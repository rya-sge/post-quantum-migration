"""The changelog and its page (D325, D326): the repository's own `CHANGELOG.md` parses, the page renders it, the
About menu reaches it, the sitemap dates it from the newest release, and a malformed line is refused by its number.

The last part is what makes this file worth running: `CHANGELOG.md` is not a data file, so `build.py --check`
never reads it. A line the renderer cannot read fails the build instead of the validation, and the only thing that
catches it earlier is this suite parsing the real file.
"""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from pqsite.render import changelog
from pqsite.render.base import ABOUT_MENU, human_date
from pqsite.render.changelog import PAGE_PATH, ChangelogError, read_releases
from pqsite.render.sitemap import SITE_URL
from tests.test_header_nav_73 import load_site, render_all

ROOT = Path(__file__).resolve().parents[1]
CHANGELOG = ROOT / "CHANGELOG.md"
HEADING = re.compile(r"<h([23])(?: id=\"([^\"]*)\")?>(.*?)</h\1>", re.S)
TIME_TAG = re.compile(r'<time datetime="([^"]*)">(.*?)</time>', re.S)
TAG = re.compile(r"<[^>]+>")


def write_changelog(body: str) -> Path:
    """A changelog file holding `body` under the usual header, in a folder of its own."""
    folder = Path(tempfile.mkdtemp())
    path = folder / "CHANGELOG.md"
    path.write_text(f"# Changelog\n\nA header the page does not render.\n\n{body}", encoding="utf-8")
    return path


class RealChangelogTest(unittest.TestCase):
    """The repository's own file: it exists, it parses, and 0.1.0 is in it as the first version."""

    @classmethod
    def setUpClass(cls):
        cls.releases = read_releases()
        cls.by_version = {release.version: release for release in cls.releases}

    def test_the_file_parses_and_holds_the_first_version(self):
        self.assertIn("0.1.0", self.by_version, [release.version for release in self.releases])
        self.assertEqual(self.by_version["0.1.0"].date, "2026-12-22")

    def test_the_unreleased_section_is_read_and_comes_first(self):
        """A reader sees today's moves before the numbered releases, and the entries above them are the ones not
        yet in a version. The section must stay, empty or not: it is where a seat writes its line."""
        self.assertEqual(self.releases[0].version, "")
        self.assertEqual(self.releases[0].title, changelog.UNRELEASED_TITLE)

    def test_the_versions_run_newest_first(self):
        dated = [release.date for release in self.releases if release.date]
        self.assertEqual(dated, sorted(dated, reverse=True), dated)

    def test_the_newest_release_date_is_the_pages_lastmod(self):
        self.assertEqual(changelog.newest_release_date(), max(r.date for r in self.releases if r.date))

    def test_every_numbered_release_names_the_commit_it_shipped_at(self):
        """D408: a release carries the commit it shipped at, and every one of them now does, v0.1.0 included."""
        for release in self.releases:
            if release.version:
                self.assertRegex(release.commit, r"^[0-9a-f]{7,40}$", f"v{release.version} names no commit")

    def test_the_first_version_says_its_hash_is_a_state_and_not_a_cut(self):
        """D411: `8a9cc5a` is the last commit of 22 December, not a commit that released v0.1.0, and the other
        hashes are release commits. A line that read like theirs would claim v0.1.0 was cut as a release."""
        first = self.by_version["0.1.0"]
        self.assertTrue(first.commit_note, "v0.1.0's commit line carries no clause distinguishing it")
        self.assertNotIn("<a ", first.commit_note)

    def test_the_unreleased_section_carries_no_commit(self):
        """D409: its commit does not exist yet, and a head that moved with every landing would be wrong within
        the hour."""
        self.assertEqual(self.releases[0].commit, "")

    def test_every_change_type_is_one_the_file_declares(self):
        """A type nobody declared is a typo or an invention; either way a reader meets a heading the conventions
        do not explain."""
        declared = set(re.findall(r"^- `([A-Z][a-z]+)` —", CHANGELOG.read_text(encoding="utf-8"), re.M))
        self.assertTrue(declared, "the Change types list was not found in CHANGELOG.md")
        used = {change_type for release in self.releases for change_type, _ in release.sections}
        self.assertEqual(used - declared - {"Summary"}, set())


class ChangelogPageTest(unittest.TestCase):
    """The page itself, rendered from the repository's data and its real changelog."""

    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)
        cls.html = cls.pages[PAGE_PATH]

    def test_the_page_is_built(self):
        self.assertIn(PAGE_PATH, self.pages)
        self.assertIn("<h1>Changelog</h1>", self.html)

    def test_each_release_is_an_h2_with_its_date_in_the_one_format(self):
        headings = [(level, inner) for level, _, inner in HEADING.findall(self.html) if level == "2"]
        self.assertTrue(headings, "no release heading on the page")
        words = [TAG.sub("", inner) for _, inner in headings]
        # Newest first: the unreleased entries sit above the numbered releases, and the section only shows while
        # it holds entries. So "Since the last version" is the first heading whenever `## Unreleased` has any, and
        # when a release has just closed and the section is empty again, the newest release takes that place.
        # Keyed on the heading itself, not on the count: with two numbered releases above an empty section there
        # are two headings and no unreleased one, which is what closing 0.2.0 on 2026-12-23 first produced.
        if "Since the last version" in words:
            self.assertEqual(words[0], "Since the last version", words)
            self.assertEqual(words.count("Since the last version"), 1, words)
        # Every version a reader meets carries a leading `v` (D379); the bare number never appears as a heading.
        self.assertTrue(any("v0.1.0" in heading for heading in words), words)
        for heading in words:
            if heading != "Since the last version":
                self.assertRegex(heading, r"^v\d+\.\d+\.\d+ ", heading)
        for iso, shown in TIME_TAG.findall(self.html):
            self.assertRegex(iso, r"^\d{4}-\d{2}-\d{2}$")
            self.assertEqual(shown, human_date(iso))

    def test_each_release_is_linkable_by_its_version(self):
        anchors = [anchor for level, anchor, _ in HEADING.findall(self.html) if level == "2"]
        self.assertIn("v0-1-0", anchors, anchors)

    def test_the_commit_line_sits_between_the_release_heading_and_its_first_change_type(self):
        """D408: every release's commit is stated before its entries, as plain text and not a link (D410). The match
        stops at `</code>`, so a release whose line carries a clause (D411) is still checked rather than skipped."""
        for release in (r for r in read_releases() if r.version):
            with self.subTest(release=release.version):
                line = f'<p class="release-commit">Commit: <code>{release.commit}</code>'
                self.assertIn(line, self.html)
                after_heading = self.html.split(f'id="{release.anchor}"', 1)[1]
                self.assertLess(after_heading.index(line), after_heading.index("<h3>"),
                                f"{release.version}: the commit follows a change type")
        self.assertNotIn("/commit/", self.html)

    def test_the_first_versions_commit_line_carries_its_clause(self):
        """D411: that v0.1.0's hash is a state and not a cut has to reach the page. The page renders nothing above
        `## Unreleased`, so a note in the file's own preamble would be invisible to every reader of the site."""
        first = next(release for release in read_releases() if release.version == "0.1.0")
        self.assertIn(
            f'<p class="release-commit">Commit: <code>{first.commit}</code> &mdash; {first.commit_note}</p>',
            self.html,
        )

    def test_the_change_types_are_h3_under_their_release(self):
        self.assertIn("<h3>Added</h3>", self.html)
        self.assertIn("<h3>Summary</h3>", self.html)

    def test_the_about_menu_reaches_it_beside_about(self):
        targets = [link.target for link in ABOUT_MENU.links]
        self.assertEqual(targets, ["gaps.html", "references.html", "about.html", PAGE_PATH,
                                   "data.html",  # D459
                                   "terms-of-use.html", "privacy.html"])
        self.assertEqual([link.label for link in ABOUT_MENU.links if link.target == PAGE_PATH], ["Changelog"])

    def test_the_page_states_what_earns_an_entry_and_the_changed_fixed_difference(self):
        """D326: a reader must be able to tell "the subject moved" from "this site was wrong". Both words have to
        be on the page, or the entries below them are ambiguous."""
        words = " ".join(TAG.sub(" ", self.html).split())
        self.assertIn("Changed", words)
        self.assertIn("Fixed", words)
        self.assertIn("this site was wrong", words)

    def test_the_page_carries_no_unresolved_marker(self):
        self.assertNotIn("[[", self.html)
        self.assertNotIn("](", self.html)


class SitemapEntryTest(unittest.TestCase):
    def test_the_sitemap_dates_the_page_from_the_newest_release(self):
        from pqsite.render.sitemap import sitemap_xml

        site = load_site()
        xml = sitemap_xml(site, [PAGE_PATH])
        self.assertIn(f"<loc>{SITE_URL}{PAGE_PATH}</loc>", xml)
        self.assertIn(f"<lastmod>{changelog.newest_release_date()}</lastmod>", xml)


class MalformedChangelogTest(unittest.TestCase):
    """Every refusal names the line, because the build is where a malformed file shows up."""

    def refuse(self, body: str, says: str) -> None:
        with self.assertRaises(ChangelogError) as raised:
            read_releases(write_changelog(body))
        self.assertIn(says, str(raised.exception))

    def test_a_body_with_no_unreleased_heading_is_refused(self):
        path = write_changelog("## [v0.1.0] - 2026-12-22\n\n### Added\n\n- A row.\n")
        with self.assertRaises(ChangelogError) as raised:
            read_releases(path)
        self.assertIn("no '## Unreleased' heading", str(raised.exception))

    def test_a_section_heading_that_is_not_a_release_is_refused(self):
        self.refuse("## Unreleased\n\n## Next up\n", "line 7: not a release heading")

    def test_a_release_without_a_date_is_refused(self):
        self.refuse("## Unreleased\n\n## [v0.2.0]\n", "not a release heading")

    def test_a_release_heading_without_the_v_is_refused(self):
        """One form only (D379), so the file cannot drift into two ways of writing the same release."""
        self.refuse("## Unreleased\n\n## [0.2.0] - 2026-12-23\n", "not a release heading")

    def test_text_before_a_change_type_heading_is_refused(self):
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\nA loose line.\n",
                    "text before any '### <change type>' heading")

    def test_a_commit_under_the_unreleased_section_is_refused(self):
        """D409: the unreleased entries have no commit of their own."""
        self.refuse("## Unreleased\n\nCommit: 946aeaa\n\n### Added\n\n- A row.\n", "carries no commit")

    def test_a_commit_after_a_change_type_heading_is_refused(self):
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\n### Added\n\n- A row.\n\nCommit: 946aeaa\n",
                    "between the release heading and its first")

    def test_a_second_commit_on_one_release_is_refused(self):
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\nCommit: 946aeaa\n\nCommit: 19e4084\n\n### Added\n"
                    "\n- A row.\n", "already carries the commit 946aeaa")

    def test_a_commit_that_is_not_a_hash_is_refused(self):
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\nCommit: 946AEAA\n\n### Added\n\n- A row.\n",
                    "7 to 40 lower-case hex digits")

    def test_a_commit_clause_behind_a_hyphen_is_refused(self):
        """One separator only, the em dash the entries themselves use, so the clause cannot drift into two forms."""
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\nCommit: 946aeaa - a state.\n\n### Added\n"
                    "\n- A row.\n", "an em dash before any note")

    def test_a_link_in_a_commit_clause_is_refused(self):
        """The clause is read as a release body line is (D411), so no half-rendered link can reach the page."""
        self.refuse("## Unreleased\n\n## [v0.1.0] - 2026-12-22\n\nCommit: 946aeaa \u2014 see [it](https://e.org).\n"
                    "\n### Added\n\n- A row.\n", "carries no link or bracket")

    def test_a_link_in_an_entry_is_refused(self):
        self.refuse("## Unreleased\n\n### Added\n\n- A row, see [the source](https://example.org).\n",
                    "carries no link or bracket")

    def test_a_sub_bullet_with_no_bullet_above_it_is_refused(self):
        self.refuse("## Unreleased\n\n### Added\n\n  - An orphan.\n", "sub-bullet with no bullet above it")

    def test_a_bullet_nested_deeper_than_one_level_is_refused(self):
        self.refuse("## Unreleased\n\n### Added\n\n- A row.\n    - Too deep.\n", "indented by 2 spaces, not 4")

    def test_a_single_asterisk_is_refused(self):
        self.refuse("## Unreleased\n\n### Added\n\n- A *row*.\n", "matched '**bold**' pair")

    def test_indented_text_that_is_not_a_bullet_is_refused(self):
        self.refuse("## Unreleased\n\n### Added\n\n- A row.\n  A continuation line.\n",
                    "indented text that is not a '- ' bullet")


class InlineRenderingTest(unittest.TestCase):
    """What the page may carry inside an entry, and what it turns into."""

    def blocks(self, body: str):
        releases = read_releases(write_changelog(f"## Unreleased\n\n### Added\n\n{body}"))
        return releases[0].sections[0][1]

    def test_bold_and_code_are_rendered_and_everything_else_is_escaped(self):
        [(text, _)] = self.blocks("- **Chains:** a row for `build.py` & <script>.\n")[0]
        self.assertEqual(text, "<strong>Chains:</strong> a row for <code>build.py</code> &amp; &lt;script&gt;.")

    def test_quotation_marks_become_the_sites_own(self):
        [(text, _)] = self.blocks('- A dated "none" is a search.\n')[0]
        self.assertEqual(text, "A dated \u201cnone\u201d is a search.")

    def test_an_apostrophe_becomes_the_sites_own(self):
        [(text, _)] = self.blocks("- The chain's own sources.\n")[0]
        self.assertEqual(text, "The chain\u2019s own sources.")

    def test_a_run_of_bullets_is_one_list_and_sub_bullets_hang_off_their_bullet(self):
        blocks = self.blocks("- One.\n- Two.\n  - Two a.\n  - Two b.\n")
        self.assertEqual(len(blocks), 1)
        [(first, under_first), (second, under_second)] = blocks[0]
        self.assertEqual((first, under_first), ("One.", []))
        self.assertEqual(second, "Two.")
        self.assertEqual([text for text, _ in under_second], ["Two a.", "Two b."])

    def test_a_paragraph_breaks_a_bullet_run_in_two(self):
        blocks = self.blocks("- One.\n\nA paragraph.\n\n- Two.\n")
        self.assertEqual([type(block) is list for block in blocks], [True, False, True])


if __name__ == "__main__":
    unittest.main()
