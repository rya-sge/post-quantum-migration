"""The downloads, the Data page and the changelog feed (D459; pq-improvement-report#D9, #D15, #D32, #D33, #D41).

The export must never disagree with the page it copies, so a sample of rows of every category is read three ways:
from the built page's own badges, from the JSON file and from the CSV file. The feed must parse as Atom with one
entry per numbered release, the Unreleased section left out.
"""

from __future__ import annotations

import csv
import html
import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from pqsite.render.base import ABOUT_MENU
from pqsite.render.category import layer_label, usable_today
from pqsite.render.changelog import FEED_PATH, FEED_TAG, PAGE_PATH as CHANGELOG_PAGE, changelog_atom, read_releases
from pqsite.render.export import DATA_FOLDER, REFERENCES_FILE, write_exports
from pqsite.render.sitemap import SITE_URL, sitemap_xml
from pqsite.render.static_pages import DATA_PAGE_PATH
from pqsite.sitedata import CATEGORY_TITLES
from tests.test_header_nav_73 import load_site, render_all

ATOM = "{http://www.w3.org/2005/Atom}"
ROW = re.compile(r'<tr id="row-(?P<id>[^"]+)"[^>]*>(?P<cells>.*?)</tr>', re.S)
CELL = re.compile(r'<td data-label="(?P<label>[^"]*)"[^>]*>(?P<inner>.*?)</td>', re.S)
BADGE = re.compile(r'<span class="status status-([\w-]+)"')


def sample(entries: list[dict]) -> list[dict]:
    """The first, the middle and the last row: three places an off-by-one or a reordering would show."""
    picks = {0, len(entries) // 2, len(entries) - 1} if entries else set()
    return [entries[index] for index in sorted(picks)]


class ExportFilesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name) / DATA_FOLDER
        cls.written = write_exports(cls.site, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def exported(self, category_id: str) -> tuple[dict, dict[str, dict]]:
        exported = json.loads((self.out / f"{category_id}.json").read_text(encoding="utf-8"))
        with (self.out / f"{category_id}.csv").open(encoding="utf-8", newline="") as handle:
            lines = {line["id"]: line for line in csv.DictReader(handle)}
        return exported, lines

    def test_every_category_has_its_json_and_csv_and_the_references_file(self):
        names = sorted(path.name for path in self.written)
        expected = sorted([f"{c}.{suffix}" for c in CATEGORY_TITLES for suffix in ("json", "csv")] + [REFERENCES_FILE])
        self.assertEqual(names, expected)
        self.assertEqual(len(CATEGORY_TITLES), 22)

    def test_a_sample_of_rows_reads_the_same_on_the_page_in_the_json_and_in_the_csv(self):
        for category_id in CATEGORY_TITLES:
            page = self.pages[f"{category_id}.html"]
            rows = {match["id"]: match["cells"] for match in ROW.finditer(page)}
            exported, lines = self.exported(category_id)
            by_id = {entry["id"]: entry for entry in exported["entries"]}
            for entry in sample(self.site.categories[category_id]["entries"]):
                with self.subTest(category=category_id, row=entry["id"]):
                    self.assertIn(entry["id"], rows, "the row is not on the page")
                    cells = {html.unescape(cell["label"]): cell["inner"] for cell in CELL.finditer(rows[entry["id"]])}
                    line, stored = lines[entry["id"]], by_id[entry["id"]]
                    self.assertEqual((line["name"], line["as_of"]), (entry["name"], entry["as_of"]))
                    self.assertEqual(stored["name"], entry["name"])
                    for layer in exported["layers"]:
                        cell = (entry.get("layers") or {}).get(layer)
                        shown = BADGE.findall(cells.get(layer_label(layer), ""))
                        page_level = shown[0] if shown else ""
                        json_level = ((stored.get("layers") or {}).get(layer) or {}).get("level", "")
                        self.assertEqual(page_level, json_level, f"{layer}: page and JSON differ")
                        self.assertEqual(line[f"{layer}_level"], json_level, f"{layer}: CSV and JSON differ")
                        self.assertEqual(line[f"{layer}_refs"], " ".join((cell or {}).get("refs") or []))
                        self.assertEqual(line[f"{layer}_short"], (cell or {}).get("short", ""))

    def test_the_json_keeps_the_markers_as_stored(self):
        exported, _ = self.exported("chains")
        text = json.dumps(exported, ensure_ascii=False)
        self.assertIn("[[CH-", text)
        self.assertIn("{{ml-dsa", text)
        self.assertEqual(exported["entries"][0]["layers"], self.site.categories["chains"]["entries"][0]["layers"])

    def test_usable_today_is_on_chain_rows_only_and_comes_from_the_one_rule(self):
        exported, _ = self.exported("chains")
        for entry in exported["entries"]:
            accounts = (entry.get("layers") or {}).get("accounts")
            with self.subTest(row=entry["id"]):
                if accounts:
                    self.assertEqual(entry["usable_today"], usable_today(accounts))
                else:
                    self.assertNotIn("usable_today", entry)
        for category_id in CATEGORY_TITLES:
            if category_id != "chains":
                exported, _ = self.exported(category_id)
                self.assertFalse(any("usable_today" in entry for entry in exported["entries"]), category_id)
        self.assertNotIn("usable_today", self.site.categories["chains"]["entries"][0], "the site's copy was changed")

    def test_an_absent_layer_leaves_empty_csv_cells(self):
        _, lines = self.exported("chains")
        missing = [entry for entry in self.site.categories["chains"]["entries"]
                   if "transport" not in (entry.get("layers") or {})]
        self.assertTrue(missing, "every chain row has a transport cell: pick another optional layer")
        line = lines[missing[0]["id"]]
        self.assertEqual([line[f"transport_{field}"] for field in ("level", "where", "via", "short", "refs")],
                         [""] * 5)

    def test_references_json_is_keyed_by_id_with_its_files_category(self):
        refs = json.loads((self.out / REFERENCES_FILE).read_text(encoding="utf-8"))
        self.assertEqual(set(refs), set(self.site.refs))
        for ref_id, ref in refs.items():
            self.assertEqual(ref["id"], ref_id)
        self.assertEqual(refs["CH-0001"]["category"], "chains")
        permissioned = next(ref_id for ref_id in refs if ref_id.startswith("PL-"))
        self.assertEqual(refs[permissioned]["category"], "permissioned-ledgers")
        privacy = next(ref_id for ref_id in refs if ref_id.startswith("PR-"))
        self.assertEqual(refs[privacy]["category"], "privacy-protocols")


class ChangelogFeedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.releases = read_releases()
        cls.root = ET.fromstring(changelog_atom(cls.releases, SITE_URL))

    def test_the_feed_parses_with_one_entry_per_numbered_release(self):
        self.assertEqual(self.root.tag, f"{ATOM}feed")
        entries = self.root.findall(f"{ATOM}entry")
        numbered = [release for release in self.releases if release.version]
        self.assertEqual(len(entries), len(numbered))
        self.assertEqual([entry.findtext(f"{ATOM}title") for entry in entries], [f"v{r.version}" for r in numbered])

    def test_each_entry_carries_the_tag_id_and_its_release_date(self):
        for entry, release in zip(self.root.findall(f"{ATOM}entry"), [r for r in self.releases if r.version]):
            with self.subTest(release=release.version):
                self.assertEqual(entry.findtext(f"{ATOM}id"),
                                 f"tag:rya-sge.github.io,2026:post-quantum-migration/changelog/{release.version}")
                self.assertEqual(entry.findtext(f"{ATOM}updated"), f"{release.date}T00:00:00Z")
                self.assertEqual(entry.find(f"{ATOM}link").get("href"),
                                 f"{SITE_URL}{CHANGELOG_PAGE}#{release.anchor}")
                self.assertIn("<h3>", entry.findtext(f"{ATOM}content"))

    def test_the_unreleased_section_is_left_out(self):
        ids = [entry.findtext(f"{ATOM}id") for entry in self.root.findall(f"{ATOM}entry")]
        self.assertNotIn(f"{FEED_TAG}/", ids)
        titles = [entry.findtext(f"{ATOM}title") for entry in self.root.findall(f"{ATOM}entry")]
        self.assertNotIn("Since the last version", titles)

    def test_the_feed_is_dated_by_its_newest_release(self):
        newest = max(release.date for release in self.releases if release.version)
        self.assertEqual(self.root.findtext(f"{ATOM}updated"), f"{newest}T00:00:00Z")


class DataPageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = load_site()
        cls.pages = render_all(cls.site)
        cls.html = cls.pages[DATA_PAGE_PATH]

    def test_the_page_links_every_file_and_the_feed(self):
        for category_id in CATEGORY_TITLES:
            for suffix in ("json", "csv"):
                self.assertIn(f'href="{DATA_FOLDER}/{category_id}.{suffix}"', self.html)
        self.assertIn(f'href="{DATA_FOLDER}/{REFERENCES_FILE}"', self.html)
        self.assertIn(f'href="{FEED_PATH}"', self.html)

    def test_the_page_states_the_licence_and_every_field(self):
        self.assertIn("CC BY 4.0", self.html)
        for field in ("level", "where", "via", "short", "usable_today", "legacy_keys", "refs", "as_of"):
            self.assertIn(f"<code>{field}</code>", self.html)

    def test_the_page_quotes_markers_without_leaving_an_unresolved_one(self):
        self.assertNotIn("[[", self.html)
        self.assertNotRegex(self.html, r"\{\{[a-z0-9-]+")
        self.assertIn("&#91;&#91;CH-0001&#93;&#93;", self.html)
        self.assertIn("&#123;&#123;ml-dsa|ML-DSA-65&#125;&#125;", self.html)

    def test_the_about_menu_and_the_sitemap_list_the_page_but_not_the_files(self):
        self.assertIn(DATA_PAGE_PATH, [link.target for link in ABOUT_MENU.links])
        xml = sitemap_xml(self.site, list(self.pages) + [f"{DATA_FOLDER}/chains.json", FEED_PATH])
        self.assertIn(f"<loc>{SITE_URL}{DATA_PAGE_PATH}</loc>", xml)
        self.assertNotIn(f"{DATA_FOLDER}/", xml)
        self.assertNotIn(FEED_PATH, xml)

    def test_the_changelog_page_announces_its_feed(self):
        changelog = self.pages[CHANGELOG_PAGE]
        head = changelog.split("</head>", 1)[0]
        self.assertIn(f'<link rel="alternate" type="application/atom+xml"', head)
        self.assertIn(f'href="{FEED_PATH}"', head)
        self.assertNotIn('rel="alternate"', self.pages["index.html"].split("</head>", 1)[0])


if __name__ == "__main__":
    unittest.main()
