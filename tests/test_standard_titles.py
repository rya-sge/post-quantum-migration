"""A standard's own title beside its number (log #D237).

Four things are held here:

- every standard in `data/standards.json` carries the title of the document it names, except the three that have
  no title of their own, which are listed below with the reason;
- a title is the document's title and never its number, so it never repeats the `name` field;
- `[[std:<id>|title]]` renders the number and that title, quoted, inside one link, and a bare `[[std:<id>]]`
  renders the number alone, as it always has;
- the data cannot ask for a title that does not exist, and cannot carry a title of its own: a marker that is
  neither form, and a `|title` marker on a standard without one, are build errors.

The titles themselves are not restated here: a test that copied them would pass against a title the data invented.
What is checked is that each one is present, differs from the number, and reaches the page.
"""

from __future__ import annotations

import copy
import json
import re
import tempfile
import unittest
from pathlib import Path

from pqsite import checks, sitedata
from pqsite.render.base import PageContext, plain_text, text
from tests.test_checks import page_html
from tests.test_sitedata import minimal_data_files, write_minimal_site

ROOT = Path(__file__).resolve().parents[1]
STANDARDS = json.loads((ROOT / "data" / "standards.json").read_text(encoding="utf-8"))

# The standards with no title of their own, and why. FIPS 206 is not published, so it has no title yet; the NIST
# additional-signatures process is a process and not a document; SIMD-0714's own `title` field holds the series
# word "SIMD", which tells a reader nothing. Each is named by its number alone, as before #D237.
WITHOUT_TITLE = {
    "fips-206": "not published yet, so NIST has given it no title",
    "nist-pqc-additional-signatures": "a standardisation process, not a document with a title",
    "simd-0714": "its own title field holds only the series word",
}


def load_site(data_files: dict | None = None) -> sitedata.Site:
    with tempfile.TemporaryDirectory() as tmp:
        return sitedata.load(*write_minimal_site(Path(tmp), data_files))


class StandardsDataTest(unittest.TestCase):
    def test_every_standard_carries_its_own_title(self):
        for standard in STANDARDS:
            with self.subTest(standard=standard["id"]):
                if standard["id"] in WITHOUT_TITLE:
                    self.assertNotIn("title", standard, f"{standard['id']} is listed as having no title")
                    continue
                title = standard.get("title")
                self.assertTrue(isinstance(title, str) and title.strip(),
                                f"{standard['id']} has no title; a standard with none belongs in WITHOUT_TITLE")

    def test_a_title_is_never_the_number_again(self):
        for standard in STANDARDS:
            if "title" in standard:
                with self.subTest(standard=standard["id"]):
                    self.assertNotEqual(standard["title"].strip(), standard["name"].strip())

    def test_the_standards_without_a_title_are_only_the_three_recorded_ones(self):
        self.assertEqual({standard["id"] for standard in STANDARDS if "title" not in standard}, set(WITHOUT_TITLE))


class StandardMarkerTest(unittest.TestCase):
    """What each marker form puts on the page, rendered from the real standards."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.site = load_site()
        cls.site.standards = {standard["id"]: standard for standard in STANDARDS}
        cls.ctx = PageContext("chains.html")

    def rendered(self, data_text: str) -> str:
        return text(data_text, self.site, self.ctx)

    def test_a_title_marker_renders_the_number_and_the_quoted_title_in_one_link(self):
        html = self.rendered("see [[std:eip-8483|title]] now")
        self.assertEqual(len(re.findall(r"<a ", html)), 1, html)
        self.assertIn("EIP-8483", html)
        self.assertIn("&ldquo;Post-Quantum Material Registration&rdquo;", html)
        self.assertIn('href="https://eips.ethereum.org/EIPS/eip-8483"', html)

    def test_a_bare_marker_still_renders_the_number_alone(self):
        html = self.rendered("see [[std:eip-8483]] now")
        self.assertIn("EIP-8483", html)
        self.assertNotIn("Post-Quantum Material Registration", html)

    def test_the_title_reaches_the_words_the_search_page_indexes(self):
        # Only what a page displays may be indexed (search.py, #M6), so the index holds the title where the
        # marker shows it, and not where it does not.
        self.assertIn('EIP-8483 "Post-Quantum Material Registration"',
                      plain_text("see [[std:eip-8483|title]] now", self.site))
        self.assertEqual(plain_text("see [[std:eip-8483]] now", self.site), "see EIP-8483 now")

    def test_a_marker_asking_for_a_title_that_does_not_exist_renders_the_number(self):
        self.assertIn("SIMD-0714", self.rendered("see [[std:simd-0714|title]] now"))
        self.assertNotIn("&ldquo;", self.rendered("see [[std:simd-0714|title]] now"))


class VisibleWordsTest(unittest.TestCase):
    """A cell's word budget counts the title a marker shows, since the reader reads it."""

    def test_a_title_marker_counts_its_title_s_words(self):
        standards = {"eip-8483": {"id": "eip-8483", "name": "EIP-8483", "title": "Post-Quantum Material Registration"}}
        self.assertEqual(sitedata.visible_words("a [[std:eip-8483]] b"), 3)
        self.assertEqual(sitedata.visible_words("a [[std:eip-8483|title]] b", standards), 6)

    def test_without_the_standards_a_title_marker_counts_as_the_one_word_it_did_before(self):
        self.assertEqual(sitedata.visible_words("a [[std:eip-8483|title]] b"), 3)


class StandardMarkerCheckTest(unittest.TestCase):
    """The build refuses a marker the renderer could not honour."""

    def setUp(self) -> None:
        self.files = copy.deepcopy(minimal_data_files())
        # The minimal site holds no standards, so this one is written here: one standard, with a title.
        self.files["standards.json"] = [{"id": "fips-204", "name": "FIPS 204",
                                         "title": "Module-Lattice-Based Digital Signature Standard",
                                         "url": "https://csrc.nist.gov/pubs/fips/204/final", "body": "NIST"}]
        self.standards = self.files["standards.json"]

    def problems(self) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            site = sitedata.load(*write_minimal_site(Path(tmp), self.files))
        return [str(problem) for problem in site.validate() if problem.severity == "error"]

    def first_cell(self) -> dict:
        return self.files["categories/chains.json"]["entries"][0]["layers"]["accounts"]

    def test_a_title_marker_on_a_standard_without_a_title_is_an_error(self):
        self.standards[0].pop("title", None)
        std_id = self.standards[0]["id"]
        self.first_cell()["text"] = f"a cell [[std:{std_id}|title]] [[CH-0001]]"
        self.assertTrue(any("asks for a title" in problem for problem in self.problems()), self.problems())

    def test_a_title_marker_on_a_standard_with_a_title_is_accepted(self):
        self.standards[0]["title"] = "Module-Lattice-Based Digital Signature Standard"
        std_id = self.standards[0]["id"]
        self.first_cell()["text"] = f"a cell [[std:{std_id}|title]] [[CH-0001]]"
        self.assertEqual([problem for problem in self.problems() if "std:" in problem], [])

    def test_a_marker_the_renderer_could_not_read_is_an_error_and_never_reaches_a_page(self):
        """Each of these would otherwise be printed to the page as its own source text.

        A marker STD_MARKER does not match is left alone by `standard_links`, REF_MARKER refuses anything
        holding `std:` or a pipe, and `UNMARKED_STANDARD` looks for an upper-case series word, which the id
        inside a marker is not. So nothing else catches these: a build error is the only guard there is.
        """
        std_id = self.standards[0]["id"]
        spoilt = {
            "a title typed into the marker": f"[[std:{std_id}|Digital Signature Standard]]",
            "a title asked for by another word": f"[[std:{std_id}|name]]",
            "the closing bracket missing": f"[[std:{std_id}|title]",
            "an upper-case id": f"[[std:{std_id.upper()}]]",
            "no id at all": "[[std:]]",
            "a space before the pipe": f"[[std:{std_id} |title]]",
        }
        for case, marker in spoilt.items():
            with self.subTest(case=case):
                self.first_cell()["text"] = f"a cell {marker} [[CH-0001]]"
                problems = self.problems()
                self.assertTrue(any("does not begin a standard marker" in problem for problem in problems),
                                f"{marker} raised no error: {problems}")

    def test_the_renderer_really_would_have_printed_the_spoilt_marker(self):
        """The negative control for the test above: without the check, the page carries the marker's own text."""
        site = load_site()
        site.standards = {standard["id"]: standard for standard in STANDARDS}
        html = text("a cell [[std:eip-8483|Post-Quantum Material Registration]]", site, PageContext("chains.html"))
        self.assertIn("[[std:eip-8483|Post-Quantum Material Registration]]", html)

    def test_a_title_that_is_only_the_number_is_an_error(self):
        self.standards[0]["title"] = self.standards[0]["name"]
        self.assertTrue(any("title repeats the name" in problem for problem in self.problems()), self.problems())

    def test_an_empty_title_is_an_error(self):
        self.standards[0]["title"] = "  "
        self.assertTrue(any("title is present but empty" in problem for problem in self.problems()), self.problems())


class UnresolvedMarkerOnAPageTest(unittest.TestCase):
    """The guard on the output: no built page carries a `[[` at all (#D237).

    The data check above knows the marker forms it was written for. This one knows none of them, which is why it
    is the wider guard: any marker form that no pattern claims -- a standard marker, a reference, a figure, a
    form invented after this was written -- ends up as visible text on a page, and this fails the build on it.
    """

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.out_dir = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def messages(self, body: str) -> list[str]:
        (self.out_dir / "index.html").write_text(page_html(body), encoding="utf-8")
        return [problem.message for problem in checks.run(self.out_dir) if problem.where == "index.html"]

    def test_a_page_holding_an_unresolved_marker_fails(self):
        for marker in ("[[std:eip-8483|title]]", "[[std:eip-8483|Post-Quantum Material Registration]]",
                       "[[CH-0001]]", "[[fig:sizes]]", "[[whatever-comes-next]]"):
            with self.subTest(marker=marker):
                messages = self.messages(f"<p>a line {marker} and more</p>")
                self.assertTrue(any("no pattern resolved" in message for message in messages),
                                f"{marker} raised no error: {messages}")

    def test_a_page_without_one_passes_this_check(self):
        self.assertEqual([m for m in self.messages("<p>a line with no marker</p>") if "no pattern resolved" in m], [])

    def test_the_whole_built_site_passes_it_today(self):
        """The control that makes the guard safe to add: it holds on the site as built, before it is a rule."""
        built = ROOT / "docs"
        if not built.is_dir():
            self.skipTest("docs/ is not built in this tree")
        carrying = [path.relative_to(built).as_posix() for path in sorted(built.rglob("*.html"))
                    if checks.UNRESOLVED_MARKER in path.read_text(encoding="utf-8")]
        self.assertEqual(carrying, [], "built pages carrying an unresolved marker")


if __name__ == "__main__":
    unittest.main()
