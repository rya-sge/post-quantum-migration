"""The "Ready for users" checklist, the Terms of use page, the licences and the "Glossary" label (plan
pq-readability-nav, #72: US8, US9; D2-D5, D17-D19, D25; must-not-claim M1, M2, M6).

The site is built once for the module, into a temporary folder, and the data is loaded once: every class reads them.
"""

from __future__ import annotations

import copy
import html
import re
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

from pqsite import sitedata
from pqsite.render.ready import READY_NOT_A_LEVEL
from pqsite.render.sitemap import SITE_URL, page_url
from pqsite.sitedata import READY_CRITERIA, _check_ready
from tests.test_checks_v2 import built_site

ROOT = Path(__file__).resolve().parents[1]
SITEMAP_NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
# US8: the nine chains whose accounts are live or in production (the plan fixes the number and the rows).
READY_ROWS = {"near", "bittensor", "sui", "algorand", "qrl", "quantus", "abelian", "mochimo", "cellframe", "nervos", "pearl"}  # D234
# US9, D3: the citation line, word for word.
CITATION = ("Post-quantum migration tracker, by Ryan S. (@ADCDIII on X), "
            "https://rya-sge.github.io/post-quantum-migration/, accessed <date>")
# M1: words the checklist must never say in the site's voice; a quoted use (a source's own words) is allowed.
BANNED_CLAIMS = re.compile(r"quantum[- ]safe|quantum[- ]proof|\bsecure\b", re.I)
QUOTED = re.compile(r'"[^"]*"|“[^”]*”|&quot;.*?&quot;')
# Log D42: no page links the repository; the author's GitHub profile (https://github.com/rya-sge) stays allowed.
REPOSITORY_LINK = re.compile(r'href="https?://(?:www\.)?github\.com/rya-sge/', re.I)
# The one exception, on About alone: the correction form (pq-improvement-report#D35, log D457).
CORRECTION_FORM_LINK = 'href="https://github.com/rya-sge/post-quantum-migration/issues/new?template=correction.yml"'

_build_dir: tempfile.TemporaryDirectory | None = None
OUT: Path
SITE: sitedata.Site
PAGES: dict[str, str]


def setUpModule() -> None:
    global _build_dir, OUT, SITE, PAGES
    _build_dir = tempfile.TemporaryDirectory()
    OUT = Path(_build_dir.name)
    built_site(OUT)
    SITE = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
    PAGES = {path.relative_to(OUT).as_posix(): path.read_text(encoding="utf-8") for path in OUT.rglob("*.html")}


def tearDownModule() -> None:
    if _build_dir is not None:
        _build_dir.cleanup()


def visible_text(page_html: str) -> str:
    """The page's words without tags, entities decoded, spaces folded."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page_html)))


def entry_section(page_html: str, row_id: str) -> str:
    """The row's Details section, `<section class="entry" id="e-<row>">`."""
    found = re.search(rf'<section class="entry" id="e-{re.escape(row_id)}">(.*?)</section>', page_html, re.S)
    if found is None:
        raise AssertionError(f"no details section for {row_id}")
    return found.group(1)


def ready_block_html(page_html: str, row_id: str) -> str:
    found = re.search(rf'<li class="ready-check" id="e-{re.escape(row_id)}-ready">(.*?)</ul></li>', page_html, re.S)
    if found is None:
        raise AssertionError(f"no ready block for {row_id}")
    return found.group(1)


def criterion_item(block_html: str, label: str) -> str:
    found = re.search(rf"<li><strong>{re.escape(label)}:</strong>(.*?)</li>", block_html, re.S)
    if found is None:
        raise AssertionError(f"no {label} item")
    return found.group(1)


def accounts_cell(page_html: str, row_id: str) -> str:
    row = re.search(rf'<tr id="row-{re.escape(row_id)}"[^>]*>(.*?)</tr>', page_html, re.S)
    if row is None:
        raise AssertionError(f"no row {row_id}")
    cell = re.search(r'<td data-label="Accounts"[^>]*>(.*?)</td>', row.group(1), re.S)
    if cell is None:
        raise AssertionError(f"no Accounts cell for {row_id}")
    return cell.group(1)


def expected_counts(ready: dict) -> tuple[int, int]:
    """US8, D18: n = the criteria marked yes, m = the criteria that are not `not-needed`, worked out from the data."""
    states = [ready[criterion]["state"] for criterion in READY_CRITERIA]
    return sum(state == "yes" for state in states), sum(state != "not-needed" for state in states)


CRITERION_LABELS = {"wallet": "Wallet", "explorer": "Explorer", "migration": "Migration path", "custody": "Exchange or custody"}


class ReadyDataTest(unittest.TestCase):
    """US8, D17-D19: which rows carry a checklist, and what each criterion must give."""

    @classmethod
    def setUpClass(cls):
        cls.chains = {entry["id"]: entry for entry in SITE.categories["chains"]["entries"]}
        cls.ready_rows = {row_id: entry["ready"] for row_id, entry in cls.chains.items() if "ready" in entry}

    def test_exactly_the_nine_chains_have_a_ready_block(self):
        self.assertEqual(set(self.ready_rows), READY_ROWS)

    def test_no_row_of_any_other_category_has_one(self):
        for category_id, category in SITE.categories.items():
            if category_id == "chains":
                continue
            with self.subTest(category=category_id):
                self.assertEqual([entry["id"] for entry in category["entries"] if "ready" in entry], [])

    def test_every_ready_row_has_live_or_production_accounts(self):
        for row_id in self.ready_rows:
            self.assertIn(self.chains[row_id]["layers"]["accounts"]["level"], {"live", "production"}, row_id)

    def test_every_yes_and_no_cites_a_reference_that_resolves(self):
        for row_id, ready in self.ready_rows.items():
            for criterion in READY_CRITERIA:
                cell = ready[criterion]
                if cell["state"] not in ("yes", "no"):
                    continue
                with self.subTest(row=row_id, criterion=criterion):
                    self.assertTrue(cell.get("refs"))
                    for ref_id in cell["refs"]:
                        self.assertIn(ref_id, SITE.refs)

    def test_every_not_found_has_a_searched_date(self):
        for row_id, ready in self.ready_rows.items():
            for criterion in READY_CRITERIA:
                cell = ready[criterion]
                if cell["state"] == "not-found":
                    self.assertRegex(cell.get("searched", ""), r"^\d{4}-\d{2}-\d{2}$", f"{row_id} {criterion}")

    def test_not_needed_only_for_migration(self):
        for row_id, ready in self.ready_rows.items():
            for criterion in READY_CRITERIA:
                if ready[criterion]["state"] == "not-needed":
                    self.assertEqual(criterion, "migration", row_id)

    def test_states_are_the_four_of_us8(self):
        for row_id, ready in self.ready_rows.items():
            self.assertEqual(set(ready) - {"as_of"}, set(READY_CRITERIA), row_id)
            for criterion in READY_CRITERIA:
                self.assertIn(ready[criterion]["state"], {"yes", "no", "not-found", "not-needed"}, f"{row_id} {criterion}")

    def test_the_data_passes_the_ready_check(self):
        for row_id, entry in self.chains.items():
            self.assertEqual(_check_ready(entry, "chains", row_id), [], row_id)


class ReadyRenderTest(unittest.TestCase):
    """US8, D17, D18: one block in the row's Details, one "n of m" badge in its Accounts cell linking to it."""

    @classmethod
    def setUpClass(cls):
        cls.page = PAGES["chains.html"]
        cls.ready_rows = {entry["id"]: entry["ready"] for entry in SITE.categories["chains"]["entries"] if "ready" in entry}

    def test_one_block_in_each_rows_details(self):
        for row_id in READY_ROWS:
            with self.subTest(row=row_id):
                section = entry_section(self.page, row_id)
                self.assertEqual(section.count('class="ready-check"'), 1)
                self.assertIn(f'id="e-{row_id}-ready"', section)

    def test_one_badge_in_each_accounts_cell_linking_to_the_block(self):
        for row_id in READY_ROWS:
            with self.subTest(row=row_id):
                cell = accounts_cell(self.page, row_id)
                self.assertEqual(cell.count('class="ready-badge"'), 1)
                self.assertIn(f'href="#e-{row_id}-ready"', cell)

    def test_no_other_page_or_row_shows_a_block_or_badge(self):
        """The badge belongs to the table alone, because it is what folds a row's checklist into its Accounts cell.

        The block itself is also drawn on the dedicated page of the chain it belongs to (D381, D391), from the same
        helper, so the one checklist is never described in two ways. Exactly one there and nowhere else: a chain with
        no `ready` in its row gets no block on its own page either."""
        self.assertEqual(self.page.count('class="ready-check"'), len(READY_ROWS))
        self.assertEqual(self.page.count('class="ready-badge"'), len(READY_ROWS))
        own_page = {path for chain_id, path in sitedata.CHAIN_PAGES.items() if chain_id in self.ready_rows}
        for path, page_html in PAGES.items():
            if path == "chains.html":
                continue
            with self.subTest(page=path):
                self.assertNotIn('class="ready-badge"', page_html)
                self.assertEqual(page_html.count('class="ready-check"'), 1 if path in own_page else 0)

    def test_n_of_m_counts_yes_over_criteria_that_apply(self):
        for row_id, ready in self.ready_rows.items():
            met, applicable = expected_counts(ready)
            words = f"Ready for users: {met} of {applicable}"
            with self.subTest(row=row_id):
                self.assertIn(words, accounts_cell(self.page, row_id))
                self.assertIn(f"<strong>{words}</strong>", ready_block_html(self.page, row_id))

    def test_cited_references_resolve_on_the_page(self):
        for row_id, ready in self.ready_rows.items():
            block = ready_block_html(self.page, row_id)
            for criterion in READY_CRITERIA:
                cell = ready[criterion]
                if cell["state"] not in ("yes", "no"):
                    continue
                item = criterion_item(block, CRITERION_LABELS[criterion])
                for ref_id in cell["refs"]:
                    with self.subTest(row=row_id, criterion=criterion, ref=ref_id):
                        self.assertIn(f'href="#ref-{ref_id}"', item)
                        self.assertIn(f'<li id="ref-{ref_id}">', self.page)

    def test_not_found_shows_its_searched_date(self):
        for row_id, ready in self.ready_rows.items():
            block = ready_block_html(self.page, row_id)
            for criterion in READY_CRITERIA:
                cell = ready[criterion]
                if cell["state"] == "not-found":
                    item = criterion_item(block, CRITERION_LABELS[criterion])
                    self.assertIn(f'not found (searched <time datetime="{cell["searched"]}">', item, f"{row_id} {criterion}")

    def test_not_needed_shows_only_for_migration(self):
        for row_id in READY_ROWS:
            block = ready_block_html(self.page, row_id)
            for criterion, label in CRITERION_LABELS.items():
                if criterion != "migration":
                    self.assertNotIn("ready-not-needed", criterion_item(block, label), f"{row_id} {criterion}")


class ReadyClaimsTest(unittest.TestCase):
    """M1, M2 (US8, D17): the checklist is never a level, a rating or a recommendation, and never says "safe"."""

    @classmethod
    def setUpClass(cls):
        cls.page = PAGES["chains.html"]
        cls.ready_rows = {entry["id"]: entry["ready"] for entry in SITE.categories["chains"]["entries"] if "ready" in entry}

    def test_each_block_says_it_is_not_a_level_rating_or_recommendation(self):
        self.assertIn("not a level, a rating or a recommendation", READY_NOT_A_LEVEL)
        for row_id in READY_ROWS:
            self.assertIn(f"<p>{html.escape(READY_NOT_A_LEVEL)}</p>", ready_block_html(self.page, row_id), row_id)

    def test_no_ready_text_claims_safety_in_the_sites_voice(self):
        for row_id, ready in self.ready_rows.items():
            for criterion in READY_CRITERIA:
                own_words = QUOTED.sub("", ready[criterion]["text"])
                self.assertIsNone(BANNED_CLAIMS.search(own_words), f"{row_id} {criterion}")

    def test_no_rendered_block_claims_safety_outside_quotes(self):
        for row_id in READY_ROWS:
            own_words = QUOTED.sub("", visible_text(ready_block_html(self.page, row_id)))
            self.assertIsNone(BANNED_CLAIMS.search(own_words), row_id)

    def test_the_quote_rule_still_catches_an_unquoted_claim(self):
        self.assertIsNotNone(BANNED_CLAIMS.search(QUOTED.sub("", 'The wallet is quantum-safe, "secure" says X.')))
        self.assertIsNone(BANNED_CLAIMS.search(QUOTED.sub("", 'Its blog calls the wallet "quantum-safe".')))


def live_chain_row(**ready_overrides: dict) -> dict:
    """A chain row with live accounts and a valid checklist; each override replaces one criterion."""
    ready = {
        "as_of": "2026-12-15",
        "wallet": {"state": "yes", "text": "A wallet signs.", "refs": ["CH-0001"]},
        "explorer": {"state": "no", "text": "No explorer names it.", "refs": ["CH-0001"]},
        "migration": {"state": "not-needed", "text": "Post-quantum from genesis."},
        "custody": {"state": "not-found", "text": "None found.", "searched": "2026-12-15"},
    }
    ready.update(ready_overrides)
    return {"id": "probe", "layers": {"accounts": {"level": "live"}}, "ready": ready}


def messages(entry: dict, category_id: str = "chains") -> str:
    return " | ".join(problem.message for problem in _check_ready(entry, category_id, "probe"))


class ReadyCheckRefusesTest(unittest.TestCase):
    """US8, D17, D18 (negative): `_check_ready` refuses a checklist that breaks the schema."""

    def test_the_valid_probe_passes(self):
        self.assertEqual(messages(live_chain_row()), "")

    def test_yes_without_refs(self):
        self.assertIn("'yes' must cite at least one reference", messages(live_chain_row(wallet={"state": "yes", "text": "A wallet."})))
        self.assertIn("'yes' must cite", messages(live_chain_row(wallet={"state": "yes", "text": "A wallet.", "refs": []})))

    def test_no_without_refs(self):
        self.assertIn("'no' must cite at least one reference", messages(live_chain_row(explorer={"state": "no", "text": "None."})))

    def test_not_found_without_searched(self):
        self.assertIn("not-found needs a searched", messages(live_chain_row(custody={"state": "not-found", "text": "None."})))
        self.assertIn("not-found needs a searched",
                      messages(live_chain_row(custody={"state": "not-found", "text": "None.", "searched": "Dec 2026"})))

    def test_not_needed_on_a_criterion_other_than_migration(self):
        for criterion in ("wallet", "explorer", "custody"):
            with self.subTest(criterion=criterion):
                entry = live_chain_row(**{criterion: {"state": "not-needed", "text": "Not needed."}})
                self.assertIn("not-needed is allowed for migration only", messages(entry))

    def test_unknown_state(self):
        self.assertIn("state 'maybe' is not one of", messages(live_chain_row(wallet={"state": "maybe", "text": "?", "refs": ["CH-0001"]})))

    def test_unknown_criterion(self):
        entry = live_chain_row()
        entry["ready"]["bridge"] = {"state": "yes", "text": "A bridge.", "refs": ["CH-0001"]}
        self.assertIn("ready key 'bridge' is not as_of or one of", messages(entry))

    def test_missing_criterion(self):
        entry = live_chain_row()
        del entry["ready"]["explorer"]
        self.assertIn("ready explorer: missing", " | ".join(p.where + ": " + p.message for p in _check_ready(entry, "chains", "probe")))

    def test_ready_outside_chains_or_on_a_row_not_live(self):
        self.assertIn("ready on category 'custody'", messages(live_chain_row(), "custody"))
        entry = copy.deepcopy(live_chain_row())
        entry["layers"]["accounts"]["level"] = "planned"
        self.assertIn("ready on a row whose accounts level is 'planned'", messages(entry))


class TermsOfUsePageTest(unittest.TestCase):
    """US9, D2-D5, M6: the Terms of use page, its licences, its citation line and what it must not claim."""

    @classmethod
    def setUpClass(cls):
        cls.page = PAGES["terms-of-use.html"]
        cls.text = visible_text(cls.page)
        tree = ElementTree.parse(OUT / "sitemap.xml")
        cls.sitemap_urls = {url.find("s:loc", SITEMAP_NS).text for url in tree.getroot().findall("s:url", SITEMAP_NS)}

    def test_built_and_in_the_sitemap(self):
        self.assertIn("terms-of-use.html", PAGES)
        self.assertIn(page_url("terms-of-use.html"), self.sitemap_urls)
        self.assertEqual(page_url("terms-of-use.html"), SITE_URL + "terms-of-use.html")

    def test_names_mit_for_the_code_and_cc_by_for_text_and_data(self):
        self.assertRegex(self.text, r"code[^.]*MIT licence")
        self.assertRegex(self.text, r"text and data[^:]*CC BY 4\.0")
        self.assertIn('href="https://creativecommons.org/licenses/by/4.0/"', self.page)

    def test_gives_the_citation_line_word_for_word(self):
        self.assertIn(CITATION, self.text)
        self.assertIn(f"<code>{html.escape(CITATION)}</code>", self.page)

    def test_does_not_claim_legal_advice_or_complete_content(self):
        # M6: the page disclaims advice and completeness; it never states either.
        self.assertIn("Nothing on this site is investment or legal advice, and neither is this page.", self.text)
        self.assertIn("no warranty", self.text)
        self.assertRegex(self.text, r"may be incomplete")
        self.assertNotRegex(self.text, r"(?i)error[- ]free|(?<!in)complete\b|\baccurate\b|\bguarantee")
        # Beside that one denial, the page never mentions legal advice.
        disclaimer = "Nothing on this site is investment or legal advice"
        self.assertNotRegex(self.text.replace(disclaimer, ""), r"(?i)legal advice")

    def test_at_most_five_short_paragraphs(self):
        main = re.search(r"<main[^>]*>(.*?)</main>", self.page, re.S)
        self.assertIsNotNone(main)
        self.assertLessEqual(main.group(1).count("<p>"), 5)


class SiteWideTermsTest(unittest.TestCase):
    """US9, D4, D25, log D42: every footer links the Terms of use beside Privacy, no page links the repository, the
    glossary keeps `terms.html` and its anchors and is called "Glossary" in the nav of every page."""

    def test_every_footer_links_terms_of_use_right_after_privacy(self):
        footer_pair = re.compile(r'<li><a href="(?:\.\./)*privacy\.html">Privacy policy</a></li>'  # pq-plan73#D49
                                 r'<li><a href="(?:\.\./)*terms-of-use\.html">Terms of use</a></li>')
        for path, page_html in PAGES.items():
            with self.subTest(page=path):
                footer = re.search(r'<ul class="footer-links">.*?</ul>', page_html, re.S)
                self.assertIsNotNone(footer)
                self.assertRegex(footer.group(0), footer_pair)

    def test_no_page_links_the_repository(self):
        for path, page_html in PAGES.items():
            if path == "about.html":
                page_html = page_html.replace(CORRECTION_FORM_LINK, "", 1)
            self.assertIsNone(REPOSITORY_LINK.search(page_html), path)

    def test_the_correction_form_is_linked_from_about_alone(self):
        self.assertEqual(PAGES["about.html"].count(CORRECTION_FORM_LINK), 1)
        for path, page_html in PAGES.items():
            if path != "about.html":
                self.assertNotIn(CORRECTION_FORM_LINK, page_html, path)

    def test_glossary_keeps_its_url_and_every_term_anchor(self):
        self.assertIn("terms.html", PAGES)
        anchors = re.findall(r'<dt id="([^"]+)">', PAGES["terms.html"])
        self.assertEqual(sorted(anchors), sorted(SITE.terms))
        self.assertEqual(len(anchors), len(set(anchors)))

    def test_glossary_nav_label_on_every_page(self):
        nav_link = re.compile(r'<nav class="site-nav"[^>]*>.*?<a href="(?:\.\./)*terms\.html"[^>]*>([^<]*)</a>', re.S)
        for path, page_html in PAGES.items():
            with self.subTest(page=path):
                found = nav_link.search(page_html)
                self.assertIsNotNone(found)
                self.assertEqual(found.group(1), "Glossary")

    def test_every_plain_link_to_the_glossary_calls_it_glossary(self):
        # US9 "the glossary is called Glossary everywhere" (D25); links to one term (`terms.html#id`) name the term.
        plain_link = re.compile(r'<a href="(?:\.\./)*terms\.html">([^<]*)</a>')
        for path, page_html in PAGES.items():
            for label in plain_link.findall(page_html):
                self.assertEqual(label.lower(), "glossary", path)

    def test_glossary_page_title_and_heading(self):
        page_html = PAGES["terms.html"]
        self.assertRegex(page_html, r"<title>Glossary ·")
        self.assertRegex(page_html, r"<h1[^>]*>Glossary</h1>")


class LicenceFilesTest(unittest.TestCase):
    """US9, D2, D3: `LICENSE` is the MIT text with the holder "Ryan S.", and the README states both licences."""

    @classmethod
    def setUpClass(cls):
        cls.licence = (ROOT / "LICENSE").read_text(encoding="utf-8")
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_licence_is_the_mit_text(self):
        self.assertTrue(self.licence.startswith("MIT License\n"))
        self.assertRegex(self.licence, r"Copyright \(c\) \d{4} Ryan S\.\n")
        for sentence in (
            "Permission is hereby granted, free of charge, to any person obtaining a copy",
            "The above copyright notice and this permission notice shall be included in all\ncopies or substantial portions of the Software.",
            'THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR',
            "OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE\nSOFTWARE.",
        ):
            self.assertIn(sentence, self.licence)

    def test_readme_states_both_licences(self):
        section = re.search(r"^## Licence\n(.*?)(?=^## )", self.readme, re.S | re.M)
        self.assertIsNotNone(section)
        words = re.sub(r"\s+", " ", section.group(1))
        self.assertRegex(words, r"Code, MIT")
        self.assertIn("LICENSE", words)
        self.assertRegex(words, r"Text and data, \[CC BY 4\.0\]")
        self.assertIn("https://creativecommons.org/licenses/by/4.0/", words)


if __name__ == "__main__":
    unittest.main()
