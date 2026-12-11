#!/usr/bin/env python3
"""Measure the rendered pages of a build: short last lines, stretched word
spacing, columns that end early, and the height a section takes.

    page_measure.py last-lines    [--below 0.33] [--blocks]
    page_measure.py word-spacing  [--factor 1.8]
    page_measure.py column-gaps   [--lines 1.5] [--pair-limit 0.65]
    page_measure.py overflows     [--tolerance 3.0]
    page_measure.py section-height --from TEXT [--to TEXT]

Every command reads the line boxes of `pdftotext -bbox-layout` (poppler) and
takes --pdf, --aux, --part main|appendix|all, --pages FIRST-LAST and --columns.
Without --pages the range comes from the aux file of the same build: the main
text ends on the page of \\label{PaperMainTextEnd}, the appendix starts on the
page of appendix A. The defaults measure the blind build. The output lists
candidates for a person to confirm on the page; it is not a check and exits 0
unless the input is unusable.
"""

from __future__ import annotations

import argparse
import re
import shutil
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

NS = "{http://www.w3.org/1999/xhtml}"
PAGE_NUMBER = re.compile(r"^(\d+|[ivxlcdm]+)$", re.IGNORECASE)


@dataclass
class Line:
    page: int
    x0: float
    y0: float
    x1: float
    y1: float
    words: list[tuple[float, float, str]] = field(default_factory=list)
    column: int = 0

    @property
    def text(self) -> str:
        return " ".join(word for _, _, word in self.words)

    @property
    def height(self) -> float:
        return self.y1 - self.y0


@dataclass
class Page:
    number: int
    width: float
    height: float
    lines: list[Line]
    word_boxes: list[tuple[float, float, float, float, str]] = field(default_factory=list)


def parse(xml: str, first: int) -> list[Page]:
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", xml))
    pages = []
    for offset, page in enumerate(root.iter(NS + "page")):
        number = first + offset
        lines = []
        word_boxes = []
        for element in page.iter(NS + "line"):
            words = []
            for w in element.iter(NS + "word"):
                x0, y0, x1, y1 = (float(w.get("xMin")), float(w.get("yMin")),
                                  float(w.get("xMax")), float(w.get("yMax")))
                text = w.text or ""
                words.append((x0, x1, text))
                word_boxes.append((x0, y0, x1, y1, text))
            if not words:
                continue
            lines.append(Line(number, float(element.get("xMin")), float(element.get("yMin")),
                              float(element.get("xMax")), float(element.get("yMax")), words))
        pages.append(Page(number, float(page.get("width")), float(page.get("height")), lines, word_boxes))
    return pages


def extract(pdf: Path, first: int, last: int) -> list[Page]:
    if not shutil.which("pdftotext"):
        raise SystemExit("page_measure: pdftotext (poppler) is not on PATH")
    out = subprocess.run(["pdftotext", "-bbox-layout", "-f", str(first), "-l", str(last), str(pdf), "-"],
                         capture_output=True, text=True, check=True)
    return parse(out.stdout, first)


def aux_pages(aux: Path) -> tuple[int | None, int | None]:
    """The page of PaperMainTextEnd and the first page of appendix A."""
    end = start = None
    for line in aux.read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.match(r"\\newlabel\{PaperMainTextEnd\}\{\{[^}]*\}\{(\d+)\}", line)
        if match:
            end = int(match.group(1))
        match = re.search(r"\\contentsline \{section\}.*\{(\d+)\}\{appendix\.A\}", line)
        if match and start is None:
            start = int(match.group(1))
    return end, start


def page_count(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    match = re.search(r"^Pages:\s+(\d+)", out, re.MULTILINE)
    if not match:
        raise SystemExit(f"page_measure: no page count for {pdf}")
    return int(match.group(1))


def page_range(args: argparse.Namespace) -> tuple[int, int]:
    if args.pages:
        first, _, last = args.pages.partition("-")
        return int(first), int(last or first)
    total = page_count(args.pdf)
    if args.part == "all":
        return 1, total
    if not args.aux.is_file():
        raise SystemExit(f"page_measure: {args.aux} is missing; build first or pass --pages")
    end, start = aux_pages(args.aux)
    if args.part == "main":
        if end is None:
            raise SystemExit(f"page_measure: no PaperMainTextEnd label in {args.aux}; pass --pages")
        return 1, end
    if start is None:
        raise SystemExit(f"page_measure: no appendix A in {args.aux}; pass --pages")
    return start, total


def assign_columns(pages: list[Page], columns: int | None) -> int:
    """Set each line's column (1..n, 0 for a line across columns); return n."""
    if columns is None:
        left = right = across = 0
        for page in pages:
            middle = page.width / 2
            for line in page.lines:
                if line.x1 < middle:
                    left += 1
                elif line.x0 > middle:
                    right += 1
                else:
                    across += 1
        total = left + right + across
        columns = 2 if total and left > 0.3 * total and right > 0.3 * total else 1
    for page in pages:
        for line in page.lines:
            if columns == 1:
                line.column = 1
                continue
            share = page.width / columns
            first = int(line.x0 // share) + 1
            last = int((line.x1 - 0.01) // share) + 1
            line.column = first if first == last else 0
    return columns


def body(pages: list[Page]) -> list[Line]:
    return [line for page in pages for line in page.lines
            if line.column and not PAGE_NUMBER.match(line.text.strip())]


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))]


def geometry(lines: list[Line]) -> dict[int, tuple[float, float]]:
    """Each column's left and right edge, from the lines of all measured pages."""
    edges = {}
    for column in sorted({line.column for line in lines}):
        mine = [line for line in lines if line.column == column]
        edges[column] = (percentile([l.x0 for l in mine], 0.05), percentile([l.x1 for l in mine], 0.9))
    return edges


def line_pitch(lines: list[Line]) -> float:
    steps = []
    ordered = sorted(lines, key=lambda l: (l.page, l.column, l.y0))
    for before, after in zip(ordered, ordered[1:]):
        if (before.page, before.column) == (after.page, after.column):
            step = after.y0 - before.y0
            if step > 0:
                steps.append(step)
    return statistics.median(steps) if steps else 12.0


def ordered(lines: list[Line]) -> list[Line]:
    return sorted(lines, key=lambda l: (l.page, l.column, l.y0))


def text_height(lines: list[Line]) -> float:
    return statistics.median(line.height for line in lines)


def last_lines(lines: list[Line], below: float, tolerance: float = 2.0) -> list[tuple[Line, float]]:
    edges = geometry(lines)
    larger = 1.1 * text_height(lines)
    found = []
    for line in ordered(lines):
        left, right = edges[line.column]
        if right - line.x1 <= tolerance or line.height > larger:
            continue
        fill = (line.x1 - left) / (right - left)
        if fill < below:
            found.append((line, fill))
    return found


def span_last_lines(pages: list[Page], body_lines: list[Line], below: float,
                    tolerance: float = 2.0) -> tuple[list[tuple[Line, float]], set[int]]:
    """Detect short last lines of full-width spanning blocks (e.g. figure*/table* captions)."""
    if not body_lines:
        return [], set()
    edges = geometry(body_lines)
    if len(edges) < 2:
        return [], set()
    span_left = min(left for left, _ in edges.values())
    span_right = max(right for _, right in edges.values())
    span_width = span_right - span_left
    if span_width <= 0:
        return [], set()
    pitch = line_pitch(body_lines)
    larger = 1.1 * text_height(body_lines)
    found: list[tuple[Line, float]] = []
    consumed: set[int] = set()
    for page in pages:
        seq = sorted((l for l in page.lines if not PAGE_NUMBER.match(l.text.strip())), key=lambda l: (l.y0, l.x0))
        i = 0
        while i < len(seq):
            if seq[i].column != 0 or seq[i].x0 > span_left + 12.0 or seq[i].height > larger:
                i += 1
                continue
            block = [seq[i]]
            j = i + 1
            while j < len(seq):
                nxt = seq[j]
                if (nxt.y0 - block[-1].y0 <= 1.8 * pitch and nxt.height <= larger
                        and abs(nxt.x0 - block[0].x0) <= 12.0
                        and (nxt.column == 0 or nxt.column == 1)):
                    block.append(nxt)
                    j += 1
                else:
                    break
            if any(span_right - b.x1 <= 12.0 for b in block[:-1]) or (len(block) >= 2 and any(b.column == 0 for b in block[:-1])):
                tail = block[-1]
                if span_right - tail.x1 > tolerance:
                    fill = (tail.x1 - span_left) / span_width
                    if fill < below:
                        found.append((tail, fill))
                        consumed.add(id(tail))
            i = j
    return found, consumed


def indented_list_last_lines(lines: list[Line], below: float,
                             tolerance: float = 2.0) -> list[tuple[Line, float, str]]:
    """Detect short or single-word last lines of indented list items, skipping verbatim blocks."""
    if not lines:
        return []
    edges = geometry(lines)
    pitch = line_pitch(lines)
    body_h = text_height(lines)
    found: list[tuple[Line, float, str]] = []
    seq = ordered(lines)
    i = 0
    while i < len(seq):
        line = seq[i]
        left, right = edges[line.column]
        if line.x0 <= left + tolerance or line.height > 1.1 * body_h or line.height < 0.75 * body_h:
            i += 1
            continue
        block = [line]
        j = i + 1
        while j < len(seq):
            nxt = seq[j]
            if ((nxt.page, nxt.column) == (line.page, line.column)
                    and 0 < nxt.y0 - block[-1].y0 <= 1.8 * pitch
                    and abs(nxt.x0 - line.x0) <= tolerance
                    and 0.75 * body_h <= nxt.height <= 1.1 * body_h):
                block.append(nxt)
                j += 1
            else:
                break
        if len(block) >= 2:
            block_left = min(b.x0 for b in block)
            width = right - block_left
            if width > 0:
                reached_edge = any(right - b.x1 <= 12.0 for b in block[:-1])
                short_prefix = sum(1 for b in block[:-1] if (b.x1 - block_left) / width < 0.70)
                if reached_edge and not (len(block) >= 4 and short_prefix >= 3):
                    tail = block[-1]
                    if right - tail.x1 > tolerance:
                        fill = (tail.x1 - block_left) / width
                        if len(tail.words) == 1:
                            found.append((tail, fill, "single-word list tail"))
                        elif fill < below:
                            found.append((tail, fill, "short list tail"))
        i = j
    return found


def table_cell_last_lines(pages: list[Page], cell_below: float = 0.30,
                          min_height: float = 5.5, max_height: float = 7.75) -> list[tuple[int, float, str, str]]:
    """Detect orphan last lines in small-font multi-line table cells (5.5-7.75 pt)."""
    found: list[tuple[int, float, str, str]] = []
    for page in pages:
        small = [wb for wb in page.word_boxes
                 if min_height <= (wb[3] - wb[1]) <= max_height and wb[4].strip()]
        if not small:
            continue
        small.sort(key=lambda wb: (round(wb[1] / 1.5), wb[0]))
        rows: list[list[tuple[float, float, float, float, str]]] = []
        for wb in small:
            if not rows or abs(wb[1] - rows[-1][0][1]) > 1.5:
                rows.append([wb])
            else:
                rows[-1].append(wb)
        segments: list[tuple[float, float, float, float, list[str]]] = []
        for row in rows:
            row.sort(key=lambda wb: wb[0])
            cur = [row[0]]
            for wb in row[1:]:
                h = max(cur[-1][3] - cur[-1][1], wb[3] - wb[1])
                if wb[0] - cur[-1][2] > 2.5 * h:
                    segments.append((cur[0][0], min(c[1] for c in cur), cur[-1][2],
                                     max(c[3] for c in cur), [c[4] for c in cur]))
                    cur = [wb]
                else:
                    cur.append(wb)
            segments.append((cur[0][0], min(c[1] for c in cur), cur[-1][2],
                             max(c[3] for c in cur), [c[4] for c in cur]))
        segments.sort(key=lambda s: (s[1], s[0]))
        used = [False] * len(segments)
        for idx, seg in enumerate(segments):
            if used[idx]:
                continue
            used[idx] = True
            cell = [seg]
            for k in range(idx + 1, len(segments)):
                if used[k]:
                    continue
                cand = segments[k]
                prev = cell[-1]
                h = max(prev[3] - prev[1], cand[3] - cand[1])
                dy = cand[1] - prev[1]
                if dy > 1.8 * h:
                    break
                if dy > 0 and abs(cand[0] - cell[0][0]) <= 2.5:
                    cell.append(cand)
                    used[k] = True
            if len(cell) < 2:
                continue
            cell_left = min(c[0] for c in cell)
            cell_right = max(c[2] for c in cell)
            width = cell_right - cell_left
            if width <= 0:
                continue
            prev_text = " ".join(cell[-2][4])
            tail = cell[-1]
            tail_text = " ".join(tail[4])
            fill = (tail[2] - cell_left) / width
            reason = None
            if prev_text.rstrip().endswith("-") and (len(tail[4]) == 1 or fill < cell_below):
                reason = "hyphenated cell tail"
            elif len(tail[4]) == 1:
                reason = "single-word cell tail"
            elif fill < cell_below:
                reason = "short cell tail"
            if reason is not None:
                found.append((page.number, fill, reason, tail_text))
    return found


def gaps(line: Line) -> list[float]:
    return [after[0] - before[1] for before, after in zip(line.words, line.words[1:])]


def word_spacing(lines: list[Line], factor: float, tolerance: float = 2.0) -> list[tuple[Line, float, float]]:
    edges = geometry(lines)
    full = [line for line in lines if edges[line.column][1] - line.x1 <= tolerance and len(line.words) > 2]
    found = []
    for page in sorted({line.page for line in full}):
        mine = [line for line in full if line.page == page]
        everything = [gap for line in mine for gap in gaps(line)]
        if not everything:
            continue
        typical = statistics.median(everything)
        for line in mine:
            spacing = statistics.median(gaps(line))
            if typical > 0 and spacing > factor * typical:
                found.append((line, spacing, spacing / typical))
    return sorted(found, key=lambda item: (item[0].page, item[0].column, item[0].y0))


def column_gaps(lines: list[Line], limit: float) -> tuple[list[tuple[int, int, float]], int]:
    pitch = line_pitch(lines)
    bottoms: dict[tuple[int, int], float] = {}
    for line in lines:
        key = (line.page, line.column)
        bottoms[key] = max(bottoms.get(key, 0.0), line.y1)
    last = max(page for page, _ in bottoms)
    floor = max(bottom for (page, _), bottom in bottoms.items() if page != last) if len(
        {page for page, _ in bottoms}) > 1 else max(bottoms.values())
    found = []
    for (page, column), bottom in sorted(bottoms.items()):
        if page == last:
            continue
        short = (floor - bottom) / pitch
        if short > limit:
            found.append((page, column, short))
    return found, last


def column_pair_gaps(lines: list[Line], pair_limit: float) -> tuple[list[tuple[int, int, float]], int]:
    """Non-last pages where left and right column bottoms differ by more than pair_limit lines."""
    pitch = line_pitch(lines)
    bottoms: dict[tuple[int, int], float] = {}
    for line in lines:
        key = (line.page, line.column)
        bottoms[key] = max(bottoms.get(key, 0.0), line.y1)
    last = max(page for page, _ in bottoms)
    pages = sorted({page for page, _ in bottoms})
    found = []
    for page in pages:
        if page == last:
            continue
        left_b = bottoms.get((page, 1))
        right_b = bottoms.get((page, 2))
        if left_b is None or right_b is None:
            continue
        diff = abs(left_b - right_b) / pitch
        if diff > pair_limit:
            shorter = 1 if left_b < right_b else 2
            found.append((page, shorter, diff))
    return found, last


def overflows(pages: list[Page], body_lines: list[Line], tolerance: float = 3.0) -> list[tuple[Line, float, str]]:
    """Detect lines protruding past the right text margin (for example unwrapped
    \\multicolumn summary rows in wide tables) or a left column's gutter edge."""
    if not body_lines:
        return []
    edges = geometry(body_lines)
    text_left = min(left for left, _ in edges.values())
    text_right = max(right for _, right in edges.values())
    col1_right = edges.get(1, (0.0, text_right))[1]
    col2_left = edges.get(2, (text_right, text_right))[0]
    found: list[tuple[Line, float, str]] = []
    for page in pages:
        margin_right = max(text_right, page.width - text_left)
        for line in sorted(page.lines, key=lambda l: (l.y0, l.x0)):
            if PAGE_NUMBER.match(line.text.strip()):
                continue
            if line.x1 > margin_right + tolerance:
                found.append((line, line.x1 - margin_right, "right-margin"))
            elif (
                len(edges) >= 2
                and line.x0 < col1_right
                and col1_right + tolerance < line.x1 < col2_left - 2.0
            ):
                found.append((line, line.x1 - col1_right, "column-gutter"))
    return found


def section_height(lines: list[Line], start: str, stop: str | None) -> tuple[Line, Line | None, float, float]:
    sequence = ordered(lines)
    begin = next((i for i, line in enumerate(sequence) if start in line.text), None)
    if begin is None:
        raise SystemExit(f"page_measure: no line contains {start!r}")
    head = sequence[begin]
    if stop is None and head.height <= 1.1 * text_height(lines):
        raise SystemExit(f"page_measure: {head.text!r} is set at text size; pass --to")
    end = None
    for i in range(begin + 1, len(sequence)):
        line = sequence[i]
        if stop is not None:
            if stop in line.text:
                end = i
                break
        elif line.height >= head.height - 0.5 and len(line.words) <= 12:
            end = i
            break
    tops: dict[tuple[int, int], float] = {}
    bottoms: dict[tuple[int, int], float] = {}
    for line in lines:
        key = (line.page, line.column)
        tops[key] = min(tops.get(key, line.y0), line.y0)
        bottoms[key] = max(bottoms.get(key, 0.0), line.y1)
    floor = max(bottoms.values())
    ceiling = statistics.median(tops.values())
    span = sequence[begin:end] if end is not None else sequence[begin:]
    after = (sequence[end].page, sequence[end].column) if end is not None else None
    keys = sorted({(line.page, line.column) for line in span})
    used = 0.0
    for key in keys:
        top = min(line.y0 for line in span if (line.page, line.column) == key)
        if key == after:
            bottom = sequence[end].y0
        elif key == keys[-1] and after is None:
            bottom = max(line.y1 for line in span if (line.page, line.column) == key)
        else:
            bottom = floor
        used += bottom - top
    return head, sequence[end] if end is not None else None, used / (floor - ceiling), used / line_pitch(lines)


def where(line: Line, columns: int) -> str:
    return f"p{line.page}" + (f" col {line.column}" if columns > 1 else "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--pdf", type=Path, default=Path(".project/build/blind.pdf"))
    common.add_argument("--aux", type=Path, default=None, help="default: the aux file of the --pdf build")
    common.add_argument("--part", choices=("main", "appendix", "all"), default="main")
    common.add_argument("--pages", help="FIRST-LAST; overrides --part")
    common.add_argument("--columns", type=int, choices=(1, 2), help="default: detected from the line boxes")
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("last-lines", parents=[common], help="lines that stop short of the column or span end")
    one.add_argument("--below", type=float, default=0.33, help="list fills below this share (LAST_LINE_FILL)")
    one.add_argument("--blocks", action="store_true",
                     help="also check indented list items and small-font multi-line table cells (5.5-7.75 pt)")
    two = commands.add_parser("word-spacing", parents=[common], help="justified lines with stretched spaces")
    two.add_argument("--factor", type=float, default=1.8, help="median space above this multiple of the page's")
    three = commands.add_parser("column-gaps", parents=[common], help="columns that end above the text area")
    three.add_argument("--lines", type=float, default=1.5, help="list gaps above this many lines")
    three.add_argument("--pair-limit", type=float, default=None,
                       help="also list non-last pages where left/right column bottoms differ by more than this many lines")
    five = commands.add_parser("overflows", parents=[common],
                               help="lines protruding past the column gutter or right text margin")
    five.add_argument("--tolerance", type=float, default=3.0,
                      help="excess width in pt beyond the text boundary before listing (default 3.0)")
    four = commands.add_parser("section-height", parents=[common], help="the column height a section takes")
    four.add_argument("--from", dest="start", required=True, help="text of the section's heading line")
    four.add_argument("--to", dest="stop", help="text of the first line after it; default the next heading")
    args = parser.parse_args()
    if args.aux is None:
        args.aux = args.pdf.parent / "aux" / args.pdf.stem / (args.pdf.stem + ".aux")
    if not args.pdf.is_file():
        raise SystemExit(f"page_measure: {args.pdf} is missing; build first")
    first, last = page_range(args)
    pages = extract(args.pdf, first, last)
    columns = assign_columns(pages, args.columns)
    lines = body(pages)
    if not lines:
        raise SystemExit(f"page_measure: no text on pages {first}-{last}")
    print(f"{args.pdf} pages {first}-{last}, {columns} column(s)")
    if args.command == "last-lines":
        spans, consumed = span_last_lines(pages, lines, args.below)
        found = [(line, fill) for line, fill in last_lines(lines, args.below) if id(line) not in consumed]
        for line, fill in found:
            print(f"{where(line, columns)}  fill {fill:.2f}  {line.text}")
        for line, fill in spans:
            print(f"p{line.page} span  fill {fill:.2f}  {line.text}")
        print(f"{len(found)} column line(s) and {len(spans)} span line(s) below {args.below:.2f}; "
              "headings, display math, footnotes and verbatim boxes are judged on the page")
        if args.blocks:
            lists = indented_list_last_lines(lines, args.below)
            cells = table_cell_last_lines(pages)
            for line, fill, kind in lists:
                print(f"{where(line, columns)}  {kind} fill {fill:.2f}  {line.text}")
            for page_no, fill, kind, text in cells:
                print(f"p{page_no} table  {kind} fill {fill:.2f}  {text}")
            print(f"{len(lists)} indented list tail(s) and {len(cells)} small-font table cell tail(s)")
    elif args.command == "word-spacing":
        found = word_spacing(lines, args.factor)
        for line, spacing, ratio in found:
            print(f"{where(line, columns)}  space {spacing:.1f}pt ({ratio:.1f}x)  {line.text}")
        print(f"{len(found)} justified line(s) above {args.factor:.1f}x the page's median space")
    elif args.command == "column-gaps":
        found, final = column_gaps(lines, args.lines)
        for page, column, short in found:
            print(f"p{page}" + (f" col {column}" if columns > 1 else "") + f"  ends {short:.1f} lines early")
        print(f"{len(found)} column(s) more than {args.lines:.1f} lines short; page {final} is judged by eye")
        if args.pair_limit is not None and columns > 1:
            pairs, _ = column_pair_gaps(lines, args.pair_limit)
            for page, shorter, diff in pairs:
                print(f"p{page} pair  col {shorter} shorter by {diff:.2f} lines")
            print(f"{len(pairs)} page(s) with left/right bottom difference above {args.pair_limit:.2f} lines")
    elif args.command == "overflows":
        found = overflows(pages, lines, args.tolerance)
        for line, excess, kind in found:
            loc = where(line, columns) if line.column else f"p{line.page} span"
            print(f"{loc}  {kind} +{excess:.1f}pt  {line.text}")
        print(f"{len(found)} overflowing line(s) beyond {args.tolerance:.1f}pt tolerance")
    else:
        head, stop, share, count = section_height(lines, args.start, args.stop)
        print(f"from {where(head, columns)}: {head.text}")
        print(f"to   {where(stop, columns) + ': ' + stop.text if stop else 'the end of the range'}")
        print(f"{share:.2f} column(s), about {count:.0f} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
