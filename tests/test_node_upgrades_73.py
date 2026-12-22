"""US7 Follow node upgrades (plan #73: D12, D17, D41, D42, D43, D48).

What the story asks a reader to be able to do: open `node-upgrades.html`, see every cited post-quantum release or
activation newest first with its chain, client, version, what it enables, network, date, status and sources; reach
the page from the menu, the sitemap, each chain's own row and the Blockchains page; and trust that an `activated`
entry has already happened while a `scheduled` one has not.

Two kinds of test, on purpose:

- **the data against the contract the plan fixes**, each rule returning (how many it checked, the violations), as in
  `test_data` and `test_coverage_data`, so one failure names every offending entry at once. These rules are written
  out here rather than called from `pqsite.sitedata`: a test that asks the build whether the build is happy proves
  nothing.
- **the status-and-date rule against made-up entries**, so the build is shown to *reject* an activation dated
  tomorrow and a scheduled date that has passed, not merely to accept today's data (D43).

`ActivationWitnessTest` holds the plan's M4, that an `activated` entry cites a source dated on or after the
activation. It was written against a real fault: Canton Splice 0.10.6 was marked `activated 2026-12-15` on the
strength of a rollout plan published on 2026-12-08 (board post #4281). The entry is now `released`, with the
activation described as scheduled and unconfirmed, so the rule runs live rather than skipped. The same question
returns for that chain's MainNet activation, which today is sourced only to the same plan.

Deliberately not repeated here:

- a code reference pinned to a branch instead of a commit: `test_coverage_data.pinned_code_links` globs
  `data/references/*.json`, so the three `node-upgrades-*.json` files are already in it;
- the header menu's keyboard behaviour and `aria-current`: T20 of this plan owns the header. This file asserts only
  that the Networks menu holds the page after Blockchains, which is the half US7 names (D48).
"""

from __future__ import annotations

import html
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit

from pqsite import sitedata
from pqsite.render import PAGES
from pqsite.render.base import category_columns
from pqsite.render.category import NODE_UPGRADES_PAGE
from pqsite.render.node_upgrades import COLUMNS, PAGE_PATH, newest_entry_date
from pqsite.render.sitemap import page_url, sitemap_xml
from pqsite.sitedata import (
    NODE_UPGRADE_GROUPS, NODE_UPGRADE_NETWORKS, NODE_UPGRADE_STATUS_WHEN, NODE_UPGRADES_FROM, REFERENCE_PREFIXES,
    period_end,
)
from tests.test_sitedata import SiteDataCase

ROOT = Path(__file__).resolve().parents[1]
CHAINS_PAGE = "chains.html"
NETWORKS_SECTION = "networks"
# The fields D17 fixes for an entry, on every one of them. Nothing else: D43 refused a `postponed` field, so a
# postponed activation has to stay `scheduled` with a new date, and a field the renderer never reads would hide that
# it did not.
ENTRY_FIELDS = frozenset({"chain", "client", "version", "enables", "network", "date", "status", "refs"})
# A field a row may carry and most do not. `release_ref` names the reference whose page is that version's release,
# which the version links to; a row whose version is a protocol version, a fork or a genesis has no release to name,
# and neither has one the project has not shipped yet.
OPTIONAL_ENTRY_FIELDS = frozenset({"release_ref"})
# What `release_ref` has to resolve to: the release page the data names, wherever the project publishes it (D262).
# Two shapes are refused. A site's front page is not a release page, so the URL needs a path of its own. And a
# github.com URL has to be one release's own page, since there a releases index, a tag listing, a commit and a
# repository root all answer 200 and only the shape tells them apart.
GITHUB_RELEASE_PAGE = re.compile(r"https://github\.com/[A-Za-z0-9][\w.-]*/[A-Za-z0-9][\w.-]*/releases/tag/[\w.+-]+")
GOOD_RELEASE_URL = "https://github.com/ZcashFoundation/zebra/releases/tag/v8.0.0"  # for the made-up entries below


def release_page_fault(url: object) -> str:
    """Why this URL is not a release page, or "" when it is. Written out rather than called from `pqsite.sitedata`:
    a test that asks the build whether the build is happy proves nothing."""
    if not (isinstance(url, str) and urlsplit(url).scheme in ("http", "https") and urlsplit(url).netloc):
        return "not a web URL"
    if urlsplit(url).path.strip("/") == "":
        return "a site's front page rather than a release page"
    if urlsplit(url).netloc.lower().removeprefix("www.") == "github.com" and not GITHUB_RELEASE_PAGE.fullmatch(url):
        return "on GitHub but not one release's own page"
    return ""

ROW = re.compile(r"<tr data-filter-item[^>]*>(.*?)</tr>", re.S)
# The client cell is the row's `<th scope="row">`, so the label is not always the first attribute.
CELL = re.compile(r"<t[hd][^>]*\sdata-label=\"([^\"]+)\"[^>]*>(.*?)</t[hd]>", re.S)
CHAIN_HEADING = re.compile(r'<h2 id="chain-([^"]+)">')
DATETIME = re.compile(r'<time datetime="([^"]+)"')
UPGRADES_LINE = re.compile(r'<li><a href="node-upgrades\.html#chain-([^"]+)">Node upgrades: (\d+)</a></li>')
SECTION = re.compile(r'<section class="node-upgrades-chain">.*?(?=<section class="node-upgrades-chain">|\Z)', re.S)

_live_site: sitedata.Site | None = None
_live_pages: dict[str, str] | None = None


def site() -> sitedata.Site:
    """The repository's own data, loaded once for the whole module."""
    global _live_site
    if _live_site is None:
        _live_site = sitedata.load(ROOT / "data", ROOT / "content", rank_file=ROOT / "no-rank-file.json")
    return _live_site


def pages() -> dict[str, str]:
    """Every page of that data, rendered once for the whole module."""
    global _live_pages
    if _live_pages is None:
        _live_pages = {}
        for render_group in PAGES.values():
            _live_pages.update(render_group(site()))
    return _live_pages


def entries() -> list[dict]:
    return site().node_upgrades_newest_first()


def where(entry: dict) -> str:
    """An entry named the way a reader of a failure would look it up."""
    return f"{entry.get('chain', '?')} {entry.get('client', '?')} {entry.get('version', '?')} ({entry.get('network', '?')})"


# --- rules over the real data ------------------------------------------------------------------

Violations = list[str]


def contract_fields(groups: dict[str, list]) -> tuple[int, Violations]:
    """Every entry carries the eight fields of D17, and nothing beyond them but `release_ref` (D43: no `postponed`)."""
    checked, bad = 0, []
    for group_name, group_entries in sorted(groups.items()):
        for index, entry in enumerate(group_entries):
            checked += 1
            if not isinstance(entry, dict):
                bad.append(f"node-upgrades/{group_name}.json#{index}: not an object")
                continue
            extra = sorted(set(entry) - ENTRY_FIELDS - OPTIONAL_ENTRY_FIELDS)
            missing = sorted(ENTRY_FIELDS - set(entry))
            if extra:
                bad.append(f"node-upgrades/{group_name}.json#{index} ({where(entry)}): field(s) {extra} are not in the contract")
            if missing:
                bad.append(f"node-upgrades/{group_name}.json#{index} ({where(entry)}): field(s) {missing} missing")
    return checked, bad


def status_matches_the_day(groups: dict[str, list], today: date) -> tuple[int, Violations]:
    """US7's own acceptance (D43): a `released` or `activated` entry is dated on or before the build day, a
    `scheduled` one is not before it. A partial date counts by the end of its period (D51)."""
    build_day = today.isoformat()
    checked, bad = 0, []
    for group_name, group_entries in sorted(groups.items()):
        for entry in group_entries:
            status, when = entry.get("status"), entry.get("date")
            if status not in NODE_UPGRADE_STATUS_WHEN or not isinstance(when, str):
                continue  # the field rules report it; this rule is only about the two agreeing
            checked += 1
            end = period_end(when)
            if NODE_UPGRADE_STATUS_WHEN[status] == "past" and end > build_day:
                bad.append(f"{where(entry)}: {status} but dated {when}, after the build day {build_day}")
            if NODE_UPGRADE_STATUS_WHEN[status] == "future" and end < build_day:
                bad.append(f"{where(entry)}: scheduled for {when}, which has passed (build day {build_day})")
    return checked, bad


def dates_in_scope(groups: dict[str, list]) -> tuple[int, Violations]:
    """No entry predates FIPS 203-205, the first day in scope (D41)."""
    checked, bad = 0, []
    for group_entries in groups.values():
        for entry in group_entries:
            when = entry.get("date")
            if not isinstance(when, str) or not when:
                continue
            checked += 1
            if period_end(when) < NODE_UPGRADES_FROM:
                bad.append(f"{where(entry)}: dated {when}, before {NODE_UPGRADES_FROM}")
    return checked, bad


def networks_in_scope(groups: dict[str, list]) -> tuple[int, Violations]:
    """Mainnet and test networks only: a development network is out of scope (D41)."""
    checked, bad = 0, []
    for group_entries in groups.values():
        for entry in group_entries:
            checked += 1
            if entry.get("network") not in NODE_UPGRADE_NETWORKS:
                bad.append(f"{where(entry)}: network {entry.get('network')!r} is not one of {NODE_UPGRADE_NETWORKS}")
    return checked, bad


def chain_belongs_to_its_group(groups: dict[str, list], chain_ids: set[str]) -> tuple[int, Violations]:
    """Each entry names a chains row, and sits in the group file that owns that row (D41): the split is what keeps
    two seats out of one file."""
    owned = set().union(*(group.chains for group in NODE_UPGRADE_GROUPS.values() if group.chains))
    checked, bad = 0, []
    for group_name, group_entries in sorted(groups.items()):
        allowed = NODE_UPGRADE_GROUPS[group_name].chains
        for entry in group_entries:
            checked += 1
            chain = entry.get("chain")
            # The group with no chain list takes every row the other groups leave over.
            in_this_group = chain not in owned if allowed is None else chain in allowed
            if chain not in chain_ids:
                bad.append(f"{where(entry)}: chain {chain!r} is not a row of categories/chains.json")
            elif not in_this_group:
                bad.append(f"{where(entry)}: chain {chain!r} does not belong to the {group_name} group")
    return checked, bad


def refs_from_the_group_file(groups: dict[str, list], ref_files: dict[str, str]) -> tuple[int, Violations]:
    """Every entry cites at least one reference, each from its own group's reference file (D42)."""
    checked, bad = 0, []
    for group_name, group_entries in sorted(groups.items()):
        expected_file = NODE_UPGRADE_GROUPS[group_name].reference_file
        for entry in group_entries:
            checked += 1
            refs = entry.get("refs")
            if not (isinstance(refs, list) and refs):
                bad.append(f"{where(entry)}: cites no reference")
                continue
            for ref_id in refs:
                if ref_files.get(ref_id) != expected_file:
                    bad.append(f"{where(entry)}: {ref_id} is not a {REFERENCE_PREFIXES[expected_file]}- reference "
                               f"of references/{expected_file}.json")
    return checked, bad


def one_entry_per_release(groups: dict[str, list]) -> tuple[int, Violations]:
    """No two entries give the same chain, client, version and network: a release is listed once."""
    checked, bad, seen = 0, [], {}
    for group_name, group_entries in sorted(groups.items()):
        for entry in group_entries:
            checked += 1
            key = tuple(entry.get(name) for name in ("chain", "client", "version", "network"))
            if key in seen:
                bad.append(f"{where(entry)}: already listed as {seen[key]}")
            seen.setdefault(key, f"{group_name}.json {where(entry)}")
    return checked, bad


def release_ref_is_a_cited_release_page(groups: dict[str, list], refs: dict[str, dict]) -> tuple[int, Violations]:
    """`release_ref`, where a row carries one, names a reference the row itself cites whose URL is the release page
    for that version (D262).

    Both halves earn their place. The reference has to be cited because the release is a source like any other: it
    appears in the Sources column with its own two dates, and the version is a shortcut to it rather than a second,
    unsourced copy of the same URL. The URL has to be a release page because a link that 404s is worse than plain
    text: it looks checked.
    """
    checked, bad = 0, []
    for group_entries in groups.values():
        for entry in group_entries:
            if "release_ref" not in entry:
                continue
            checked += 1
            ref_id = entry["release_ref"]
            if not (isinstance(ref_id, str) and ref_id.strip()):
                bad.append(f"{where(entry)}: release_ref {ref_id!r} is not a reference id")
                continue
            if ref_id not in (entry.get("refs") or []):
                bad.append(f"{where(entry)}: release_ref {ref_id} is not among the row's own refs")
                continue
            url = (refs.get(ref_id) or {}).get("url", "")
            if fault := release_page_fault(url):
                bad.append(f"{where(entry)}: {ref_id} is {url!r}, {fault}")
    return checked, bad


def release_tag_matches_the_version(groups: dict[str, list], refs: dict[str, dict]) -> tuple[int, Violations]:
    """The tag the `release_ref` link ends on and the version the row shows say the same thing.

    Neither contains the other outright: a row may name the release and what it carried (`v488 (runtime 488)`), and a
    version may drop the leading `v` its tag keeps (`3.7.7` against `v3.7.7`). So one has to sit inside the other.
    This is the rule that catches a version pointed at the wrong release of the right repository, which the
    well-formedness rule above cannot see.

    Only a GitHub release URL has a tag to read. A project's own changelog or documentation page carries no tag in
    its URL, so this rule passes over those rows; what stands behind them is that each was read at its URL and
    found to name the version, which no pattern can check.
    """
    checked, bad = 0, []
    for group_entries in groups.values():
        for entry in group_entries:
            ref_id = entry.get("release_ref")
            url = (refs.get(ref_id) or {}).get("url", "") if isinstance(ref_id, str) else ""
            if not GITHUB_RELEASE_PAGE.fullmatch(url):
                continue  # not a GitHub release: no tag to compare, and the rule above has judged the URL
            checked += 1
            tag = url.rsplit("/", 1)[-1]
            version = str(entry.get("version", ""))
            if tag not in version and version not in tag:
                bad.append(f"{where(entry)}: tagged {tag} but the row shows version {version!r}")
    return checked, bad


class RuleCase(unittest.TestCase):
    def assertRuleHolds(self, result) -> None:
        checked, violations = result
        self.assertGreater(checked, 0, "the rule checked nothing")
        self.assertEqual(violations, [], f"{len(violations)} of {checked} break it:\n" + "\n".join(violations))


class EntryContractTest(RuleCase):
    """The shape D17 and D41 fix for an entry, over the real data."""

    def test_every_entry_carries_the_eight_fields_and_no_ninth(self):
        self.assertRuleHolds(contract_fields(site().node_upgrades))

    def test_every_date_is_in_scope(self):
        self.assertRuleHolds(dates_in_scope(site().node_upgrades))

    def test_every_entry_is_on_mainnet_or_a_test_network(self):
        self.assertRuleHolds(networks_in_scope(site().node_upgrades))

    def test_every_entry_sits_in_the_group_that_owns_its_chain(self):
        chain_ids = {entry["id"] for entry in site().categories["chains"]["entries"]}
        self.assertRuleHolds(chain_belongs_to_its_group(site().node_upgrades, chain_ids))

    def test_every_entry_cites_its_own_groups_reference_file(self):
        self.assertRuleHolds(refs_from_the_group_file(site().node_upgrades, site().ref_files))

    def test_each_release_is_listed_once(self):
        self.assertRuleHolds(one_entry_per_release(site().node_upgrades))

    def test_every_group_file_is_a_group_the_plan_names(self):
        self.assertEqual(set(site().node_upgrades) - set(NODE_UPGRADE_GROUPS), set())

    def test_the_field_rule_catches_a_ninth_field_and_a_missing_one(self):
        """D43 refused a `postponed` field, so the rule has to see one. A field the renderer never reads would let a
        postponement be recorded where no reader and no check would find it."""
        entry = {"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                 "date": "2026-11-02", "status": "activated", "enables": "x", "refs": ["NL-0001"]}
        _, violations = contract_fields({"l1": [dict(entry, postponed="2027-01-01")]})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("['postponed'] are not in the contract", violations[0])
        del entry["enables"]
        _, violations = contract_fields({"l1": [entry]})
        self.assertIn("['enables'] missing", violations[0])

    def test_the_one_release_rule_catches_the_same_release_in_two_groups(self):
        entry = {"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                 "date": "2026-11-02", "status": "activated", "enables": "x", "refs": ["NL-0001"]}
        _, violations = one_entry_per_release({"l1": [entry], "pq-native": [dict(entry)]})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("already listed as", violations[0])


class ReleaseLinkTest(RuleCase):
    """The version links to its release, and the link is checked rather than guessed.

    A release URL built from a version string is wrong often enough to matter: tags vary (`v8.0.0`, `8.0.0`,
    `mainnet-v1.85.3`), repositories move, and several of these projects publish their release notes on their own
    documentation or changelog rather than on GitHub (D262). So the URL is not derived anywhere — each row names the
    reference that carries it, and these two rules stand between a typo and a link that looks checked and is not.
    """

    def released_rows(self) -> list[dict]:
        return [entry for entry in entries() if "release_ref" in entry]

    def test_every_release_ref_is_a_cited_release_page(self):
        self.assertRuleHolds(release_ref_is_a_cited_release_page(site().node_upgrades, site().refs))

    def test_every_release_tag_says_the_same_as_its_version(self):
        self.assertRuleHolds(release_tag_matches_the_version(site().node_upgrades, site().refs))

    def test_the_rule_catches_a_release_ref_the_row_does_not_cite(self):
        entry = {"chain": "zcash", "client": "zebra", "version": "8.0.0", "network": "mainnet", "date": "2026-11-02",
                 "status": "activated", "enables": "x", "refs": ["NL-0001"], "release_ref": "NL-0002"}
        _, violations = release_ref_is_a_cited_release_page({"l1": [entry]}, {"NL-0002": {"url": GOOD_RELEASE_URL}})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("is not among the row's own refs", violations[0])

    def test_the_rule_catches_a_releases_index_and_a_bare_repository(self):
        """The two near misses worth naming: the project's releases page, and the repository itself. Both answer 200,
        so only their shape tells them from the release the row means."""
        entry = {"chain": "zcash", "client": "zebra", "version": "8.0.0", "network": "mainnet", "date": "2026-11-02",
                 "status": "activated", "enables": "x", "refs": ["NL-0001"], "release_ref": "NL-0001"}
        for url in ("https://github.com/ZcashFoundation/zebra/releases", "https://github.com/ZcashFoundation/zebra"):
            with self.subTest(url=url):
                _, violations = release_ref_is_a_cited_release_page({"l1": [entry]}, {"NL-0001": {"url": url}})
                self.assertEqual(len(violations), 1, violations)
                self.assertIn("on GitHub but not one release's own page", violations[0])

    def test_the_rule_catches_a_docs_front_page_but_takes_a_changelog(self):
        """The widening of D262 is not "any URL will do": a project's front page is still refused, while its own
        changelog or release-notes page, which is where five of these projects publish, is taken."""
        entry = {"chain": "cellframe", "client": "Cellframe node", "version": "5.3-277", "network": "mainnet",
                 "date": "2024-08-26", "status": "released", "enables": "x", "refs": ["NP-0029"],
                 "release_ref": "NP-0029"}
        _, violations = release_ref_is_a_cited_release_page(
            {"pq-native": [entry]}, {"NP-0029": {"url": "https://cellframe.net/"}})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("front page rather than a release page", violations[0])
        checked, violations = release_ref_is_a_cited_release_page(
            {"pq-native": [entry]}, {"NP-0029": {"url": "https://cellframe.net/changelog/"}})
        self.assertEqual((checked, violations), (1, []))

    def test_the_tag_rule_passes_over_a_release_page_that_is_not_on_github(self):
        """A changelog URL carries no tag, so the tag rule has nothing to compare and must not invent a fault. What
        stands behind those rows is that each page was read and found to name its version."""
        entry = {"chain": "tezos", "client": "Octez", "version": "v25 (Ushuaia protocol)", "network": "mainnet",
                 "date": "2026-06-30", "status": "activated", "enables": "x", "refs": ["NL-0004"],
                 "release_ref": "NL-0004"}
        url = "https://octez.tezos.com/docs/releases/version-25.html"
        self.assertEqual(release_tag_matches_the_version({"l1": [entry]}, {"NL-0004": {"url": url}}), (0, []))

    def test_the_rule_catches_a_version_pointed_at_the_wrong_release(self):
        entry = {"chain": "zcash", "client": "zebra", "version": "7.1.0", "network": "mainnet", "date": "2026-11-02",
                 "status": "activated", "enables": "x", "refs": ["NL-0001"], "release_ref": "NL-0001"}
        _, violations = release_tag_matches_the_version({"l1": [entry]}, {"NL-0001": {"url": GOOD_RELEASE_URL}})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("tagged v8.0.0 but the row shows version '7.1.0'", violations[0])

    def test_a_version_that_only_drops_the_tags_v_passes(self):
        """`3.7.7` against the tag `v3.7.7` is the Canton row, and `v488 (runtime 488)` the Bittensor one: the rule
        has to accept both directions of containment, or the data it was written for fails it."""
        entry = {"chain": "zcash", "client": "zebra", "version": "8.0.0", "network": "mainnet", "date": "2026-11-02",
                 "status": "activated", "enables": "x", "refs": ["NL-0001"], "release_ref": "NL-0001"}
        checked, violations = release_tag_matches_the_version({"l1": [entry]}, {"NL-0001": {"url": GOOD_RELEASE_URL}})
        self.assertEqual((checked, violations), (1, []))

    def test_a_row_without_a_release_ref_is_not_checked_and_not_faulted(self):
        """A protocol version, a fork and a genesis have no release to name: the rules pass over them in silence."""
        entry = {"chain": "zcash", "client": "zebra", "version": "protocol version 9", "network": "mainnet",
                 "date": "2026-11-02", "status": "activated", "enables": "x", "refs": ["NL-0001"]}
        self.assertEqual(release_ref_is_a_cited_release_page({"l1": [entry]}, {}), (0, []))
        self.assertEqual(release_tag_matches_the_version({"l1": [entry]}, {}), (0, []))

    def test_the_rows_that_carry_a_release_are_the_ones_expected(self):
        """A count, so that a `release_ref` dropped by a later edit shows up here rather than as a page quietly losing
        a link. Raise it when a row gains one; lower it when a project's release page goes away.

        Of the 48 rows, 32 carry a release and 16 do not: 13 name a protocol version, a fork, a genesis, a governance
        proposal or a feature phase rather than a release, and three are scheduled and not yet shipped."""
        self.assertEqual(len(self.released_rows()), 32)
        self.assertEqual(len(entries()) - len(self.released_rows()), 16)


def activation_has_a_witness(groups: dict[str, list], refs: dict[str, dict]) -> tuple[int, Violations]:
    """The plan's M4: an `activated` entry cites at least one reference whose own date is on or after the day it
    says the network turned the release on. A schedule published beforehand says what was going to happen, not what
    did, so it cannot be the only source for an activation."""
    checked, bad = 0, []
    for group_entries in groups.values():
        for entry in group_entries:
            if entry.get("status") != "activated" or not isinstance(entry.get("date"), str):
                continue
            checked += 1
            activation = period_end(entry["date"])
            cited = [(refs[ref].get("date") or "", ref) for ref in entry.get("refs", []) if ref in refs]
            if not any(when and period_end(when) >= activation for when, _ in cited):
                dated = ", ".join(f"{ref} dated {when or 'undated'}" for when, ref in cited) or "no reference"
                bad.append(f"{where(entry)}: activated {entry['date']}, witnessed only by {dated}")
    return checked, bad


class ActivationWitnessTest(RuleCase):
    """M4 in the plan's *Must not claim* list: an activation needs a source that saw it happen."""

    def test_every_activation_cites_a_source_dated_on_or_after_it(self):
        self.assertRuleHolds(activation_has_a_witness(site().node_upgrades, site().refs))

    def test_the_rule_catches_an_activation_sourced_only_to_a_plan(self):
        """The rule against the shape that failed: an activation sourced only to a plan written before it. The test
        above passes because the data is right, this one because the rule is."""
        groups = {"l1": [{"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                          "date": "2026-12-15", "status": "activated", "enables": "x", "refs": ["NL-999"]}]}
        _, violations = activation_has_a_witness(groups, {"NL-999": {"date": "2026-12-08"}})
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("witnessed only by NL-999 dated 2026-12-08", violations[0])

    def test_the_rule_accepts_a_source_dated_on_the_day_itself(self):
        groups = {"l1": [{"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                          "date": "2026-12-15", "status": "activated", "enables": "x", "refs": ["NL-999"]}]}
        self.assertRuleHolds(activation_has_a_witness(groups, {"NL-999": {"date": "2026-12-15"}}))


class StatusAndDayTest(RuleCase):
    """US7: "every `activated` entry dated on or before the build day, every `scheduled` one after it" (D43)."""

    def test_no_entry_claims_to_have_happened_before_it_has(self):
        self.assertRuleHolds(status_matches_the_day(site().node_upgrades, date.today()))

    def test_the_rule_catches_an_activation_dated_ahead_of_the_build_day(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        groups = {"l1": [{"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                          "date": tomorrow, "status": "activated", "enables": "x", "refs": ["NL-0001"]}]}
        _, violations = status_matches_the_day(groups, date.today())
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("after the build day", violations[0])

    def test_the_rule_catches_a_scheduled_date_that_has_passed(self):
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        groups = {"l1": [{"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                          "date": yesterday, "status": "scheduled", "enables": "x", "refs": ["NL-0001"]}]}
        _, violations = status_matches_the_day(groups, date.today())
        self.assertEqual(len(violations), 1, violations)
        self.assertIn("has passed", violations[0])

    def test_an_activation_set_for_later_today_is_still_scheduled(self):
        """The boundary D43 chose: the build day itself is allowed, so a fork due this afternoon reads correctly
        this morning and only errors from tomorrow on."""
        groups = {"l1": [{"chain": "zcash", "client": "zcashd", "version": "9.9.9", "network": "mainnet",
                          "date": date.today().isoformat(), "status": "scheduled", "enables": "x", "refs": ["NL-0001"]}]}
        self.assertRuleHolds(status_matches_the_day(groups, date.today()))


class BuildRejectsABadEntryTest(SiteDataCase):
    """The build itself, not only this file's rule: minimal data with one release passes, and one change to that
    release breaks it. Without this the suite would prove the data clean and leave the build free to ship anything.
    """

    def setUp(self) -> None:
        super().setUp()
        self.files["references/node-upgrades-l1.json"] = [{
            "id": "NL-0001", "title": "Alpha v2 release notes", "url": "https://alpha.example/v2",
            "publisher": "Alpha", "date": "2026-11-02", "kind": "official", "accessed": "2026-12-16",
        }]
        self.files["node-upgrades/l1.json"] = [{
            "chain": "alpha", "client": "alpha-node", "version": "v2.0.0",
            "enables": "ML-DSA-65 account keys", "network": "mainnet",
            "date": "2026-11-02", "status": "activated", "refs": ["NL-0001"],
        }]

    def entry_under_test(self) -> dict:
        return self.files["node-upgrades/l1.json"][0]

    def test_a_listed_release_passes(self):
        self.assertNoErrors()
        self.assertEqual(len(self.load().node_upgrades_newest_first()), 1)

    def test_an_activation_dated_after_the_build_day_is_an_error(self):
        self.entry_under_test()["date"] = (date.today() + timedelta(days=30)).isoformat()
        self.assertError("after today")

    def test_a_scheduled_date_that_has_passed_is_an_error(self):
        self.entry_under_test().update(status="scheduled", date=(date.today() - timedelta(days=1)).isoformat())
        self.assertError("has passed")

    def test_a_scheduled_date_of_today_is_accepted(self):
        self.entry_under_test().update(status="scheduled", date=date.today().isoformat())
        self.assertNoErrors()

    def test_a_release_before_the_standards_is_an_error(self):
        self.entry_under_test()["date"] = "2024-08-12"
        self.assertError(f"before {NODE_UPGRADES_FROM}")

    def test_a_development_network_is_an_error(self):
        self.entry_under_test()["network"] = "devnet"
        self.assertError("devnet is out of scope")

    def test_an_entry_citing_nothing_is_an_error(self):
        self.entry_under_test()["refs"] = []
        self.assertError("cites no reference")

    def test_an_entry_citing_another_files_reference_is_an_error(self):
        self.entry_under_test()["refs"] = ["CH-0001"]
        self.assertError("is not an NL- reference")

    def test_a_chain_of_another_group_is_an_error(self):
        """`alpha` is an l1 chain only because no other group claims it; a chain the pq-native group owns belongs in
        that file, which is what keeps two seats out of one file (D41)."""
        self.files["categories/chains.json"]["entries"][0]["id"] = "near"
        self.entry_under_test()["chain"] = "near"
        self.assertError("belongs to the pq-native group")

    def test_a_chain_that_is_not_a_row_is_an_error(self):
        self.entry_under_test()["chain"] = "not-a-chain"
        self.assertError("is not a row of categories/chains.json")

    def test_the_same_release_listed_twice_is_an_error(self):
        self.files["node-upgrades/l1.json"].append(dict(self.entry_under_test()))
        self.assertError("same chain, client, version and network as")

    def test_a_file_named_for_no_group_is_an_error(self):
        self.files["node-upgrades/not-a-group.json"] = []
        self.assertError("no such group")

    def test_a_release_ref_the_entry_does_not_cite_is_an_error(self):
        self.files["references/node-upgrades-l1.json"].append({
            "id": "NL-0002", "title": "alpha-node v2.0.0", "url": "https://github.com/alpha/alpha-node/releases/tag/v2.0.0",
            "publisher": "Alpha", "date": "2026-11-02", "kind": "official", "accessed": "2026-12-19",
        })
        self.entry_under_test()["release_ref"] = "NL-0002"
        self.assertError("release_ref 'NL-0002' is not one of the entry's own refs")

    def test_a_release_ref_pointing_at_a_front_page_is_an_error(self):
        self.files["references/node-upgrades-l1.json"][0]["url"] = "https://alpha.example/"
        self.entry_under_test()["release_ref"] = "NL-0001"
        self.assertError("a site's front page rather than a release page")

    def test_a_github_url_that_is_not_one_releases_page_is_an_error(self):
        self.files["references/node-upgrades-l1.json"][0]["url"] = "https://github.com/alpha/alpha-node/releases"
        self.entry_under_test()["release_ref"] = "NL-0001"
        self.assertError("on GitHub but is not one release's own page")

    def test_a_release_ref_naming_a_projects_own_changelog_passes(self):
        """D262: where a project publishes its release notes is the project's choice. NL-0001's url is
        https://alpha.example/v2, a page of the project's own, and that is a release page."""
        self.entry_under_test()["release_ref"] = "NL-0001"
        self.assertNoErrors()

    def test_a_release_ref_naming_one_release_page_passes(self):
        self.files["references/node-upgrades-l1.json"][0]["url"] = "https://github.com/alpha/alpha-node/releases/tag/v2.0.0"
        self.entry_under_test()["release_ref"] = "NL-0001"
        self.assertNoErrors()


class PageTest(unittest.TestCase):
    """What the page itself shows (D12): every entry once, under its chain, newest first, in the seven columns."""

    @classmethod
    def setUpClass(cls):
        cls.page = pages()[PAGE_PATH]
        cls.sections = SECTION.findall(cls.page)

    def test_the_page_is_built(self):
        self.assertIn(PAGE_PATH, pages())

    def test_every_entry_is_a_row_of_its_chains_table(self):
        rows = sum(len(ROW.findall(section)) for section in self.sections)
        self.assertEqual(rows, len(entries()), "the page's rows and the data's entries differ")

    def test_every_row_carries_all_seven_columns_by_name(self):
        expected = [heading for _, heading in COLUMNS]
        self.assertEqual(expected, ["Date", "Client", "Version", "What it enables", "Network", "Status", "Sources"])
        for section in self.sections:
            for row in ROW.findall(section):
                self.assertEqual([label for label, _ in CELL.findall(row)], expected)

    def test_every_chain_with_entries_has_its_own_anchored_heading(self):
        anchored = set(CHAIN_HEADING.findall(self.page))
        self.assertEqual(anchored, set(site().node_upgrade_counts()))

    def test_each_chains_rows_are_newest_first(self):
        """Newest first by the end of each date's period, so "2026-07" follows "2026-07-09" and not the other way
        round (D51): a month-only date can be any day of that month."""
        for section in self.sections:
            dates = [period_end(found.group(1)) for row in ROW.findall(section) if (found := DATETIME.search(row))]
            self.assertEqual(dates, sorted(dates, reverse=True), "a chain's releases are not newest first")

    def test_the_chains_themselves_are_ordered_by_their_newest_release(self):
        newest = []
        for section in self.sections:
            found = DATETIME.findall(section)
            self.assertTrue(found, "a chain section with no dated release")
            newest.append(period_end(found[0]))
        self.assertEqual(newest, sorted(newest, reverse=True), "the chain sections are not newest first")

    def test_every_row_cites_a_source(self):
        for section in self.sections:
            for row in ROW.findall(section):
                sources = dict(CELL.findall(row))["Sources"]
                self.assertRegex(sources, r'<sup class="ref"><a href="#ref-', f"a row citing nothing: {row[:120]}")

    def test_the_page_says_what_the_three_status_words_mean(self):
        readable = html.unescape(re.sub(r"<[^>]+>", " ", self.page))
        for status in NODE_UPGRADE_STATUS_WHEN:
            self.assertIn(status, readable, f"the page never explains {status!r}")

    def test_the_page_says_a_release_is_not_a_migration(self):
        """D12 and the intro: the page must not read as a list of chains that are done."""
        readable = html.unescape(re.sub(r"<[^>]+>", " ", self.page))
        self.assertIn("A release is not a migration", readable)

    def version_cells(self) -> dict[str, str]:
        """Each row's Version cell, by the version string the data gives it: the words a reader sees, with the
        new-tab mark and its screen-reader phrase taken back off."""
        cells = {}
        for section in self.sections:
            for row in ROW.findall(section):
                shown = dict(CELL.findall(row))["Version"]
                reading = html.unescape(re.sub(r"<[^>]+>", "", shown))
                cells[reading.replace("(opens in a new tab)", "").replace("\u2197", "").strip()] = shown
        return cells

    def test_a_version_with_a_release_is_a_link_to_it_and_nothing_else(self):
        """The link text is the version alone (no "release notes"), and it carries the site's own new-tab mark, which
        is the shape that tells a linked version from a plain one without asking anyone to see a colour (D92)."""
        cells = self.version_cells()
        for entry in (row for row in entries() if "release_ref" in row):
            with self.subTest(version=entry["version"]):
                url = site().refs[entry["release_ref"]]["url"]
                cell = cells[entry["version"]]
                self.assertIn(f'<a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">', cell)
                self.assertIn('<span class="new-tab" aria-hidden="true">', cell)
                self.assertNotIn("release notes", cell.lower())

    def test_a_version_without_a_release_stays_readable_text(self):
        """The page must not look broken where it links nothing: such a cell is the version, with no empty link and no
        marker left behind."""
        cells = self.version_cells()
        for entry in (row for row in entries() if "release_ref" not in row):
            with self.subTest(version=entry["version"]):
                cell = cells[entry["version"]]
                self.assertNotIn("<a ", cell)
                self.assertNotIn("new-tab", cell)
                self.assertTrue(cell.strip(), "an empty Version cell")

    def test_both_shapes_are_on_the_page_at_once(self):
        """The mixed page is the one worth testing: a run that linked everything, or nothing, would pass the two
        tests above and still not be what this change is."""
        linked = [row for row in entries() if "release_ref" in row]
        self.assertTrue(linked and len(linked) < len(entries()))


class ReachingThePageTest(unittest.TestCase):
    """US7: the page is reachable from the sitemap, the Networks menu, each chain's row and the Blockchains page."""

    @classmethod
    def setUpClass(cls):
        cls.pages = pages()
        cls.chains = cls.pages[CHAINS_PAGE]

    def test_the_sitemap_lists_the_page(self):
        xml = sitemap_xml(site(), sorted(self.pages))
        self.assertIn(f"<loc>{page_url(PAGE_PATH)}</loc>", xml)

    def test_the_sitemaps_lastmod_is_the_newest_release_that_has_happened(self):
        """D115 and the repository's CLAUDE.md: the date comes from the data. A `scheduled` entry is dated ahead, so
        it must not become a `lastmod` in the future."""
        newest = newest_entry_date(site())
        self.assertTrue(newest, "no past-dated entry to date the page by")
        self.assertLessEqual(newest, date.today().isoformat())
        xml = sitemap_xml(site(), sorted(self.pages))
        block = xml.split(f"<loc>{page_url(PAGE_PATH)}</loc>")[1].split("</url>")[0]
        self.assertIn(f"<lastmod>{newest}</lastmod>", block)

    def test_the_networks_column_of_the_menu_lists_the_page_after_blockchains(self):
        # The Networks section was a tab of its own until pq-plan74#D217 made it a column of the Categories panel.
        networks = next(column for column in category_columns(site()) if column.column_id == NETWORKS_SECTION)
        targets = [link.target for link in networks.links]
        self.assertIn(PAGE_PATH, targets)
        self.assertGreater(targets.index(PAGE_PATH), targets.index(CHAINS_PAGE))

    def test_every_chain_with_releases_links_them_from_its_row(self):
        counts = site().node_upgrade_counts()
        linked = {chain: int(n) for chain, n in UPGRADES_LINE.findall(self.chains)}
        self.assertEqual(linked, counts, "the chains rows' \"Node upgrades: n\" lines do not match the data")

    def test_no_chain_without_a_release_claims_one(self):
        rows = {entry["id"] for entry in site().categories["chains"]["entries"]}
        linked = {chain for chain, _ in UPGRADES_LINE.findall(self.chains)}
        self.assertEqual(linked - set(site().node_upgrade_counts()), set())
        self.assertEqual(linked - rows, set(), "a row link for a chain that has no row")

    def test_every_row_link_lands_on_a_heading_of_the_page(self):
        anchors = set(CHAIN_HEADING.findall(self.pages[PAGE_PATH]))
        for chain, _ in UPGRADES_LINE.findall(self.chains):
            self.assertIn(chain, anchors, f"chains row links #chain-{chain}, which the page has no heading for")

    def test_the_blockchains_page_links_the_page_above_its_table(self):
        note = self.chains.index(f'<a href="{NODE_UPGRADES_PAGE}">Node upgrades page</a>')
        self.assertLess(note, self.chains.index("<table"), "the link sits below the table")


if __name__ == "__main__":
    unittest.main()
