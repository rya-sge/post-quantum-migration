"""The Glossary, plan pq-plan73: US1 "Find a term" and US2 "Know the words the site uses".

Decisions read: #D2 (an A-Z bar, the one-sentence definition always visible, the long text folded, a filter box),
#D7 (the terms and the four nuances), #D20 ("More" holds `long`, related terms and references; the "?" pop-ups keep
using `short`), #D21 (the forgiving filter announcing "N of M terms"; digits and symbols under "#"), #D37 (the row
filter generalised to any `data-filter-list`; the bar replaces the old "All terms" list), #D54 (the paired entries and
the Secure Enclave nuance), #D64 (Q-Day carries no date).

Every expectation is worked out from `data/terms.json` and from the decisions, never read off the built page: a test
that copies today's output would freeze whatever is wrong in it. The site is built once for the module.
"""

from __future__ import annotations

import html
import json
import re
import string
import tempfile
import unicodedata
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render.category import fold_for_filter
from pqsite.render.terms import BAR_LETTERS, LIST_ID, OTHER_LETTER, _bar_letter
from pqsite.sitedata import REF_MARKER, STD_MARKER
from tests.test_checks_v2 import built_site

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
SHIPPED_SCRIPT = ROOT / "static" / "site.js"

# US1: the ids the site published before this plan; every `terms.html#<id>` link ever shared must still land.
OLD_TERM_IDS: set[str] = set(json.loads((FIXTURES / "terms-ids-before-73.json").read_text(encoding="utf-8"))["ids"])

# D7, as the decision words them: the terms the glossary had to gain. Matched on what the reader sees, the entry's
# `term`, not on an id, so that renaming an id does not quietly drop a term. D54 pairs four of them into one entry
# each, which is why those rows name two things.
D7_TERMS: tuple[tuple[str, ...], ...] = (
    ("ERC-1271",),
    ("ecrecover", "permit"),  # D54: one entry naming both
    ("EIP-7702",),
    ("ERC-4337",),
    ("SHRINCS",),
    ("leanXMSS", "leanSPHINCS"),  # D54
    ("P2MR",),
    ("LMS", "HSS"),  # D54
    ("secp256k1",),
    ("P-256",),
    ("BLS12-381",),
    ("P-384", "P-521"),  # D54
    ("composite signature",),
    ("X25519MLKEM768",),
    ("QKD",),
    ("DVT",),
    ("long-range attack",),
    ("quantum recoverability",),
    ("CBOM",),
    ("Q-Day",),
    ("NGCC",),
)

# D7's four nuances: the entry each belongs to, and the words of the nuance's own name that its long text must spell
# out. D54 settles the one that joins an entry the glossary already had ("the Secure Enclave nuance goes in the
# `secure-element` entry"). Each required word comes from the nuance's name, never from wording this test invented.
NUANCES: tuple[tuple[str, str, str], ...] = (
    ("HNDL", "hndl", "harvest now, decrypt later"),
    ("HSM certificates", "hsm", "certificate"),
    ("Secure Enclave", "secure-element", "secure enclave"),  # D54
    ("precompile", "precompile", "precompile"),
)

# M5 (and log D27, D57): no definition is taken from another tracker.
OTHER_TRACKERS = re.compile(r"defillama|certik|alchemy\.com|ethbeat", re.I)
# M2, D64: Q-Day is dated by nobody, so its entry states no year. A number joined to a name is a parameter, not a
# date (RSA-2048, BLS12-381, P-521), so only a free-standing year counts.
A_YEAR = re.compile(r"(?<![\w-])20[2-9]\d(?![\w-])")

_build_dir: tempfile.TemporaryDirectory | None = None
SITE: sitedata.Site
GLOSSARY: str
PAGES: dict[str, str]
GLOSSARY_IDS: set[str]
TERM_ANCHORS: set[str]


def setUpModule() -> None:
    global _build_dir, SITE, GLOSSARY, PAGES, GLOSSARY_IDS, TERM_ANCHORS
    _build_dir = tempfile.TemporaryDirectory()
    out_dir = Path(_build_dir.name)
    built_site(out_dir)
    PAGES = {path.relative_to(out_dir).as_posix(): path.read_text(encoding="utf-8") for path in out_dir.rglob("*.html")}
    GLOSSARY = PAGES["terms.html"]
    SITE = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
    # Every id the glossary page offers as a link target, and the entry anchors among them. Assertions compare ids
    # against these sets so that a failure names the id instead of printing the page.
    GLOSSARY_IDS = set(re.findall(r'\bid="([^"]+)"', GLOSSARY))
    TERM_ANCHORS = set(re.findall(r'<dt id="([^"]+)">', GLOSSARY))


def tearDownModule() -> None:
    if _build_dir is not None:
        _build_dir.cleanup()


def visible_words(fragment: str) -> set[str]:
    """The words a reader sees in a piece of the page: tags dropped, entities decoded, lowercased."""
    return set(re.findall(r"[a-z0-9]+", html.unescape(re.sub(r"<[^>]+>", " ", fragment)).lower()))


def distinctive_words(value: str | list) -> list[str]:
    """Long words of a prose field, citation markers and term links removed: enough to tell one entry from another."""
    written = " ".join(block if isinstance(block, str) else " ".join(block)
                       for block in ([value] if isinstance(value, str) else value or []))
    written = re.sub(r"\{\{[^}]*\}\}|\[\[[^\]]*\]\]", " ", written)
    return [word for word in re.findall(r"[a-z]{7,}", written.lower()) if word not in {"quantum"}]


def ordered_terms() -> list[tuple[str, dict]]:
    """The entries in the order the page puts them (D2: alphabetical, as `terms.render` sorts them)."""
    return sorted(SITE.terms.items(), key=lambda item: item[1].get("term", item[0]).lower())


def entry_html(term_id: str) -> str:
    """One entry, from its opening `<div class="glossary-entry"` to the end of its `</dd>`."""
    found = re.search(
        rf'<div class="glossary-entry"[^>]*>\s*<dt id="{re.escape(term_id)}">.*?</dd>', GLOSSARY, re.S
    )
    if found is None:
        raise AssertionError(f"no glossary entry for {term_id!r}")
    return found.group(0)


def letter_bar() -> str:
    found = re.search(r'<nav class="letter-bar"[^>]*>.*?</nav>', GLOSSARY, re.S)
    if found is None:
        raise AssertionError("no A-Z letter bar on the glossary")
    return found.group(0)


def prose_blocks(value: str | list) -> list[str]:
    """Every string of a prose field, walked explicitly: a string is one block; a list holds blocks, each a string or
    a list of strings (a bulleted list), as `render/base.py:prose` reads them.

    The traversal is spelled out rather than done by serialising the field, because a reader that inspects only
    string-valued fields silently skips `long`, which is a list for almost every entry - and `long` is where most
    entries cite. A citation check built on such a reader passes today for the wrong reason and would not notice a
    term that lost its last citation.
    """
    if isinstance(value, str):
        return [value]
    blocks: list[str] = []
    for block in value or []:
        if isinstance(block, str):
            blocks.append(block)
        else:
            blocks.extend(item for item in block or [] if isinstance(item, str))
    return blocks


def term_text(term: dict) -> list[str]:
    """Every piece of writing in an entry: its `short` and every block of its `long`."""
    return [term.get("short", ""), *prose_blocks(term.get("long", ""))]


def cited_ids(term: dict) -> set[str]:
    """Every reference a term cites: its `refs` list and the `[[TE-nnn]]` markers written anywhere in its text."""
    cited = set(term.get("refs") or [])
    for block in term_text(term):
        cited |= set(REF_MARKER.findall(block))
    return cited


def cited_standards(term: dict) -> set[str]:
    """Every standard a term cites, `[[std:<id>]]`: for a term that *is* a standard (ERC-1271, BIP-360), the
    standard's own text is its primary source."""
    cited: set[str] = set()
    for block in term_text(term):
        cited |= set(STD_MARKER.findall(block))
    return cited


def names(term: dict, term_id: str) -> str:
    return term.get("term", term_id)


class LetterBarTest(unittest.TestCase):
    """US1, D2, D21, D37: the bar is a landmark of 27 letters; a letter with terms leads to the first of them."""

    @classmethod
    def setUpClass(cls):
        cls.bar = letter_bar()
        cls.ordered = ordered_terms()
        cls.first_of_letter: dict[str, str] = {}
        for term_id, term in cls.ordered:
            cls.first_of_letter.setdefault(_bar_letter(names(term, term_id)), term_id)

    def test_the_bar_is_a_labelled_nav_landmark(self):
        self.assertRegex(self.bar, r'<nav class="letter-bar" aria-label="[^"]+"')

    def test_it_offers_the_hash_then_a_to_z_in_that_order(self):
        shown = re.findall(r"<li><(?:a[^>]*|span[^>]*)>([^<]+)</(?:a|span)></li>", self.bar)
        self.assertEqual(shown, [OTHER_LETTER, *string.ascii_uppercase])
        self.assertEqual(tuple(shown), BAR_LETTERS)

    def test_each_letter_with_terms_links_the_first_term_of_that_letter(self):
        for letter, term_id in self.first_of_letter.items():
            with self.subTest(letter=letter):
                self.assertIn(f'<li><a href="#{term_id}">{letter}</a></li>', self.bar)

    def test_each_letter_without_terms_is_plain_text_and_not_a_link(self):
        for letter in BAR_LETTERS:
            if letter not in self.first_of_letter:
                with self.subTest(letter=letter):
                    self.assertIn(f'<span class="letter-empty">{letter}</span>', self.bar)
                    self.assertNotRegex(self.bar, rf'<a href="#[^"]*">{re.escape(letter)}</a>')

    def test_every_bar_link_lands_on_an_entry_of_the_page(self):
        for target in re.findall(r'<li><a href="#([^"]+)">', self.bar):
            with self.subTest(target=target):
                self.assertIn(target, TERM_ANCHORS)

    def test_digits_and_symbols_file_under_the_hash(self):
        # D21: the rule itself, on names the data may or may not hold today.
        for name in ("3-of-5 multisig", "160-bit security", "#hashtag"):
            self.assertEqual(_bar_letter(name), OTHER_LETTER, name)
        for name, letter in (("ML-DSA", "M"), ("ecrecover", "E"), ("Éclair", "E")):
            self.assertEqual(_bar_letter(name), letter, name)

    def test_every_term_files_under_a_letter_the_bar_offers(self):
        for term_id, term in self.ordered:
            with self.subTest(term=term_id):
                self.assertIn(_bar_letter(names(term, term_id)), BAR_LETTERS)

    def test_the_old_all_terms_list_is_gone(self):
        # D37: the bar replaces it; two indexes of the same 102 terms is what the decision removed.
        self.assertNotIn("All terms", GLOSSARY)


class EntryShapeTest(unittest.TestCase):
    """US1, D20: `short` is always visible; `long`, the related terms and the references sit under "More"."""

    @classmethod
    def setUpClass(cls):
        cls.ordered = ordered_terms()

    def test_every_term_has_one_entry_with_its_name_and_anchor(self):
        for term_id, term in self.ordered:
            with self.subTest(term=term_id):
                entry = entry_html(term_id)
                self.assertEqual(GLOSSARY.count(f'<dt id="{term_id}">'), 1)
                self.assertIn(f">{names(term, term_id)}</dt>", html.unescape(entry))

    def test_entries_are_in_alphabetical_order(self):
        shown = re.findall(r'<dt id="([^"]+)">', GLOSSARY)
        self.assertEqual(shown, [term_id for term_id, _ in self.ordered])

    def test_the_short_definition_sits_outside_the_fold(self):
        for term_id, term in self.ordered:
            with self.subTest(term=term_id):
                entry = entry_html(term_id)
                before_fold = entry.split("<details", 1)[0]
                self.assertIn('<p class="term-short">', before_fold)
                self.assertNotIn('class="term-short"', entry.split("<details", 1)[-1] if "<details" in entry else "")

    def test_the_long_text_and_related_terms_sit_inside_the_fold(self):
        for term_id, term in self.ordered:
            if not term.get("long") and not term.get("related"):
                continue
            with self.subTest(term=term_id):
                entry = entry_html(term_id)
                self.assertIn('<details class="term-more"><summary>More</summary>', entry)
                folded = entry.split('<details class="term-more">', 1)[1]
                if term.get("long"):
                    self.assertIn("<p>", folded)
                if any(related in SITE.terms for related in term.get("related", [])):
                    self.assertIn('<p class="term-related">', folded)
                    self.assertNotIn('class="term-related"', entry.split("<details", 1)[0])

    def test_the_references_of_an_entry_sit_inside_its_fold(self):
        # US1: the entry shows `short` "with `long` and its references in a `<details>`". No term cites a reference in
        # its `short`, so every reference marker of an entry belongs under "More".
        for term_id, term in self.ordered:
            if not cited_ids(term):
                continue
            with self.subTest(term=term_id):
                entry = entry_html(term_id)
                self.assertIn("<details", entry)
                before_fold, folded = entry.split("<details", 1)
                self.assertNotIn('<sup class="ref">', before_fold)
                for ref_id in cited_ids(term):
                    self.assertIn(f'href="#ref-{ref_id}"', folded, f"{term_id}: {ref_id} is not in the fold")

    def test_without_the_script_the_folded_text_is_still_in_the_page(self):
        # US1: "without the script the page is complete". A <details> holds its content either way, so the words of
        # the long text have to be in the HTML, not fetched or revealed by script. Compared as words on the stripped
        # text, since the build turns quotes, apostrophes and citation markers into markup.
        for term_id, term in self.ordered:
            if not term.get("long"):
                continue
            shown = visible_words(entry_html(term_id))
            with self.subTest(term=term_id):
                for word in distinctive_words(term["long"])[:5]:
                    self.assertIn(word, shown, f"{term_id}: {word!r} of its long text is not in the page")

    def test_an_entry_with_nothing_to_fold_has_no_more_button(self):
        for term_id, term in self.ordered:
            if term.get("long") or any(r in SITE.terms for r in term.get("related", [])):
                continue
            with self.subTest(term=term_id):
                self.assertNotIn("<details", entry_html(term_id))

    def test_related_links_point_at_entries_that_exist(self):
        for term_id, term in self.ordered:
            entry = entry_html(term_id)
            for target in re.findall(r'<p class="term-related">.*?</p>', entry, re.S):
                for related in re.findall(r'href="#([^"]+)"', target):
                    with self.subTest(term=term_id, related=related):
                        self.assertIn(related, SITE.terms)
                        self.assertIn(related, TERM_ANCHORS)

    def test_the_help_popups_elsewhere_still_show_the_short_definition(self):
        # D20: the "?" pop-ups are unchanged by the fold; each still links the entry and carries `short`.
        popups = 0
        for path, page_html in PAGES.items():
            for term_id in re.findall(r'href="(?:\.\./)*terms\.html#([^"]+)"[^>]*>\s*\?\s*</a>', page_html):
                popups += 1
                with self.subTest(page=path, term=term_id):
                    self.assertIn(term_id, SITE.terms)
                    self.assertIn(term_id, TERM_ANCHORS)
        self.assertGreater(popups, 0, "no \"?\" help link found on any page")


class OldAnchorsTest(unittest.TestCase):
    """US1: "every old `terms.html#<id>` anchor resolves to its entry" - the 81 ids the site published before #73."""

    def test_the_fixture_is_the_set_this_plan_started_from(self):
        self.assertEqual(len(OLD_TERM_IDS), 81)
        self.assertEqual(OLD_TERM_IDS - set(SITE.terms), set(), "term ids dropped or renamed by this plan")

    def test_every_old_anchor_still_lands_on_an_entry(self):
        self.assertEqual(OLD_TERM_IDS - TERM_ANCHORS, set(), "old anchors that no longer resolve")

    def test_no_anchor_on_the_page_is_a_duplicate(self):
        anchors = re.findall(r'\bid="([^"]+)"', GLOSSARY)
        self.assertEqual(sorted(a for a in anchors if anchors.count(a) > 1), [])

    def test_every_term_link_written_anywhere_on_the_site_resolves(self):
        # A link into the glossary names an entry (`#<term id>`) or one of the references it lists (`#ref-<id>`);
        # both are ids of that page, so both are checked against the ids the page actually offers.
        for path, page_html in PAGES.items():
            for target in set(re.findall(r'href="(?:\.\./)*terms\.html#([^"]+)"', page_html)):
                with self.subTest(page=path, target=target):
                    self.assertIn(target, GLOSSARY_IDS)
                    self.assertTrue(target in TERM_ANCHORS or target.startswith("ref-"), target)


class FilterTest(unittest.TestCase):
    """US1, D21, D37: the list is wired for the forgiving filter, which the script - and only the script - builds."""

    @classmethod
    def setUpClass(cls):
        cls.script = SHIPPED_SCRIPT.read_text(encoding="utf-8")
        cls.ordered = ordered_terms()

    def test_the_list_is_marked_for_the_generalised_filter_with_its_noun(self):
        self.assertRegex(GLOSSARY, rf'<dl class="glossary" id="{LIST_ID}" data-filter-list data-filter-noun="terms">')

    def test_every_entry_is_an_item_carrying_the_words_the_filter_matches(self):
        for term_id, term in self.ordered:
            with self.subTest(term=term_id):
                entry = entry_html(term_id)
                self.assertIn("data-filter-item", entry)
                self.assertRegex(entry, r'data-filter-text="[^"]+"')

    def test_the_matched_words_are_the_name_and_the_short_definition_folded(self):
        # D37: "On the glossary it matches the term name and its `short`" - recomputed, not copied off the page.
        for term_id, term in self.ordered:
            with self.subTest(term=term_id):
                found = re.search(
                    rf'<div class="glossary-entry" data-filter-item data-filter-text="([^"]*)">'
                    rf'<dt id="{re.escape(term_id)}">', GLOSSARY)
                self.assertIsNotNone(found)
                words = set(found.group(1).split())
                self.assertTrue(set(fold_for_filter(names(term, term_id)).split()) <= words)
                self.assertNotIn("<", found.group(1))

    def test_a_query_typed_without_punctuation_reaches_the_term(self):
        # US1: "the filter finds 'mldsa' in 'ML-DSA'". The script compacts both sides, so the test does too.
        for query, term_id in (("mldsa", "ml-dsa"), ("ml dsa", "ml-dsa"), ("slhdsa", "slh-dsa"),
                               ("secp256k1", "secp256k1"), ("qday", "q-day")):
            with self.subTest(query=query):
                self.assertIn(term_id, SITE.terms, term_id)
                term = SITE.terms[term_id]
                haystack = fold_for_filter(f"{names(term, term_id)} {term.get('short', '')}").replace(" ", "")
                for word in fold_for_filter(query).split():
                    self.assertIn(word, haystack, f"{query!r} does not reach {term_id}")

    def test_the_script_builds_the_box_and_announces_n_of_m_terms(self):
        self.assertIn('querySelectorAll("[data-filter-list][id]")', self.script)
        self.assertIn('getAttribute("data-filter-noun")', self.script)
        self.assertIn('"Filter " + noun', self.script)
        self.assertIn('shown + " of " + view.items.length + " " + view.noun', self.script)
        self.assertIn('count.setAttribute("aria-live", "polite")', self.script)

    def test_without_the_script_the_box_is_absent_and_the_page_complete(self):
        # US1: "without the script the page is complete and the box absent".
        #
        # The box is looked for inside the page's own content and not in the whole document, because from
        # pq-plan74#D228 the header of every page carries the site's search field, which is a `type="search"` input
        # of its own: a search of the document reports this page's filter box present because another page's header
        # is in it. Scoped to <main> the check is stricter than the three strings were -- *no* input reaches the
        # content, whatever its type and whatever it is called -- so nothing US1 promised is given up here.
        content = GLOSSARY.split("<main id=\"main\">", 1)[1].split("</main>", 1)[0]
        for absent in ("Filter terms", 'class="row-filter"', 'type="search"', "<input"):
            self.assertNotIn(absent, content, absent)
        self.assertEqual({term_id for term_id, _ in self.ordered} - TERM_ANCHORS, set())

    def test_the_script_stores_nothing_for_the_filter(self):
        self.assertNotRegex(self.script, r"localStorage|sessionStorage|document\.cookie")


class D7TermsTest(unittest.TestCase):
    """US2, D7, D54: every term the decision lists has an entry with a short definition, a long text and a source."""

    @classmethod
    def setUpClass(cls):
        cls.by_name = {names(term, term_id).lower(): (term_id, term) for term_id, term in SITE.terms.items()}

    def entry_naming(self, pieces: tuple[str, ...]) -> tuple[str, dict]:
        """The one entry whose `term` names every piece of a D7 item (D54 pairs two names in one entry)."""
        matches = [
            (term_id, term) for name, (term_id, term) in self.by_name.items()
            if all(piece.lower() in name for piece in pieces)
        ]
        self.assertEqual(len(matches), 1, f"{' and '.join(pieces)}: {[m[0] for m in matches]}")
        return matches[0]

    def test_every_d7_term_has_exactly_one_entry(self):
        for pieces in D7_TERMS:
            with self.subTest(term=" and ".join(pieces)):
                self.entry_naming(pieces)

    def test_the_decision_lists_twenty_one_terms(self):
        self.assertEqual(len(D7_TERMS), 21)

    def test_every_d7_term_has_a_one_sentence_short_definition(self):
        for pieces in D7_TERMS:
            term_id, term = self.entry_naming(pieces)
            with self.subTest(term=term_id):
                short = term.get("short", "")
                self.assertTrue(short.strip(), term_id)
                self.assertLessEqual(short.count(". "), 1, f"{term_id}: `short` is more than one sentence")

    def test_every_d7_term_has_a_long_text(self):
        for pieces in D7_TERMS:
            term_id, term = self.entry_naming(pieces)
            with self.subTest(term=term_id):
                self.assertTrue(term.get("long"), f"{term_id}: no long text")

    def test_every_d7_term_cites_at_least_one_source_that_resolves(self):
        # US2: "at least one primary reference". A term that *is* a standard cites the standard's own text through
        # `[[std:<id>]]`; both kinds count, and both must resolve.
        for pieces in D7_TERMS:
            term_id, term = self.entry_naming(pieces)
            with self.subTest(term=term_id):
                refs, standards = cited_ids(term), cited_standards(term)
                self.assertTrue(refs or standards, f"{term_id}: cites no reference and no standard")
                for ref_id in refs:
                    self.assertIn(ref_id, SITE.refs, f"{term_id} cites {ref_id}")
                for std_id in standards:
                    self.assertIn(std_id, SITE.standards, f"{term_id} cites std:{std_id}")

    def test_the_citation_reader_reaches_the_long_text(self):
        """The reader must see a citation wherever the data may put it, `long` included.

        A check that inspects only string-valued fields skips `long`, which is a list for almost every entry, and
        then reports terms as uncited that cite perfectly well. This asserts the reader against a probe built for the
        purpose, so the test cannot pass for that reason.
        """
        probes = {
            "short only": {"short": "A probe [[TE-0001]].", "long": ""},
            "long as a string": {"short": "A probe.", "long": "Cited here [[TE-0001]]."},
            "long as blocks": {"short": "A probe.", "long": ["No citation.", "Cited here [[TE-0001]]."]},
            "long with a bulleted list": {"short": "A probe.", "long": ["Intro.", ["An item [[TE-0001]]."]]},
            "refs array only": {"short": "A probe.", "long": ["No citation."], "refs": ["TE-0001"]},
        }
        for where, probe in probes.items():
            with self.subTest(where=where):
                self.assertEqual(cited_ids(probe), {"TE-0001"}, f"a citation in {where} was not seen")
        standard_probes = {
            "short": {"short": "A probe [[std:bip-360]].", "long": ""},
            "long as blocks": {"short": "A probe.", "long": ["x", "See [[std:bip-360]]."]},
            "long with a bulleted list": {"short": "A probe.", "long": [["See [[std:bip-360]]."]]},
        }
        for where, probe in standard_probes.items():
            with self.subTest(standard_in=where):
                self.assertEqual(cited_standards(probe), {"bip-360"}, f"a standard in {where} was not seen")

    def test_the_citation_reader_reports_an_entry_that_cites_nothing(self):
        # The other half: the reader must not invent a citation, or every term would pass whatever the data said.
        for where, probe in {
            "empty": {"short": "A probe.", "long": ""},
            "blocks without markers": {"short": "A probe.", "long": ["One.", ["Two."]]},
            "an empty refs array": {"short": "A probe.", "long": ["One."], "refs": []},
        }.items():
            with self.subTest(where=where):
                self.assertEqual(cited_ids(probe), set())
                self.assertEqual(cited_standards(probe), set())

    def test_every_cited_reference_of_every_entry_resolves_on_the_page(self):
        for term_id, term in SITE.terms.items():
            for ref_id in cited_ids(term):
                with self.subTest(term=term_id, ref=ref_id):
                    self.assertIn(ref_id, SITE.refs)
                    self.assertIn(f"ref-{ref_id}", GLOSSARY_IDS)

    def test_each_nuance_is_explained_in_the_entry_it_belongs_to(self):
        for nuance, term_id, required in NUANCES:
            with self.subTest(nuance=nuance):
                self.assertIn(term_id, SITE.terms, f"{nuance}: no {term_id!r} entry")
                term = SITE.terms[term_id]
                self.assertTrue(term.get("long"), f"{nuance}: {term_id} has no long text")
                written = json.dumps([term.get("short", ""), term.get("long", "")]).lower()
                self.assertIn(required, written, f"{nuance}: {term_id} never spells out {required!r}")

    def test_no_nuance_was_given_an_entry_of_its_own(self):
        # D54 puts each nuance inside an entry, so a stand-alone "Secure Enclave" or "HSM certificates" term would be
        # the wrong shape even though its words would be on the page.
        for nuance, term_id, _ in NUANCES:
            for name, (other_id, _term) in self.by_name.items():
                if other_id == term_id:
                    continue
                with self.subTest(nuance=nuance, entry=other_id):
                    self.assertNotEqual(name, nuance.lower(), f"{nuance} has its own entry {other_id!r}")

    def test_q_day_carries_no_date_or_year(self):
        # D64 and M2: "no standards body defines or dates it".
        term_id, term = self.entry_naming(("Q-Day",))
        written = json.dumps([term.get("short", ""), term.get("long", "")])
        self.assertIsNone(A_YEAR.search(written), f"{term_id} states a year: {A_YEAR.findall(written)}")

    def test_no_entry_takes_its_words_from_another_tracker(self):
        # M5, log D27 and D57.
        for term_id, term in SITE.terms.items():
            with self.subTest(term=term_id):
                self.assertIsNone(OTHER_TRACKERS.search(json.dumps(term)), term_id)
            for ref_id in cited_ids(term):
                with self.subTest(term=term_id, ref=ref_id):
                    self.assertIsNone(OTHER_TRACKERS.search(SITE.refs[ref_id].get("url", "")), f"{term_id} -> {ref_id}")


class ProposedNotAdoptedTest(unittest.TestCase):
    """D8 and M3: the glossary carries Ethereum's 160-bit proposal, worded as a direction and not as parameters the
    network has adopted. Taken by T17 rather than T19, since the sentence lives in a glossary entry (thread #4272)."""

    @classmethod
    def setUpClass(cls):
        cls.entry = SITE.terms["leanxmss-leansphincs"]
        cls.written = " ".join(str(block) for block in cls.entry.get("long", []))

    def test_the_entry_names_the_160_bit_proposal(self):
        self.assertIn("160 bits", self.written)
        self.assertRegex(self.written, r"Buterin|proposed")

    def test_it_says_the_level_is_proposed_and_not_adopted(self):
        """M3: "a proposed parameter stated as adopted" is the claim this guards against.

        This asserted the literal sentence "proposed direction, not adopted parameters" until 2026-12-17, when
        that sentence became inaccurate: the two repositories merged the 160-bit parameters on 14 Dec 2026
        (CH-0912, CH-0913), so the scheme parameters *were* adopted while the network-wide level was not. A test
        pinned to the wording defended the stale wording. It now asserts the distinction itself, which is what
        M3 is about, and which survives a rewrite of the sentence."""
        self.assertRegex(self.written, r"(?i)proposed direction|not a parameter Ethereum has adopted",
                         "the network-wide level must be marked as proposed")
        self.assertNotRegex(self.written, r"(?i)Ethereum (?:has )?adopted 160|Ethereum now uses 160|"
                                          r"the new security level is|160 bits is Ethereum's")

    def test_it_says_the_schemes_own_parameters_were_merged_and_cites_them(self):
        """The other direction of the same claim, which the two assertions above do not guard (validator V1-10).

        Those two forbid stating the network-wide level as adopted. They do not require the entry to say that the
        schemes' *own* parameters were adopted, so restoring the pre-correction sentence "This is a proposed
        direction, not adopted parameters" left the whole suite green: it contains "proposed direction" and none
        of the forbidden phrases. The correction of 2026-12-17 would have regressed silently. This grips the
        citation rather than a sentence, so a rewrite that keeps the fact keeps passing."""
        cited = cited_ids(self.entry)
        for ref in ("CH-0912", "CH-0913"):
            self.assertIn(ref, cited,
                          f"the entry must cite {ref}, the merged pull request its parameter claim rests on")
        self.assertRegex(self.written, r"(?i)merged|20-byte",
                         "the entry must say the schemes' own parameters changed, not only that the level is proposed")

    def test_the_schemes_are_not_called_a_finished_standard(self):
        # M6: a draft of Ethereum's own is never FIPS 203, 204, 205 or 206.
        self.assertNotRegex(self.written, r"(?i)FIPS\s?20[3-6]")

    def test_the_proposal_sentence_cites_a_source_that_resolves(self):
        self.assertTrue(cited_ids(self.entry), "the entry cites no reference")
        for ref_id in cited_ids(self.entry):
            with self.subTest(ref=ref_id):
                self.assertIn(ref_id, SITE.refs)


class TermsDataTest(unittest.TestCase):
    """US2: the data behind the glossary, checked where the page cannot show it."""

    def test_every_entry_has_a_name_and_a_short_definition(self):
        for term_id, term in SITE.terms.items():
            with self.subTest(term=term_id):
                self.assertTrue(term.get("term", "").strip())
                self.assertTrue(term.get("short", "").strip())

    def test_ids_are_slugs_so_an_anchor_needs_no_escaping(self):
        for term_id in SITE.terms:
            with self.subTest(term=term_id):
                self.assertRegex(term_id, r"^[a-z0-9][a-z0-9-]*$")

    def test_related_terms_name_entries_that_exist(self):
        for term_id, term in SITE.terms.items():
            for related in term.get("related", []):
                with self.subTest(term=term_id, related=related):
                    self.assertIn(related, SITE.terms)

    def test_no_two_entries_share_a_name(self):
        shown = [unicodedata.normalize("NFKD", term["term"]).lower() for term in SITE.terms.values()]
        self.assertEqual(len(shown), len(set(shown)), sorted(n for n in shown if shown.count(n) > 1))

    def test_the_glossary_data_raises_no_build_error(self):
        # `terms.json#<id>` only: `references/terms.json` carries accepted shared-URL warnings (log D183), which are
        # not the glossary's own data and are not errors.
        errors = [
            f"{problem.where}: {problem.message}" for problem in SITE.validate()
            if problem.severity == "error" and re.fullmatch(r"terms\.json#.+", problem.where)
        ]
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
