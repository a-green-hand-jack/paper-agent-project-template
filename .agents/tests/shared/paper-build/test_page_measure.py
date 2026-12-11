from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
TOOL = ROOT / ".agents/scripts/shared/paper-build/page_measure.py"
SPEC = importlib.util.spec_from_file_location("page_measure", TOOL)
measure = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = measure
SPEC.loader.exec_module(measure)


def line(y: float, words: list[tuple[float, float, str]], height: float = 10.0) -> str:
    inner = "".join(f'<word xMin="{a}" yMin="{y}" xMax="{b}" yMax="{y + height}">{w}</word>' for a, b, w in words)
    return (f'<line xMin="{words[0][0]}" yMin="{y}" xMax="{words[-1][1]}" yMax="{y + height}">'
            f"{inner}</line>")


def spaced(left: float, right: float, count: int, gap: float) -> list[tuple[float, float, str]]:
    width = (right - left - gap * (count - 1)) / count
    return [(left + i * (width + gap), left + i * (width + gap) + width, f"w{i}") for i in range(count)]


def page(lines: list[str]) -> str:
    return '<page width="600" height="800"><flow><block>' + "".join(lines) + "</block></flow></page>"


def document(pages: list[str]) -> str:
    return '<html xmlns="http://www.w3.org/1999/xhtml"><body><doc>' + "".join(pages) + "</doc></body></html>"


def two_columns(bottom: int, right_bottom: int) -> str:
    rows = []
    for i in range(bottom):
        rows.append(line(100 + 12 * i, spaced(50, 290, 8, 3)))
    for i in range(right_bottom):
        rows.append(line(100 + 12 * i, spaced(310, 550, 8, 3)))
    return page(rows)


class PageMeasureTest(unittest.TestCase):
    def lines(self, xml: str, columns: int | None = None) -> list:
        pages = measure.parse(xml, 1)
        self.columns = measure.assign_columns(pages, columns)
        return measure.body(pages)

    def test_two_columns_are_detected(self) -> None:
        self.lines(document([two_columns(40, 40)]))
        self.assertEqual(self.columns, 2)

    def test_short_last_line_is_listed(self) -> None:
        rows = [line(100 + 12 * i, spaced(50, 550, 10, 3)) for i in range(5)]
        rows.append(line(160, [(50, 90, "stub")]))
        rows.append(line(172, spaced(50, 550, 10, 3)))
        rows.append(line(184, spaced(50, 450, 8, 3)))
        found = measure.last_lines(self.lines(document([page(rows)])), 0.33)
        self.assertEqual([item[0].text for item in found], ["stub"])

    def test_heading_is_not_a_short_line(self) -> None:
        rows = [line(100 + 12 * i, spaced(50, 550, 10, 3)) for i in range(5)]
        rows.append(line(160, [(50, 120, "Method")], height=13))
        self.assertEqual(measure.last_lines(self.lines(document([page(rows)])), 0.33), [])

    def test_stretched_line_is_listed(self) -> None:
        rows = [line(100 + 12 * i, spaced(50, 550, 12, 3)) for i in range(8)]
        rows.append(line(200, spaced(50, 550, 4, 30)))
        found = measure.word_spacing(self.lines(document([page(rows)])), 1.8)
        self.assertEqual(len(found), 1)
        self.assertGreater(found[0][2], 5)

    def test_early_column_end_is_listed_but_not_on_the_last_page(self) -> None:
        xml = document([two_columns(40, 40), two_columns(40, 36), two_columns(40, 10)])
        found, last = measure.column_gaps(self.lines(xml), 1.5)
        self.assertEqual(last, 3)
        self.assertEqual([(p, c) for p, c, _ in found], [(2, 2)])
        self.assertAlmostEqual(found[0][2], 4.0)

    def test_section_height_counts_the_next_column(self) -> None:
        rows = [line(100, [(50, 120, "Method")], height=13)]
        rows += [line(115 + 12 * i, spaced(50, 290, 8, 3)) for i in range(40)]
        rows += [line(100 + 12 * i, spaced(310, 550, 8, 3)) for i in range(20)]
        rows.append(line(340, [(310, 400, "Experiments")], height=13))
        rows += [line(355 + 12 * i, spaced(310, 550, 8, 3)) for i in range(5)]
        head, stop, share, _ = measure.section_height(self.lines(document([page(rows)])), "Method", None)
        self.assertEqual(stop.text, "Experiments")
        self.assertGreater(share, 1.4)
        self.assertLess(share, 1.6)

    def test_aux_pages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            aux = Path(tmp) / "blind.aux"
            aux.write_text(
                "\\newlabel{PaperMainTextEnd}{{6}{9}{Limitations}{section.6}{}}\n"
                "\\@writefile{toc}{\\contentsline {section}{\\numberline {A}Proofs}{11}{appendix.A}"
                "\\protected@file@percent }\n",
                encoding="utf-8")
            self.assertEqual(measure.aux_pages(aux), (9, 11))

    def test_spanning_caption_short_last_line_is_listed(self) -> None:
        rows = [
            line(60, spaced(50, 550, 14, 3)),
            line(72, [(50, 115, "short"), (118, 160, "tail.")]),
        ]
        for i in range(25):
            rows.append(line(100 + 12 * i, spaced(50, 290, 8, 3)))
            rows.append(line(100 + 12 * i, spaced(310, 550, 8, 3)))
        pages = measure.parse(document([page(rows)]), 1)
        measure.assign_columns(pages, None)
        body_lines = measure.body(pages)
        spans, consumed = measure.span_last_lines(pages, body_lines, 0.33)
        self.assertEqual([item[0].text for item in spans], ["short tail."])
        self.assertIn(id(spans[0][0]), consumed)
        self.assertLess(spans[0][1], 0.33)

    def test_indented_list_short_and_single_word_tails_are_listed(self) -> None:
        rows = [line(100 + 12 * i, spaced(50, 290, 8, 3)) for i in range(10)]
        rows += [line(100 + 12 * i, spaced(310, 550, 8, 3)) for i in range(10)]
        rows.append(line(240, spaced(70, 290, 7, 3)))
        rows.append(line(252, [(70, 110, "rounds).")]))
        rows.append(line(276, spaced(70, 290, 7, 3)))
        rows.append(line(288, [(70, 100, "two"), (103, 125, "words")]))
        found = measure.indented_list_last_lines(self.lines(document([page(rows)]), 2), 0.33)
        self.assertEqual([(item[0].text, item[2]) for item in found], [
            ("rounds).", "single-word list tail"),
            ("two words", "short list tail"),
        ])

    def test_small_font_table_cell_tails_are_listed(self) -> None:
        rows = [
            line(100, [(50, 90, "Alpha"), (93, 130, "beta"), (133, 175, "gamma"),
                       (220, 260, "Check"), (263, 305, "consis-")], height=6.5),
            line(108, [(50, 85, "paper"),
                       (220, 255, "tency)")], height=6.5),
            line(130, [(50, 90, "Long"), (93, 135, "entry"), (138, 180, "text")], height=6.5),
            line(138, [(50, 70, "a"), (73, 88, "b")], height=6.5),
        ]
        pages = measure.parse(document([page(rows)]), 1)
        found = measure.table_cell_last_lines(pages)
        self.assertEqual([(item[2], item[3]) for item in found], [
            ("single-word cell tail", "paper"),
            ("hyphenated cell tail", "tency)"),
            ("short cell tail", "a b"),
        ])

    def test_column_pair_gaps_flags_non_last_pages(self) -> None:
        xml = document([two_columns(40, 40), two_columns(40, 39), two_columns(40, 10)])
        found, last = measure.column_pair_gaps(self.lines(xml, 2), 0.65)
        self.assertEqual(last, 3)
        self.assertEqual([(p, col) for p, col, _ in found], [(2, 2)])
        self.assertAlmostEqual(found[0][2], 1.0)

    def test_overflows_flags_right_margin_and_gutter_protrusions(self) -> None:
        rows = [line(100 + 12 * i, spaced(50, 290, 8, 3)) for i in range(15)]
        rows += [line(100 + 12 * i, spaced(310, 550, 8, 3)) for i in range(15)]
        rows.append(line(320, [(50, 302, "gutter_overflow")]))
        rows.append(line(340, [(50, 585, "wide_multicolumn_summary_overflow")]))
        pages = measure.parse(document([page(rows)]), 1)
        measure.assign_columns(pages, 2)
        body_lines = measure.body(pages)
        found = measure.overflows(pages, body_lines, 3.0)
        self.assertEqual(
            [(item[0].text, round(item[1], 1), item[2]) for item in found],
            [
                ("gutter_overflow", 12.0, "column-gutter"),
                ("wide_multicolumn_summary_overflow", 35.0, "right-margin"),
            ],
        )


if __name__ == "__main__":
    unittest.main()
