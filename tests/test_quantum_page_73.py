"""The Quantum computers page of plan #73: US3 (trust the numbers), US4 (progress without a countdown) and US5
(the page on a phone).

What each story asks for, and where it is checked below:

- **US3** each new figure rests on its own primary source, and no figure is cited to another tracker (M5). The tests
  check what a unit test can: that the corrected rows cite the paper the fix names, that no reference the page cites
  comes from a site the About page lists as another tracker, and that the decisions taken on particular numbers
  (pq-plan73#D79 IonQ, #D73 Litinski, #D74 the demonstrated classes) hold. Whether a number occurs in its source is
  the research notes' and the validator's work, not a test's.
- **US4** two chart figures, each followed by a table of the same figures with their references and their error model
  (needed) or code (demonstrated), under a caption that rules out a forecast (#D18, #D39); a milestones box of four
  measures with the latest cited figure each and no predicted date (#D19, #D72); an empty list leaves its figure or
  box out (#D38).
- **US5** every quantum table row reads as a labelled card below 40rem (#D6), hardware results older than 12 months
  before `checked` sit in a closed "Earlier results" fold (#D22, #D51), and the estimates carry a "Physical model"
  column (#D23).
"""

import calendar
import html as html_module
import json
import re
import unittest
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render import quantum as quantum_page
from pqsite.render.static_pages import OTHER_TRACKERS
from tests.test_quantum_v3 import QC_REFERENCE, minimal_quantum
from tests.test_readability import css_rules, headings, media_blocks, plain, real_site
from tests.test_sitedata import SiteDataCase

REPO_DIR = Path(__file__).resolve().parents[1]
PAGE = "quantum.html"

# A tracker the About page names, by host: no figure of this page may be cited to one (M5, log D27, D57).
OTHER_TRACKER_HOSTS = frozenset(urlsplit(url).hostname.removeprefix("www.") for url, _title, _line in OTHER_TRACKERS)
ETHBEAT_HOST = "ethbeat.org"  # the fourth tracker of M5, named in the data but not on the About list

# The paper each corrected figure must be cited to, by the arXiv identifier in its reference URL (the report's B
# items, as `run73-quantum-notes.md` records them). The fix in every case was "cite the paper that states the
# figure", so the test asks for the citation and leaves the wording free.
CORRECTED_FIGURES = {
    "B11 Google magic-state cultivation": "2512.13908",
    "B12 Quantinuum colour codes": "2610.24077",
    "B19 Sharma and Lau": "2611.08907",
    "B20 Li et al.": "2611.31158",
    "B21 Schrottenloher": "2606.02235",
    "B18/D79 Haener et al. (IonQ)": "2609.05625",
}

REF_LINK = re.compile(r'href="#ref-([A-Z]+-\d+)"')
BODY_CELL = re.compile(r'<t[hd]\b[^>]*\bdata-label="([^"]+)"[^>]*>(.*?)</t[hd]>', re.S)
FIGCAPTION = re.compile(r'<figure class="chart chart-bars"><figcaption>(.*?)</figcaption>', re.S)
CHART_ITEM = re.compile(
    r'<li class="chart-item"><span class="chart-item-label">(.*?)</span>.*?'
    r'<span class="chart-numbers">(.*?)</span></li>',
    re.S,
)
YEAR = re.compile(r"\b(20[2-9]\d)\b")
GROUPED_NUMBER = re.compile(r"\d[\d,  ]*")


def quantum_html() -> str:
    return real_site()[1][PAGE]


def quantum_data() -> dict:
    return json.loads((REPO_DIR / "data" / "quantum.json").read_text(encoding="utf-8"))


def references() -> dict[str, dict]:
    refs: dict[str, dict] = {}
    for path in sorted((REPO_DIR / "data" / "references").glob("*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8")):
            refs[entry["id"]] = entry
    return refs


def slice_between(page: str, start: str, *ends: str) -> str:
    """The page from `start` up to the first of `ends` that follows it (or the page's end)."""
    begin = page.index(start)
    stops = [page.index(end, begin) for end in ends if end in page[begin:]]
    return page[begin:min(stops)] if stops else page[begin:]


def progress_section(page: str) -> str:
    return slice_between(page, '<h2 id="progress">', '<section class="milestones"', '<h2 id="hardware">')


def milestones_section(page: str) -> str:
    return slice_between(page, '<section class="milestones"', "</section>")


def structure(fragment: str) -> list[tuple[str, str]]:
    """The figures and tables of a fragment, in the order a reader meets them: ("figure", caption) and
    ("table", its first column heading)."""
    found = []
    for match in re.finditer(r'<figure class="chart chart-bars"><figcaption>(.*?)</figcaption>|<table class="quantum-table">\s*<thead>(.*?)</thead>', fragment, re.S):
        caption, head = match.groups()
        found.append(("figure", plain(caption)) if caption is not None
                     else ("table", plain(re.findall(r"<th scope=\"col\">(.*?)</th>", head, re.S)[0])))
    return found


def tables(fragment: str) -> list[str]:
    return re.findall(r'<table class="quantum-table">.*?</table>', fragment, re.S)


def body_rows(table: str) -> list[str]:
    body = table[table.index("<tbody>"):table.index("</tbody>")]
    return re.findall(r"<tr>.*?</tr>", body, re.S)


def labelled_cells(row: str) -> list[tuple[str, str]]:
    """(column heading, cell HTML) for every cell of a row, in order; a row heading included."""
    return [(html_module.unescape(label), cell) for label, cell in BODY_CELL.findall(row)]


def chart_bars(figure: str) -> list[tuple[str, str]]:
    """(label, the numbers shown) of each bar of a chart figure."""
    return [(plain(label), plain(numbers)) for label, numbers in CHART_ITEM.findall(figure)]


def chart_figures(fragment: str) -> list[tuple[str, str]]:
    """(caption, the figure's HTML) for each bar chart of a fragment."""
    return [(plain(match.group(1)), fragment[match.start():fragment.index("</figure>", match.start())])
            for match in FIGCAPTION.finditer(fragment)]


def longest_plain_run(text: str) -> str:
    """The longest stretch of a data sentence that carries no `{{term}}` marker, so a rendered page (where a marker
    becomes a link and a pop-up) can be searched for it."""
    runs = [" ".join(run.split()).strip(" .,:;") for run in re.split(r"\{\{[^}]*\}\}", text)]
    return max(runs, key=len)


def plain_numbers(text: str) -> list[str]:
    """Every number of a text with its thousands separators removed, so "2,330" and "2330" read the same."""
    return [re.sub(r"[,  ]", "", number) for number in GROUPED_NUMBER.findall(text)]


def months_before(when: str, months: int) -> str:
    """`when` less `months` months, as an ISO date, written here rather than taken from the renderer."""
    day = date.fromisoformat(when)
    year, month = divmod(day.year * 12 + day.month - 1 - months, 12)
    month += 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1])).isoformat()


def date_period_end(when: str) -> str:
    """The last day a full or partial ISO date can mean: 2025 -> 2025-12-31, 2025-02 -> 2025-02-28 (#D51)."""
    parts = when.split("-")
    if len(parts) == 1:
        return f"{int(parts[0]):04d}-12-31"
    if len(parts) == 2:
        year, month = int(parts[0]), int(parts[1])
        return f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    return when


class QuantumPageCase(unittest.TestCase):
    """The page built from the repository's own data, rendered once for the module."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site: sitedata.Site = real_site()[0]
        cls.page: str = quantum_html()
        cls.quantum: dict = quantum_data()
        cls.refs: dict[str, dict] = references()

    def estimates(self, target: str) -> list[dict]:
        return [row for row in self.quantum["estimates"] if row.get("target") == target]

    def estimate_named(self, fragment: str, target: str = sitedata.QUANTUM_CURVE_TARGET) -> dict:
        found = [row for row in self.estimates(target) if fragment in row["paper"]]
        self.assertEqual(len(found), 1, f"expected one {target} estimate naming {fragment!r}, found {len(found)}")
        return found[0]

    def progress_items(self, kind: str) -> list[dict]:
        return [item for item in self.quantum.get("progress", []) if item.get("kind") == kind]

    def cited_refs(self, fragment: str) -> set[str]:
        return set(REF_LINK.findall(fragment))


# --- US4: the progress chart and its table (#D18, #D38, #D39, #D73, #D74) ------------------------------------------


class ProgressFiguresTest(QuantumPageCase):
    def test_there_are_figures_to_check(self):
        for kind in sitedata.QUANTUM_PROGRESS_KINDS:
            with self.subTest(kind=kind):
                self.assertTrue(self.progress_items(kind), f"no {kind} progress item: the checks below test nothing")

    def test_each_figure_is_a_chart_followed_at_once_by_its_table(self):
        """#D18: "a chart, followed by a table of the same figures". A reader meets figure, table, figure, table."""
        shape = [kind for kind, _ in structure(progress_section(self.page))]
        self.assertEqual(shape, ["figure", "table", "figure", "table"])

    def test_the_two_charts_are_the_demonstrated_and_the_needed_counts(self):
        captions = [caption for caption, _ in chart_figures(progress_section(self.page))]
        self.assertEqual(len(captions), 2)
        self.assertTrue(captions[0].lower().startswith("demonstrated"), captions[0])
        self.assertTrue(captions[1].lower().startswith("needed"), captions[1])

    def test_each_bar_is_one_data_item_in_date_order(self):
        """Every `progress` item of the kind is a bar, oldest first, and no bar is invented."""
        for (caption, figure), kind in zip(chart_figures(progress_section(self.page)), sitedata.QUANTUM_PROGRESS_KINDS):
            with self.subTest(chart=caption):
                expected = sorted(self.progress_items(kind), key=lambda item: str(item["date"]))
                self.assertEqual([label for label, _ in chart_bars(figure)], [item["label"] for item in expected])

    def test_every_bar_states_the_count_its_data_gives(self):
        """US4: "every number in the chart text ... equals its data", thousands separators aside."""
        for (caption, figure), kind in zip(chart_figures(progress_section(self.page)), sitedata.QUANTUM_PROGRESS_KINDS):
            by_label = {item["label"]: item["logical_qubits"] for item in self.progress_items(kind)}
            for label, numbers in chart_bars(figure):
                with self.subTest(chart=caption, bar=label):
                    self.assertEqual(plain_numbers(numbers), [str(by_label[label])])
                    self.assertIn("logical qubit", numbers)

    def test_each_table_gives_every_bar_its_figure_its_model_and_its_references(self):
        """US4: each chart figure is followed by a table giving each bar's figure, its references and its error model
        (needed) or code (demonstrated)."""
        # The one column that tells the two tables apart: a demonstrated figure gives its code, a needed one its
        # error model (#D39).
        detail_key = {"demonstrated": "code", "needed": "error_model"}
        for table, kind in zip(tables(progress_section(self.page)), sitedata.QUANTUM_PROGRESS_KINDS):
            expected = sorted(self.progress_items(kind), key=lambda item: str(item["date"]))
            rows = body_rows(table)
            self.assertEqual(len(rows), len(expected), f"the {kind} table has a row per bar")
            for row, item in zip(rows, expected):
                cells = dict(labelled_cells(row))
                with self.subTest(kind=kind, figure=item["label"]):
                    fixed = ("Figure", "Date", "Logical qubits", "References")
                    detail_column = [column for column in cells if column not in fixed]
                    self.assertEqual(len(detail_column), 1, f"columns no story asked for: {sorted(cells)}")
                    self.assertEqual(plain(cells["Figure"]), item["label"])
                    self.assertIn(item["date"], cells["Date"])
                    self.assertEqual(plain_numbers(cells["Logical qubits"]), [str(item["logical_qubits"])])
                    self.assertEqual(self.cited_refs(cells["References"]), set(item["refs"]))
                    self.assertIn(longest_plain_run(item[detail_key[kind]]), plain(cells[detail_column[0]]))

    def test_the_chart_carries_no_citation_of_its_own(self):
        """#D39: "every citation and error model sits in the table that follows". A bar is a shape and a number; a
        reader who wants the source reads the table under it, so the figure holds no reference marker."""
        for caption, figure in chart_figures(progress_section(self.page)):
            with self.subTest(chart=caption):
                self.assertEqual(self.cited_refs(figure), set(), "a reference inside the chart figure")

    def test_the_caption_says_the_numbers_are_not_a_forecast(self):
        """#D18: the caption says the numbers come from different models and are not a forecast."""
        notice = re.search(r'<p class="notice">(.*?)</p>', progress_section(self.page), re.S)
        self.assertIsNotNone(notice, "the progress section has no caption")
        caption = plain(notice.group(1)).lower()
        self.assertIn("different models", caption)
        self.assertRegex(caption, r"\b(?:not|never|neither)\b[^.]{0,60}\bforecast\b")

    def test_the_progress_section_names_no_year_still_to_come(self):
        """M2: no date for breaking a key. Every year the section states is an attribution of a published result or
        estimate, so none may be later than the year the page was checked."""
        checked_year = int(self.quantum["checked"][:4])
        later = {year for year in YEAR.findall(plain(progress_section(self.page))) if int(year) > checked_year}
        self.assertEqual(later, set(), f"the progress section names a year still to come: {sorted(later)}")

    def test_a_needed_count_cites_an_estimate_of_the_same_curve(self):
        """#D39: a needed item's refs must include a ref of an estimates row for 256-bit elliptic curves, so the bar
        and the table it is drawn from agree."""
        estimate_refs = {ref for row in self.estimates(sitedata.QUANTUM_CURVE_TARGET) for ref in row["refs"]}
        for item in self.progress_items("needed"):
            with self.subTest(figure=item["label"]):
                self.assertTrue(estimate_refs.intersection(item["refs"]),
                                f"{item['label']} cites no {sitedata.QUANTUM_CURVE_TARGET} estimate reference")

    def test_a_demonstrated_count_corrects_errors_rather_than_only_detecting_them(self):
        """#D74: a demonstrated bar is either error-corrected or a distance-4 result with post-selection; a code that
        can only detect errors (distance 2, every detected error discarded) is kept off the chart. The code cell
        therefore either says it is error-corrected or names a distance of 4 or more."""
        for item in self.progress_items("demonstrated"):
            code = item["code"]
            distances = [int(found) for found in re.findall(r"distance[ -](\d+)", code, re.I)]
            with self.subTest(figure=item["label"]):
                self.assertTrue(re.match(r"error[ -]corrected", code, re.I) or (distances and min(distances) >= 4),
                                f"{item['label']} is charted on a code that may only detect errors: {code!r}")

    def test_litinskis_allowance_stays_in_the_table_and_off_the_chart(self):
        """#D73: Litinski's 3,000 memory qubits are a stated allowance, not a computed count: the estimate stays in
        the table, and no bar rests on it."""
        litinski = self.estimate_named("Litinski")
        charted = {ref for item in self.quantum.get("progress", []) for ref in item["refs"]}
        self.assertFalse(charted.intersection(litinski["refs"]),
                         "Litinski's allowance is charted; #D73 keeps it off the chart")
        shown = [plain(cells) for table in tables(self.page) for row in body_rows(table)
                 for label, cells in labelled_cells(row) if label == "Paper" and "Litinski" in plain(cells)]
        self.assertTrue(shown, "Litinski's estimate is not in the estimates table")

    def test_no_progress_note_repeats_a_sentence(self):
        """A caption line written twice is a slip, not a reading aid: the reader meets the same sentence once."""
        for index, paragraph in enumerate(self.quantum.get("progress_notes", [])):
            sentences = [part.strip() for part in re.split(r"(?<=\.)\s+", plain(paragraph)) if part.strip()]
            with self.subTest(paragraph=index):
                self.assertEqual(len(sentences), len(set(sentences)), f"a sentence written twice: {paragraph[:80]!r}")


class EmptyProgressDataTest(SiteDataCase):
    """#D38: an empty `progress` or `milestones` list leaves its figure or box out, and does not break the page."""

    def setUp(self) -> None:
        super().setUp()
        self.files["references/quantum.json"] = [QC_REFERENCE]
        self.files["quantum.json"] = minimal_quantum()

    def rendered(self) -> str:
        return quantum_page.render(self.load())[PAGE]

    def test_without_progress_items_the_charts_are_left_out(self):
        self.files["quantum.json"]["progress"] = []
        self.assertNoErrors()
        page = self.rendered()
        self.assertNotIn('id="progress"', page)
        self.assertIn('id="hardware"', page)

    def test_without_milestones_the_box_is_left_out(self):
        self.files["quantum.json"]["milestones"] = []
        self.assertNoErrors()
        self.assertNotIn('class="milestones"', self.rendered())

    def test_a_demonstrated_item_needs_its_code_and_takes_no_error_model(self):
        item = {"label": "A lab", "kind": "demonstrated", "logical_qubits": 2, "date": "2026-01",
                "code": "Error-corrected: a distance-5 code.", "refs": ["QC-0001"]}
        self.files["quantum.json"]["progress"] = [dict(item, code="")]
        self.assertError("a demonstrated item needs its code")
        self.files["quantum.json"]["progress"] = [dict(item, error_model="0.1%")]
        self.assertError("a demonstrated item takes no error_model")

    def test_a_needed_item_needs_its_error_model_and_an_estimate_reference(self):
        item = {"label": "A paper", "kind": "needed", "logical_qubits": 1200, "date": "2026-01",
                "error_model": "Surface code, 0.1% error.", "refs": ["QC-0001"]}
        self.files["quantum.json"]["estimates"][0]["target"] = sitedata.QUANTUM_CURVE_TARGET
        self.files["quantum.json"]["progress"] = [dict(item, error_model="")]
        self.assertError("a needed item needs its error_model")
        self.files["quantum.json"]["estimates"][0]["refs"] = ["QC-0002"]
        self.files["references/quantum.json"] = [QC_REFERENCE, dict(QC_REFERENCE, id="QC-0002")]
        self.files["quantum.json"]["progress"] = [item]
        self.assertError(f"a needed item must cite a reference of an {sitedata.QUANTUM_CURVE_TARGET} estimate")

    def test_a_count_that_is_not_a_whole_number_is_an_error(self):
        self.files["quantum.json"]["progress"] = [
            {"label": "A lab", "kind": "demonstrated", "logical_qubits": "48", "date": "2026-01",
             "code": "Error-corrected.", "refs": ["QC-0001"]}]
        self.assertError("logical_qubits is not a whole number")


# --- US4: the milestones box (#D19, #D72) -------------------------------------------------------------------------


class MilestonesBoxTest(QuantumPageCase):
    # #D19's four measures, each by a word the measure's name must carry whatever its final wording (#D72 renamed the
    # third from throughput to quality).
    MEASURES = ("logical qubit", "error rate", "magic-state", "runtime")

    def test_the_box_lists_the_four_measures_to_watch(self):
        measures = [plain(name) for name in re.findall(r"<li><strong>(.*?)</strong>", milestones_section(self.page))]
        self.assertEqual(len(measures), len(self.quantum["milestones"]))
        self.assertGreaterEqual(len(measures), 4)
        spelled = " ".join(measures).lower()
        for measure in self.MEASURES:
            with self.subTest(measure=measure):
                self.assertIn(measure, spelled)

    def test_the_magic_state_measure_is_quality_and_not_a_throughput(self):
        """#D72: the fourth measure is magic-state quality, not throughput: no source publishes a production rate, so
        a throughput figure could only be invented."""
        box = plain(milestones_section(self.page)).lower()
        self.assertIn("magic-state", box)
        self.assertNotIn("throughput", box)

    def test_every_measure_gives_a_figure_with_its_reference(self):
        box = milestones_section(self.page)
        for item in re.findall(r"<li>.*?</li>", box, re.S):
            with self.subTest(measure=plain(item)[:40]):
                self.assertTrue(self.cited_refs(item), "a measure with no reference")
                self.assertTrue(any(character.isdigit() for character in plain(item)), "a measure with no figure")

    def test_the_box_names_no_year_still_to_come(self):
        """#D19: "no predicted date". A year in the box attributes a published figure, so none is later than the year
        the page was checked."""
        checked_year = int(self.quantum["checked"][:4])
        later = {year for year in YEAR.findall(plain(milestones_section(self.page))) if int(year) > checked_year}
        self.assertEqual(later, set(), f"the milestones box names a year still to come: {sorted(later)}")

    def test_the_runtime_figure_comes_from_the_estimates_table(self):
        """#D39: the box's runtime is the lowest estimated attack runtime in the estimates table. A test cannot read
        "lowest" out of prose, but it can hold the figure to the table: the measure cites a reference that an
        estimates row with a runtime also cites."""
        runtime = [item for item in self.quantum["milestones"] if "runtime" in item["measure"].lower()]
        self.assertEqual(len(runtime), 1, "no single runtime measure")
        timed_refs = {ref for row in self.quantum["estimates"] if row.get("runtime") for ref in row["refs"]}
        self.assertTrue(timed_refs.intersection(runtime[0]["refs"]),
                        "the runtime measure cites no estimates row that states a runtime")


# --- US5: phone cards, the fold and the physical model (#D6, #D22, #D23, #D51) -------------------------------------


class QuantumCardsTest(QuantumPageCase):
    def test_every_table_cell_carries_its_column_heading(self):
        """#D6: below 40rem each row reads as a labelled card, which needs every cell to name its column."""
        page_tables = tables(self.page)
        self.assertGreaterEqual(len(page_tables), 6)  # progress x2, hardware, earlier results, targets, estimates x2
        for table in page_tables:
            columns = headings(table)
            for row in body_rows(table):
                with self.subTest(table=columns[0], row=plain(row)[:40]):
                    self.assertEqual([label for label, _ in labelled_cells(row)], columns)

    def test_the_stylesheet_turns_a_labelled_table_into_cards_below_40rem(self):
        """#D6, as log D149's status tables: below 40rem the table, its body, its rows and its cells each become a
        block, and every cell shows its column heading above its value. The rule reaches the quantum tables through
        `td[data-label]`, so no page class is needed."""
        css = (REPO_DIR / "static" / "style.css").read_text(encoding="utf-8")
        rules = [rule for block in media_blocks(css, "(max-width: 40rem)") for rule in css_rules(block)]
        labelled = [(selector, body) for selectors, body in rules for selector in selectors
                    if "[data-label]" in selector and not selector.startswith("table.status-table")]
        stacked = {selector.rsplit(" ", 1)[-1] for selector, body in labelled
                   if re.search(r"\bdisplay:\s*block\b", body)}
        for part in ("tbody", "tr", "td"):
            with self.subTest(part=part):
                self.assertIn(part, stacked, f"no rule stacks a labelled table's {part}")
        self.assertTrue(any(selector.endswith("::before") and "content: attr(data-label)" in body
                            for selector, body in labelled),
                        "no rule writes a cell's column heading above its value")

    def test_every_quantum_table_has_a_labelled_value_cell_the_card_rule_can_match(self):
        """The card rule reaches a table through `td[data-label]`: a table of row headings alone would not match."""
        for table in tables(self.page):
            with self.subTest(table=headings(table)[0]):
                self.assertRegex(table, r'<td\b[^>]*data-label="')


class EarlierResultsFoldTest(QuantumPageCase):
    def test_the_fold_is_present_and_closed(self):
        fold = re.search(r"<details class=\"earlier-results\"([^>]*)>", self.page)
        self.assertIsNotNone(fold, "no 'Earlier results' fold")
        self.assertNotIn("open", fold.group(1))

    def test_the_fold_holds_exactly_the_results_older_than_twelve_months(self):
        """#D22 with #D51: a result whose date's period ends before `checked` less 12 months is folded; the rest stay
        in the open table."""
        cut = months_before(self.quantum["checked"], quantum_page.EARLIER_RESULTS_MONTHS)
        older = {longest_plain_run(row["finding"]) for row in self.quantum["hardware"]
                 if date_period_end(row["date"]) < cut}
        recent = {longest_plain_run(row["finding"]) for row in self.quantum["hardware"]
                  if date_period_end(row["date"]) >= cut}
        self.assertTrue(older and recent, "the data has no result on one side of the cut: this test checks nothing")
        fold = plain(slice_between(self.page, '<details class="earlier-results"', "</details>"))
        before_fold = plain(self.page[self.page.index('<h2 id="hardware">'):
                                      self.page.index('<details class="earlier-results"')])
        for finding in older:
            with self.subTest(folded=finding[:40]):
                self.assertIn(finding, fold)
                self.assertNotIn(finding, before_fold)
        for finding in recent:
            with self.subTest(open=finding[:40]):
                self.assertIn(finding, before_fold)
                self.assertNotIn(finding, fold)

    def test_the_summary_says_how_many_results_it_holds_and_from_when(self):
        summary = plain(re.search(r"<details class=\"earlier-results\"><summary>(.*?)</summary>", self.page, re.S).group(1))
        cut = months_before(self.quantum["checked"], quantum_page.EARLIER_RESULTS_MONTHS)
        folded = [row for row in self.quantum["hardware"] if date_period_end(row["date"]) < cut]
        self.assertIn(str(len(folded)), summary)
        self.assertIn(f'datetime="{cut}"', self.page)

    def test_the_estimates_and_the_targets_never_fold(self):
        """#D22: only hardware results fold."""
        for heading in ('<h2 id="targets">', '<h2 id="estimates">'):
            with self.subTest(section=heading):
                self.assertNotIn("<details", slice_between(self.page, heading, '<h2 id="', "</main>"))

    def test_a_partial_date_is_folded_by_the_end_of_its_period(self):
        """#D51: a result dated "2025" counts as 31 December 2025, so it is still recent on a cut inside 2025."""
        self.assertEqual(date_period_end("2025"), "2025-12-31")
        self.assertEqual(quantum_page.period_end("2025"), "2025-12-31")
        self.assertEqual(quantum_page.period_end("2025-02"), "2025-02-28")
        self.assertEqual(quantum_page.earlier_results_cut("2026-06-15"), "2025-06-15")


class PartialDateFoldTest(SiteDataCase):
    """The cut on data of this test's own making, so the rule is read and not the repository's dates (#D22, #D51)."""

    def setUp(self) -> None:
        super().setUp()
        self.files["references/quantum.json"] = [QC_REFERENCE]
        self.files["quantum.json"] = minimal_quantum()
        self.files["quantum.json"]["checked"] = "2026-06-15"

    def hardware_sides(self) -> tuple[str, str]:
        page = quantum_page.render(self.load())[PAGE]
        if '<details class="earlier-results"' not in page:
            return page[page.index('<h2 id="hardware">'):], ""
        return (page[page.index('<h2 id="hardware">'):page.index('<details class="earlier-results"')],
                slice_between(page, '<details class="earlier-results"', "</details>"))

    def test_a_year_only_result_on_the_cuts_year_stays_open(self):
        self.files["quantum.json"]["hardware"] = [
            {"date": "2025", "who": "Lab", "modality": "ions", "kind": "paper", "finding": "A year-only result.",
             "refs": ["QC-0001"]}]
        open_side, folded = self.hardware_sides()
        self.assertIn("A year-only result.", open_side)
        self.assertNotIn("A year-only result.", folded)

    def test_a_result_a_day_before_the_cut_folds(self):
        self.files["quantum.json"]["hardware"] = [
            {"date": "2025-06-14", "who": "Lab", "modality": "ions", "kind": "paper", "finding": "Just too old.",
             "refs": ["QC-0001"]},
            {"date": "2025-06-15", "who": "Lab", "modality": "ions", "kind": "paper", "finding": "Just recent enough.",
             "refs": ["QC-0001"]}]
        open_side, folded = self.hardware_sides()
        self.assertIn("Just too old.", folded)
        self.assertIn("Just recent enough.", open_side)
        self.assertNotIn("Just recent enough.", folded)


class PhysicalModelColumnTest(QuantumPageCase):
    def test_both_estimate_tables_show_the_physical_model(self):
        """#D23: the estimates table gains a "Physical model" column, between the runtime and the error model."""
        shown = 0
        for table in tables(self.page):
            columns = headings(table)
            if "Paper" not in columns:
                continue
            shown += 1
            with self.subTest(table=columns):
                self.assertEqual(columns[columns.index("Runtime") + 1], "Physical model")
                self.assertLess(columns.index("Physical model"), columns.index("Error model (as stated)"))
        self.assertEqual(shown, len(quantum_page.ESTIMATE_TABLES))

    def test_every_estimate_states_whether_it_models_the_physical_layer(self):
        for row in self.quantum["estimates"]:
            with self.subTest(paper=row["paper"][:40]):
                self.assertIn(row.get("physical_model"), sitedata.QUANTUM_PHYSICAL_MODELS)

    def test_every_cell_of_the_column_reads_as_one_of_the_two_answers(self):
        for table in tables(self.page):
            for row in body_rows(table):
                for label, cell in labelled_cells(row):
                    if label == "Physical model":
                        with self.subTest(row=plain(row)[:40]):
                            self.assertIn(plain(cell), sitedata.QUANTUM_PHYSICAL_MODELS)


class PhysicalModelCheckTest(SiteDataCase):
    def setUp(self) -> None:
        super().setUp()
        self.files["references/quantum.json"] = [QC_REFERENCE]
        self.files["quantum.json"] = minimal_quantum()

    def test_an_estimate_without_a_physical_model_is_an_error(self):
        """#D38: optional while the layouts were empty, required once the estimates carry it."""
        del self.files["quantum.json"]["estimates"][0]["physical_model"]
        self.assertError("physical_model None is not one of")

    def test_an_unknown_physical_model_is_an_error(self):
        self.files["quantum.json"]["estimates"][0]["physical_model"] = "partly"
        self.assertError("physical_model 'partly' is not one of")

    def test_without_the_column_the_page_does_not_show_it(self):
        """The column appears once an estimate carries the field, never as an empty heading."""
        self.files["quantum.json"]["estimates"][0]["physical_model"] = "yes"
        self.assertIn("Physical model", quantum_page.render(self.load())[PAGE])


# --- US3: trusting the numbers (M1, M2, M5, #D79) -------------------------------------------------------------------


class QuantumSourcesTest(QuantumPageCase):
    def test_no_figure_is_cited_to_another_tracker(self):
        """US3 and M5: no figure of this page rests on another migration tracker. The hosts come from the list the
        About page shows, so a tracker added there is covered without touching this test."""
        forbidden = OTHER_TRACKER_HOSTS | {ETHBEAT_HOST}
        self.assertTrue(forbidden, "no tracker host to check against")
        for ref_id in sorted(self.cited_refs(self.page)):
            host = (urlsplit(self.refs[ref_id]["url"]).hostname or "").removeprefix("www.")
            with self.subTest(reference=ref_id):
                self.assertNotIn(host, forbidden, f"{ref_id} cites the tracker {host}")

    def test_every_reference_the_page_cites_names_a_datable_source(self):
        """A figure a reader cannot date is a figure they cannot check: each cited reference names its title,
        publisher and URL, and carries a date. A living page (a vendor roadmap) has no publication date of its own,
        so the date it was read stands in."""
        cited = self.cited_refs(self.page)
        self.assertGreater(len(cited), 30, "the page cites almost nothing: this test would pass on nothing")
        for ref_id in sorted(cited):
            reference = self.refs[ref_id]
            with self.subTest(reference=ref_id):
                for field in ("title", "publisher", "url"):
                    self.assertTrue(str(reference.get(field, "")).strip(), f"{ref_id} has no {field}")
                dates = [str(reference.get(field, "")).strip() for field in ("date", "accessed")]
                self.assertTrue(any(dates), f"{ref_id} carries neither a date nor the date it was read")

    def test_each_corrected_figure_cites_the_paper_that_states_it(self):
        """US3: the B11, B12, B19, B20 and B21 fixes each replaced a blog, a stale version or a missing row with the
        paper that states the figure; B18 is the IonQ estimate (#D79). The test asks for the citation and leaves the
        wording to the editor."""
        cited_urls = {self.refs[ref_id]["url"] for ref_id in self.cited_refs(self.page)}
        for item, identifier in CORRECTED_FIGURES.items():
            with self.subTest(item=item):
                self.assertTrue(any(identifier in url for url in cited_urls),
                                f"{item}: no reference of the page cites {identifier}")

    def test_the_ionq_estimate_gives_its_runtime_per_attempt_with_both_success_figures(self):
        """#D79: 25.7 days is one attempt; the row names 63.3% from Ekera's heuristic post-processing estimate and
        40.7% from Mosca's rigorous lower bound, and the chance of a logical error both include."""
        row = self.estimate_named("Häner")
        self.assertIn("attempt", row["runtime"], "the runtime does not say it is one attempt")
        stated = " ".join((row["runtime"], row["error_model"]))
        for figure in ("63.3%", "40.7%", "26.45%"):
            with self.subTest(figure=figure):
                self.assertIn(figure, stated)
        self.assertIn("19,397", row["physical_qubits"])

    def test_the_page_never_quotes_the_five_machines_clause(self):
        """#D79: the paper's own 99.3% five-machines clause is left out as the sentence most likely to be quoted out
        of context."""
        self.assertNotIn("99.3", plain(self.page))

    def test_the_page_calls_nothing_quantum_safe(self):
        """M1: the site never calls a scheme, chain or product quantum-safe or quantum-proof in its own voice."""
        words = plain(self.page).lower()
        for claim in ("quantum-safe", "quantum safe", "quantum-proof", "quantum proof"):
            with self.subTest(claim=claim):
                self.assertNotIn(claim, words)

    def test_recent_estimates_are_said_to_assume_magic_state_cultivation(self):
        """US3 (B14): a sentence saying that recent estimates assume magic-state cultivation, and which estimate does
        not."""
        notes = " ".join(paragraph for paragraphs in (self.quantum.get("estimate_notes") or {}).values()
                         for paragraph in paragraphs)
        self.assertIn("cultivation", notes.lower())
        self.assertIn("cultivation", plain(self.page).lower())

    def test_standards_news_points_to_the_strip_instead_of_repeating_it(self):
        """US3 (B16, #D56): the HAWK withdrawal and RFC 10024 live in the Algorithms page's standards strip; the
        quantum page carries one sentence pointing there."""
        self.assertIn('href="algorithms/index.html#standards-dates"', self.page)
        self.assertNotIn("10024", plain(self.page))  # the RFC's number belongs to the strip, not to this page

    def test_every_roadmap_row_states_a_published_year(self):
        """US3 (B10), the orchestrator's F18-2 ruling: a roadmap row with no published year is not a row. Each row
        therefore carries a year, a range or an "by <year>" of its own; a company whose own pages name no year is
        left out rather than given a year from press coverage."""
        self.assertTrue(self.quantum["targets"], "no roadmap row: this test would pass on nothing")
        for row in self.quantum["targets"]:
            with self.subTest(who=row["who"], year=row.get("year")):
                self.assertRegex(str(row.get("year", "")), r"\b20\d\d\b",
                                 "a roadmap row without a year of its own")

    def test_every_roadmap_row_is_cited_to_the_company_that_promised_it(self):
        """US3 (B10): a roadmap row is the company's own promise, so the body that published its source is the
        company the row names, never a paper and never someone writing about them."""
        # Words that name no company on their own, so they cannot carry the match.
        GENERIC = {"quantum", "ai", "computing", "computers", "labs", "technologies", "inc", "and", "the"}
        for row in self.quantum["targets"]:
            named = {word for word in re.findall(r"[\w&-]+", row["who"].lower()) if word not in GENERIC and len(word) > 1}
            publishers = [self.refs[ref].get("publisher", "") for ref in row["refs"]]
            with self.subTest(who=row["who"], year=row["year"]):
                self.assertTrue(row["refs"], "a roadmap row with no reference")
                self.assertTrue(
                    any(named.intersection(re.findall(r"[\w&-]+", publisher.lower())) for publisher in publishers),
                    f"{row['who']}'s promise is published by {publishers}, not by {row['who']}")


class StandardsNewsTest(unittest.TestCase):
    """US3 (B16, #D56): the HAWK withdrawal and RFC 10024 are on the Algorithms page's standards strip, each from the
    body that published it: NIST's own pages and the RFC Editor's, never another tracker's timeline."""

    # The hosts that count as the body's own pages, by what the item is about.
    PUBLISHERS = {"HAWK": ("nist.gov", "csrc.nist.gov"),
                  "10024": ("rfc-editor.org", "datatracker.ietf.org")}

    @classmethod
    def setUpClass(cls) -> None:
        cls.refs = references()
        cls.standards = {entry["id"]: entry for entry in
                         json.loads((REPO_DIR / "data" / "standards.json").read_text(encoding="utf-8"))}
        cls.strip = json.loads((REPO_DIR / "data" / "standards-timeline.json").read_text(encoding="utf-8"))

    def items_about(self, word: str) -> list[dict]:
        return [item for item in self.strip if word.lower() in json.dumps(item).lower()]

    def source_urls(self, item: dict) -> list[str]:
        """Every page an item points at: its `refs`, where a `std:<id>` is the standard's own page and anything else a
        reference id, and the `[[<ref>]]` markers of its text."""
        ids = list(item.get("refs", [])) + re.findall(r"\[\[([A-Z]+-\d+)\]\]", item.get("text", ""))
        urls = []
        for identifier in ids:
            if identifier.startswith("std:"):
                urls.append(self.standards[identifier.removeprefix("std:")]["url"])
            elif identifier in self.refs:
                urls.append(self.refs[identifier]["url"])
        return urls

    def test_the_hawk_withdrawal_is_on_the_standards_strip(self):
        found = self.items_about("HAWK")
        self.assertTrue(found, "the HAWK withdrawal is not on the standards strip")
        self.assertTrue(any("withdr" in item["text"].lower() for item in found),
                        "no strip item says HAWK was withdrawn")

    def test_rfc_10024_is_on_the_standards_strip(self):
        self.assertTrue(self.items_about("10024"), "RFC 10024 is not on the standards strip")

    def test_both_are_cited_to_the_body_that_published_them(self):
        for word, hosts in self.PUBLISHERS.items():
            items = self.items_about(word)
            self.assertTrue(items, f"nothing on the strip about {word}")
            for item in items:
                with self.subTest(item=word, date=item.get("date")):
                    found = [(urlsplit(url).hostname or "").removeprefix("www.") for url in self.source_urls(item)]
                    self.assertTrue(found, f"{word} points at no page")
                    self.assertTrue(set(found).intersection(hosts),
                                    f"{word} is cited to {found}, none of them {hosts}")

    def test_neither_is_cited_to_another_tracker(self):
        """B16 asked for NIST's and the RFC Editor's pages because another tracker's timeline had been the source."""
        forbidden = OTHER_TRACKER_HOSTS | {ETHBEAT_HOST}
        for word in self.PUBLISHERS:
            for item in self.items_about(word):
                for url in self.source_urls(item):
                    with self.subTest(item=word, url=url):
                        self.assertNotIn((urlsplit(url).hostname or "").removeprefix("www."), forbidden)


if __name__ == "__main__":
    unittest.main()
