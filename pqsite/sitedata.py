"""The one entry to the site's data: load `data/` and `content/`, then validate them.

Pages never read JSON themselves; they get a `Site` from `load()` (plan pq-roadmap-site, §3.1).
The data contract is the plan's §3.6 (pq-roadmap-site#D17).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator
from urllib.parse import urlsplit

# The eight category pages, in display order, with the title used when a category file is missing.
CATEGORY_TITLES: dict[str, str] = {
    "chains": "Blockchains",
    "oracles": "Oracles",
    "bridges": "Cross-chain bridges",
    "hardware-wallets": "Hardware wallets",
    "stablecoins": "Stablecoin issuers",
    "software-wallets": "Software wallets",
    "custody": "Custody, MPC and HSM",
    "rollup-proofs": "Rollup proof systems",
}

# Reference file name -> the id prefix its entries carry.
REFERENCE_PREFIXES: dict[str, str] = {
    "chains": "CH",
    "oracles": "OR",
    "bridges": "BR",
    "hardware-wallets": "HW",
    "stablecoins": "ST",
    "software-wallets": "SW",
    "custody": "CU",
    "rollup-proofs": "RP",
    "guidance": "GU",
    "timeline": "TL",
    "algorithms": "AL",
    "learn": "LE",
    "terms": "TE",
}

REFERENCE_KINDS = ("official", "media", "x", "paper", "code", "third-party")

# The closed list of algorithm ids (plan §3.6, extended by D20); adding one is a plan change.
ALGORITHM_IDS = (
    "ml-kem", "ml-dsa", "slh-dsa", "fn-dsa", "hqc", "xmss", "lms", "shrincs",
    "hash-based-other", "hash-based-proofs", "lattice-fhe",
    "ecdsa-secp256k1", "ecdsa-p256", "eddsa-ed25519", "schnorr-secp256k1",
    "bls12-381", "bn254", "rsa",
    "sr25519", "bls12-377", "ecdsa-stark-curve",  # pq-roadmap-site#D20
)


@dataclass(frozen=True)
class Level:
    """One status of the legend: shown as a shape and a word beside the colour, never colour alone."""

    word: str
    shape: str
    meaning: str


LEGEND: dict[str, Level] = {
    "live": Level("Live", "●", "live on mainnet, or shipped"),
    "partial": Level("Partial", "◐", "on a testnet or devnet, or partly live"),
    "planned": Level("Planned", "◇", "on a roadmap or in a proposal"),
    "none": Level("None", "✕", "no published plan found"),
    "not-covered": Level("Not covered", "○", "outside the published plan"),
    "na": Level("n/a", "–", "not applicable"),
}

# A cell at one of these levels must cite at least one reference.
LEVELS_NEEDING_REFS = frozenset({"live", "partial", "planned"})

REF_MARKER = re.compile(r"\[\[([^\[\]|]+)\]\]")
TERM_MARKER = re.compile(r"\{\{([a-z0-9-]+)(?:\|([^{}]*))?\}\}")
SEARCHED_SUFFIX = re.compile(r"\(searched \d{4}-\d{2}-\d{2}\)\s*$")
LESSON_FILE = re.compile(r"^(\d+)-([a-z0-9-]+)\.html$")
LESSON_TITLE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
HTML_TAG = re.compile(r"<[^>]+>")


@dataclass
class Problem:
    severity: str  # "error" | "warning"
    where: str
    message: str

    def __str__(self) -> str:
        return f"{self.severity}: {self.where}: {self.message}"


def error(where: str, message: str) -> Problem:
    return Problem("error", where, message)


def warning(where: str, message: str) -> Problem:
    return Problem("warning", where, message)


@dataclass
class Site:
    categories: dict[str, dict]
    refs: dict[str, dict]
    terms: dict[str, dict]
    algorithms: dict[str, dict]
    timeline: list[dict]
    guidance: list[dict]
    gaps: list[dict]
    accounts: list[dict]
    lessons: list[dict]  # {"slug", "title", "order", "html"}, sorted by order
    snapshot: str  # the newest `as_of` of the category data, "" when there is none
    ref_files: dict[str, str] = field(default_factory=dict)  # reference id -> its reference file name
    load_problems: list[Problem] = field(default_factory=list, repr=False)

    def validate(self) -> list[Problem]:
        problems = list(self.load_problems)
        problems += _check_reference_entries(self)
        problems += _check_categories(self)
        problems += _check_citations(self)
        problems += _check_algorithms(self)
        problems += _check_terms(self)
        problems += _check_accounts(self)
        return problems

    def users_of(self, algo_id: str) -> list[tuple[str, dict]]:
        """(category id, entry) pairs using an algorithm: by `today` for a classical id, else `schemes`."""
        key = "today" if self.algorithms.get(algo_id, {}).get("classical") else "schemes"
        return [
            (category_id, entry)
            for category_id, category in self.categories.items()
            for entry in category.get("entries", [])
            if algo_id in entry.get(key, [])
        ]

    def accounts_for(self, topic: str) -> list[dict]:
        return [account for account in self.accounts if topic in account.get("topics", [])]


# --- loading ---------------------------------------------------------------------------------


class _JsonReader:
    """Reads the data files, turning a missing or broken file into a Problem instead of a crash."""

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.problems: list[Problem] = []

    def read(self, relative: str, expected: type, missing_is: str | None = "warning"):
        path = self.data_dir / relative
        if not path.is_file():
            if missing_is:
                self.problems.append(Problem(missing_is, relative, "file missing; its page says the data is coming"))
            return None
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            self.problems.append(error(relative, f"invalid JSON: {exc}"))
            return None
        if not isinstance(value, expected):
            self.problems.append(error(relative, f"expected a JSON {expected.__name__}"))
            return None
        return value


def load(data_dir: Path, content_dir: Path) -> Site:
    reader = _JsonReader(Path(data_dir))
    categories = _load_categories(reader)
    refs, ref_files = _load_references(reader)
    lessons, lesson_problems = _load_lessons(Path(content_dir) / "learn")
    site = Site(
        categories=categories,
        refs=refs,
        terms=_by_id(reader.read("terms.json", list) or [], "terms.json", reader.problems),
        algorithms=_by_id(reader.read("algorithms.json", list) or [], "algorithms.json", reader.problems),
        timeline=reader.read("timeline.json", list) or [],
        guidance=reader.read("guidance.json", list) or [],
        gaps=reader.read("gaps.json", list) or [],
        accounts=reader.read("accounts.json", list) or [],
        lessons=lessons,
        snapshot=_newest_as_of(categories),
        ref_files=ref_files,
    )
    site.load_problems = reader.problems + lesson_problems
    return site


def _load_categories(reader: _JsonReader) -> dict[str, dict]:
    categories = {}
    for category_id in CATEGORY_TITLES:
        category = reader.read(f"categories/{category_id}.json", dict)
        if category is not None:
            categories[category_id] = category
    return categories


def _load_references(reader: _JsonReader) -> tuple[dict[str, dict], dict[str, str]]:
    refs: dict[str, dict] = {}
    ref_files: dict[str, str] = {}
    for name in REFERENCE_PREFIXES:
        relative = f"references/{name}.json"
        for ref in reader.read(relative, list, missing_is=None) or []:
            ref_id = ref.get("id") if isinstance(ref, dict) else None
            if not ref_id:
                reader.problems.append(error(relative, "reference without an id"))
                continue
            if ref_id in refs:
                reader.problems.append(error(f"{relative}#{ref_id}", f"reference id also in references/{ref_files[ref_id]}.json"))
                continue
            refs[ref_id] = ref
            ref_files[ref_id] = name
    return refs, ref_files


def _by_id(items: list, relative: str, problems: list[Problem]) -> dict[str, dict]:
    by_id: dict[str, dict] = {}
    for item in items:
        item_id = item.get("id") if isinstance(item, dict) else None
        if not item_id or item_id in by_id:
            problems.append(error(relative, f"entry without an id, or a repeated id: {item_id!r}"))
            continue
        by_id[item_id] = item
    return by_id


def _load_lessons(learn_dir: Path) -> tuple[list[dict], list[Problem]]:
    lessons, problems = [], []
    if not learn_dir.is_dir():
        return lessons, problems
    for path in sorted(learn_dir.iterdir()):
        if path.name.startswith("."):
            continue
        match = LESSON_FILE.match(path.name)
        if not match:
            problems.append(warning(f"content/learn/{path.name}", "not a lesson file name (<nn>-<slug>.html); skipped"))
            continue
        fragment = path.read_text(encoding="utf-8")
        title_match = LESSON_TITLE.search(fragment)
        if not title_match:
            problems.append(warning(f"content/learn/{path.name}", "no <h1> title; the slug is used"))
        title = HTML_TAG.sub("", title_match.group(1)).strip() if title_match else match.group(2)
        lessons.append({"slug": match.group(2), "title": title, "order": int(match.group(1)), "html": fragment})
    lessons.sort(key=lambda lesson: lesson["order"])
    return lessons, problems


def _newest_as_of(categories: dict[str, dict]) -> str:
    dates = [category.get("as_of", "") for category in categories.values()]
    dates += [entry.get("as_of", "") for category in categories.values() for entry in category.get("entries", [])]
    return max((date for date in dates if isinstance(date, str)), default="")


# --- validation ------------------------------------------------------------------------------


def _is_web_url(url: object) -> bool:
    return isinstance(url, str) and urlsplit(url).scheme in ("http", "https") and bool(urlsplit(url).netloc)


def _check_reference_entries(site: Site) -> list[Problem]:
    problems = []
    first_file_of_url: dict[str, str] = {}
    for ref_id, ref in site.refs.items():
        file_name = site.ref_files[ref_id]
        where = f"references/{file_name}.json#{ref_id}"
        if not ref.get("title"):
            problems.append(error(where, "reference without a title"))
        if not _is_web_url(ref.get("url")):
            problems.append(error(where, f"reference URL is not an http(s) URL: {ref.get('url')!r}"))
        if ref.get("kind") not in REFERENCE_KINDS:
            problems.append(warning(where, f"kind {ref.get('kind')!r} is not one of {', '.join(REFERENCE_KINDS)}"))
        if not ref_id.startswith(REFERENCE_PREFIXES[file_name] + "-"):
            problems.append(warning(where, f"id does not carry this file's prefix {REFERENCE_PREFIXES[file_name]}-"))
        url = ref.get("url")
        if url in first_file_of_url and first_file_of_url[url] != file_name:
            problems.append(warning(where, f"same URL as an entry of references/{first_file_of_url[url]}.json"))
        first_file_of_url.setdefault(url, file_name)
    return problems


def _check_categories(site: Site) -> list[Problem]:
    problems = []
    for category_id, category in site.categories.items():
        where = f"categories/{category_id}.json"
        if category.get("id") != category_id:
            problems.append(error(where, f"id {category.get('id')!r} does not match the file name"))
        if not category.get("as_of"):
            problems.append(error(where, "category without as_of"))
        layers = category.get("layers") or []
        if not layers:
            problems.append(error(where, "category without layers"))
        seen_ids: set[str] = set()
        for entry in category.get("entries", []):
            entry_where = f"{where}#{entry.get('id', '?')}"
            if entry.get("id") in seen_ids:
                problems.append(error(entry_where, "entry id repeated in this category"))
            seen_ids.add(entry.get("id"))
            problems += _check_entry(entry, layers, entry_where, site)
    return problems


def _check_entry(entry: dict, layers: list[str], where: str, site: Site) -> list[Problem]:
    problems = []
    if not entry.get("id") or not entry.get("name"):
        problems.append(error(where, "entry without an id or a name"))
    if not entry.get("as_of"):
        problems.append(error(where, "entry without as_of"))
    if entry.get("url") and not _is_web_url(entry["url"]):
        problems.append(error(where, f"url is not an http(s) URL: {entry['url']!r}"))
    for layer, cell in (entry.get("layers") or {}).items():
        if layer not in layers:
            problems.append(warning(where, f"layer {layer!r} is not one of the category's layers; not shown"))
        problems += _check_cell(cell, f"{where} layer {layer}")
    for layer in layers:
        if layer not in (entry.get("layers") or {}):
            problems.append(warning(where, f"no cell for layer {layer!r}"))
    problems += _check_algorithm_ids(entry, where, site)
    return problems


def _check_cell(cell: dict, where: str) -> list[Problem]:
    level, cell_text = cell.get("level"), cell.get("text", "")
    if level not in LEGEND:
        return [error(where, f"level {level!r} is not one of {', '.join(LEGEND)}")]
    cites = cell.get("refs") or REF_MARKER.search(cell_text)
    if level in LEVELS_NEEDING_REFS and not cites:
        return [error(where, f"a {level!r} cell must cite at least one reference")]
    if level == "none" and not SEARCHED_SUFFIX.search(cell_text):
        return [error(where, "a 'none' cell's text must end with \"(searched YYYY-MM-DD)\"")]
    return []


def _check_algorithm_ids(entry: dict, where: str, site: Site) -> list[Problem]:
    problems = []
    for key in ("schemes", "today"):
        for algo_id in entry.get(key, []):
            if algo_id not in site.algorithms:
                problems.append(error(where, f"unknown algorithm id {algo_id!r} in {key}"))
    for algo_id in entry.get("schemes", []):
        if site.algorithms.get(algo_id, {}).get("classical"):
            problems.append(warning(where, f"{algo_id!r} is classical; it belongs in today, not schemes"))
    return problems


def _cited_places(site: Site) -> Iterator[tuple[str, object]]:
    """Every place that may cite a reference or a term: (where, its JSON value or lesson HTML)."""
    for category_id, category in site.categories.items():
        where = f"categories/{category_id}.json"
        yield where, {key: value for key, value in category.items() if key != "entries"}
        for entry in category.get("entries", []):
            yield f"{where}#{entry.get('id', '?')}", entry
    for index, item in enumerate(site.timeline):
        yield f"timeline.json#{item.get('date', index)}", item
    for item in site.guidance:
        yield f"guidance.json#{item.get('id', '?')}", item
    for index, item in enumerate(site.gaps):
        yield f"gaps.json#{index}", item
    for algo_id, algorithm in site.algorithms.items():
        yield f"algorithms.json#{algo_id}", algorithm
    for term_id, term in site.terms.items():
        yield f"terms.json#{term_id}", {key: value for key, value in term.items() if key != "related"}
    for lesson in site.lessons:
        yield f"content/learn/{lesson['order']:02d}-{lesson['slug']}.html", lesson["html"]


def _walk(value: object) -> Iterator[tuple[str, object]]:
    """Yield ("ref", id) for every id under a `refs` key and ("text", s) for every string."""
    if isinstance(value, str):
        yield "text", value
    elif isinstance(value, list):
        for item in value:
            yield from _walk(item)
    elif isinstance(value, dict):
        for key, item in value.items():
            if key == "refs" and isinstance(item, list):
                yield from (("ref", ref_id) for ref_id in item)
            else:
                yield from _walk(item)


def _check_citations(site: Site) -> list[Problem]:
    problems, cited = [], set()
    for where, value in _cited_places(site):
        for kind, found in _walk(value):
            ref_ids = [found] if kind == "ref" else REF_MARKER.findall(found)
            term_ids = [] if kind == "ref" else [match[0] for match in TERM_MARKER.findall(found)]
            cited.update(ref_ids)
            problems += [error(where, f"unknown reference id {ref_id!r}") for ref_id in ref_ids if ref_id not in site.refs]
            problems += [error(where, f"unknown term id {term_id!r}") for term_id in term_ids if term_id not in site.terms]
    for ref_id in site.refs:
        if ref_id not in cited:
            problems.append(warning(f"references/{site.ref_files[ref_id]}.json#{ref_id}", "reference never cited"))
    return problems


def _check_algorithms(site: Site) -> list[Problem]:
    problems = []
    for algo_id, algorithm in site.algorithms.items():
        if algo_id not in ALGORITHM_IDS:
            problems.append(error(f"algorithms.json#{algo_id}", "id not in the closed list of plan §3.6"))
        if not algorithm.get("name"):
            problems.append(error(f"algorithms.json#{algo_id}", "algorithm without a name"))
    return problems


def _check_terms(site: Site) -> list[Problem]:
    problems = []
    for term_id, term in site.terms.items():
        where = f"terms.json#{term_id}"
        if not term.get("term") or not term.get("short"):
            problems.append(error(where, "term without its 'term' or 'short' text"))
        problems += [warning(where, f"related term {related!r} is not a term id") for related in term.get("related", []) if related not in site.terms]
    return problems


def _check_accounts(site: Site) -> list[Problem]:
    problems = []
    for account in site.accounts:
        where = f"accounts.json#{account.get('handle', '?')}"
        if not account.get("handle") or account.get("kind") not in ("person", "org"):
            problems.append(error(where, "account without a handle, or kind not person/org"))
        if not _is_web_url(account.get("evidence")):
            problems.append(error(where, "account without an http(s) evidence URL"))
    return problems
