"""A row's own channels, X handle and blog (N5, the person's decision "Verified only, per row"; #D46: text links)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import category
from pqsite.render.base import PageContext

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ROOT / "data" / "categories"
# The x-twitter account graph, outside the repository: the one store of verified handles.
GRAPH = Path.home() / ".claude" / "skills" / "x-twitter" / "accounts" / "nodes.jsonl"
ACCEPTED_CONFIDENCE = ("high", "medium")


def rows_with_channels() -> list[tuple[str, dict]]:
    rows = []
    for path in sorted(CATEGORIES.glob("*.json")):
        for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
            if "channels" in entry:
                rows.append((f"{path.stem}/{entry['id']}", entry))
    return rows


class ChannelsDataTest(unittest.TestCase):
    def test_some_rows_carry_channels(self):
        rows = rows_with_channels()
        self.assertGreater(sum("x" in entry["channels"] for _, entry in rows), 0)
        self.assertGreater(sum("blog" in entry["channels"] for _, entry in rows), 0)

    def test_every_channels_field_is_valid(self):
        for where, entry in rows_with_channels():
            with self.subTest(row=where):
                self.assertEqual(sitedata.check_channels(entry["channels"]), [])

    def test_channels_follow_the_url(self):
        """Placed right after `url`, so merges with work on the row's other fields stay clean."""
        for where, entry in rows_with_channels():
            with self.subTest(row=where):
                keys = list(entry)
                self.assertEqual(keys[keys.index("channels") - 1], "url")

    def test_every_handle_is_in_the_graph_with_high_or_medium_confidence(self):
        if not GRAPH.is_file():
            self.skipTest(f"x-twitter account graph not found at {GRAPH}: handles not checked against it")
        confidence = {}
        for line in GRAPH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            node = json.loads(line)
            if node.get("x", {}).get("handle"):
                confidence[node["x"]["handle"].casefold()] = node["x"].get("confidence")
        for where, entry in rows_with_channels():
            handle = entry["channels"].get("x")
            if handle is None:
                continue
            with self.subTest(row=where, handle=handle):
                self.assertIn(confidence.get(handle.removeprefix("@").casefold()), ACCEPTED_CONFIDENCE)


class ChannelsValidatorTest(unittest.TestCase):
    def test_accepts_either_or_both_keys(self):
        self.assertEqual(sitedata.check_channels({"x": "@zcash"}), [])
        self.assertEqual(sitedata.check_channels({"blog": "https://example.org/blog"}), [])
        self.assertEqual(sitedata.check_channels({"x": "@a_b_1", "blog": "https://example.org/"}), [])

    def test_refuses_a_bad_shape(self):
        bad = [
            "@zcash",
            ["@zcash"],
            {},
            {"x": "@zcash", "github": "https://github.com/zcash"},
            {"x": "zcash"},
            {"x": "@"},
            {"x": "@sixteen_chars_xx"},
            {"x": "@bad-handle"},
            {"x": "@zcash\n"},
            {"x": 5},
            {"blog": "http://example.org/blog"},
            {"blog": "example.org/blog"},
            {"blog": "https://"},
            {"blog": None},
        ]
        for channels in bad:
            with self.subTest(channels=channels):
                self.assertNotEqual(sitedata.check_channels(channels), [])

    def test_bad_channels_is_a_validation_error(self):
        problems = sitedata._check_channels({"id": "t", "channels": {"x": "nohandle"}}, "categories/t.json#t")
        self.assertTrue(problems)
        self.assertTrue(all(problem.severity == "error" for problem in problems))


class ChannelsRenderTest(unittest.TestCase):
    def details(self, channels: dict | None, url: str = "") -> str:
        entry = {"id": "t", "name": "T", "as_of": "2026-12-12"}
        if url:
            entry["url"] = url
        if channels is not None:
            entry["channels"] = channels
        return category._entry_details(entry, None, PageContext("chains.html"))

    def test_the_website_leads_the_channels(self):
        """D378: the row's `url` is cited here, because the name no longer leaves the site for it."""
        html = self.details({"x": "@zcash"}, url="https://example.org/")
        self.assertIn('Channels: <a href="https://example.org/" target="_blank" rel="noopener noreferrer">Website', html)
        self.assertIn("Website", html.split("Channels:", 1)[1].split(" · ", 1)[0])

    def test_a_website_alone_is_a_channels_line(self):
        self.assertIn("Channels: <a", self.details(None, url="https://example.org/"))

    def test_every_real_row_with_a_website_cites_it(self):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        pages = category.render(site)
        checked = 0
        for path in sorted(CATEGORIES.glob("*.json")):
            for entry in json.loads(path.read_text(encoding="utf-8"))["entries"]:
                if not entry.get("url"):
                    continue
                section = pages[f"{path.stem}.html"].split(f'id="e-{entry["id"]}"', 1)[1].split("</section>", 1)[0]
                with self.subTest(row=f"{path.stem}/{entry['id']}"):
                    self.assertIn(f'href="{entry["url"]}"', section)
                checked += 1
        self.assertGreater(checked, 300, "the rows were not found: the check would pass vacuously")

    def test_shows_both_links_in_new_tabs(self):
        html = self.details({"x": "@zcash", "blog": "https://example.org/blog"})
        self.assertIn('<p class="channels">Channels: X <a href="https://x.com/zcash" target="_blank" rel="noopener noreferrer">@zcash', html)
        self.assertIn('<a href="https://example.org/blog" target="_blank" rel="noopener noreferrer">Blog', html)
        self.assertIn(" · ", html)
        self.assertNotIn("style=", html)
        self.assertNotIn("<img", html)

    def test_one_key_only(self):
        html = self.details({"blog": "https://example.org/blog"})
        self.assertIn("Channels: <a", html)
        self.assertNotIn("x.com", html)

    def test_no_line_without_channels(self):
        self.assertNotIn("Channels:", self.details(None))

    def test_real_pages_link_the_rows_channels(self):
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
        pages = category.render(site)
        for where, entry in rows_with_channels():
            # A row whose only key is `x_none` publishes no link, so it has nothing to find here, and where it has
            # nothing else to detail either it gets no section at all (D286). The handle rows below are unchanged.
            if not (entry["channels"].get("x") or entry["channels"].get("blog")):
                continue
            page_html = pages[f"{where.split('/')[0]}.html"]
            section = page_html.split(f'id="e-{entry["id"]}"', 1)[1].split("</section>", 1)[0]
            with self.subTest(row=where):
                if "x" in entry["channels"]:
                    self.assertIn(f'href="https://x.com/{entry["channels"]["x"][1:]}"', section)
                if "blog" in entry["channels"]:
                    self.assertIn(f'href="{entry["channels"]["blog"]}"', section)


if __name__ == "__main__":
    unittest.main()
