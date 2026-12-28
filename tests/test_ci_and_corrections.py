"""CI, the correction form and the stale report (plan pq-improvement-report: US7, US8, US9; #D7, #D8, #D28, #D34,
#D35, #D38).

The workflow and the form are YAML, read here as text: the suite runs on the standard library alone.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import build
from pqsite import sitedata
from pqsite.render import static_pages
from tests import ci_fixtures

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "check.yml"
CORRECTION_FORM = ROOT / ".github" / "ISSUE_TEMPLATE" / "correction.yml"
PINNED_ACTION = re.compile(r"^\s*- uses: [\w.-]+/[\w.-]+@[0-9a-f]{40}  # v\d+(\.\d+)*$")


class FixtureSwitchTest(unittest.TestCase):
    def test_off_without_the_variable(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ci_fixtures.FIXTURE_SWITCH, None)
            self.assertEqual(ci_fixtures.build_market_args(), [])
            self.assertEqual(ci_fixtures.load_market_kwargs(), {})

    def test_on_points_at_the_committed_fixtures(self):
        with mock.patch.dict(os.environ, {ci_fixtures.FIXTURE_SWITCH: "1"}):
            self.assertEqual(ci_fixtures.build_market_args(),
                             ["--rank-file", str(ci_fixtures.FIXTURE_RANK_FILE),
                              "--price-file", str(ci_fixtures.FIXTURE_PRICE_FILE)])
            self.assertEqual(ci_fixtures.load_market_kwargs(),
                             {"rank_file": ci_fixtures.FIXTURE_RANK_FILE, "price_file": ci_fixtures.FIXTURE_PRICE_FILE})

    def test_the_fixtures_are_made_up_and_load_cleanly(self):
        for fixture in (ci_fixtures.FIXTURE_RANK_FILE, ci_fixtures.FIXTURE_PRICE_FILE):
            with self.subTest(fixture=fixture.name):
                self.assertIn("made-up", json.loads(fixture.read_text(encoding="utf-8"))["source"])
        site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ci_fixtures.FIXTURE_RANK_FILE,
                             price_file=ci_fixtures.FIXTURE_PRICE_FILE)
        self.assertIsNotNone(site.market_rank)
        self.assertIsNotNone(site.bitcoin_price)
        market_problems = [str(p) for p in site.validate()
                           if p.severity == "error" and ("rank" in p.message or "price" in p.message)]
        self.assertEqual(market_problems, [])


class WorkflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_runs_on_push_and_pull_request_with_a_read_only_token(self):
        self.assertRegex(self.text, r"(?m)^on:\n  push:\n  pull_request:\n")
        self.assertRegex(self.text, r"(?m)^permissions:\n  contents: read\n")
        self.assertNotIn("schedule", self.text)  # #D11: no scheduled workflow

    def test_every_action_is_pinned_by_full_commit_hash_with_its_version(self):
        uses = [line for line in self.text.splitlines() if "uses:" in line]
        self.assertGreater(len(uses), 0)
        for line in uses:
            with self.subTest(line=line.strip()):
                self.assertRegex(line, PINNED_ACTION)

    def test_python_312_and_the_three_commands_on_the_fixtures(self):
        self.assertIn('python-version: "3.12"', self.text)
        self.assertIn(f"RANK_FILE: {ci_fixtures.FIXTURE_RANK_FILE.relative_to(ROOT).as_posix()}", self.text)
        self.assertIn(f"PRICE_FILE: {ci_fixtures.FIXTURE_PRICE_FILE.relative_to(ROOT).as_posix()}", self.text)
        runs = re.findall(r"(?m)^\s*run: (.*)$", self.text)
        self.assertEqual(runs, [
            'python -I build.py --check --rank-file "$RANK_FILE" --price-file "$PRICE_FILE"',
            'python -I build.py --out "$RUNNER_TEMP/site" --rank-file "$RANK_FILE" --price-file "$PRICE_FILE"',
            "python -m unittest discover -s tests -t .",
        ])
        self.assertIn(f'{ci_fixtures.FIXTURE_SWITCH}: "1"', self.text)


class CorrectionFormTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = CORRECTION_FORM.read_text(encoding="utf-8")

    def test_category_options_follow_the_category_list(self):
        options = re.search(r"(?ms)^    id: category\n.*?      options:\n((?:        - [^\n]*\n)+)", self.text)
        self.assertIsNotNone(options)
        listed = [line.removeprefix("        - ") for line in options.group(1).splitlines()]
        self.assertEqual(listed, [*sitedata.CATEGORY_TITLES.values(), "Another page"])

    def test_asks_for_the_row_the_claim_and_a_dated_primary_source(self):
        for field_id in ("category", "row", "claim", "source-url", "source-date"):
            with self.subTest(field=field_id):
                field = re.search(rf"(?ms)^    id: {field_id}\n(.*?)(?=^  - type:|\Z)", self.text)
                self.assertIsNotNone(field)
                self.assertIn("required: true", field.group(1))
        self.assertIn("primary source", self.text)

    def test_linked_from_the_about_page_after_the_x_note(self):
        about = static_pages.render(sitedata.load(ROOT / "data", ROOT / "content",
                                                  rank_file=ROOT / "no-rank-file.json"))["about.html"]
        corrections = re.search(r'(?s)<h2 id="contact">Corrections</h2>\n(.*?)<h2', about)
        self.assertIsNotNone(corrections)
        x_note = corrections.group(1).index('class="contact-note"')
        form_link = corrections.group(1).index(f'href="{static_pages.CORRECTION_FORM_URL}"')
        self.assertLess(x_note, form_link)
        self.assertTrue(static_pages.CORRECTION_FORM_URL.endswith("/issues/new?template=" + CORRECTION_FORM.name))


def stale_report(data_dir: Path, *args: str) -> tuple[int, str]:
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        status = build.main(["--stale", "--data", str(data_dir), *args])
    return status, printed.getvalue()


class StaleReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data_dir = Path(self.tmp.name) / "data"
        (self.data_dir / "categories").mkdir(parents=True)
        none_cell = {"level": "none", "text": "No plan found (searched 2026-12-01)"}
        live_cell = {"level": "live", "text": "Live (searched 2026-11-01 appears only at the end of a none cell)"}
        self._write("chains", [
            {"id": "old-row", "as_of": "2026-12-10", "layers": {"accounts": none_cell, "consensus": live_cell}},
            {"id": "fresh-row", "as_of": "2026-12-14", "layers": {"accounts": {**none_cell, "text": "None (searched 2026-12-20)"}}},
        ])
        self._write("custody", [{"id": "custodian", "as_of": "2026-12-01", "layers": {}}])

    def _write(self, category_id: str, entries: list[dict]) -> None:
        path = self.data_dir / "categories" / f"{category_id}.json"
        path.write_text(json.dumps({"id": category_id, "entries": entries}, indent=2), encoding="utf-8")

    def test_lists_rows_and_none_cells_older_than_the_threshold(self):
        status, printed = stale_report(self.data_dir, "--today", "2026-12-28")
        self.assertEqual(status, 0)
        self.assertIn("chains/old-row  as_of 2026-12-10  (18 days)", printed)
        self.assertIn("custody/custodian  as_of 2026-12-01  (27 days)", printed)
        self.assertIn("chains/old-row accounts  searched 2026-12-01  (27 days)", printed)
        # 14 days is the threshold, not over it; a live cell's text is never read as a searched date.
        self.assertNotIn("fresh-row", printed)
        self.assertNotIn("consensus", printed)
        self.assertIn("rows (2):", printed)
        self.assertIn("None cells (1):", printed)

    def test_days_moves_the_threshold(self):
        _, printed = stale_report(self.data_dir, "--today", "2026-12-28", "--days", "30")
        self.assertIn("rows (0):", printed)
        self.assertIn("None cells (0):", printed)

    def test_writes_nothing(self):
        before = {path: path.read_bytes() for path in Path(self.tmp.name).rglob("*") if path.is_file()}
        stale_report(self.data_dir, "--today", "2026-12-28")
        after = {path: path.read_bytes() for path in Path(self.tmp.name).rglob("*") if path.is_file()}
        self.assertEqual(before, after)

    def test_covers_every_category_of_the_real_data(self):
        far_future = date(2100, 1, 1).isoformat()
        status, printed = stale_report(ROOT / "data", "--today", far_future, "--days", "0")
        self.assertEqual(status, 0)
        listed = {line.split()[0].split("/")[0] for line in printed.splitlines() if line.startswith("  ") and "/" in line}
        self.assertEqual(listed, set(sitedata.CATEGORY_TITLES))


if __name__ == "__main__":
    unittest.main()
