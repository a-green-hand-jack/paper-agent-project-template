#!/usr/bin/env python3
"""Run a locked reference tool under a deadline that covers its whole process
tree, keep its caches free of credentials, and spare it a keyless OpenAlex."""
from __future__ import annotations

import json
import os
import signal
import sqlite3
import subprocess
import time
from pathlib import Path
from typing import Callable

CREDENTIAL_VARIABLES = ("OPENALEX_API_KEY", "S2_API_KEY")
CIRCUIT_KEY = "__bibtex_updater_circuit_open_until__"
GRACE_SECONDS = 3.0


class BoundedResult:
    def __init__(self, returncode: int | None, stdout: str, stderr: str) -> None:
        self.returncode = returncode  # None when the deadline ended the run
        self.stdout = stdout
        self.stderr = stderr

    @property
    def timed_out(self) -> bool:
        return self.returncode is None


def _signal_group(group: int, sig: int) -> None:
    try:
        os.killpg(group, sig)
    except (ProcessLookupError, PermissionError):
        pass


def run_bounded(
    command: list[str],
    *,
    cwd: Path,
    env: dict[str, str],
    timeout: float,
    on_tick: Callable[[], None] | None = None,
    tick_interval: float = 2.0,
) -> BoundedResult:
    """Run command in a new process group. At the deadline (or on external
    SIGTERM/SIGINT) the whole group is stopped: `uv run` leaves its child in
    that group, and killing uv alone leaves the checker running and writing its
    report and cache."""
    process = subprocess.Popen(
        command, cwd=cwd, env=env, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True,
    )
    deadline = time.monotonic() + max(1.0, timeout)
    step = max(0.1, tick_interval)
    previous_handlers: dict[int, object] = {}

    def _forward_signal(signum: int, _frame: object) -> None:
        _signal_group(process.pid, signal.SIGTERM)
        if on_tick is not None:
            on_tick()
        raise KeyboardInterrupt(f"received signal {signum}")

    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            previous_handlers[sig] = signal.getsignal(sig)
            signal.signal(sig, _forward_signal)
        except ValueError:
            pass

    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            wait_slice = remaining if on_tick is None else min(step, remaining)
            try:
                stdout, stderr = process.communicate(timeout=max(0.05, wait_slice))
                if on_tick is not None:
                    on_tick()
                return BoundedResult(process.returncode, stdout, stderr)
            except subprocess.TimeoutExpired:
                if on_tick is not None:
                    on_tick()
                if time.monotonic() >= deadline:
                    raise
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        _signal_group(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            pass
        _signal_group(process.pid, signal.SIGKILL)
        try:
            stdout, stderr = process.communicate(timeout=GRACE_SECONDS)
        except subprocess.TimeoutExpired:
            # A descendant that left the group still holds the pipes.
            process.kill()
            stdout = stderr = ""
        if on_tick is not None:
            on_tick()
        if isinstance(exc, KeyboardInterrupt):
            raise SystemExit(143) from exc
        return BoundedResult(None, stdout or "", stderr or "")
    finally:
        for sig, handler in previous_handlers.items():
            try:
                signal.signal(sig, handler)
            except ValueError:
                pass
        if process.poll() is None:
            _signal_group(process.pid, signal.SIGKILL)
            process.wait()


def skip_keyless_openalex(cache_file: Path, env: dict[str, str], seconds: float) -> bool:
    """Open the locked tool's own OpenAlex circuit for a run without a key, and
    close it for a run with one. Keyless OpenAlex allows about 100 searches a
    day per address; once they are spent it answers 429 with a Retry-After of
    hours, which bibtex-updater 1.6.1 waits out (bibtex-check) or retries for
    minutes per request (bibtex-update). Returns True when OpenAlex is skipped."""
    keyless = not env.get("OPENALEX_API_KEY", "").strip()
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(cache_file)
    try:
        # The table and key of bibtex-updater's SqliteCache and HttpClient circuit state.
        connection.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, value TEXT NOT NULL, timestamp REAL NOT NULL)")
        row = connection.execute("SELECT value FROM cache WHERE key = ?", (CIRCUIT_KEY,)).fetchone()
        try:
            state = json.loads(row[0]) if row else {}
        except json.JSONDecodeError:
            state = {}
        state = state if isinstance(state, dict) else {}
        if keyless:
            state["openalex"] = time.time() + seconds
        else:
            state.pop("openalex", None)
        connection.execute("INSERT OR REPLACE INTO cache (key, value, timestamp) VALUES (?, ?, ?)",
                           (CIRCUIT_KEY, json.dumps(state), time.time()))
        connection.commit()
    finally:
        connection.close()
    return keyless


def credential_values(env: dict[str, str]) -> list[str]:
    return [value for name in CREDENTIAL_VARIABLES if (value := env.get(name, "").strip())]


def scrub_cache(directory: Path, secrets: list[str]) -> list[str]:
    """Remove every cached row whose request or response holds a credential, so
    the cache can be kept between CI runs. A request URL can carry an API key
    (OpenAlex takes it as a query parameter). Returns the files changed."""
    changed: list[str] = []
    if not secrets or not directory.is_dir():
        return changed
    for path in sorted(directory.glob("*.db")):
        connection = sqlite3.connect(path)
        try:
            tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
            removed = 0
            for table in tables:
                columns = [row[1] for row in connection.execute(f'PRAGMA table_info("{table}")')]
                condition = " OR ".join(f'instr(CAST("{column}" AS TEXT), ?) > 0' for column in columns)
                for secret in secrets:
                    removed += connection.execute(
                        f'DELETE FROM "{table}" WHERE {condition}', [secret] * len(columns)
                    ).rowcount
            connection.commit()
            if removed:
                connection.execute("VACUUM")  # deleted rows must not survive in free pages
                changed.append(path.name)
            connection.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        finally:
            connection.close()
    # Whatever still holds a credential (another file, a write-ahead log) goes.
    for path in sorted(directory.iterdir()):
        if path.is_file() and any(secret.encode() in path.read_bytes() for secret in secrets):
            path.unlink()
            changed.append(path.name)
    return changed
