#!/usr/bin/env python3
"""Check a finished paper build: LaTeX log problems, the main-text page count,
the PDF text layer, anonymity of the blind build and leftovers in a build.

Each subcommand reads one build job from BUILD_DIR as paper/Makefile writes it:
BUILD_DIR/<job>.pdf and BUILD_DIR/aux/<job>/<job>.{log,blg,fls,aux}. It prints
one line per finding and exits 1 when a finding fails the check.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

LOG_PATTERNS = (
    ("undefined reference", re.compile(r"Reference [`']([^']+)' on page \S+ undefined")),
    ("undefined citation", re.compile(r"Citation [`']([^']+)' on page \S+ undefined")),
    ("multiply defined label", re.compile(r"Label [`']([^']+)' multiply defined")),
    ("missing file", re.compile(r"File [`']([^']+)' not found")),
)
LATEX_ERROR = re.compile(r"^(?:\./)?([^\s:]+\.(?:tex|sty|cls)):(\d+): (.+)$", re.M)
BLG_MISSING = re.compile(r'I didn\'t find a database entry for "([^"]+)"')
MAIN_TEXT_END = re.compile(r"\\newlabel\{PaperMainTextEnd\}\{\{[^{}]*\}\{([^{}]*)\}")
IDENTITY = re.compile(r"\\PaperIdentity\{([^{}]+)\}")
# The identity paper/authors.tex ships with; a release declares the real one.
PLACEHOLDER_IDENTITIES = ("Template-Author-Name", "template-author@example.invalid", "Template-Institution")
LEFTOVER_MACROS = ("PaperTODO", "PaperNote", "AuthorComment", "agent")
DEFINERS = r"(?:(?:new|renew|provide)command|DeclareRobustCommand|(?:New|Renew|Provide|Declare)DocumentCommand|[egx]?def)"
DEFINITION = re.compile(r"\\" + DEFINERS + r"\b")
DECLARATION = re.compile(r"\\" + DEFINERS + r"\*?\s*(?:\{\s*\\([A-Za-z@]+)\s*\}|\\([A-Za-z@]+))")
AUTHOR_COMMENT_CALL = re.compile(r"\\AuthorComment(?![A-Za-z@])")
UNDERSCORE_TOKEN = re.compile(r"[A-Za-z0-9.:/-]*[A-Za-z0-9](?:\\_[A-Za-z0-9.:/-]*[A-Za-z0-9])+")
SOURCE_SUFFIXES = {".tex", ".sty", ".cls", ""}
UNREFERENCED_DATA_SUFFIXES = {
    ".csv", ".tsv", ".json", ".jsonl", ".yaml", ".yml", ".md",
    ".py", ".sh", ".ipynb", ".parquet", ".db", ".sqlite", ".log",
}
XHTML_NS = "{http://www.w3.org/1999/xhtml}"
PAGE_NUM_RE = re.compile(r"^(\d+|[ivxlcdm]+)$", re.IGNORECASE)


def job_files(build_dir: Path, job: str) -> dict[str, Path]:
    aux = build_dir / "aux" / job
    return {
        "pdf": build_dir / f"{job}.pdf",
        "log": aux / f"{job}.log",
        "blg": aux / f"{job}.blg",
        "fls": aux / f"{job}.fls",
        "aux": aux / f"{job}.aux",
        "bbl": aux / f"{job}.bbl",
    }


def active(text: str) -> str:
    """Drop TeX comments from one line or many, keeping an escaped percent sign."""
    return "\n".join(re.split(r"(?<!\\)%", line, maxsplit=1)[0] for line in text.split("\n"))


def lines_of(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def shown(path: Path, paper: Path) -> str:
    return path.relative_to(paper.parent).as_posix()


def paper_sources(files: dict[str, Path], paper: Path) -> list[Path]:
    """The files under paper/ that the build read, from the recorder file."""
    if not files["fls"].is_file():
        raise SystemExit(f"ERROR missing {files['fls']}; build the job first")
    pwd = paper
    found: list[Path] = []
    for line in lines_of(files["fls"]):
        if line.startswith("PWD "):
            pwd = Path(line[4:])
            continue
        if not line.startswith("INPUT "):
            continue
        path = Path(line[6:])
        path = (path if path.is_absolute() else pwd / path).resolve()
        if path.suffix not in SOURCE_SUFFIXES or not path.is_file():
            continue
        try:
            path.relative_to(paper)
        except ValueError:
            continue
        if path not in found:
            found.append(path)
    return found


def pdf_text(pdf: Path) -> str:
    if shutil.which("pdftotext") is None:
        raise SystemExit("ERROR pdftotext is required (poppler-utils)")
    if not pdf.is_file():
        raise SystemExit(f"ERROR missing {pdf}; build the job first")
    return subprocess.run(["pdftotext", str(pdf), "-"], check=True, capture_output=True, text=True).stdout


def pdf_info(pdf: Path) -> str:
    if shutil.which("pdfinfo") is None:
        raise SystemExit("ERROR pdfinfo is required (poppler-utils)")
    return subprocess.run(["pdfinfo", str(pdf)], check=True, capture_output=True, text=True).stdout


def locate(paper: Path, key: str) -> list[str]:
    hits = []
    for path in sorted(paper.rglob("*.tex")):
        for number, line in enumerate(lines_of(path), 1):
            if key in active(line):
                hits.append(f"{shown(path, paper)}:{number}")
    return hits[:3]


def cmd_log(args: argparse.Namespace) -> int:
    files = job_files(args.build_dir, args.job)
    if not files["log"].is_file():
        print(f"ERROR {args.job}: no log at {files['log']}")
        return 1
    log = files["log"].read_text(encoding="utf-8", errors="replace")
    findings: list[tuple[str, str]] = []
    for kind, pattern in LOG_PATTERNS:
        for key in dict.fromkeys(pattern.findall(log)):
            findings.append((kind, key))
    if files["blg"].is_file():
        for key in dict.fromkeys(BLG_MISSING.findall(files["blg"].read_text(errors="replace"))):
            if ("undefined citation", key) not in findings:
                findings.append(("undefined citation", key))
    failed = bool(findings)
    for kind, key in findings:
        where = ", ".join(locate(args.paper, key)) or "source location not found"
        print(f"ERROR {args.job}: {kind} {key} ({where})")
    for name, number, message in dict.fromkeys(LATEX_ERROR.findall(log)):
        if any(p.search(message) for _, p in LOG_PATTERNS):
            continue
        print(f"ERROR {args.job}: LaTeX error at paper/{name}:{number}: {message.strip()}")
        failed = True
    if not failed:
        print(f"OK {args.job}: no undefined references or citations, missing files or multiply defined labels")
    return 1 if failed else 0


def main_text_pages(files: dict[str, Path]) -> int | None:
    if not files["aux"].is_file():
        return None
    match = MAIN_TEXT_END.search(files["aux"].read_text(encoding="utf-8", errors="replace"))
    return int(match.group(1)) if match and match.group(1).isdigit() else None


def cmd_pages(args: argparse.Namespace) -> int:
    files = job_files(args.build_dir, args.job)
    main = main_text_pages(files)
    match = re.search(r"^Pages:\s+(\d+)", pdf_info(files["pdf"]), re.M)
    total = match.group(1) if match else "unknown"
    if main is None:
        print(f"ERROR {args.job}: cannot read the main-text page count; is \\label{{PaperMainTextEnd}} in main.tex?")
        return 1
    if args.budget.strip().lower() == "none":
        print(f"PAGES {args.job}: main text {main} pages, {total} in total; no page limit (PAGE_BUDGET=none)")
        return 0
    if not args.budget:
        level = "ERROR" if args.require_budget else "PAGES"
        print(f"{level} {args.job}: main text {main} pages, {total} in total; no page budget set"
              " (PAGE_BUDGET=<pages>, or PAGE_BUDGET=none for a release without a page limit)")
        return 1 if args.require_budget else 0
    if not args.budget.strip().isdigit():
        print(f"ERROR {args.job}: PAGE_BUDGET must be a number of pages or none, not '{args.budget}'")
        return 1
    budget = int(args.budget)
    if main <= budget:
        print(f"PAGES {args.job}: main text {main} of {budget} pages, {total} in total")
        return 0
    level = "ERROR" if args.fail_over else "PAGES"
    print(f"{level} {args.job}: main text {main} pages is OVER the budget of {budget}, {total} in total")
    return 1 if args.fail_over else 0


def cmd_underscores(args: argparse.Namespace) -> int:
    files = job_files(args.build_dir, args.job)
    tokens: list[tuple[str, str]] = []
    for path in paper_sources(files, args.paper):
        if path.suffix != ".tex":
            continue
        for number, line in enumerate(lines_of(path), 1):
            text = active(line)
            if DEFINITION.search(text):
                continue
            for token in UNDERSCORE_TOKEN.findall(text):
                tokens.append((token.replace("\\_", "_"), f"{shown(path, args.paper)}:{number}"))
    if not tokens:
        print(f"OK {args.job}: no escaped underscores in the sources to check in the PDF text layer")
        return 0
    flat = re.sub(r"[\s-]", "", pdf_text(files["pdf"]))
    missing = [(t, w) for t, w in tokens if t.replace("-", "") not in flat]
    for token, where in missing:
        print(f"ERROR {args.job}: '{token}' ({where}) lost its underscore in the PDF text layer; load T1 font encoding")
    if not missing:
        print(f"OK {args.job}: {len(tokens)} escaped underscores survive in the PDF text layer")
    return 1 if missing else 0


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).casefold()


def bbl_text(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"\\newblock|\\bibitem(\[[^\]]*\])?\{[^}]*\}", " ", text)
    return normalize(re.sub(r"[{}]", "", text.replace("~", " ").replace("\\ ", " ")))


def cmd_identity(args: argparse.Namespace) -> int:
    files = job_files(args.build_dir, args.job)
    authors = args.paper / "authors.tex"
    identities: list[str] = []
    if authors.is_file():
        for line in lines_of(authors):
            identities += [i.strip() for i in IDENTITY.findall(active(line)) if i.strip()]
    if not identities:
        print(f"ERROR no \\PaperIdentity declarations in {shown(authors, args.paper)}")
        return 1
    failed = 0
    for identity in identities:
        if identity in PLACEHOLDER_IDENTITIES:
            print(f"ERROR {args.job}: {shown(authors, args.paper)} still declares the template placeholder"
                  f" '{identity}'; declare the paper's real identity")
            failed = 1
    text = normalize(pdf_text(files["pdf"]))
    info = normalize(pdf_info(files["pdf"]))
    bibliography = bbl_text(files["bbl"])
    sources = paper_sources(files, args.paper)
    for identity in identities:
        needle = normalize(identity)
        in_text, in_bib = text.count(needle), bibliography.count(needle)
        if in_text > in_bib:
            print(f"ERROR {args.job}: '{identity}' appears {in_text} time(s) in the PDF text"
                  + (f", only {in_bib} of them explained by the bibliography" if in_bib else ""))
            failed = 1
        elif in_text:
            print(f"NOTE {args.job}: '{identity}' appears {in_text} time(s), all in the bibliography;"
                  " cite your own work in the third person")
        if needle in info:
            print(f"ERROR {args.job}: '{identity}' appears in the PDF metadata")
            failed = 1
        for path in sources:
            for number, line in enumerate(lines_of(path), 1):
                if needle in normalize(line):
                    print(f"ERROR {args.job}: '{identity}' in {shown(path, args.paper)}:{number}, a source the blind build reads")
                    failed = 1
    if not failed:
        print(f"OK {args.job}: none of {len(identities)} identity strings in the PDF text, its metadata"
              f" or the {len(sources)} sources it read")
    return failed


def definition_end(text: str, start: int) -> int:
    """Where the definition that declares a name at `start` ends: after its
    bracket and brace groups, the arguments and the body."""
    position = end = start
    while position < len(text):
        char = text[position]
        if char.isspace() or char.isdigit() or char == "#":
            position += 1
            continue
        if char not in "[{":
            break
        close = "]" if char == "[" else "}"
        depth = 0
        while position < len(text):
            if text[position] == "\\":
                position += 2
                continue
            depth += (text[position] == char) - (text[position] == close)
            position += 1
            if depth == 0:
                break
        end = position
    return end


def author_comment_names(paper: Path, sources: tuple[Path, ...] | list[Path] = ()) -> list[str]:
    """Author commands: every command paper/style/author-comments.sty declares, and
    every command another source declares with a definition that calls \\AuthorComment."""
    style = paper / "style/author-comments.sty"
    names: list[str] = []
    paths = [style] if style.is_file() else []
    paths += [path for path in sources if path.resolve() != style.resolve()]
    for path in paths:
        text = active(path.read_text(encoding="utf-8", errors="replace"))
        for match in DECLARATION.finditer(text):
            name = match.group(1) or match.group(2)
            if name in LEFTOVER_MACROS or name in names:
                continue
            if path is style or AUTHOR_COMMENT_CALL.search(text, match.end(), definition_end(text, match.end())):
                names.append(name)
    return names


def cmd_leftovers(args: argparse.Namespace) -> int:
    files = job_files(args.build_dir, args.job)
    sources = paper_sources(files, args.paper)
    names = tuple(LEFTOVER_MACROS) + tuple(author_comment_names(args.paper, sources))
    calls = re.compile(r"\\(" + "|".join(re.escape(name) for name in names) + r")(?![A-Za-z@])")
    failed = 0
    for path in sources:
        text = active(path.read_text(encoding="utf-8", errors="replace"))
        definitions = [(match.start(), definition_end(text, match.end())) for match in DECLARATION.finditer(text)]
        lines = text.split("\n")
        for match in calls.finditer(text):
            number = text.count("\n", 0, match.start()) + 1
            if any(start <= match.start() < end for start, end in definitions) or DEFINITION.search(lines[number - 1]):
                continue
            print(f"ERROR {args.job}: unresolved \\{match.group(1)} in {shown(path, args.paper)}:{number}")
            failed = 1
    for line in pdf_text(files["pdf"]).splitlines():
        if re.search(r"\bTODO\b", line):
            print(f"ERROR {args.job}: 'TODO' in the PDF text: {line.strip()[:80]}")
            failed = 1
    if not failed:
        checked = ", ".join("\\" + name for name in names)
        print(f"OK {args.job}: no unresolved \\PaperTODO, \\PaperNote or author comment (checked: {checked})")
    return failed


def all_recorded_inputs(files: dict[str, Path], paper: Path) -> set[Path]:
    """Every file under paper/ that the build recorder (.fls) opened."""
    if not files["fls"].is_file():
        raise SystemExit(f"ERROR missing {files['fls']}; build the job first")
    pwd = paper
    opened: set[Path] = set()
    for line in lines_of(files["fls"]):
        if line.startswith("PWD "):
            pwd = Path(line[4:])
        elif line.startswith("INPUT "):
            raw = Path(line[6:])
            candidate = (raw if raw.is_absolute() else pwd / raw).resolve()
            try:
                candidate.relative_to(paper)
            except ValueError:
                continue
            opened.add(candidate)
    return opened


def unreferenced_paper_files(paper: Path, opened: set[Path]) -> list[Path]:
    """Development metadata, data or script files sitting under paper/ that
    neither the build recorder nor any active paper source references."""
    candidates = [
        path.resolve()
        for path in sorted(paper.rglob("*"))
        if path.is_file() and path.suffix.lower() in UNREFERENCED_DATA_SUFFIXES
    ]
    if not candidates:
        return []
    haystack_parts: list[str] = []
    for source in sorted(paper.rglob("*")):
        if not source.is_file():
            continue
        if source.suffix in {".tex", ".sty", ".cls", ".bib"} or source.name == "Makefile":
            text = source.read_text(encoding="utf-8", errors="replace")
            haystack_parts.append(active(text) if source.suffix in {".tex", ".sty", ".cls"} else text)
    haystack = "\n".join(haystack_parts)
    unreferenced: list[Path] = []
    for candidate in candidates:
        if candidate in opened:
            continue
        rel = candidate.relative_to(paper).as_posix()
        if rel in haystack or candidate.name in haystack:
            continue
        unreferenced.append(candidate)
    return unreferenced


def pdf_bbox_xml(pdf: Path) -> str:
    if shutil.which("pdftotext") is None:
        raise SystemExit("ERROR pdftotext is required (poppler-utils)")
    if not pdf.is_file():
        raise SystemExit(f"ERROR missing {pdf}; build the job first")
    return subprocess.run(["pdftotext", "-bbox-layout", str(pdf), "-"], check=True, capture_output=True, text=True).stdout


def right_margin_overflows(xml: str, tolerance: float = 4.0) -> list[tuple[int, float, str]]:
    """Advisory check for lines protruding past the page's right text margin."""
    clean = re.sub(r"<!DOCTYPE[^>]*>", "", xml)
    root = ET.fromstring(clean)
    all_x0: list[float] = []
    all_x1: list[float] = []
    parsed_pages: list[tuple[int, float, list[tuple[float, float, str]]]] = []
    for number, page in enumerate(root.iter(XHTML_NS + "page"), 1):
        width = float(page.get("width", "0"))
        page_lines: list[tuple[float, float, str]] = []
        for elem in page.iter(XHTML_NS + "line"):
            words = [w.text or "" for w in elem.iter(XHTML_NS + "word") if (w.text or "").strip()]
            if not words:
                continue
            text = " ".join(words)
            if PAGE_NUM_RE.match(text.strip()):
                continue
            x0, x1 = float(elem.get("xMin", "0")), float(elem.get("xMax", "0"))
            page_lines.append((x0, x1, text))
            all_x0.append(x0)
            all_x1.append(x1)
        parsed_pages.append((number, width, page_lines))
    if len(all_x0) < 3:
        return []
    ordered_x0 = sorted(all_x0)
    ordered_x1 = sorted(all_x1)
    p05_left = ordered_x0[int(0.05 * (len(ordered_x0) - 1))]
    p75_right = ordered_x1[int(0.75 * (len(ordered_x1) - 1))]
    findings: list[tuple[int, float, str]] = []
    for number, width, page_lines in parsed_pages:
        boundary = max(p75_right, width - p05_left) if width > 0 else p75_right
        for _, x1, text in page_lines:
            if x1 > boundary + tolerance:
                findings.append((number, x1 - boundary, text))
    return findings


def cmd_hygiene(args: argparse.Namespace) -> int:
    """Advisory warnings for unreferenced data/metadata files under paper/ and
    lines overflowing the right text margin (never fails existing builds)."""
    files = job_files(args.build_dir, args.job)
    opened = all_recorded_inputs(files, args.paper)
    unreferenced = unreferenced_paper_files(args.paper, opened)
    for path in unreferenced:
        print(
            f"WARN {args.job}: unreferenced file in paper/: {shown(path, args.paper)}; "
            "move development metadata or scripts to .agents/ or reference it explicitly"
        )
    overflows = right_margin_overflows(pdf_bbox_xml(files["pdf"]))
    for page_no, excess, text in overflows:
        snippet = text.strip()[:60]
        print(
            f"WARN {args.job}: page {page_no} line overflows right text margin by {excess:.1f}pt "
            f"('{snippet}'); inspect wide tables/\\multicolumn or run page_measure.py overflows"
        )
    if not unreferenced and not overflows:
        print(f"OK {args.job}: paper/ tree hygiene and page right margins clean")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", type=Path, required=True)
    parser.add_argument("--paper", type=Path, default=Path("paper"))
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func in (("log", cmd_log), ("pages", cmd_pages), ("underscores", cmd_underscores),
                       ("identity", cmd_identity), ("leftovers", cmd_leftovers), ("hygiene", cmd_hygiene)):
        command = sub.add_parser(name)
        command.add_argument("job")
        command.set_defaults(func=func)
        if name == "pages":
            command.add_argument("--budget", default="")
            command.add_argument("--fail-over", action="store_true")
            command.add_argument("--require-budget", action="store_true")
    args = parser.parse_args()
    args.paper = args.paper.resolve()
    args.build_dir = args.build_dir.resolve()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
