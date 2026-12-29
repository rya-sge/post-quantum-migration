"""The one entry to the site's data: load `data/` and `content/`, then validate them.

Pages never read JSON themselves; they get a `Site` from `load()` (plan pq-roadmap-site, §3.1).
The data contract is the plan's §3.6 (pq-roadmap-site#D17).
"""

from __future__ import annotations

import calendar
import html
import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Callable, Iterator
from urllib.parse import urlsplit

# The category pages, in display order, with the title used when a category file is missing.
CATEGORY_TITLES: dict[str, str] = {
    "chains": "Blockchains",
    "bitcoin-layers": "Bitcoin layers",  # D117
    # N7 seat E, the person's choice of name (not "private", to avoid confusion with privacy): listed after
    # Blockchains and Bitcoin layers (D117), the other ledgers; Canton moved here from chains.json and keeps citing its CH- references
    "permissioned-ledgers": "Permissioned ledgers",
    "oracles": "Oracles",
    "bridges": "Cross-chain bridges",
    "staking": "Staking & restaking",  # N7 (review §7): protocols beside bridges and oracles, before the wallets
    # The firms that operate validators for other people, beside the protocols they operate for: a provider
    # defines no protocol, so staking.json's two layers cannot hold one.
    "staking-providers": "Staking providers",
    "hardware-wallets": "Hardware wallets",
    "stablecoins": "Stablecoin issuers",
    "wrapped-assets": "Wrapped assets",  # pq-readability-hw-staking#D56: custodial tokens moved from bridges
    "software-wallets": "Software wallets",
    "smart-wallets": "Smart-contract wallets",  # pq-roadmap-site-v2#D12
    "passkey-authenticators": "Passkey authenticators",  # D442
    "custody": "Custody providers",  # pq-roadmap-site-v3#D47: today's custody page split in three
    "mpc-wallets": "MPC & wallet infrastructure",
    "hsm-kms": "HSMs & cloud KMS",
    "software-kms": "Software key management & PKI",  # D113
    "exchanges": "Centralised exchanges",  # pq-roadmap-site-v3#D43
    "rollup-proofs": "Rollup proof systems",
    # pq-roadmap-site-v3#D31; not "privacy", whose page privacy.html is the site's privacy statement
    "privacy-protocols": "Privacy protocols",
    "enclaves": "Secure enclaves & secure elements",  # pq-roadmap-site-v3#D48
    # The content delivery networks and cloud edges that terminate TLS for other people's sites and APIs. Last,
    # because it is the one category whose rows protect connections rather than keys: nothing on it ever changes a
    # custody, wallet or exchange status.
    "cdn": "CDN & edge (transport)",
}

# The six sections the categories are grouped in, in display order: (section id, title, category ids in menu order)
# (pq-readability-nav#D6). Every category of CATEGORY_TITLES is in exactly one section, checked at build time.
CATEGORY_SECTIONS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("networks", "Networks", ("chains", "bitcoin-layers", "rollup-proofs", "permissioned-ledgers", "privacy-protocols")),
    ("cross-chain", "Cross-chain & data", ("bridges", "oracles")),
    ("assets", "Assets & staking", ("stablecoins", "wrapped-assets", "staking", "staking-providers")),
    ("wallets", "Wallets", ("hardware-wallets", "software-wallets", "smart-wallets", "passkey-authenticators")),
    ("custody-keys", "Custody, keys & exchanges", ("custody", "mpc-wallets", "hsm-kms", "software-kms", "enclaves", "exchanges")),
    # Its own section, and not a sixth member of "Custody, keys & exchanges": a CDN row says what a connection is
    # protected by, never what a key is protected by, and a reader who met it among the custodians would read it as
    # one more key-holding vendor. The menu panel lays its columns out with `auto-fit`, so a sixth column wraps.
    ("transport", "Transport & edge", ("cdn",)),
)


@dataclass(frozen=True)
class MenuPageInSection:
    """A page the Categories menu lists inside a section, beside that section's categories (pq-plan73#D48)."""

    section_id: str  # a section of CATEGORY_SECTIONS
    after_category: str  # the category of that section it is listed after
    page_path: str  # its output path, from the site root
    label: str
    # The menu's one-line description, as a category's `nav_line` is (pq-plan73#D82). A page is not a category and
    # has no data file to hold one, so its line sits beside its label; without it the page reads as an oversight
    # among the described links around it.
    nav_line: str = ""


# Pages the menu lists beside the categories. Node upgrades is a page, not a category: it has no home row and no
# count, and this constant is the one source of its link, so that the section tabs of pq-plan73#D59 keep it.
# It comes third in Networks, after Bitcoin layers: D117 keeps Bitcoin layers right after Blockchains (the person,
# 2026-12-16), so pq-plan73#D48's "right after Blockchains" yields to it.
MENU_PAGES_IN_SECTIONS: tuple[MenuPageInSection, ...] = (
    MenuPageInSection("networks", "bitcoin-layers", "node-upgrades.html", "Node upgrades",
                      "Every cited post-quantum client release and network activation, newest first within each chain."),
    # The Bitcoin exposed-keys page is a page for the same reason (D258): an address has no migration state, so no
    # level of the legend could be assigned to a row of it. It follows Node upgrades in Networks, fourth, because
    # D117 holds the two slots above it for Blockchains and Bitcoin layers.
    MenuPageInSection("networks", "bitcoin-layers", "bitcoin-exposure.html", "Bitcoin: exposed keys",
                      "Which Bitcoin holdings already have their public key on the chain, read address by address."),
)


# --- the dedicated chain pages (D381) --------------------------------------------------------
#
# A chain whose row has more material than a row can hold gets a page of its own: the Blockchains row keeps its
# summary and gains one link, and the page carries the depth. The map is here and not in the data because the page
# only exists where a renderer writes one, and a data file naming a page nobody builds would be a dead link.
#
# **The page states no fact of its own.** Every level, date, size, count and proposal statement on it is rendered
# from the row in `data/categories/chains.json`, from `data/algorithms.json` and from `data/bitcoin-exposure.json`,
# through the helpers the category and algorithm pages already use. What the page adds is its own prose and its own
# order, and `data/chain-pages/<id>.json` holds nothing else (D382).
CHAIN_PAGES: dict[str, str] = {
    "bitcoin": "chains/bitcoin.html",
    "abelian": "chains/abelian.html",
    "qrl": "chains/qrl.html",
    "zcash": "chains/zcash.html",
    "nervos": "chains/nervos.html",
    "ethereum": "chains/ethereum.html",
    "algorand": "chains/algorand.html",
    "aptos": "chains/aptos.html",
    "canton": "chains/canton.html",
}
# The sections the renderer draws, in page order, with the heading each one carries. Every section's lead is written
# in the chain's prose file, and a section the file does not cover is an error: the page is written on purpose.
#
# **One shape for a chain that has shipped and a chain that has not.** A section is drawn only where the row holds
# what it draws (`chain_page_sections` below), so a chain running post-quantum signatures since its genesis has no
# upgrade-path section rather than an empty one, and a chain with nothing shipped has no "Ready for users" section
# rather than four empty criteria. The headings are therefore worded for both: "the signature schemes, and whether
# they are standardised" is the same question whether a scheme is in use or proposed, and it is where a row that
# grades `production` on a scheme nobody has standardised says so.
CHAIN_PAGE_SECTIONS: tuple[tuple[str, str], ...] = (
    ("standing", "Where this chain stands today"),
    ("ready", "Ready for users"),
    ("design", "The design, in one diagram"),
    ("published", "What has been published"),
    ("schemes", "The signature schemes, and whether they are standardised"),
    ("path", "The published upgrade path"),
    ("oldkeys", "What becomes of the classical keys"),
    ("exposure", "Keys already readable on the chain"),
    ("standards", "The documents this page names"),
    ("elsewhere", "This chain elsewhere on the site"),
)
# A prose block of a chain page's file carries **no digit** outside a `[[std:…]]` marker (D382). A figure, a date, a
# version, a byte size or a parameter set written here would be a copy of something the row already states, and a
# copy is what goes stale while nobody re-reads the deep page. A standard marker is exempt because the number a
# reader sees in it comes from `standards.json`, not from the author's keyboard.
CHAIN_PAGE_DIGIT = re.compile(r"\d")
# The one chain the exposed-keys dataset is about (D258), so the one chain page that draws its headline figures.
EXPOSURE_CHAIN = "bitcoin"


def chain_row(site: Site, chain_id: str) -> dict:
    """A row of `categories/chains.json` by id, or {} when the category or the row is absent."""
    rows = (site.categories.get("chains") or {}).get("entries", [])
    return next((row for row in rows if isinstance(row, dict) and row.get("id") == chain_id), {})


def chain_page_standards(site: Site, row: dict) -> list[str]:
    """The standards the row's own texts name, in the order they first appear: the ids of every `[[std:…]]` marker
    anywhere in the row that `standards.json` knows.

    This is the whole of the page's standards section: it names no document the row does not already cite, and a
    document the row stops naming leaves the page by itself.
    """
    named: list[str] = []
    for kind, found in _walk(row):
        for std_id in (STD_MARKER.findall(found) if kind != "ref" else []):
            if std_id in site.standards and std_id not in named:
                named.append(std_id)
    return named


def chain_page_sections(site: Site, chain_id: str) -> tuple[tuple[str, str], ...]:
    """The sections this chain's page draws, decided by the data the chain has (D381).

    One function for the renderer and the validator alike: the renderer draws exactly these, and the prose file must
    hold a lead for exactly these. A section whose derived content the chain has not got is drawn on no page, so no
    lead is written for it and none is asked for; a lead for a section the chain cannot fill is prose a reader never
    sees, and is an error.
    """
    row = chain_row(site, chain_id)
    has = {
        "standing": bool(row.get("layers")),
        "ready": bool(row.get("ready")),
        "design": bool(diagram_placements(site, CHAIN_PAGES.get(chain_id, ""), "intro")),
        "published": bool(row.get("details")),
        "schemes": bool(row.get("schemes") or row.get("today")),
        "path": bool(row.get("path")),
        "oldkeys": bool((row.get("legacy_keys") or {}).get("text")),
        "exposure": bool(chain_id == EXPOSURE_CHAIN and site.bitcoin_exposure),
        "standards": bool(chain_page_standards(site, row)),
        "elsewhere": bool(row),
    }
    return tuple((section_id, heading) for section_id, heading in CHAIN_PAGE_SECTIONS if has[section_id])


def section_of(category: str) -> tuple[str, str]:
    """The (section id, section title) a category is listed under; KeyError for a category in no section."""
    for section_id, title, categories in CATEGORY_SECTIONS:
        if category in categories:
            return section_id, title
    raise KeyError(f"category {category!r} is in no section of CATEGORY_SECTIONS")


# The topic of a timeline event, by what is published, in display order (pq-readability-nav#D15).
TIMELINE_TOPICS: dict[str, str] = {
    "research": "Research & standards",
    "government": "Governments & agencies",
    "chains": "Blockchains",
    "companies": "Companies & products",
}

# Reference file name -> the id prefix its entries carry.
REFERENCE_PREFIXES: dict[str, str] = {
    "chains": "CH",
    "bitcoin-layers": "BL",  # D117
    "permissioned": "PL",  # N7 seat E: Permissioned ledgers
    "oracles": "OR",
    "bridges": "BR",
    "hardware-wallets": "HW",
    "stablecoins": "ST",
    "wrapped-assets": "WA",  # pq-readability-hw-staking#D56
    "software-wallets": "SW",
    "smart-wallets": "SA",
    "passkey-authenticators": "PK",  # D442
    "custody": "CU",
    "mpc-wallets": "MW",  # pq-roadmap-site-v3#D47; rows that moved keep citing their CU- references
    "hsm-kms": "HK",
    "software-kms": "KM",  # D113
    "exchanges": "EX",  # pq-roadmap-site-v3#D43
    "rollup-proofs": "RP",
    "privacy": "PR",  # pq-roadmap-site-v3#D31
    "enclaves": "SE",
    "staking": "SK",  # N7
    "staking-providers": "SP",
    "guidance": "GU",
    "timeline": "TL",
    "algorithms": "AL",
    "learn": "LE",
    "terms": "TE",
    "quantum": "QC",  # pq-roadmap-site-v3#D34
    "bitcoin-exposure": "BX",  # D258: the Bitcoin exposed-keys page
    "cdn": "CE",  # the CDN & edge (transport) category
    # One file per Node upgrades group, so the seats that fill them never append to one file (pq-plan73#D42)
    "node-upgrades-ethereum": "NE",
    "node-upgrades-l1": "NL",
    "node-upgrades-pq": "NP",
}



@dataclass(frozen=True)
class NodeUpgradeGroup:
    """One file of `data/node-upgrades/` (pq-plan73#D17, D41): the chains rows it may name and the reference file it cites."""

    reference_file: str  # a key of REFERENCE_PREFIXES (pq-plan73#D42)
    chains: frozenset[str] | None  # None: every chains row that no other group lists


# Group file name -> its group, by row id of data/categories/chains.json (pq-plan73#D41).
NODE_UPGRADE_GROUPS: dict[str, NodeUpgradeGroup] = {
    "ethereum": NodeUpgradeGroup("node-upgrades-ethereum", frozenset({
        "ethereum", "base", "optimism", "arbitrum", "linea", "ink", "scroll", "unichain", "world-chain", "zksync-era",
        "starknet", "aztec", "mantle", "plume", "robinhood-chain"})),
    # The nine rows whose accounts are live or in production today.
    "pq-native": NodeUpgradeGroup("node-upgrades-pq", frozenset({
        "near", "bittensor", "algorand", "qrl", "sui", "quantus", "abelian", "mochimo", "cellframe"})),
    "l1": NodeUpgradeGroup("node-upgrades-l1", None),
}
NODE_UPGRADE_NETWORKS = ("mainnet", "testnet")  # devnet is out of scope (pq-plan73#D41)
# Whether a status's date lies on or before the build day ("past") or after it ("future") (pq-plan73#D17, D43).
NODE_UPGRADE_STATUS_WHEN: dict[str, str] = {"released": "past", "activated": "past", "scheduled": "future"}
NODE_UPGRADES_FROM = "2024-08-13"  # FIPS 203-205 published: the first day in scope (pq-plan73#D41)
NODE_UPGRADE_TEXT_FIELDS = ("client", "version", "enables")
# An entry's `release_ref` names the reference whose page is that version's release, which the Version cell links to.
# It is a reference id and not a URL on purpose: the release is a source like any other, cited in the Sources column
# with its own publication and access dates, so the page holds one copy of the URL and not two. A URL guessed from a
# version string would be wrong often enough to ship a link that only looks checked, so each one is looked up.
#
# What the id has to resolve to is **the release page the data names**, wherever the project publishes it: GitHub for
# most, the project's own documentation or changelog for the rest (D262: the maintainer's call, since where a project
# publishes its release notes is the project's choice). Two shapes are refused. A site's front page is not a release
# page, so the URL needs a path of its own. And a github.com URL has to be one release's own page: there a releases
# index, a tag listing, a commit and a repository root all answer 200, so only the shape tells them apart.
NODE_UPGRADE_GITHUB_RELEASE_PAGE = re.compile(
    r"https://github\.com/[A-Za-z0-9][\w.-]*/[A-Za-z0-9][\w.-]*/releases/tag/[\w.+-]+")

# --- the Bitcoin exposed-keys page (D258) ----------------------------------------------------
#
# Its data file is `data/bitcoin-exposure.json`, read whole rather than row by row: it is one page's dataset and
# not a category, and nothing else on the site reads it.

# The groups of that file whose items may cite a reference or a term; the address rows may not (they are figures).
BITCOIN_EXPOSURE_CITING = ("method", "caveats", "comparison")
# The groups the page cannot be drawn without, with the fields each of their items must carry.
BITCOIN_EXPOSURE_ROWS: dict[str, tuple[str, ...]] = {
    "rules": ("type", "address_form", "when", "exposed"),
    "addresses": ("address", "type", "balance_btc", "spent_outputs", "why"),
    "not_exposed": ("address", "type", "balance_btc", "spent_outputs", "why"),
    "exposed_outside_top100": ("address", "type", "balance_btc", "spent_outputs", "why"),
    "proofs": ("type", "address", "where", "revealed"),
    "p2pk_sample": ("blocks", "coinbases", "p2pk", "unspent", "btc"),
    "comparison": ("source", "source_as_of", "figure", "difference"),
}
# The counts and totals the page prints as its headline figures, each of which the rows must agree with.
BITCOIN_EXPOSURE_TOTALS = ("checked", "checked_btc", "exposed_addresses", "exposed_btc", "exposed_still_holding",
                           "not_exposed_addresses", "not_exposed_btc")
# Why a row is exposed: the two words `render/bitcoin_exposure.py` knows how to print. `not_exposed` rows carry the
# opposite claim and have their own word, because "exposed" and "not exposed" are not the same question (D258).
BITCOIN_EXPOSURE_WHY = ("spent", "taproot")
BITCOIN_EXPOSURE_WHY_NOT_EXPOSED = ("never spent",)
# The groups whose rows must every one be exposed, and so carry a word from BITCOIN_EXPOSURE_WHY. The six addresses
# that have left the hundred largest are among them: they are exposed, and only their rank changed.
BITCOIN_EXPOSURE_EXPOSED_ROWS = ("addresses", "exposed_outside_top100")
# A field no row that carries an address may have. Publishing an address is a statement of fact about the chain;
# publishing a name beside it is an attribution this project cannot support from the chain alone, so the shape of
# the data refuses one rather than leaving it to a reviewer to notice (D258).
BITCOIN_EXPOSURE_NAMES_AN_OWNER = ("owner", "entity", "label", "name", "exchange", "wallet", "attribution", "holder")
BITCOIN_EXPOSURE_ADDRESS_ROWS = ("addresses", "not_exposed", "exposed_outside_top100", "proofs")
BITCOIN_EXPOSURE_BTC_TOLERANCE = 0.5  # the rows are rounded to the cent; the total may differ by less than a bitcoin

# Groups a reader can show on their own above a status table (the person's request, 2026-12-13): a category lists
# the ids it offers in `filters`; membership is computed by the renderer from the data (see render/category.py).
TABLE_FILTERS = ("pq-production", "privacy", "layer2", "pow", "top10")

REFERENCE_KINDS = ("official", "media", "x", "paper", "code", "third-party")
# Labels of a reference's optional alternative links, `also` (v2.1, the person's request 2026-12-11): the main
# url stays the best reference for the reader; these are other legitimate copies.
ALSO_LABELS = ("DOI", "HAL", "arXiv", "Author's copy", "Publisher")
# A rollup's stage in ETHBEAT's (L2BEAT's) Stages Framework and ETHBEAT's wording for it (pq-roadmap-site-v3,
# "Levels + rollup stage column"): a decentralisation stage, never a post-quantum level.
ROLLUP_STAGE_LABELS = {0: "Full training wheels", 1: "Limited training wheels", 2: "No training wheels"}
STAGE_NOTE_PLAIN = "Decentralisation stage, not post-quantum readiness."

# The closed list of algorithm ids (plan §3.6, extended by D20); adding one is a plan change.
ALGORITHM_IDS = (
    "ml-kem", "ml-dsa", "slh-dsa", "fn-dsa", "hqc", "xmss", "lms", "shrincs",
    "hash-based-other", "hash-based-proofs", "lattice-fhe",
    "ecdsa-secp256k1", "ecdsa-p256", "eddsa-ed25519", "schnorr-secp256k1",
    "bls12-381", "bn254", "rsa",
    "sr25519", "bls12-377", "ecdsa-stark-curve",  # pq-roadmap-site#D20
    "redjubjub", "redpallas",  # second review, 2026-12-13: Zcash's shielded spend signatures
    "ecdsa-p384",  # pq-guidance-bridges#D50: the AWS Nitro attestation that registers Base's enclave keys
    "lattice-other",  # D388: Abelian's own lattice signatures, which no standard specifies
)
# Each of these algorithm pages carries at least one "Security research" entry (pq-roadmap-site-v2 §3.2, D9);
# every other algorithm has entries or the date it was searched (`security_searched`).
SECURITY_RESEARCH_REQUIRED = (
    "ml-kem", "ml-dsa", "slh-dsa", "fn-dsa", "hqc", "xmss", "lms", "shrincs",
    "hash-based-other", "hash-based-proofs", "lattice-fhe", "bn254", "bls12-381",
)


@dataclass(frozen=True)
class Level:
    """One status of the legend: shown as a shape and a word beside the colour, never colour alone."""

    word: str
    shape: str
    meaning: str


LEGEND: dict[str, Level] = {
    # pq-roadmap-site-v2#D62: "in production" needs cited proof of use beyond the provider's own announcement.
    "production": Level("In production", "■", "in use, with proof beyond the provider's own announcement"),
    "live": Level("Live (announced)", "●", "available now by the provider's own statement or code; no real use found yet"),
    # Partial split in two (the person's choice, 2026-12-13): is it in real use, or only on a test network?
    "partly-live": Level("Partly live", "◕", "in real use, but limited: optional or experimental, some accounts only, or one part still classical"),
    "testing": Level("Testing", "◐", "usable on a public testnet or devnet, in a pilot, or in released software not yet switched on"),
    "planned": Level("Planned", "◇", "on a roadmap or in a proposal"),
    # pq-roadmap-site-v2#D61: the project's own proof of concept, benchmark, prototype or paper, nothing usable.
    "research": Level("Research", "△", "a proof of concept, benchmark or paper only"),
    "none": Level("None", "✕", "no published plan found"),
    "not-covered": Level("Not covered", "○", "outside the published plan"),
    "na": Level("n/a", "–", "not applicable"),
}


@dataclass(frozen=True)
class Band:
    """A colour band (pq-readability-hw-staking#D6): levels that share one colour, each keeping its shape and word."""

    band_id: str
    name: str
    levels: tuple[str, ...]


LEVEL_BANDS: tuple[Band, ...] = (
    Band("in-use", "In use", ("production", "live", "partly-live")),
    Band("testing", "Testing", ("testing",)),
    Band("planned", "Planned or research", ("planned", "research")),
    Band("no-plan", "No plan", ("none", "not-covered", "na")),
)
assert [level for band in LEVEL_BANDS for level in band.levels] == list(LEGEND)

# A long layer cell gets a `short` line (pq-readability-hw-staking#D2–D4, #D30, #D42).
SHORT_NEEDED_OVER_WORDS = 25
SHORT_MAX_WORDS = 20
ANY_MARKER = re.compile(r"\[\[[^\[\]]*\]\]")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")

# Where a testing cell's post-quantum signatures run (the person's choice, 2026-12-13): the tag shown next to the
# badge. Required on the Blockchains page; allowed on a testing cell only.
TESTING_WHERE: dict[str, str] = {
    "testnet": "testnet",
    "devnet": "devnet",
    "released-off": "released, not enabled",
}
TESTING_WHERE_REQUIRED = frozenset({"chains"})

# How a Blockchains Accounts cell's post-quantum keys are reached when the chain's own default account cannot use
# them (pq-improvement-report#D5, #D25, #D26, #D39): the tag shown after the badge and the `where` tag. `contracts`:
# the default account still signs classically and post-quantum verification is reachable only through a contract the
# holder must deploy or move to, on a chain whose ordinary accounts are not themselves contracts. `backup`: a
# post-quantum key can be registered on chain but cannot sign a spend yet. Allowed at Testing and above only.
ACCOUNTS_VIA: dict[str, str] = {
    "contracts": "contracts only",
    "backup": "backup key only",
}
ACCOUNTS_VIA_CATEGORIES = frozenset({"chains"})
ACCOUNTS_VIA_LAYER = "accounts"
ACCOUNTS_VIA_LEVELS = frozenset({"production", "live", "partly-live", "testing"})

# The cells that carry a `short` line whatever their length (pq-improvement-report#D14, log D455): the Blockchains list
# shows each Accounts and Consensus cell's short line only, so these layers no longer wait for the 25-word threshold
# of pq-readability-hw-staking#D3 (log D147).
SHORT_REQUIRED_LAYERS: dict[str, frozenset[str]] = {"chains": frozenset({"accounts", "consensus"})}

# The key technology of a two-column row (pq-roadmap-site-v3#D41), only as the provider's own source states it.
KEY_TECH_VALUES = ("HSM", "MPC", "both", "TEE", "MPC + TEE", "not disclosed")
# How a key-technology value is shown; TEE added at the person's request (2026-12-12, Privy).
KEY_TECH_LABELS = {"TEE": "TEE (secure enclave)"}
# Vendor-link fields (#D41): an id list linking to rows of one category, only where the row's own source names them.
VENDOR_LINK_CATEGORIES = {"hsm_vendors": "hsm-kms", "mpc_vendors": "mpc-wallets", "enclaves": "enclaves"}

# --- the columns a category shows beside its layers (the maintainer, 2026-12-17) -------------
#
# A layer column holds a level of LEGEND; these two hold a fact about the company instead, so each is a field of
# every row rather than a cell with a badge. A category lists the ones it shows in `extra_columns`, in this order,
# and every one of its rows must then carry that column's field.
#
# `customer-action` exists so that "default" and "opt-in" stop competing with the levels: a leg that a customer has
# to switch on is still live, and the ladder should not have to say both things at once.
# `country` is on the CDN & edge page alone. It is deliberately not on the provider categories, where the maintainer
# had ruled jurisdiction out: transport is where outsourcing and data-residency rules bite, because the traffic of a
# site goes through a third party's network. The page says that the entity serving a given customer may not be the
# one the headquarters names.
EXTRA_COLUMNS: dict[str, str] = {
    "country": "country",
    "customer-action": "customer_action",
}
# The `country` column's optional second line, shown under the country: what a reader needs before reading that
# country as the jurisdiction, such as the parent company and the country it answers to.
COUNTRY_NOTE_FIELD = "country_note"
# What a customer must do to get the post-quantum key exchange the row's layers describe. Three values, no more: a
# row whose legs differ puts the difference in `note`, which is what keeps the column readable at a glance.
CUSTOMER_ACTION_VALUES = ("default", "opt-in", "not available")

# Structured `uses` of a provider row (pq-roadmap-site-v3#D53): what a post-quantum algorithm is used for, from a
# fixed vocabulary, each item with its own references. `other: <word>` is the one open value.
USE_PURPOSES = (
    "transaction signing", "key exchange / transport", "data or backup encryption", "key wrapping or storage",
    "firmware or code signing", "attestation", "key generation in an HSM", "purpose not stated",
)
USE_OTHER = re.compile(r"^other: \S.*$")
# A provider's key exchange on its own connections belongs in its `transport` cell (pq-provider-split-paths#D5).
TRANSPORT_LAYER = "transport"
TRANSPORT_USE_PURPOSE = "key exchange / transport"
USE_STATUSES = ("production", "live", "partly-live", "testing", "planned", "research")
# The scheme of a use whose source names no algorithm (Taurus's quantum-safe backups, for example).
USE_SCHEME_NOT_NAMED = "not named"

# A cell at one of these levels must cite at least one reference.
LEVELS_NEEDING_REFS = frozenset({"production", "live", "partly-live", "testing", "planned", "research"})

# A standard marker `[[std:<id>]]` links a standard and is never a reference (pq-roadmap-site-v2#D7).
# `[[std:<id>|title]]` asks for the document's own title after its number, quoted (#D237); nothing else may
# follow the pipe, so a hand-typed title can never reach a page in the data's name.
STD_MARKER = re.compile(r"\[\[std:([a-z0-9-]+)(?:\|title)?\]\]")
STD_TITLE_SUFFIX = "|title]]"  # how a marker that asks for the title ends
# Where a standard marker begins. The renderer replaces what it matches and leaves everything else as text, so a
# marker it cannot read is printed to the page as its own source instead of failing: every one of these must
# begin a marker STD_MARKER matches, and `_check_standard_markers` is what holds that (#D237).
STD_MARKER_START = "[[std:"
MARKER_SNIPPET = 40  # how much of a spoilt marker an error quotes back
REF_MARKER = re.compile(r"\[\[(?!std:|fig:)([^\[\]|]+)\]\]")
# A figure marker `[[fig:<diagram id>]]` places a diagram of `data/diagrams.json` in a lesson (v3.1 diagrams).
FIG_MARKER = re.compile(r"\[\[fig:([a-z0-9-]+)\]\]")


def asks_for_title(marker: str) -> bool:
    """Whether a matched standard marker asks for the standard's own title (`[[std:<id>|title]]`)."""
    return marker.endswith(STD_TITLE_SUFFIX)
# The diagrams' SVG files, copied into the site with the rest of `static/` (served under `diagrams/`).
DIAGRAM_DIR = Path(__file__).resolve().parents[1] / "static" / "diagrams"
DIAGRAM_SLOTS = ("summary", "intro", "marker")  # plus "entry:<entry id>" on a category page
SVG_SIZE = re.compile(r'<svg\b[^>]*\bviewBox="0 0 (\d+) (\d+)"')
# A figure states every fact twice: once in the drawing and once in the text description beside it. Until D424
# nothing compared the two, because the drawing is an image -- `--check` read the data and not the picture, and a
# search of `data/` for a wrong figure found nothing, since the number was rendered into the SVG.
SVG_TEXT_NODE = re.compile(r"<text\b[^>]*>(.*?)</text>", re.DOTALL)
# A magnitude a drawing states: a number standing as its own word. Every number welded into an identifier is
# excluded by construction, with no list to maintain -- ML-DSA-44, secp256k1, 0x02, v0.11.11, P-256, 3-of-5,
# SHA2-256, X25519 and NU6.3 all have a letter, a dot or a hyphen against the digits.
DRAWN_NUMBER = re.compile(r"(?<![A-Za-z0-9.\-#x])(\d[\d,]*(?:\.\d+)?)(?![A-Za-z0-9.\-])")
# The same read in prose, and read permissively: a number inside a hyphenated adjective counts, so a description
# saying "a 40-byte public key" satisfies a drawing saying "40 B".
STATED_NUMBER = re.compile(r"(?<![A-Za-z0-9.])(\d[\d,]*(?:\.\d+)?)")
# Under this, a number is a small cardinal that prose writes as a word -- "four validators", "two years later".
# Pinning those would be nearly free and so nearly meaningless: see D424 on why the number-word mapping was
# rejected after 2 of its 5 pins turned out to be coincidence.
SMALLEST_DRAWN_MAGNITUDE = 13
STANDARD_ID = re.compile(
    r"^(fips-\d+(-\d+)?|sp-800-\d+[a-z0-9]*|ir-\d+|rfc-\d+|draft-[a-z0-9-]+|eip-\d+|erc-\d+|bip-\d+"
    r"|simd-\d{4}|cip-\d+|cps-\d{4}|tip-\d+|nep-\d+|cap-\d{4}|aip-\d+"
    # The W3C WebAuthn level and the FIDO Alliance CTAP version the Passkey authenticators page cites (D442).
    r"|webauthn-\d+|ctap-\d+-\d+"
    # NIST's additional-signatures selection process, not a standard: the strip cites it for HAWK (pq-plan73#D56).
    r"|nist-pqc-additional-signatures)$"
)
FAMILY_GROUPS = ("post-quantum", "classical")
# The kinds of source a row of `data/quantum.json` carries (pq-roadmap-site-v3 §4, D34).
QUANTUM_KINDS = ("paper", "vendor", "vendor paper", "media", "official", "university", "target")
QUANTUM_TARGETS = ("RSA-2048", "ECC-256")
QUANTUM_CURVE_TARGET = "ECC-256"  # the target a needed progress figure is for (pq-plan73#D39)
QUANTUM_PROGRESS_KINDS = ("demonstrated", "needed")  # pq-plan73#D39
QUANTUM_PHYSICAL_MODELS = ("yes", "logical only")  # whether an estimate models the physical layer (pq-plan73#D23)
SECURITY_KINDS = ("paper", "blog", "news", "advisory", "standard")
ISO_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")
FULL_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TERM_MARKER = re.compile(r"\{\{([a-z0-9-]+)(?:\|([^{}]*))?\}\}")
SEARCHED_SUFFIX = re.compile(r"\(searched \d{4}-\d{2}-\d{2}\)\s*$")
# Typed market figures are refused: the rank is derived, never typed; no price, market cap or volume (D5).
# A row's own channels (N5, "verified only, per row"): an X handle from the x-twitter account graph, and the blog it
# already cites; text links only, no logos (#D46).
CHANNEL_KEYS = ("x", "blog", "x_none")
X_HANDLE = re.compile(r"^@[A-Za-z0-9_]{1,15}$")
# `x_none` says the project's own properties were read on this date and carried no X account, so that a row with no
# handle is not read as one nobody checked (#D226). It never sits beside `x`, and nothing renders it.
X_NONE_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MARKET_FIELD = re.compile(r"(^|_)(price|market|volume|rank)", re.IGNORECASE)
LESSON_FILE = re.compile(r"^(\d+)-([a-z0-9-]+)\.html$")
LESSON_TITLE = re.compile(r"<h1[^>]*>(.*?)</h1>", re.IGNORECASE | re.DOTALL)
HTML_TAG = re.compile(r"<[^>]+>")
# The assumptions page (pq-roadmap-site-v3#D29, §4): one row per classical algorithm, each cell cited or a dated "none".
ASSUMPTION_CELLS = ("rests_on", "designed", "classical", "pitfall", "quantum", "exposes")
# Signature sizes (pq-roadmap-site-v3#D37, §4): a NIST category, or a classical level as its source states it.
SIGNATURE_CATEGORIES = (1, 2, 3, 5)
CLASSICAL_LEVEL = re.compile(r"^(about )?\d+ bits$")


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


@dataclass(frozen=True)
class MarketRank:
    """Market-cap ranks of the chains, derived from the rank file written by
    `python3 -I ~/.claude/skills/crypto-market-data/scripts/cmc_rank.py <listings> --chains data/categories/chains.json`
    (pq-roadmap-site-v2#D5).

    Only the rank reaches the pages: no price, market cap or volume is ever read.
    """

    source: str
    as_of: str
    by_entry: dict[str, int]  # chain entry id -> its market-cap rank
    where: str = ""  # the file it was read from, so a problem can name it


@dataclass
class BitcoinPrice:
    """One bitcoin price, for the dollar values beside the balances on the Bitcoin exposed-keys page (D258).

    Stored outside the repository, like the rank file and for the same reason: CoinMarketCap's commercial terms
    allow the Content to be stored only "temporarily ... in order to make the Content available via Your Product"
    and distributed "only as part of Your Product but not on a standalone basis" (read 2026-12-22). A price
    committed to a public repository would be neither temporary nor part of the product, so #D5's storage rule is
    reused here. What #D5 is *not* extended to is its display clause: the ranking alone is shown on the chains
    table, while this page shows a figure derived from the price, which the maintainer decided separately.

    One price, not one per row: rows re-read at different moments would drift apart while looking equally
    authoritative. Every dollar figure on the page is a balance times this number, and the page says so.
    """

    source: str
    price_usd: float
    fetched_at: str  # the instant it was read, to the minute; a date alone does not date a price
    where: str = ""  # the file it was read from, so a problem can name it


@dataclass
class Site:
    categories: dict[str, dict]
    refs: dict[str, dict]
    terms: dict[str, dict]
    algorithms: dict[str, dict]
    timeline: list[dict]
    guidance: list[dict]
    gaps: list[dict]
    lessons: list[dict]  # {"slug", "title", "order", "html"}, sorted by order
    snapshot: str  # the newest `as_of` of the category data, "" when there is none
    ref_files: dict[str, str] = field(default_factory=dict)  # reference id -> its reference file name
    standards: dict[str, dict] = field(default_factory=dict)  # standard id -> {id, name, url, body}
    families: list[dict] = field(default_factory=list)  # {id, name, group, description}, in display order
    market_rank: MarketRank | None = None  # None when no rank file is in place: the site builds unranked
    # None when no price file is in place: the Bitcoin exposed-keys page then shows no dollar column (D258)
    bitcoin_price: BitcoinPrice | None = None
    quantum: dict = field(default_factory=dict)  # data/quantum.json (pq-roadmap-site-v3#D34); {} when missing
    assumptions: dict = field(default_factory=dict)  # {as_of, intro, note, rows}, pq-roadmap-site-v3#D29
    diagrams: dict[str, dict] = field(default_factory=dict)  # data/diagrams.json by id (v3.1 diagrams)
    # data/standards-timeline.json, the dated standards milestones (pq-readability-nav#D21); [] when the file is absent
    standards_timeline: list[dict] = field(default_factory=list)
    # data/node-upgrades/<group>.json by group file name (pq-plan73#D17); a group without its file is absent
    node_upgrades: dict[str, list] = field(default_factory=dict)
    # data/bitcoin-exposure.json, the Bitcoin exposed-keys page's own data (D258); {} when the file is absent
    bitcoin_exposure: dict = field(default_factory=dict)
    # data/chain-pages/<id>.json by chains row id (D381): the dedicated pages' own prose, and nothing else
    chain_pages: dict[str, dict] = field(default_factory=dict)
    load_problems: list[Problem] = field(default_factory=list, repr=False)

    def validate(self) -> list[Problem]:
        problems = list(self.load_problems)
        problems += _check_reference_entries(self)
        problems += check_category_sections(CATEGORY_SECTIONS, CATEGORY_TITLES)
        problems += _check_categories(self)
        problems += _check_gap_texts(self)
        problems += _check_timeline(self)
        problems += _check_citations(self)
        problems += _check_algorithms(self)
        problems += _check_standards(self)
        problems += _check_standards_timeline(self)
        problems += _check_families(self)
        problems += _check_terms(self)
        problems += _check_quantum(self)
        problems += _check_node_upgrades(self)
        problems += _check_bitcoin_exposure(self)
        problems += _check_chain_pages(self)
        problems += _check_bitcoin_price(self)
        problems += _check_market_rank_age(self)
        problems += _check_assumptions(self)
        problems += _check_signature_sizes(self)
        problems += _check_kem_sizes(self)
        problems += _check_diagrams(self)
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

    def node_upgrades_newest_first(self) -> list[dict]:
        """Every Node upgrades entry of every group, by date, newest first (a partial date by its period's end,
        pq-plan73#D51); entries of one date by chain, client and version."""
        entries = [entry for group in self.node_upgrades.values() for entry in group if isinstance(entry, dict)]
        entries.sort(key=lambda entry: (str(entry.get("chain", "")), str(entry.get("client", "")), str(entry.get("version", ""))))
        return sorted(entries, key=lambda entry: _sortable_period_end(entry.get("date")), reverse=True)

    def node_upgrade_counts(self) -> dict[str, int]:
        """Chains row id -> how many Node upgrades entries name it; a row with none is absent."""
        counts: dict[str, int] = {}
        for entry in self.node_upgrades_newest_first():
            chain = entry.get("chain")
            if isinstance(chain, str):
                counts[chain] = counts.get(chain, 0) + 1
        return counts

    def market_cap_rank(self, entry: dict) -> int | None:
        """A chain entry's market-cap rank, or None when unranked (no rank file, no `cmc_id`, or not in the file)."""
        return self.market_rank.by_entry.get(entry.get("id", "")) if self.market_rank else None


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


DEFAULT_RANK_FILE = Path.home() / ".cache" / "pq-roadmap" / "market-rank.json"
DEFAULT_PRICE_FILE = Path.home() / ".cache" / "pq-roadmap" / "bitcoin-price.json"


def load(data_dir: Path, content_dir: Path, rank_file: Path | None = None,
         price_file: Path | None = None) -> Site:
    """Load the site; `rank_file` defaults to `~/.cache/pq-roadmap/market-rank.json`, outside the repository (#D5)."""
    reader = _JsonReader(Path(data_dir))
    categories = _load_categories(reader)
    refs, ref_files = _load_references(reader)
    lessons, lesson_problems = _load_lessons(Path(content_dir) / "learn")
    market_rank, rank_problems = _load_market_rank(categories.get("chains"), Path(rank_file or DEFAULT_RANK_FILE))
    bitcoin_price, price_problems = _load_bitcoin_price(Path(price_file or DEFAULT_PRICE_FILE))
    site = Site(
        categories=categories,
        refs=refs,
        terms=_by_id(reader.read("terms.json", list) or [], "terms.json", reader.problems),
        algorithms=_by_id(reader.read("algorithms.json", list) or [], "algorithms.json", reader.problems),
        timeline=reader.read("timeline.json", list) or [],
        guidance=reader.read("guidance.json", list) or [],
        gaps=_fill_counts(reader.read("gaps.json", list) or [], categories),
        lessons=lessons,
        snapshot=_newest_as_of(categories),
        ref_files=ref_files,
        standards=_by_id(reader.read("standards.json", list, missing_is=None) or [], "standards.json", reader.problems),
        families=reader.read("families.json", list) or [],
        market_rank=market_rank,
        quantum=reader.read("quantum.json", dict, missing_is=None) or {},
        assumptions=reader.read("assumptions.json", dict) or {},
        diagrams=_by_id(reader.read("diagrams.json", list, missing_is=None) or [], "diagrams.json", reader.problems),
        standards_timeline=reader.read("standards-timeline.json", list, missing_is=None) or [],
        node_upgrades=_load_node_upgrades(reader),
        bitcoin_exposure=reader.read("bitcoin-exposure.json", dict, missing_is=None) or {},
        bitcoin_price=bitcoin_price,
        chain_pages=_load_chain_pages(reader),
    )
    site.load_problems = reader.problems + lesson_problems + rank_problems + price_problems
    return site


# Counts written into a gap's text at build time, so they follow the data (v3 D39): `{chains}` is the number of
# chain rows, `{accounts_before_consensus}` the chains whose accounts layer is in production, live, partly live or testing
# while consensus is planned, research, none, not covered or n/a; `{transport_shipped}` the chains whose TLS transport
# layer is in use, which on an optional column means the chains that have shipped a post-quantum key exchange rather
# than proposed one (D334). A gap that typed either number would go stale as the column fills.
ACCOUNTS_AHEAD = frozenset({"production", "live", "partly-live", "testing"})
CONSENSUS_BEHIND = frozenset({"planned", "research", "none", "not-covered", "na"})
TRANSPORT_IN_USE = frozenset({"production", "live", "partly-live"})


def gap_counts(categories: dict) -> dict[str, int]:
    chains = (categories.get("chains") or {}).get("entries", [])
    ahead = [
        entry for entry in chains
        if (entry.get("layers") or {}).get("accounts", {}).get("level") in ACCOUNTS_AHEAD
        and (entry.get("layers") or {}).get("consensus", {}).get("level") in CONSENSUS_BEHIND
    ]
    shipped = [
        entry for entry in chains
        if ((entry.get("layers") or {}).get(TRANSPORT_LAYER) or {}).get("level") in TRANSPORT_IN_USE
    ]
    return {"chains": len(chains), "accounts_before_consensus": len(ahead), "transport_shipped": len(shipped)}


def _fill_counts(gaps: list, categories: dict) -> list:
    counts = gap_counts(categories)
    filled = []
    for gap in gaps:
        if isinstance(gap, dict) and gap.get("counts"):
            gap = {**gap, "text": _fill_prose(gap.get("text", ""), counts)}
        filled.append(gap)
    return filled


def _fill_prose(value: str | list, counts: dict) -> str | list:
    """A gap's `text`, a string or a prose list (pq-guidance-bridges#D57), with each `{name}` replaced by its count."""
    if isinstance(value, list):
        return [_fill_prose(block, counts) for block in value]
    for name, count in counts.items():
        value = value.replace("{" + name + "}", str(count))
    return value


def _load_market_rank(chains: dict | None, rank_file: Path) -> tuple[MarketRank | None, list[Problem]]:
    """Ranks for the chains that carry a `cmc_id`; a chain with one that the file lacks stops the build (#D5)."""
    with_cmc_id = [entry for entry in (chains or {}).get("entries", []) if entry.get("cmc_id") is not None]
    where = str(rank_file)
    if not rank_file.is_file():
        missing = [error(f"categories/chains.json#{entry.get('id', '?')}", f"has cmc_id but the rank file {where} is missing")
                   for entry in with_cmc_id]
        return None, missing
    try:
        content = json.loads(rank_file.read_text(encoding="utf-8"))
        source, as_of, ranks = content["source"], content["as_of"], content["ranks"]
        ranks = {str(cmc_id): int(rank) for cmc_id, rank in ranks.items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return None, [error(where, f"not a rank file {{source, as_of, ranks}}: {exc}")]
    problems, by_entry = [], {}
    for entry in with_cmc_id:
        rank = ranks.get(str(entry["cmc_id"]))
        if rank is None:
            problems.append(error(f"categories/chains.json#{entry.get('id', '?')}", f"cmc_id {entry['cmc_id']} has no rank in {where}"))
        else:
            by_entry[entry.get("id", "")] = rank
    # A file that ranks none of the chains leaves the site unranked: no Rank column, no attribution line.
    return (MarketRank(str(source), str(as_of), by_entry, where) if by_entry else None), problems


def _load_bitcoin_price(price_file: Path) -> tuple[BitcoinPrice | None, list[Problem]]:
    """The one bitcoin price, or None when the file is absent.

    A missing file is **not** an error: the page drops its dollar column and still builds, as the site builds
    unranked without the rank file. That is the path a future build will actually take, since the file lives
    outside the repository and nothing checks it out. A file that is present but malformed *is* an error — a
    half-read price would put a wrong number beside every balance.
    """
    if not price_file.is_file():
        # Not an error, and the page still builds with no dollar column: a fresh clone has no price file and must
        # build. But the silence was wrong. Rebuilding without it strips every dollar figure and the attribution
        # from a committed page while the build reports success, so it says that is what happened.
        return None, [warning(str(price_file), "no bitcoin price file, so bitcoin-exposure.html is built with no "
                                               "dollar column. A keyed CoinMarketCap call writes this file; this is "
                                               "a normal state for a fresh checkout, not a fault")]
    where = str(price_file)
    try:
        content = json.loads(price_file.read_text(encoding="utf-8"))
        source, price, fetched_at = content["source"], float(content["price_usd"]), str(content["fetched_at"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        return None, [error(where, f"not a price file {{source, price_usd, fetched_at}}: {exc}")]
    if not price > 0:
        return None, [error(where, f"price_usd must be above zero, not {price!r}")]
    if not fetched_at:
        return None, [error(where, "fetched_at is empty; a dollar figure has to carry the instant it was priced")]
    return BitcoinPrice(str(source), price, fetched_at, where), []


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


def _load_node_upgrades(reader: _JsonReader) -> dict[str, list]:
    """Each `data/node-upgrades/<group>.json` there is; a file named for no group of NODE_UPGRADE_GROUPS is an error."""
    folder = reader.data_dir / "node-upgrades"
    found = sorted(path.stem for path in folder.glob("*.json")) if folder.is_dir() else []
    for stem in found:
        if stem not in NODE_UPGRADE_GROUPS:
            reader.problems.append(error(f"node-upgrades/{stem}.json", f"no such group; the groups are {', '.join(NODE_UPGRADE_GROUPS)}"))
    by_group = {}
    for group in NODE_UPGRADE_GROUPS:
        entries = reader.read(f"node-upgrades/{group}.json", list, missing_is=None) if group in found else None
        if entries is not None:
            by_group[group] = entries
    return by_group


def _load_chain_pages(reader: _JsonReader) -> dict[str, dict]:
    """Each `data/chain-pages/<id>.json` of CHAIN_PAGES (D381); a file named for no such page is an error, because a
    prose file nobody renders is prose nobody reads."""
    folder = reader.data_dir / "chain-pages"
    found = sorted(path.stem for path in folder.glob("*.json")) if folder.is_dir() else []
    for stem in found:
        if stem not in CHAIN_PAGES:
            reader.problems.append(error(f"chain-pages/{stem}.json", f"no dedicated page for the chain {stem!r}; the "
                                                                     f"pages are {', '.join(CHAIN_PAGES)}"))
    by_chain = {}
    for chain_id in CHAIN_PAGES:
        # Silent when the file is absent, as the other page datasets are: a fixture data folder holds none of them
        # and must still load without errors. The missing file is reported by `_check_chain_pages`, which can see
        # whether the chain has a row at all and so whether the page will really be built.
        content = reader.read(f"chain-pages/{chain_id}.json", dict, missing_is=None)
        if content is not None:
            by_chain[chain_id] = content
    return by_chain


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
        problems += _check_also(ref, where)
        url = ref.get("url")
        if url in first_file_of_url and first_file_of_url[url] != file_name:
            problems.append(warning(where, f"same URL as an entry of references/{first_file_of_url[url]}.json"))
        first_file_of_url.setdefault(url, file_name)
    return problems


def _check_also(ref: dict, where: str) -> list[Problem]:
    """A reference's optional `also` list: https links with a known label, none repeating the main url."""
    also = ref.get("also")
    if also is None:
        return []
    if not isinstance(also, list):
        return [error(where, "also is not a list")]
    problems = []
    for item in also:
        if not isinstance(item, dict):
            problems.append(error(where, "an also item is not an object"))
            continue
        url = item.get("url")
        if not (isinstance(url, str) and urlsplit(url).scheme == "https" and urlsplit(url).netloc):
            problems.append(error(where, f"also URL is not an https URL: {url!r}"))
        elif url == ref.get("url"):
            problems.append(error(where, f"also URL repeats the main url: {url!r}"))
        if item.get("label") not in ALSO_LABELS:
            problems.append(error(where, f"also label {item.get('label')!r} is not one of {', '.join(ALSO_LABELS)}"))
    return problems


def check_category_sections(sections: tuple[tuple[str, str, tuple[str, ...]], ...],
                            categories: dict[str, str]) -> list[Problem]:
    """Each category in exactly one section, and no section naming an unknown category (pq-readability-nav#D6):
    a category in no section would vanish from the Categories menu."""
    where = "sitedata.CATEGORY_SECTIONS"
    listed = [category for _, _, members in sections for category in members]
    problems = [error(where, f"category {category!r} is in {listed.count(category)} sections; each category is in exactly one")
                for category in categories if listed.count(category) != 1]
    problems += [error(where, f"section lists {category!r}, which is not a category of CATEGORY_TITLES")
                 for category in dict.fromkeys(listed) if category not in categories]
    return problems


# The header menu's one-line description of a category (pq-plan73#D62, #D82). It is written by hand, in plain
# words, because the build cannot shorten an intro reliably: the first sentences ran 7 to 30 words and several did
# not describe the page (menu-library-test.md, finding F2).
NAV_LINE_MAX_WORDS = 16


def _check_nav_line(category: dict, where: str) -> list[Problem]:
    """Every category needs a `nav_line`: one plain sentence, no marker, of about 12 words. The menu shows it as
    text beside the link, so a `[[…]]` or `{{…}}` marker would be read out as written, and a long one fills a
    phone screen (pq-plan73#D82)."""
    nav_line = category.get("nav_line")
    if not isinstance(nav_line, str) or not nav_line.strip():
        return [error(where, "nav_line is missing or is not a non-empty string (the header menu shows one per category)")]
    problems = []
    if ANY_MARKER.search(nav_line) or TERM_MARKER.search(nav_line):
        problems.append(error(where, "nav_line holds a [[…]] or {{…}} marker; the menu shows it as plain text"))
    words = len(nav_line.split())
    if words > NAV_LINE_MAX_WORDS:
        problems.append(error(where, f"nav_line has {words} words (at most {NAV_LINE_MAX_WORDS}; about 12 reads best in the menu)"))
    return problems


def _check_categories(site: Site) -> list[Problem]:
    problems = []
    for category_id, category in site.categories.items():
        where = f"categories/{category_id}.json"
        if category.get("id") != category_id:
            problems.append(error(where, f"id {category.get('id')!r} does not match the file name"))
        if not category.get("as_of"):
            problems.append(error(where, "category without as_of"))
        problems += _check_nav_line(category, where)
        layers = category.get("layers") or []
        if not layers:
            problems.append(error(where, "category without layers"))
        if not _is_intro(category.get("intro", "")):
            problems.append(error(where, "intro is neither a string nor a non-empty list of strings"))
        optional_problems, optional_layers = _check_optional_layers(category, where)
        problems += optional_problems
        seen_ids: set[str] = set()
        for entry in category.get("entries", []):
            entry_where = f"{where}#{entry.get('id', '?')}"
            if entry.get("id") in seen_ids:
                problems.append(error(entry_where, "entry id repeated in this category"))
            seen_ids.add(entry.get("id"))
            problems += _check_entry(entry, layers, entry_where, site, optional_layers)
            problems += _check_ready(entry, category_id, entry_where)
        problems += _check_see_also(category.get("see_also"), where, site)
        problems += _check_rollup_stages(category, where)
        problems += _check_extra_columns(category, where)
        for filter_id in category.get("filters", []):
            if filter_id not in TABLE_FILTERS:
                problems.append(error(where, f"filter {filter_id!r} is not one of {', '.join(TABLE_FILTERS)}"))
    return problems


# Levels that state an absence, which an optional layer never carries: the cell is written where a project has
# published something, so "no published plan found" there would be a claim nobody searched for.
ABSENCE_LEVELS = frozenset({"none", "not-covered", "na"})


def _check_optional_layers(category: dict, where: str) -> tuple[list[Problem], frozenset[str]]:
    """A category's optional `optional_layers`: layers of its own whose cell is written only where a project has
    published something, so a row without that cell is not a gap and gets no warning.

    The column still exists, and a row with no cell shows "not recorded", which claims nothing. What such a column
    must never hold is an absence: `none`, `not covered` or `n/a` in a layer nobody researched row by row would be a
    claim that has to be re-searched to stay true, and it is exactly the claim an empty cell avoids making. So an
    absence level in an optional layer is an error, and the fix is to leave the cell out.
    """
    shown = category.get("optional_layers")
    if shown is None:
        return [], frozenset()
    layers = category.get("layers") or []
    if not isinstance(shown, list) or not all(isinstance(layer, str) for layer in shown):
        return [error(where, "optional_layers is not a list of layer names")], frozenset()
    problems = [error(where, f"optional_layers {layer!r} is not one of the category's layers")
                for layer in shown if layer not in layers]
    optional = frozenset(layer for layer in shown if layer in layers)
    for entry in category.get("entries", []):
        for layer in optional:
            level = ((entry.get("layers") or {}).get(layer) or {}).get("level")
            if level in ABSENCE_LEVELS:
                problems.append(error(
                    f"{where}#{entry.get('id', '?')}",
                    f"layer {layer!r} is optional and holds {level!r}: leave the cell out instead of claiming an absence",
                ))
    return problems, optional


def _check_extra_columns(category: dict, where: str) -> list[Problem]:
    """A category's optional `extra_columns`: the company columns of `EXTRA_COLUMNS` it shows, and the field each of
    them needs on every row. A column with a row that has no field would print "not recorded" in a column the reader
    cannot tell apart from a level, so an empty one is an error and not a warning.

    A row outside such a category may not carry the fields either: a `country` nobody shows is a fact the page never
    states and no reviewer ever reads, and the maintainer ruled jurisdiction out of the provider categories.
    """
    shown = category.get("extra_columns", [])
    if not isinstance(shown, list):
        return [error(where, f"extra_columns is not a list of {', '.join(EXTRA_COLUMNS)}")]
    problems = [error(where, f"extra_columns {column!r} is not one of {', '.join(EXTRA_COLUMNS)}")
                for column in shown if column not in EXTRA_COLUMNS]
    for entry in category.get("entries", []):
        entry_where = f"{where}#{entry.get('id', '?')}"
        for column, field in EXTRA_COLUMNS.items():
            if column in shown:
                problems += _check_extra_column_field(entry.get(field), column, entry_where)
            elif field in entry:
                problems.append(error(entry_where, f"{field} on a category whose extra_columns does not show {column!r}"))
        if COUNTRY_NOTE_FIELD in entry and "country" not in shown:
            problems.append(error(entry_where, f"{COUNTRY_NOTE_FIELD} without the country column"))
        if COUNTRY_NOTE_FIELD in entry and not (isinstance(entry[COUNTRY_NOTE_FIELD], str) and entry[COUNTRY_NOTE_FIELD].strip()):
            problems.append(error(entry_where, f"{COUNTRY_NOTE_FIELD} is empty; leave it out instead"))
    return problems


def _check_extra_column_field(value: object, column: str, where: str) -> list[Problem]:
    if column == "country":
        if not (isinstance(value, str) and value.strip()):
            return [error(where, f"country is missing or is not a country name: {value!r}")]
        return []
    if not isinstance(value, dict):
        return [error(where, "customer_action is not an object {value, note}")]
    problems = []
    if value.get("value") not in CUSTOMER_ACTION_VALUES:
        problems.append(error(where, f"customer_action value {value.get('value')!r} is not one of "
                                     f"{', '.join(CUSTOMER_ACTION_VALUES)}"))
    if "note" in value and not (isinstance(value["note"], str) and value["note"].strip()):
        problems.append(error(where, "customer_action note is empty; leave it out instead"))
    problems += [error(where, f"customer_action key {key!r} is not value, note or refs")
                 for key in value if key not in ("value", "note", "refs")]
    return problems


def _check_rollup_stages(category: dict, where: str) -> list[Problem]:
    """`rollup_stage` on every row and a `stage_note` saying it is no PQ level, or neither (see README)."""
    entries = category.get("entries", [])
    note = category.get("stage_note")
    if note is None and not any("rollup_stage" in entry for entry in entries):
        return []
    problems = []
    if not (isinstance(note, dict) and is_prose(note.get("text")) and STAGE_NOTE_PLAIN in plain_join(note["text"]) and note.get("refs")):
        problems.append(error(where, f"stage_note needs a text containing {STAGE_NOTE_PLAIN!r} and refs"))
    for entry in entries:
        entry_where = f"{where}#{entry.get('id', '?')}"
        stage = entry.get("rollup_stage")
        if not isinstance(stage, dict):
            problems.append(error(entry_where, "rollup_stage missing: give a stage or {\"not_listed\": date}"))
        elif "not_listed" in stage:
            if set(stage) != {"not_listed"} or not (isinstance(stage["not_listed"], str) and FULL_ISO_DATE.match(stage["not_listed"])):
                problems.append(error(entry_where, "rollup_stage {\"not_listed\": YYYY-MM-DD} takes nothing else"))
        else:
            number = stage.get("stage")
            if number not in ROLLUP_STAGE_LABELS or isinstance(number, bool):
                problems.append(error(entry_where, f"rollup_stage stage {number!r} is not 0, 1 or 2"))
            elif stage.get("label") != ROLLUP_STAGE_LABELS[number]:
                problems.append(error(entry_where, f"rollup_stage label for Stage {number} is {ROLLUP_STAGE_LABELS[number]!r}"))
            if not (isinstance(stage.get("project"), str) and stage["project"]):
                problems.append(error(entry_where, "rollup_stage without the project name the source lists"))
            if not (isinstance(stage.get("as_of"), str) and FULL_ISO_DATE.match(stage["as_of"])):
                problems.append(error(entry_where, "rollup_stage as_of is not YYYY-MM-DD"))
            if not stage.get("refs"):
                problems.append(error(entry_where, "rollup_stage must cite a reference"))
    return problems


def _check_see_also(see_also: object, where: str, site: Site) -> list[Problem]:
    """A category's optional `see_also` {text, links: [{category, entry}]}: each link names a row of another category
    (pq-roadmap-site-v3#D31: the privacy chains stay in chains.json and are linked, not repeated)."""
    if see_also is None:
        return []
    if not isinstance(see_also, dict) or not isinstance(see_also.get("links"), list) or not see_also["links"]:
        return [error(where, "see_also is not an object with a non-empty links list")]
    problems = []
    for link in see_also["links"]:
        target = site.categories.get(link.get("category")) if isinstance(link, dict) else None
        entry_ids = {entry.get("id") for entry in (target or {}).get("entries", [])}
        if target is None or link.get("entry") not in entry_ids:
            problems.append(error(where, f"see_also link {link!r} does not name a row of a category"))
    return problems


def _check_entry(entry: dict, layers: list[str], where: str, site: Site,
                 optional_layers: frozenset[str] = frozenset()) -> list[Problem]:
    problems = []
    if not entry.get("id") or not entry.get("name"):
        problems.append(error(where, "entry without an id or a name"))
    if not entry.get("as_of"):
        problems.append(error(where, "entry without as_of"))
    if entry.get("url") and not _is_web_url(entry["url"]):
        problems.append(error(where, f"url is not an http(s) URL: {entry['url']!r}"))
    problems += [error(where, f"market field {key!r}: only the rank is shown, derived from the rank file (D5)")
                 for key in entry if MARKET_FIELD.search(key)]
    if "cmc_id" in entry and (not isinstance(entry["cmc_id"], int) or isinstance(entry["cmc_id"], bool)):
        problems.append(error(where, f"cmc_id must be CoinMarketCap's numeric id: {entry['cmc_id']!r}"))
    for layer, cell in (entry.get("layers") or {}).items():
        if layer not in layers:
            problems.append(warning(where, f"layer {layer!r} is not one of the category's layers; not shown"))
        problems += _check_cell(cell, f"{where} layer {layer}", site.standards)
        problems += _check_testing_where(cell, f"{where} layer {layer}", where.split("/")[-1].split(".json")[0])
        problems += _check_accounts_via(cell, f"{where} layer {layer}", where.split("/")[-1].split(".json")[0], layer)
        problems += _check_short_required(cell, f"{where} layer {layer}", where.split("/")[-1].split(".json")[0], layer)
    for layer in layers:
        # An optional layer is recorded where a project has published something, so a row without its cell is not a
        # gap and gets no warning: an unfilled cell shows "not recorded", which claims nothing.
        if layer not in (entry.get("layers") or {}) and layer not in optional_layers:
            problems.append(warning(where, f"no cell for layer {layer!r}"))
    problems += _check_milestone_words(entry.get("milestone"), where, site.standards)
    problems += _check_channels(entry, where)
    problems += _check_algorithm_ids(entry, where, site)
    if "key_tech" in entry and entry["key_tech"] not in KEY_TECH_VALUES:
        problems.append(error(where, f"key_tech {entry['key_tech']!r} is not one of {', '.join(KEY_TECH_VALUES)}"))
    problems += _check_vendor_links(entry, where, site)
    problems += _check_uses(entry, where, site)
    if TRANSPORT_LAYER in layers:
        problems += _check_transport_use(entry, where)
    problems += _check_path(entry, layers, where)
    problems += _check_legacy_keys(entry, where, site)
    for item in entry.get("see_also", []):
        # The same organisation's row on another page (#D45); a link that leads nowhere is an error.
        target = site.categories.get(item.get("category", "")) if isinstance(item, dict) else None
        if target is None or item.get("id") not in {row.get("id") for row in target.get("entries", [])}:
            problems.append(error(where, f"see_also {item!r} is not a row of a loaded category"))
    return problems


# pq-provider-split-paths#D15 put an upgrade path on chain rows only; D293 (2026-12-22) adds software wallets,
# where the steps a holder must take are the page's practical point. Every other category still rejects one.
PATH_CATEGORIES = frozenset({"chains", "software-wallets"})
PATH_OTHER_LAYER = "other"  # a step that changes neither user accounts nor validator consensus
PATH_MIN_STEPS = 2  # pq-provider-split-paths#D16: a path is two or more ordered steps
PATH_DATE = re.compile(r"^(\d{4}(-Q[1-4]|-(0[1-9]|1[0-2]))?)?$")  # "", YYYY, YYYY-Qn or YYYY-MM
OLD_KEYS_NOT_STATED = "Not stated"
# `path_by` (D443): the parenthesis after "Upgrade path", for a row whose path no single body published in that order.
# Without it the heading reads "as published by <row name>". It is a label and not a claim, so it carries no figure and
# no marker: the steps below it carry the dates and the sources.
PATH_BY_FORBIDDEN = re.compile(r"\d|\[\[|\]\]|\{\{|\}\}|<|>")


def _check_path(entry: dict, layers: list[str], where: str) -> list[Problem]:
    """A row's optional upgrade path, the ordered steps its own project published, with `old_keys`, what the plan says
    of keys that never move (pq-provider-split-paths#D15). A path is only ever written on purpose, so every fault is an
    error. Whether each ref id resolves is checked with every other citation, in `_check_citations`."""
    if "path" not in entry:
        orphans = [field for field in ("old_keys", "path_by") if field in entry]
        return [error(where, f"{field} without a path") for field in orphans]
    category_id = where.split("/")[-1].split(".json")[0]
    if category_id not in PATH_CATEGORIES:
        return [error(where, f"path on category {category_id!r}: only {', '.join(sorted(PATH_CATEGORIES))} rows carry one")]
    steps = entry["path"]
    if not isinstance(steps, list) or len(steps) < PATH_MIN_STEPS:
        return [error(where, f"path needs a list of at least {PATH_MIN_STEPS} steps")]
    problems = []
    if "path_by" in entry:
        path_by = entry["path_by"]
        if not (isinstance(path_by, str) and path_by.strip() and path_by == path_by.strip()):
            problems.append(error(where, "path_by must be a non-empty string with no leading or trailing space"))
        elif PATH_BY_FORBIDDEN.search(path_by):
            problems.append(error(where, f"path_by {path_by!r} carries a digit, a marker or a tag: it is a label, "
                                         "and the steps carry the dates and the sources (D443)"))
    step_layers = [*layers, PATH_OTHER_LAYER]
    for number, step in enumerate(steps, start=1):
        step_where = f"{where} path step {number}"
        if not isinstance(step, dict):
            problems.append(error(step_where, "step is not an object"))
            continue
        if not (isinstance(step.get("text"), str) and step["text"].strip()):
            problems.append(error(step_where, "step without a text"))
        if step.get("layer") not in step_layers:
            problems.append(error(step_where, f"layer {step.get('layer')!r} is not one of {', '.join(step_layers)}"))
        if step.get("level") not in LEGEND:
            problems.append(error(step_where, f"level {step.get('level')!r} is not one of {', '.join(LEGEND)}"))
        if not (isinstance(step.get("date"), str) and PATH_DATE.match(step["date"])):
            problems.append(error(step_where, f"date {step.get('date')!r} is not \"\", YYYY, YYYY-Qn or YYYY-MM"))
        if not (isinstance(step.get("refs"), list) and step["refs"]):
            problems.append(error(step_where, "step must cite at least one reference"))
    old_keys = entry.get("old_keys")
    # `text` is a prose field (#D428): one string, or blocks of paragraphs and bulleted lists, as every other prose
    # field on the site. It renders as one paragraph with a label, so a cell carrying parallel ideas ran past D60's
    # 60 words with no way to split; six of the ten did. `is_prose` is what the other prose fields are checked by.
    if not (isinstance(old_keys, dict) and is_prose(old_keys.get("text"))):
        problems.append(error(where, f"path without old_keys {{text, refs}}: say what happens to keys that never move, or {OLD_KEYS_NOT_STATED!r}"))
    elif not old_keys.get("refs"):
        # Every old_keys cites, "Not stated" included (D15 amended, 2026-12-21). The old rule refused a
        # reference here, while `legacy_keys` a few items down the same row requires one: two opposite
        # conventions for the identical phrase. A source that was read and does not answer is worth
        # showing, because without it a reader cannot tell silence from a row nobody looked at.
        problems.append(error(where, "old_keys text must cite at least one reference"))
    return problems


# "Old keys" (`legacy_keys`): what the migration a chain offers does to an account's classical key. The question is
# PQ Tracker's, credited on the About page; every answer is built from the project's own sources.
#
# This is **not** `old_keys` above, which belongs to a published upgrade path and answers a different question: what
# the plan says of keys whose holder never moves them. A row can honestly carry "Not stated" there and a documented
# answer here, as NEAR and Algorand do — their roadmaps are silent, their account docs are not.
#
# The label is unranked on purpose (the maintainer, 2026-12-21): the other columns measure progress toward
# post-quantum, this measures residual exposure after migrating, and ranking it would make a reversible rotation look
# worse than an irreversible revocation when reversibility is a feature only the post-quantum key holder can use.
LEGACY_KEYS_CATEGORIES = frozenset({"chains"})
LEGACY_KEYS_LABELS = (
    "No classical key",          # the chain never had one: Abelian, Cellframe, Mochimo, QRL, Quantus
    "Revoked",                   # off for good, per account and by the holder's choice: Bittensor, Ethereum
    "Replaced",                  # off, and the post-quantum key can hand authority back: Algorand, Aptos
    "Valid until removed",       # both sign at one address until the holder removes the classical key
    "Both keys sign",            # both are required, and neither can be removed: Flare
    "Separate account",          # the old account is untouched; the post-quantum option is a different account
    "Classical key still signs", # a post-quantum key is registered and authorises nothing: QANplatform, Solana, TON
    "Sunset by rule",            # a consensus rule stops honouring it chain-wide, on a schedule: Bitcoin
    "Retirement announced",      # no account can migrate yet, and the end of classical signatures has no date
    "Not stated",                # there is a post-quantum path and the project has not said
    "No migration yet",          # no published plan or path: every account's classical key is all it has (plan D27)
)


def _check_legacy_keys(entry: dict, where: str, site: Site) -> list[Problem]:
    """A row's optional "Old keys" answer: a label from the vocabulary, a sentence in the project's own terms, and at
    least one reference. "Not stated" cites too: a source that was read and does not answer the question is worth
    showing, and without a citation a reader cannot tell it from a row nobody looked at. `old_keys` above is governed
    the same way since D15 was amended (D276), so the identical phrase now means the identical thing on both lines."""
    category_id = where.split("/")[-1].split(".json")[0].split("#")[0]
    if "legacy_keys" not in entry:
        return _legacy_keys_missing(entry, category_id, where)
    if category_id not in LEGACY_KEYS_CATEGORIES:
        return [error(where, f"legacy_keys on category {category_id!r}: only "
                             f"{', '.join(sorted(LEGACY_KEYS_CATEGORIES))} rows carry one")]
    cell = entry["legacy_keys"]
    if not isinstance(cell, dict):
        return [error(where, "legacy_keys is not an object {label, text, refs}")]
    problems = []
    if cell.get("label") not in LEGACY_KEYS_LABELS:
        problems.append(error(where, f"legacy_keys label {cell.get('label')!r} is not one of "
                                     f"{', '.join(repr(label) for label in LEGACY_KEYS_LABELS)}"))
    if not (isinstance(cell.get("text"), str) and cell["text"].strip()):
        problems.append(error(where, "legacy_keys without a text: say what the migration does to the classical key"))
    if not (isinstance(cell.get("refs"), list) and cell["refs"]):
        problems.append(error(where, "legacy_keys text must cite at least one reference"))
    problems += _check_legacy_keys_against_today(entry, cell, where, site)
    return problems


def _legacy_keys_missing(entry: dict, category_id: str, where: str) -> list[Problem]:
    """Every Blockchains row answers Old keys (pq-improvement-report#D40, log D462), so "no answer" never stands in
    for "No migration yet". The one exception is a row whose Accounts cell is n/a: it has no accounts to migrate."""
    if category_id not in LEGACY_KEYS_CATEGORIES:
        return []
    accounts = (entry.get("layers") or {}).get(ACCOUNTS_VIA_LAYER) or {}
    if accounts.get("level") == "na":
        return []
    return [error(where, "no legacy_keys: every Blockchains row except an n/a one answers Old keys, "
                         "\"No migration yet\" where nothing is published")]


def _check_legacy_keys_against_today(entry: dict, cell: dict, where: str, site: Site) -> list[Problem]:
    """"No classical key" and the row's `today` schemes have to agree, in the one direction the data supports.

    A row whose `today` names a classical scheme cannot claim never to have had a classical account key. The reverse
    is deliberately not checked: Abelian's `today` is empty, so "holds no classical scheme" is true of it for the
    wrong reason, and an empty list must not be read as an answer. Filling that field would let this check run both
    ways."""
    today = entry.get("today")
    if cell.get("label") != "No classical key" or not isinstance(today, list):
        return []
    classical = [algo_id for algo_id in today if site.algorithms.get(algo_id, {}).get("classical")]
    if classical:
        return [error(where, f"legacy_keys label 'No classical key' with classical schemes in today: "
                             f"{', '.join(classical)}")]
    return []


# "Ready for users" (pq-readability-nav#D17, #D18): a cited four-point checklist beside the levels, never one.
READY_CATEGORIES = frozenset({"chains"})
READY_ACCOUNT_LEVELS = frozenset({"live", "production"})
READY_CRITERIA = ("wallet", "explorer", "migration", "custody")
# Each state and the key it needs besides `text`; `not-needed` is allowed for READY_NOT_NEEDED_CRITERIA only.
READY_STATE_NEEDS = {"yes": "refs", "no": "refs", "not-found": "searched", "not-needed": ""}
READY_NOT_NEEDED_CRITERIA = frozenset({"migration"})


def _check_ready(entry: dict, category_id: str, where: str) -> list[Problem]:
    """A row's optional `ready` block: only on a chain row whose accounts level is live or production; the four
    criteria, each with a state and a text; `yes` and `no` cite references, `not-found` gives its searched date.
    Whether each ref id resolves is checked with every other citation, in `_check_citations`."""
    if "ready" not in entry:
        return []
    if category_id not in READY_CATEGORIES:
        return [error(where, f"ready on category {category_id!r}: only {', '.join(sorted(READY_CATEGORIES))} rows carry one")]
    accounts_level = ((entry.get("layers") or {}).get("accounts") or {}).get("level")
    if accounts_level not in READY_ACCOUNT_LEVELS:
        return [error(where, f"ready on a row whose accounts level is {accounts_level!r}: only "
                             f"{' or '.join(sorted(READY_ACCOUNT_LEVELS))} rows carry one")]
    ready = entry["ready"]
    if not isinstance(ready, dict):
        return [error(where, "ready is not an object {as_of, wallet, explorer, migration, custody}")]
    problems = []
    if not (isinstance(ready.get("as_of"), str) and FULL_ISO_DATE.match(ready["as_of"])):
        problems.append(error(where, f"ready as_of is not a YYYY-MM-DD date: {ready.get('as_of')!r}"))
    problems += [error(where, f"ready key {key!r} is not as_of or one of {', '.join(READY_CRITERIA)}")
                 for key in ready if key != "as_of" and key not in READY_CRITERIA]
    for criterion in READY_CRITERIA:
        problems += _check_ready_criterion(ready.get(criterion), criterion, f"{where} ready {criterion}")
    return problems


def _check_ready_criterion(criterion: object, name: str, where: str) -> list[Problem]:
    if not isinstance(criterion, dict):
        return [error(where, "missing, or not an object {state, text, refs | searched}")]
    state = criterion.get("state")
    if state not in READY_STATE_NEEDS:
        return [error(where, f"state {state!r} is not one of {', '.join(READY_STATE_NEEDS)}")]
    problems = []
    if not (isinstance(criterion.get("text"), str) and criterion["text"].strip()):
        problems.append(error(where, "no text"))
    if state == "not-needed" and name not in READY_NOT_NEEDED_CRITERIA:
        problems.append(error(where, f"not-needed is allowed for {', '.join(sorted(READY_NOT_NEEDED_CRITERIA))} only"))
    needed = READY_STATE_NEEDS[state]
    if needed == "refs" and not (isinstance(criterion.get("refs"), list) and criterion["refs"]):
        problems.append(error(where, f"{state!r} must cite at least one reference"))
    if needed == "searched" and not (isinstance(criterion.get("searched"), str) and FULL_ISO_DATE.match(criterion["searched"])):
        problems.append(error(where, f"not-found needs a searched YYYY-MM-DD date: {criterion.get('searched')!r}"))
    return problems


def check_channels(channels: object) -> list[str]:
    """What is wrong with a row's `channels`: an object with only `x` ("@handle") and `blog` (an https URL)."""
    if not isinstance(channels, dict) or not channels:
        return ["channels is not a non-empty object {x, blog}"]
    messages = [f"channels key {key!r} is not one of {', '.join(CHANNEL_KEYS)}" for key in channels if key not in CHANNEL_KEYS]
    if "x" in channels and not (isinstance(channels["x"], str) and X_HANDLE.fullmatch(channels["x"])):
        messages.append(f"channels x {channels['x']!r} is not an @handle of 1 to 15 letters, digits or _")
    if "blog" in channels:
        blog = channels["blog"]
        if not (isinstance(blog, str) and urlsplit(blog).scheme == "https" and urlsplit(blog).netloc):
            messages.append(f"channels blog {blog!r} is not an https URL")
    if "x_none" in channels:
        if not (isinstance(channels["x_none"], str) and X_NONE_DATE.fullmatch(channels["x_none"])):
            messages.append(f"channels x_none {channels['x_none']!r} is not a YYYY-MM-DD date the account was looked for")
        if "x" in channels:
            messages.append("channels has both x and x_none: a row cannot have a handle and no account at once")
    return messages


def _check_channels(entry: dict, where: str) -> list[Problem]:
    return [error(where, message) for message in check_channels(entry["channels"])] if "channels" in entry else []


def _check_uses(entry: dict, where: str, site: Site) -> list[Problem]:
    """Each `uses` item: a known scheme (or "not named"), a purpose of the vocabulary, a status, its own refs (#D53)."""
    uses = entry.get("uses")
    if uses is None:
        return []
    if not isinstance(uses, list):
        return [error(where, "uses is not a list")]
    problems = []
    for index, item in enumerate(uses):
        item_where = f"{where} uses[{index}]"
        if not isinstance(item, dict):
            problems.append(error(item_where, "not an object {scheme, params, purpose, status, refs}"))
            continue
        scheme = item.get("scheme")
        if scheme != USE_SCHEME_NOT_NAMED and scheme not in site.algorithms:
            problems.append(error(item_where, f"scheme {scheme!r} is neither an algorithm id nor {USE_SCHEME_NOT_NAMED!r}"))
        purpose = item.get("purpose")
        if purpose not in USE_PURPOSES and not (isinstance(purpose, str) and USE_OTHER.match(purpose)):
            problems.append(error(item_where, f"purpose {purpose!r} is not in the vocabulary (or 'other: <word>')"))
        if item.get("status") not in USE_STATUSES:
            problems.append(error(item_where, f"status {item.get('status')!r} is not one of {', '.join(USE_STATUSES)}"))
        if not isinstance(item.get("params", ""), str):
            problems.append(error(item_where, "params is not a string"))
        refs = item.get("refs")
        if not refs or not isinstance(refs, list):
            problems.append(error(item_where, "a use must cite at least one reference"))
        else:
            problems += [error(item_where, f"unknown reference id {ref_id!r}") for ref_id in refs if ref_id not in site.refs]
    return problems


def _check_transport_use(entry: dict, where: str) -> list[Problem]:
    """On a page with a transport layer, a row that uses a post-quantum key exchange (a `uses` item for transport, not
    `none`) needs a transport cell that says so (pq-provider-split-paths#D5). A warning: the cell may be still to fill,
    or the use may not be the provider's own connections, and then its purpose is the thing to correct."""
    uses = entry.get("uses")
    if not isinstance(uses, list):
        return []
    key_exchange_used = any(isinstance(item, dict) and item.get("purpose") == TRANSPORT_USE_PURPOSE
                            and item.get("status") != "none" for item in uses)
    transport_level = ((entry.get("layers") or {}).get(TRANSPORT_LAYER) or {}).get("level")
    if key_exchange_used and transport_level in (None, "none"):
        state = "missing" if transport_level is None else "none"
        return [warning(where, f"key exchange use but transport cell {state}")]
    return []


def _check_vendor_links(entry: dict, where: str, site: Site) -> list[Problem]:
    """`hsm_vendors`, `mpc_vendors` and `enclaves` name rows of their own category (#D41)."""
    problems = []
    for key, target in VENDOR_LINK_CATEGORIES.items():
        ids = entry.get(key)
        if ids is None:
            continue
        if not isinstance(ids, list) or not all(isinstance(item, str) for item in ids):
            problems.append(error(where, f"{key} is not a list of row ids"))
            continue
        category = site.categories.get(target)
        if category is None:
            # The target page may not be built yet (enclaves, seat6): say so once per field, never silently.
            if ids:
                problems.append(warning(where, f"{key} names {', '.join(ids)} but categories/{target}.json is not loaded"))
            continue
        row_ids = {row.get("id") for row in category.get("entries", [])}
        problems += [error(where, f"{key} id {item!r} is not a row of categories/{target}.json") for item in ids if item not in row_ids]
    return problems


def plain_join(value: str | list) -> str:
    """A prose field (string, or list of paragraphs and bullet lists) as one string, blocks joined by spaces."""
    if isinstance(value, str):
        return value
    return " ".join(plain_join(block) for block in value or [])


def is_prose(value: object) -> bool:
    """A prose field: a non-empty string, or a non-empty list of non-empty strings and non-empty lists of them."""
    if isinstance(value, str):
        return bool(value.strip())
    return isinstance(value, list) and bool(value) and all(
        (isinstance(block, str) and block.strip())
        or (isinstance(block, list) and block and all(isinstance(item, str) and item.strip() for item in block))
        for block in value
    )


def _is_intro(intro: object) -> bool:
    """A category intro: one string, a list of strings (a lead paragraph, then a list; pq-roadmap-site-v2 §3.2), or
    a prose list holding a nested list (paragraphs and bulleted lists, #D60)."""
    if isinstance(intro, str):
        return True
    return isinstance(intro, list) and bool(intro) and (all(isinstance(item, str) for item in intro) or is_prose(intro))


def visible_words(cell_text: str, standards: dict[str, dict] | None = None) -> int:
    """The words a reader sees in a data string (pq-readability-hw-staking#D42): `[[ref]]` and `[[fig:…]]` markers
    dropped, a `[[std:…]]` one word, a labelled term its label's words, a bare `{{id}}` one word.

    A marker that asks for the standard's title (`[[std:<id>|title]]`, #D237) also shows that title, so with the
    standards at hand its words are counted; without them it counts as the one word a bare marker does.

    Punctuation stuck to a marker joins its word, as the reader sees it: `({{ml-dsa}})` is one word, and so is
    `accounts [[CH-0001]].`, where the full stop follows a dropped reference. A marker touching a letter or a digit
    stays a word of its own, so two words never merge."""
    shown = _shown_in_place(STD_MARKER, lambda match: _standard_shown_as(match, standards), cell_text or "")
    shown = _shown_in_place(ANY_MARKER, lambda match: DROPPED_MARKER, shown)
    shown = _shown_in_place(TERM_MARKER, lambda match: match.group(2) if match.group(2) is not None else "term", shown)
    return sum(1 for token in shown.split() if _is_visible_word(token))


def _standard_shown_as(match: re.Match, standards: dict[str, dict] | None) -> str:
    """What a standard marker puts in the reader's line: its number, and its title when the marker asks for one."""
    if not asks_for_title(match.group(0)) or not standards:
        return "standard"
    title = str(standards.get(match.group(1), {}).get("title") or "")
    return f'standard "{title}"' if title else "standard"


# Where a `[[ref]]` or `[[fig:…]]` marker stood: no word of its own, but punctuation stuck to it is not one either.
# It is the private-use character U+E000, never an empty string, so `_is_visible_word` can tell such a token apart.
DROPPED_MARKER = "\ue000"


def _shown_in_place(marker: re.Pattern, shown_as: Callable[[re.Match], str], data_text: str) -> str:
    """Each `marker` replaced by what the reader sees, one at a time so a marker next to another sees its words;
    a space is added only on a side that touches a letter or a digit."""
    while match := marker.search(data_text):
        before, after = data_text[:match.start()], data_text[match.end():]
        left = " " if before[-1:].isalnum() else ""
        right = " " if after[:1].isalnum() else ""
        data_text = f"{before}{left}{shown_as(match)}{right}{after}"
    return data_text


def _is_visible_word(token: str) -> bool:
    """A whitespace-separated token is a word unless it is only dropped markers and the punctuation stuck to them."""
    seen = token.replace(DROPPED_MARKER, "")
    if DROPPED_MARKER in token:
        return any(character.isalnum() for character in seen)
    return bool(seen)


def _check_cell(cell: dict, where: str, standards: dict[str, dict] | None = None) -> list[Problem]:
    level, cell_text = cell.get("level"), cell.get("text", "")
    if level not in LEGEND:
        return [error(where, f"level {level!r} is not one of {', '.join(LEGEND)}")]
    cites = cell.get("refs") or REF_MARKER.search(cell_text)
    if level in LEVELS_NEEDING_REFS and not cites:
        return [error(where, f"a {level!r} cell must cite at least one reference")]
    if level == "none" and not SEARCHED_SUFFIX.search(cell_text):
        return [error(where, "a 'none' cell's text must end with \"(searched YYYY-MM-DD)\"")]
    return _check_short(cell, where, standards)


def _check_milestone_words(milestone: object, where: str, standards: dict[str, dict] | None = None) -> list[Problem]:
    """The milestone cell carries the same visible-word budget as a layer cell, and for a harder reason (log D243).

    A layer cell over the budget folds: it keeps a `short` line in the table and its full text goes to the row's
    details list. The milestone has no such fold — the details list holds the layer texts and not the milestone — so
    the only remedy here is to tighten the sentence, and the budget says when one needs tightening.

    Why it is worth checking at all: a row is as tall as its tallest cell, and on the Blockchains table at 1280 px the
    milestone sets the height of 13 rows of 90 while averaging 112 px of content against the tallest cell's 317 px.
    The same number as the layer cells, not a second one, so the site has one idea of too long for a cell.
    """
    if not isinstance(milestone, dict):
        return []
    problems: list[Problem] = []
    # The date is also checked here, because the only other reader of it is the timeline strip, which
    # indexes a month table with it and raises rather than reporting (`charts.py`, `_shown_date`). A
    # quarter written as a quarter ("2027-Q1") is the shape that found this: it crashed the build with a
    # traceback naming no row, where a validation error naming the row is what the author needs.
    when = milestone.get("date", "")
    if when and not re.fullmatch(r"\d{4}(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?", str(when)):
        problems.append(error(where, f"milestone date {when!r} is not a year, a year-month or a year-month-day "
                                     "(YYYY, YYYY-MM or YYYY-MM-DD); write a quarter as its first month"))
    words = visible_words(milestone.get("text", ""), standards)
    if words <= SHORT_NEEDED_OVER_WORDS:
        return problems
    return problems + [warning(where, f"milestone has {words} visible words (over {SHORT_NEEDED_OVER_WORDS}); this "
                                      "column has no short line to fold into, so the sentence itself is what "
                                      "shortens")]


def _check_short(cell: dict, where: str, standards: dict[str, dict] | None = None) -> list[Problem]:
    """A cell over 25 visible words needs a `short` line, which adds no fact (pq-readability-hw-staking#D3, #D4, #D30:
    warnings until the tests take over in P3); a marker in it is an error, since the cell would cite nothing there."""
    cell_text = cell.get("text", "")
    if "short" not in cell:
        if visible_words(cell_text, standards) > SHORT_NEEDED_OVER_WORDS:
            return [warning(where, f"{visible_words(cell_text, standards)} visible words and no short line (over {SHORT_NEEDED_OVER_WORDS} needs one)")]
        return []
    short = cell["short"]
    if not isinstance(short, str) or not short.strip():
        return [error(where, "short is not a non-empty string")]
    if ANY_MARKER.search(short):
        return [error(where, "short holds a [[…]] marker; name a standard in words and leave references to the text")]
    problems = []
    if visible_words(short, standards) > SHORT_MAX_WORDS:
        problems.append(warning(where, f"short has {visible_words(short, standards)} visible words (at most {SHORT_MAX_WORDS})"))
    in_text = set(NUMBER.findall(cell_text))
    missing = [number for number in NUMBER.findall(short) if number not in in_text]
    if missing:
        problems.append(warning(where, f"short holds {', '.join(missing)}, not in the cell's text"))
    return problems


def _check_testing_where(cell: dict, where: str, category_id: str) -> list[Problem]:
    """A `where` tag only on a testing cell and from TESTING_WHERE; required on the Blockchains page."""
    tag = cell.get("where")
    if tag is None:
        if cell.get("level") == "testing" and category_id in TESTING_WHERE_REQUIRED:
            return [error(where, f"a testing cell needs where: one of {', '.join(TESTING_WHERE)}")]
        return []
    if cell.get("level") != "testing":
        return [error(where, "where is only for a testing cell")]
    if tag not in TESTING_WHERE:
        return [error(where, f"where {tag!r} is not one of {', '.join(TESTING_WHERE)}")]
    return []


def _check_short_required(cell: dict, where: str, category_id: str, layer: str) -> list[Problem]:
    """Every cell of a layer in SHORT_REQUIRED_LAYERS carries a `short` line, however short its text
    (pq-improvement-report#D14). What a short line may hold is `_check_short`'s."""
    if layer in SHORT_REQUIRED_LAYERS.get(category_id, frozenset()) and "short" not in cell:
        return [error(where, f"a {category_id} {layer} cell needs a short line, whatever its length "
                             "(the list shows the short line only)")]
    return []


def _check_accounts_via(cell: dict, where: str, category_id: str, layer: str) -> list[Problem]:
    """A `via` tag only on a Blockchains Accounts cell at Testing or above, and from ACCOUNTS_VIA
    (pq-improvement-report#D5, #D25, #D39). It may sit beside `where`."""
    if "via" not in cell:
        return []
    tag = cell["via"]
    if category_id not in ACCOUNTS_VIA_CATEGORIES or layer != ACCOUNTS_VIA_LAYER:
        return [error(where, "via is only for an Accounts cell on the Blockchains page")]
    if tag not in ACCOUNTS_VIA:
        return [error(where, f"via {tag!r} is not one of {', '.join(ACCOUNTS_VIA)}")]
    if cell.get("level") not in ACCOUNTS_VIA_LEVELS:
        return [error(where, f"via is only for a cell at testing or above, not {cell.get('level')!r}")]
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
    if site.quantum:
        yield "quantum.json", site.quantum
    for lesson in site.lessons:
        yield f"content/learn/{lesson['order']:02d}-{lesson['slug']}.html", lesson["html"]
    if site.assumptions:
        yield "assumptions.json", site.assumptions
    for diagram_id, diagram in site.diagrams.items():
        yield f"diagrams.json#{diagram_id}", {key: value for key, value in diagram.items() if key != "placements"}
    for group, entries in site.node_upgrades.items():
        for index, entry in enumerate(entries):
            # `enables` may carry markers; the `refs` group check is _check_node_upgrade_refs's
            yield _node_upgrade_where(group, index, entry), entry
    for index, item in enumerate(site.standards_timeline):
        # Only the text: its refs are std: ids, checked by _check_standards_timeline, not reference ids.
        if isinstance(item, dict):
            yield f"standards-timeline.json#{index}", {"text": item.get("text", "")}
    # The cited parts of the Bitcoin exposed-keys page (D258). The address rows are not among them: they carry no
    # text and no refs, and walking 49 of them would say the same thing 49 times in any error.
    for group in BITCOIN_EXPOSURE_CITING:
        for index, item in enumerate(site.bitcoin_exposure.get(group) or []):
            yield f"bitcoin-exposure.json#{group}[{index}]", item
    # A dedicated chain page's prose cites no reference (D382, checked in `_check_chain_pages`), but it may name a
    # standard and may mark a term, and both ids have to resolve like every other.
    for chain_id, content in site.chain_pages.items():
        yield f"chain-pages/{chain_id}.json", content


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
            standard_ids = [] if kind == "ref" else STD_MARKER.findall(found)
            cited.update(ref_ids)
            problems += [error(where, f"unknown reference id {ref_id!r}") for ref_id in ref_ids if ref_id not in site.refs]
            problems += [error(where, f"unknown term id {term_id!r}") for term_id in term_ids if term_id not in site.terms]
            problems += [error(where, f"unknown standard id {std_id!r} (not in standards.json)")
                         for std_id in standard_ids if std_id not in site.standards]
            if kind != "ref":
                problems += _check_standard_markers(where, found, site)
    for ref_id in site.refs:
        if ref_id not in cited:
            problems.append(warning(f"references/{site.ref_files[ref_id]}.json#{ref_id}", "reference never cited"))
    return problems


def _check_standard_markers(where: str, data_text: str, site: Site) -> list[Problem]:
    """Every `[[std:` in the data begins a marker the renderer understands, and a marker that asks for a title
    names a standard that has one (#D237).

    The first half matters more than it looks: a marker the renderer cannot read is not dropped and does not
    fail, it is printed to the page as its own source text. `[[std:eip-8530|title]]` written against a renderer
    that knows only `[[std:<id>]]` matches neither STD_MARKER nor REF_MARKER, and no other check sees it, so the
    page would carry the marker's own characters where a citation belongs. So every start is checked, not only
    the ones a regex can recognise as spoilt: a missing bracket, an upper-case id and a title typed into the
    marker all fail the build here."""
    problems = []
    position = data_text.find(STD_MARKER_START)
    while position != -1:
        if not STD_MARKER.match(data_text, position):
            spoilt = data_text[position:position + MARKER_SNIPPET]
            problems.append(error(where, f"{spoilt!r} does not begin a standard marker the build can render; "
                                         "write [[std:<id>]] or [[std:<id>|title]]"))
        position = data_text.find(STD_MARKER_START, position + 1)
    for match in STD_MARKER.finditer(data_text):
        standard = site.standards.get(match.group(1))
        if asks_for_title(match.group(0)) and standard is not None and not standard.get("title"):
            problems.append(error(where, f"{match.group(0)} asks for a title, and {match.group(1)} has none in "
                                         "standards.json"))
    return problems


def _check_gap_texts(site: Site) -> list[Problem]:
    """A gap's `text` is a non-empty string or a prose list: paragraphs and bulleted lists (pq-guidance-bridges#D57)."""
    places = [(f"categories/{category_id}.json#gaps[{index}]", gap)
              for category_id, category in site.categories.items() for index, gap in enumerate(category.get("gaps", []))]
    places += [(f"gaps.json#{index}", gap) for index, gap in enumerate(site.gaps)]
    return [error(where, "gap text must be a non-empty string or a list of paragraphs and bullet lists")
            for where, gap in places if not (isinstance(gap, dict) and is_prose(gap.get("text")))]


def iso_date_fault(when: object) -> str:
    """What is wrong with an ISO date, full or partial (YYYY, YYYY-MM or YYYY-MM-DD), or "" when it is a real date."""
    if not (isinstance(when, str) and ISO_DATE.match(when)):
        return f"date is not an ISO date (full or partial): {when!r}"
    if len(when) >= 7 and not 1 <= int(when[5:7]) <= 12:
        return f"month out of range: {when!r}"
    if len(when) == 10:
        try:
            date.fromisoformat(when)
        except ValueError:
            return f"not a real calendar date: {when!r}"
    return ""


def _check_timeline(site: Site) -> list[Problem]:
    """Each timeline `date` is an ISO date, full or partial; from 2025 on it carries a month (pq-roadmap-site-v3 D36)."""
    problems = []
    for index, item in enumerate(site.timeline):
        when = item.get("date") if isinstance(item, dict) else None
        where = f"timeline.json#{index}"
        fault = iso_date_fault(when)
        if fault:
            problems.append(error(where, fault))
        elif when >= "2025" and len(when) == 4:
            problems.append(error(where, f"a date from 2025 on needs at least a month (the page groups by month): {when!r}"))
        # Every event carries one topic, by what is published (pq-readability-nav#D15).
        if isinstance(item, dict) and item.get("topic") not in TIMELINE_TOPICS:
            problems.append(error(where, f"topic {item.get('topic')!r} is not one of {', '.join(TIMELINE_TOPICS)}"
                                         f" (event {item.get('date')!r}, {item.get('who')!r})"))
    return problems


def _check_algorithms(site: Site) -> list[Problem]:
    problems = []
    for algo_id, algorithm in site.algorithms.items():
        if algo_id not in ALGORITHM_IDS:
            problems.append(error(f"algorithms.json#{algo_id}", "id not in the closed list of plan §3.6"))
        if not algorithm.get("name"):
            problems.append(error(f"algorithms.json#{algo_id}", "algorithm without a name"))
        if algorithm.get("summary") and not is_prose(algorithm["summary"]):
            problems.append(error(f"algorithms.json#{algo_id}", "summary is neither a string nor a list of paragraphs and bulleted lists (#D60)"))
        problems += _check_security(algo_id, algorithm, site)
    return problems


def _check_security(algo_id: str, algorithm: dict, site: Site) -> list[Problem]:
    """The shape of an algorithm's "Security research" entries (pq-roadmap-site-v2 §3.2, D9)."""
    where = f"algorithms.json#{algo_id}"
    entries = algorithm.get("security", [])
    if not isinstance(entries, list):
        return [error(where, "security is not a list")]
    problems = []
    searched = algorithm.get("security_searched")
    if not entries and algo_id in SECURITY_RESEARCH_REQUIRED:
        problems.append(error(where, "no security research entry; this algorithm needs at least one (D9)"))
    elif not entries and not searched:
        problems.append(error(where, "no security research entry and no security_searched date (D9)"))
    if searched is not None and not (isinstance(searched, str) and FULL_ISO_DATE.match(searched)):
        problems.append(error(where, f"security_searched is not a YYYY-MM-DD date: {searched!r}"))
    for index, item in enumerate(entries):
        item_where = f"{where} security[{index}]"
        if not isinstance(item, dict):
            problems.append(error(item_where, "not an object {date, kind, finding, refs}"))
            continue
        if not (isinstance(item.get("date"), str) and ISO_DATE.match(item["date"])):
            problems.append(error(item_where, f"date is not an ISO date (full or partial): {item.get('date')!r}"))
        if item.get("kind") not in SECURITY_KINDS:
            problems.append(error(item_where, f"kind {item.get('kind')!r} is not one of {', '.join(SECURITY_KINDS)}"))
        if not item.get("finding"):
            problems.append(error(item_where, "no finding"))
        refs = item.get("refs") or []
        if not refs:
            problems.append(error(item_where, "cites no reference"))
        problems += [error(item_where, f"reference {ref_id!r} is not in references/algorithms.json")
                     for ref_id in refs if ref_id in site.refs and site.ref_files[ref_id] != "algorithms"]
    return problems


def _check_standards(site: Site) -> list[Problem]:
    problems = []
    for std_id, standard in site.standards.items():
        where = f"standards.json#{std_id}"
        if not STANDARD_ID.match(std_id):
            problems.append(error(where, "id does not follow the standard id patterns (fips-<n>, rfc-<n>, eip-<n>, ...)"))
        if not standard.get("name") or not standard.get("body"):
            problems.append(error(where, "standard without its name or its body"))
        title = standard.get("title")
        if title is not None and not (isinstance(title, str) and title.strip()):
            problems.append(error(where, "title is present but empty; a standard with no title of its own leaves "
                                         "the field out (#D237)"))
        elif isinstance(title, str) and title.strip() == str(standard.get("name", "")).strip():
            problems.append(error(where, "title repeats the name; a title is the document's own title, not its "
                                         "number (#D237)"))
        if not _is_web_url(standard.get("url")):
            problems.append(error(where, f"url is not an http(s) URL: {standard.get('url')!r}"))
    return problems


STANDARDS_TIMELINE_STATES = ("done", "planned")
STD_REF_PREFIX = "std:"


# How old a stored market figure may be before the build says so. The two windows differ because the figures do:
# a price moves hourly, so a week is short enough to catch one nobody refreshed and long enough not to cry wolf on
# ordinary week-to-week work; a market-cap rank that has not moved in a week is very likely still correct, so a
# 7-day window there would announce a problem that is not one, and a month fits. Both are the maintainer's choice.
PRICE_STALE_DAYS = 7
RANK_STALE_DAYS = 30


def _stale_figure(where: str, stored: str, window: int, source: str, field: str,
                  read_phrase: str, shows_phrase: str, today: date | None = None) -> list[Problem]:
    """One stored market figure's age, for the price and the market-cap ranks alike.

    Both are read by hand from a keyed call, kept outside the repository and built into the committed pages, so
    both go wrong in the same way: nothing changes, nobody notices, and a rebuild republishes an old figure as
    though it were current. The windows differ, the wording differs, the mechanism does not.

    Always a **warning**, so a figure that is merely old still renders and still builds. "Over the window" means
    strictly over: a figure read exactly `window` days ago is not yet stale, which is the same boundary the price
    has had since it shipped.
    """
    day = (stored or "")[:10]
    try:
        read_on = date.fromisoformat(day)
    except ValueError:
        # Nothing to age it against. Silence here is the failure this check exists to prevent, so it is said.
        return [warning(where, f"{field} {stored!r} does not start with a date, so the build cannot tell how old "
                               f"this figure is")]
    age = ((today or date.today()) - read_on).days
    if age <= window:
        return []
    return [warning(where, f"{read_phrase} {age} days ago ({stored}), over the {window}-day limit; {shows_phrase}. "
                           f"Refresh it with a keyed {source} call, which rewrites this file")]


def _check_bitcoin_price(site: Site, today: date | None = None) -> list[Problem]:
    """A stored price older than a week earns a warning, and still renders.

    The price is the one figure on the site that goes wrong while nothing changes: the balances are pinned to a
    block and stay true, but a rebuild three weeks from now would republish a three-week-old price as though it
    were current, because the figure only moves when somebody re-runs the keyed call. The page dates it, which
    relies on a reader looking; this tells whoever rebuilds.

    A **warning, never an error, and the column is never dropped**: a stale figure that still renders and
    announces itself is better than a page that silently loses a column, which is the variant the maintainer
    rejected. The warning carries the age in days, because "stale" sends someone looking and "read 23 days ago"
    tells them what to do.
    """
    price = site.bitcoin_price
    if price is None:
        return []
    return _stale_figure(price.where or "the bitcoin price file", price.fetched_at, PRICE_STALE_DAYS,
                         price.source, "fetched_at", "the bitcoin price was read",
                         "the dollar column on bitcoin-exposure.html still shows it", today)


def _check_market_rank_age(site: Site, today: date | None = None) -> list[Problem]:
    """The market-cap ranks older than a month earn a warning, and still render.

    A missing or unusable rank file is already an **error** under #D5, so the Rank column cannot vanish in
    silence the way the dollar column could. What was unchecked is the file's age: a rank file from last spring
    loads cleanly and ranks every chain, and nothing says the ranking is months out of date.
    """
    rank = site.market_rank
    if rank is None:
        return []
    return _stale_figure(rank.where or "the market-cap rank file", rank.as_of, RANK_STALE_DAYS,
                         rank.source, "as_of", "the market-cap ranks were read",
                         "the Rank column and the Top 10 list on chains.html still show them", today)


def _check_standards_timeline(site: Site, today: date | None = None) -> list[Problem]:
    """data/standards-timeline.json, when present (pq-readability-nav#D21): each item an ISO date, a text, refs that are
    `std:` ids of data/standards.json, and a state of done or planned; a `done` item dated after the build's day is
    refused (a future date stated as done, pq-readability-nav M5), and a `planned` item dated before it (O25). No file, no strip, nothing checked."""
    build_day = (today or date.today()).isoformat()
    problems = []
    for index, item in enumerate(site.standards_timeline):
        where = f"standards-timeline.json#{index}"
        if not isinstance(item, dict):
            problems.append(error(where, "not an object {date, text, refs, state}"))
            continue
        fault = iso_date_fault(item.get("date"))
        if fault:
            problems.append(error(where, fault))
        if not (isinstance(item.get("text"), str) and item["text"].strip()):
            problems.append(error(where, "no text"))
        refs = item.get("refs")
        if not (isinstance(refs, list) and refs):
            problems.append(error(where, f"must cite at least one standard as {STD_REF_PREFIX}<id>"))
        else:
            problems += [error(where, f"ref {ref!r} is not {STD_REF_PREFIX}<id> of a standard in standards.json")
                         for ref in refs if not (isinstance(ref, str) and ref.startswith(STD_REF_PREFIX)
                                                 and ref[len(STD_REF_PREFIX):] in site.standards)]
        if item.get("state") not in STANDARDS_TIMELINE_STATES:
            problems.append(error(where, f"state {item.get('state')!r} is not one of {', '.join(STANDARDS_TIMELINE_STATES)}"))
        elif item["state"] == "done" and not fault and item["date"] > build_day[:len(item["date"])]:
            # A partial date is compared at its own precision: "2026-12" is not after 15 December 2026.
            problems.append(error(where, f"dated {item['date']!r}, after today ({build_day}), yet marked done; a future date is planned"))
        elif item["state"] == "planned" and not fault and item["date"] < build_day[:len(item["date"])]:
            # The reverse (O25): a past date marked planned reads as a date the document sets for the future.
            problems.append(error(where, f"dated {item['date']!r}, before today ({build_day}), yet marked planned; a past date is done"))
    return problems


def _check_families(site: Site) -> list[Problem]:
    problems, seen = [], set()
    for index, family in enumerate(site.families):
        family_id = family.get("id") if isinstance(family, dict) else None
        where = f"families.json#{family_id or index}"
        if not family_id or family_id in seen:
            problems.append(error(where, "family without an id, or a repeated id"))
            continue
        seen.add(family_id)
        if not family.get("name"):
            problems.append(error(where, "family without a name"))
        if family.get("group") not in FAMILY_GROUPS:
            problems.append(error(where, f"group {family.get('group')!r} is not one of {', '.join(FAMILY_GROUPS)}"))
        if not is_prose(family.get("description")):
            problems.append(error(where, "family without a description (D8), or one that is not a prose field (#D60)"))
    # Without families.json (already reported missing) every family would be unknown: say it once, not per algorithm.
    for algo_id, algorithm in site.algorithms.items() if seen else ():
        if algorithm.get("family") not in seen:
            problems.append(error(f"algorithms.json#{algo_id}", f"family {algorithm.get('family')!r} is not an id of families.json"))
    return problems


def _check_terms(site: Site) -> list[Problem]:
    problems = []
    for term_id, term in site.terms.items():
        where = f"terms.json#{term_id}"
        if not term.get("term") or not term.get("short"):
            problems.append(error(where, "term without its 'term' or 'short' text"))
        if "long" in term and term["long"] != "" and not is_prose(term["long"]):
            problems.append(error(where, "long is neither a string nor a list of paragraphs and bulleted lists (#D60)"))
        problems += [warning(where, f"related term {related!r} is not a term id") for related in term.get("related", []) if related not in site.terms]
    return problems


def _check_quantum(site: Site) -> list[Problem]:
    """`data/quantum.json` (pq-roadmap-site-v3 §4, D34): ISO dates, a known `kind`, every row cites a reference.

    Whether each cited id resolves is checked with every other citation, in `_check_citations`.
    """
    quantum = site.quantum
    if not quantum:
        return []
    problems = []
    if not (isinstance(quantum.get("checked"), str) and FULL_ISO_DATE.match(quantum["checked"])):
        problems.append(error("quantum.json", f"checked is not a YYYY-MM-DD date: {quantum.get('checked')!r}"))
    for section in ("hardware", "targets", "estimates"):
        rows = quantum.get(section, [])
        if not isinstance(rows, list):
            problems.append(error(f"quantum.json {section}", "not a list"))
            continue
        for index, row in enumerate(rows):
            where = f"quantum.json {section}[{index}]"
            if not isinstance(row, dict):
                problems.append(error(where, "not an object"))
                continue
            if section != "targets" and not (isinstance(row.get("date"), str) and ISO_DATE.match(row["date"])):
                problems.append(error(where, f"date is not an ISO date (full or partial): {row.get('date')!r}"))
            if section != "estimates" and row.get("kind") not in QUANTUM_KINDS:
                problems.append(error(where, f"kind {row.get('kind')!r} is not one of {', '.join(QUANTUM_KINDS)}"))
            if section == "estimates" and row.get("target") not in QUANTUM_TARGETS:
                problems.append(error(where, f"target {row.get('target')!r} is not one of {', '.join(QUANTUM_TARGETS)}"))
            if not row.get("refs"):
                problems.append(error(where, "cites no reference"))
    survey = quantum.get("survey") or {}
    if survey:
        if not (isinstance(survey.get("published"), str) and ISO_DATE.match(survey["published"])):
            problems.append(error("quantum.json survey", f"published is not an ISO date: {survey.get('published')!r}"))
        if not survey.get("refs"):
            problems.append(error("quantum.json survey", "cites no reference"))
    for index, item in enumerate(quantum.get("deadlines", [])):
        if not (isinstance(item, dict) and item.get("refs")):
            problems.append(error(f"quantum.json deadlines[{index}]", "cites no reference"))
    # Free-text notes (the 2026-12-13 review triage): paragraphs after the intro, and under an estimate table.
    notes = quantum.get("notes", [])
    if not (isinstance(notes, list) and all(isinstance(item, str) and item for item in notes)):
        problems.append(error("quantum.json notes", "must be a list of non-empty paragraphs"))
    for target, paragraphs in (quantum.get("estimate_notes") or {}).items():
        if target not in QUANTUM_TARGETS:
            problems.append(error(f"quantum.json estimate_notes.{target}", f"not one of {', '.join(QUANTUM_TARGETS)}"))
        if not (isinstance(paragraphs, list) and paragraphs and all(isinstance(item, str) and item for item in paragraphs)):
            problems.append(error(f"quantum.json estimate_notes.{target}", "must be a non-empty list of paragraphs"))
    estimates = quantum.get("estimates", []) if isinstance(quantum.get("estimates"), list) else []
    for index, row in enumerate(estimates):
        # Required since every estimate carries it (pq-plan73#D23, #D38).
        if isinstance(row, dict) and row.get("physical_model") not in QUANTUM_PHYSICAL_MODELS:
            problems.append(error(f"quantum.json estimates[{index}]",
                                  f"physical_model {row.get('physical_model')!r} is not one of {', '.join(map(repr, QUANTUM_PHYSICAL_MODELS))}"))
    progress_notes = quantum.get("progress_notes", [])
    if not (isinstance(progress_notes, list) and all(isinstance(item, str) and item for item in progress_notes)):
        problems.append(error("quantum.json progress_notes", "must be a list of non-empty paragraphs"))
    problems += _check_quantum_progress(quantum.get("progress", []), estimates)
    problems += _check_quantum_milestones(quantum.get("milestones", []))
    return problems


def _check_quantum_progress(items: object, estimates: list) -> list[Problem]:
    """The progress chart's hand-entered figures (pq-plan73#D39): demonstrated counts with their code, needed counts
    with their error model, a needed count citing a reference of a 256-bit elliptic-curve estimate."""
    if not isinstance(items, list):
        return [error("quantum.json progress", "not a list")]
    curve_estimate_refs = {
        ref_id for row in estimates if isinstance(row, dict) and row.get("target") == QUANTUM_CURVE_TARGET
        for ref_id in row.get("refs", [])
    }
    problems = []
    for index, item in enumerate(items):
        where = f"quantum.json progress[{index}]"
        if not isinstance(item, dict):
            problems.append(error(where, "not an object"))
            continue
        where = f"{where} ({item.get('label', '?')})"
        if not (isinstance(item.get("label"), str) and item["label"].strip()):
            problems.append(error(where, "label is missing"))
        count = item.get("logical_qubits")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            problems.append(error(where, f"logical_qubits is not a whole number of zero or more: {count!r}"))
        if not (isinstance(item.get("date"), str) and ISO_DATE.match(item["date"])):
            problems.append(error(where, f"date is not an ISO date (full or partial): {item.get('date')!r}"))
        if not item.get("refs"):
            problems.append(error(where, "cites no reference"))
        kind = item.get("kind")
        if kind not in QUANTUM_PROGRESS_KINDS:
            problems.append(error(where, f"kind {kind!r} is not one of {', '.join(QUANTUM_PROGRESS_KINDS)}"))
            continue
        own, other = ("code", "error_model") if kind == "demonstrated" else ("error_model", "code")
        if not (isinstance(item.get(own), str) and item[own].strip()):
            problems.append(error(where, f"a {kind} item needs its {own}"))
        if other in item:
            problems.append(error(where, f"a {kind} item takes no {other}"))
        if kind == "needed" and not curve_estimate_refs.intersection(item.get("refs") or []):
            problems.append(error(where, f"a needed item must cite a reference of an {QUANTUM_CURVE_TARGET} estimate"))
    return problems


def _check_quantum_milestones(items: object) -> list[Problem]:
    """The "Milestones to watch" box (pq-plan73#D19): each measure with its latest cited figure, no date of its own."""
    if not isinstance(items, list):
        return [error("quantum.json milestones", "not a list")]
    problems = []
    for index, item in enumerate(items):
        where = f"quantum.json milestones[{index}]"
        if not isinstance(item, dict):
            problems.append(error(where, "not an object"))
            continue
        where = f"{where} ({item.get('measure', '?')})"
        for key in ("measure", "latest"):
            if not (isinstance(item.get(key), str) and item[key].strip()):
                problems.append(error(where, f"{key} is missing"))
        if not item.get("refs"):
            problems.append(error(where, "cites no reference"))
    return problems


# --- Node upgrades (pq-plan73#D17, D41-D43, D51) ------------------------------------------------


def period_end(when: str) -> str:
    """The last day of a full or partial ISO date's period: 2025 -> 2025-12-31, 2025-02 -> 2025-02-28 (pq-plan73#D51)."""
    parts = when.split("-")
    if len(parts) == 1:
        return f"{int(parts[0]):04d}-12-31"
    if len(parts) == 2:
        year, month = int(parts[0]), int(parts[1])
        return f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    return when


def _sortable_period_end(when: object) -> str:
    """A date's period end for sorting; "" for a date the checks refuse, so it sorts last when newest come first."""
    return "" if iso_date_fault(when) else period_end(when)


def _check_node_upgrades(site: Site, today: date | None = None) -> list[Problem]:
    """Every entry of `data/node-upgrades/*.json`, against the contract of pq-plan73 §3 (#D17): each failure names the
    entry. `today` stands for the build day (tests and scratch checks pass one)."""
    build_day = (today or date.today()).isoformat()
    chain_ids = {entry.get("id") for entry in (site.categories.get("chains") or {}).get("entries", [])}
    listed_elsewhere = set().union(*(group.chains for group in NODE_UPGRADE_GROUPS.values() if group.chains))
    problems: list[Problem] = []
    first_place_of: dict[tuple, str] = {}
    for group_name, entries in site.node_upgrades.items():
        group = NODE_UPGRADE_GROUPS[group_name]
        for index, entry in enumerate(entries):
            where = _node_upgrade_where(group_name, index, entry)
            if not isinstance(entry, dict):
                problems.append(error(where, "not an object {chain, client, version, enables, network, date, status, refs}"))
                continue
            problems += _check_node_upgrade_chain(entry, group_name, group, chain_ids, listed_elsewhere, where)
            problems += _check_node_upgrade_fields(entry, where)
            problems += _check_node_upgrade_date(entry, build_day, where)
            problems += _check_node_upgrade_refs(entry, group, site, where)
            problems += _check_node_upgrade_release(entry, site, where)
            key = tuple(entry.get(name) for name in ("chain", "client", "version", "network"))
            if key in first_place_of:
                problems.append(error(where, f"same chain, client, version and network as {first_place_of[key]}"))
            first_place_of.setdefault(key, where)
    return problems


def _node_upgrade_where(group_name: str, index: int, entry: object) -> str:
    """`node-upgrades/<group>.json#<index> (<chain> <client> <version>, <network>)`: the entry, named."""
    if not isinstance(entry, dict):
        return f"node-upgrades/{group_name}.json#{index}"
    named = " ".join(str(entry.get(name, "?")) for name in ("chain", "client", "version"))
    return f"node-upgrades/{group_name}.json#{index} ({named}, {entry.get('network', '?')})"


def _check_node_upgrade_chain(entry: dict, group_name: str, group: NodeUpgradeGroup, chain_ids: set,
                              listed_elsewhere: set[str], where: str) -> list[Problem]:
    """`chain` is a chains.json row of this file's group (pq-plan73#D41)."""
    chain = entry.get("chain")
    if chain not in chain_ids:
        return [error(where, f"chain {chain!r} is not a row of categories/chains.json")]
    in_group = chain in group.chains if group.chains is not None else chain not in listed_elsewhere
    if not in_group:
        owner = next((name for name, other in NODE_UPGRADE_GROUPS.items() if other.chains and chain in other.chains),
                     next(name for name, other in NODE_UPGRADE_GROUPS.items() if other.chains is None))
        return [error(where, f"chain {chain!r} belongs to the {owner} group: move the entry to node-upgrades/{owner}.json")]
    return []


def _check_node_upgrade_fields(entry: dict, where: str) -> list[Problem]:
    """The texts are there, the network is in scope and the status is one of the three (pq-plan73#D17, D41)."""
    problems = [error(where, f"{name} is missing or empty") for name in NODE_UPGRADE_TEXT_FIELDS
                if not (isinstance(entry.get(name), str) and entry[name].strip())]
    network = entry.get("network")
    if network == "devnet":
        problems.append(error(where, "a devnet is out of scope: only mainnet and testnet entries are listed (pq-plan73#D41)"))
    elif network not in NODE_UPGRADE_NETWORKS:
        problems.append(error(where, f"network {network!r} is not one of {', '.join(NODE_UPGRADE_NETWORKS)}"))
    if entry.get("status") not in NODE_UPGRADE_STATUS_WHEN:
        problems.append(error(where, f"status {entry.get('status')!r} is not one of {', '.join(NODE_UPGRADE_STATUS_WHEN)}"))
    return problems


def _check_node_upgrade_date(entry: dict, build_day: str, where: str) -> list[Problem]:
    """The date is in scope and agrees with the status; a partial date compares by its period's end (pq-plan73#D51)."""
    when = entry.get("date")
    fault = iso_date_fault(when)
    if fault:
        return [error(where, fault)]
    end = period_end(when)
    if end < NODE_UPGRADES_FROM:
        return [error(where, f"dated {when!r}, before {NODE_UPGRADES_FROM} (FIPS 203-205), the first day in scope")]
    status = entry.get("status")
    expected = NODE_UPGRADE_STATUS_WHEN.get(status)
    if expected == "past" and end > build_day:
        return [error(where, f"{status} but dated {when!r}, after today ({build_day}); a future date is scheduled")]
    if expected == "future" and end < build_day:
        # pq-plan73#D43, D45, D86: a date that has passed is never left as scheduled. The build day itself is
        # allowed: an activation set for later today is still scheduled, and the entry errors from tomorrow on.
        return [error(where, f"scheduled for {when!r}, which has passed (today {build_day}): update the status or cite the postponement")]
    return []


def _check_node_upgrade_refs(entry: dict, group: NodeUpgradeGroup, site: Site, where: str) -> list[Problem]:
    """At least one reference, each from the group's own reference file (pq-plan73#D42); unknown ids are reported by
    `_check_citations`."""
    refs = entry.get("refs")
    if not (isinstance(refs, list) and refs):
        return [error(where, "cites no reference")]
    prefix = REFERENCE_PREFIXES[group.reference_file]
    return [error(where, f"reference {ref_id!r} is not an {prefix}- reference of references/{group.reference_file}.json")
            for ref_id in refs
            if ref_id in site.refs and site.ref_files.get(ref_id) != group.reference_file]


def _check_node_upgrade_release(entry: dict, site: Site, where: str) -> list[Problem]:
    """`release_ref`, where an entry carries one, names a reference the entry itself cites whose URL is the release
    page for that version (NODE_UPGRADE_GITHUB_RELEASE_PAGE and the rules above it, D262).

    An entry may carry none, and most do: a version that names a protocol version, a fork or a genesis has no release
    to point at, and neither has one the project has not shipped yet."""
    if "release_ref" not in entry:
        return []
    ref_id = entry["release_ref"]
    if not (isinstance(ref_id, str) and ref_id.strip()):
        return [error(where, f"release_ref {ref_id!r} is not a reference id")]
    refs = entry.get("refs")
    if ref_id not in (refs if isinstance(refs, list) else []):
        return [error(where, f"release_ref {ref_id!r} is not one of the entry's own refs: the release is cited like "
                             "every other source, and the version links to what the Sources column already names")]
    url = (site.refs.get(ref_id) or {}).get("url", "")
    if not _is_web_url(url):
        return [error(where, f"release_ref {ref_id!r} is {url!r}, which is not a web URL")]
    if urlsplit(url).path.strip("/") == "":
        return [error(where, f"release_ref {ref_id!r} is {url!r}, a site's front page rather than a release page")]
    if urlsplit(url).netloc.lower().removeprefix("www.") == "github.com" \
            and not NODE_UPGRADE_GITHUB_RELEASE_PAGE.fullmatch(url):
        return [error(where, f"release_ref {ref_id!r} is {url!r}, which is on GitHub but is not one release's own "
                             "page: a releases index, a tag listing, a commit and a repository root all answer 200")]
    return []


# --- the Bitcoin exposed-keys page (D258) ----------------------------------------------------


def _check_bitcoin_exposure(site: Site) -> list[Problem]:
    """`data/bitcoin-exposure.json`: the page's dataset, against the contract this module states above.

    The checks are of three kinds. The first two are the ordinary ones — every group the page draws is present,
    and every row of it carries its fields. The third is the one worth having: the headline figures are
    recomputed from the address rows, so a total edited without its rows, or a row dropped without its total,
    fails the build instead of shipping a page whose own two numbers disagree.
    """
    data = site.bitcoin_exposure
    if not data:
        return []  # the file is optional; `render` draws "no data yet" and the page still builds
    where = "bitcoin-exposure.json"
    problems: list[Problem] = []
    if not (isinstance(data.get("as_of"), str) and FULL_ISO_DATE.match(data["as_of"])):
        problems.append(error(where, f"as_of {data.get('as_of')!r} is not a YYYY-MM-DD date; the page's lastmod "
                                     "and its own 'read from the chain on' line both come from it"))
    for group, fields in BITCOIN_EXPOSURE_ROWS.items():
        rows = data.get(group)
        if not isinstance(rows, list) or not rows:
            problems.append(error(f"{where}#{group}", "missing or empty; the page cannot be drawn without it"))
            continue
        problems += _check_bitcoin_exposure_rows(group, rows, fields)
    problems += _check_bitcoin_exposure_totals(data, where)
    for group in BITCOIN_EXPOSURE_CITING:
        if not isinstance(data.get(group), list) or not data.get(group):
            problems.append(error(f"{where}#{group}", "missing or empty"))
    return problems


def _check_chain_pages(site: Site) -> list[Problem]:
    """`data/chain-pages/<id>.json`: a dedicated chain page's own prose, and the guard that keeps it prose (D381, D382).

    Three ordinary checks: the id matches the file and names a row of `chains.json`, there is a title, and every
    section of `CHAIN_PAGE_SECTIONS` has a prose lead.

    One that is the point of the file. **A lead may not cite, and may not carry a digit outside a `[[std:…]]`
    marker.** On this site every factual claim cites its source, so a block that cannot cite cannot carry one; and a
    figure, date, version or parameter set typed here would be a second copy of something the row already states.
    The deep page is the copy nobody re-reads, so the shape of the data refuses one rather than leaving it to a
    reviewer to notice. Where such a claim is genuinely needed, it belongs in the row, which cites.
    """
    problems: list[Problem] = []
    for chain_id in CHAIN_PAGES:
        # A page whose chain has a row is really built, so its prose file has to be there; with no row the page
        # renders a notice and says nothing, which is the state a fixture data folder is in.
        if chain_id not in site.chain_pages and chain_row(site, chain_id):
            problems.append(error(f"chain-pages/{chain_id}.json", "file missing; the page is built and in the "
                                                                  "sitemap, and would carry no prose at all"))
    for chain_id, content in site.chain_pages.items():
        where = f"chain-pages/{chain_id}.json"
        if content.get("id") != chain_id:
            problems.append(error(where, f"id {content.get('id')!r} does not match the file name"))
        rows = (site.categories.get("chains") or {}).get("entries", [])
        if site.categories.get("chains") and not any(row.get("id") == chain_id for row in rows):
            problems.append(error(where, f"{chain_id!r} is not a row of categories/chains.json"))
        if not (isinstance(content.get("title"), str) and content["title"].strip()):
            problems.append(error(where, "title missing; it is the page's <h1> and its tab title"))
        problems += [error(where, f"key {key!r} is not id, title, lead or sections")
                     for key in content if key not in ("id", "title", "lead", "sections")]
        sections = content.get("sections")
        if not isinstance(sections, dict):
            problems.append(error(where, "sections is not an object of section id to prose"))
            sections = {}
        drawn = dict(chain_page_sections(site, chain_id))
        for key in sections:
            if key in drawn:
                continue
            if key in dict(CHAIN_PAGE_SECTIONS):
                problems.append(error(where, f"a lead for the {key!r} section, which this chain's data does not fill, "
                                             "so the page draws no such section and nobody reads this prose"))
            else:
                problems.append(error(where, f"section {key!r} is not one of "
                                             f"{', '.join(name for name, _ in CHAIN_PAGE_SECTIONS)}"))
        for section_id in drawn:
            if section_id not in sections:
                problems.append(error(where, f"no lead for the {section_id!r} section; every section the page draws "
                                             "is introduced in its own words"))
        for name, block in [("lead", content.get("lead"))] + sorted(sections.items()):
            block_where = f"{where}#{name}"
            if not is_prose(block):
                problems.append(error(block_where, "not a prose field (a paragraph, or paragraphs and bullet lists)"))
                continue
            problems += _check_chain_page_prose(block, block_where)
    return problems


def _check_chain_page_prose(block: str | list, where: str) -> list[Problem]:
    """One prose block of a chain page: no reference, and no digit outside a standard marker (D382)."""
    joined = plain_join(block)
    problems = []
    cited = REF_MARKER.findall(joined)
    if cited:
        problems.append(error(where, f"cites {', '.join(sorted(set(cited)))}: a lead on a dedicated chain page frames "
                                     "the blocks the page renders from the row and states no claim of its own, so it "
                                     "has nothing to cite. Put the claim in the row, which cites"))
    without_standards = STD_MARKER.sub("", joined)
    if CHAIN_PAGE_DIGIT.search(without_standards):
        digits = "".join(sorted(set(CHAIN_PAGE_DIGIT.findall(without_standards))))
        problems.append(error(where, f"carries the digit(s) {digits}: a figure, date, version, byte size or parameter "
                                     "set written into this file is a copy of something the row states, and the copy "
                                     "is what goes stale. Let the rendered blocks carry the number"))
    return problems


def _check_bitcoin_exposure_rows(group: str, rows: list, fields: tuple[str, ...]) -> list[Problem]:
    """Every row of one group: its fields, and — where the row carries an address — that it names no owner."""
    problems = []
    for index, row in enumerate(rows):
        where = f"bitcoin-exposure.json#{group}[{index}]"
        if not isinstance(row, dict):
            problems.append(error(where, "not an object"))
            continue
        missing = [name for name in fields if row.get(name) in (None, "")]
        # A balance of exactly zero is a value, not a gap: four of the exposed addresses hold nothing today.
        missing = [name for name in missing if row.get(name) != 0]
        if missing:
            problems.append(error(where, f"missing {', '.join(missing)}"))
        if group in BITCOIN_EXPOSURE_ADDRESS_ROWS:
            named = [name for name in row if name.lower() in BITCOIN_EXPOSURE_NAMES_AN_OWNER]
            if named:
                problems.append(error(where, f"carries {', '.join(named)}: a row with an address names no owner "
                                             "unless that owner published the address themselves (D258)"))
        if group in BITCOIN_EXPOSURE_EXPOSED_ROWS and row.get("why") not in BITCOIN_EXPOSURE_WHY:
            problems.append(error(where, f"why {row.get('why')!r} is not one of {', '.join(BITCOIN_EXPOSURE_WHY)}"))
        if group == "not_exposed":
            if row.get("why") not in BITCOIN_EXPOSURE_WHY_NOT_EXPOSED:
                problems.append(error(where, f"why {row.get('why')!r} is not one of "
                                             f"{', '.join(BITCOIN_EXPOSURE_WHY_NOT_EXPOSED)}"))
            # The one claim this group makes: these addresses have published no key. A spend, or a Taproot
            # output, would make the row belong in `addresses` instead, so the loader refuses it here.
            if (row.get("spent_outputs") or 0) > 0:
                problems.append(error(where, f"spent_outputs {row.get('spent_outputs')} on a not-exposed row: "
                                             "an address that has spent belongs in `addresses`"))
            if str(row.get("address", "")).startswith("bc1p"):
                problems.append(error(where, "a Taproot address publishes its key with no spend, so it cannot "
                                             "be listed as not exposed"))
    return problems


def _check_bitcoin_exposure_totals(data: dict, where: str) -> list[Problem]:
    """The headline figures against the address rows they summarise."""
    totals = data.get("top100")
    if not isinstance(totals, dict):
        return [error(f"{where}#top100", "missing; the page's headline figures come from it")]
    problems = [error(f"{where}#top100", f"missing {name}") for name in BITCOIN_EXPOSURE_TOTALS
                if not isinstance(totals.get(name), (int, float)) or isinstance(totals.get(name), bool)]
    if problems:
        return problems
    rows = [row for row in data.get("addresses") or [] if isinstance(row, dict)]
    unexposed = [row for row in data.get("not_exposed") or [] if isinstance(row, dict)]
    counted = {
        "exposed_addresses": len(rows),
        "exposed_still_holding": sum(1 for row in rows if (row.get("balance_btc") or 0) > 0),
        "not_exposed_addresses": len(unexposed),
    }
    for name, found in counted.items():
        if totals[name] != found:
            problems.append(error(f"{where}#top100", f"{name} says {totals[name]} and the address rows give {found}"))
    summed = sum(float(row.get("balance_btc") or 0) for row in rows)
    if abs(summed - float(totals["exposed_btc"])) > BITCOIN_EXPOSURE_BTC_TOLERANCE:
        problems.append(error(f"{where}#top100", f"exposed_btc says {totals['exposed_btc']:,.2f} and the address "
                                                 f"rows sum to {summed:,.2f}"))
    # The other side of the hundred, held to the same standard: before the never-spent addresses were stored, this
    # figure was the one number on the page that nothing could check (D300).
    unexposed_sum = sum(float(row.get("balance_btc") or 0) for row in unexposed)
    if abs(unexposed_sum - float(totals["not_exposed_btc"])) > BITCOIN_EXPOSURE_BTC_TOLERANCE:
        problems.append(error(f"{where}#top100", f"not_exposed_btc says {totals['not_exposed_btc']:,.2f} and the "
                                                 f"not-exposed rows sum to {unexposed_sum:,.2f}"))
    whole = float(totals["not_exposed_btc"]) + float(totals["exposed_btc"])
    if abs(whole - float(totals["checked_btc"])) > BITCOIN_EXPOSURE_BTC_TOLERANCE:
        problems.append(error(f"{where}#top100", f"exposed_btc and not_exposed_btc sum to {whole:,.2f}, not to "
                                                 f"checked_btc {totals['checked_btc']:,.2f}"))
    if totals["exposed_addresses"] + totals["not_exposed_addresses"] != totals["checked"]:
        problems.append(error(f"{where}#top100", "exposed_addresses and not_exposed_addresses do not sum to checked"))
    problems += _check_bitcoin_exposure_by_type(data, rows, where)
    return problems


def _check_bitcoin_exposure_by_type(data: dict, rows: list[dict], where: str) -> list[Problem]:
    """The by-type split against the same rows: a type's count and its bitcoin both come from them."""
    by_type = data.get("by_type")
    if not isinstance(by_type, list) or not by_type:
        return [error(f"{where}#by_type", "missing or empty")]
    counted: dict[str, list] = {}
    for row in rows:
        tally = counted.setdefault(str(row.get("type", "")), [0, 0.0])
        tally[0] += 1
        tally[1] += float(row.get("balance_btc") or 0)
    problems = []
    for index, shown in enumerate(by_type):
        if not isinstance(shown, dict):
            problems.append(error(f"{where}#by_type[{index}]", "not an object"))
            continue
        name = str(shown.get("type", ""))
        if name not in counted:
            problems.append(error(f"{where}#by_type[{index}]", f"type {name!r} is in no address row"))
            continue
        addresses, amount = counted[name]
        if shown.get("addresses") != addresses:
            problems.append(error(f"{where}#by_type[{index}]",
                                  f"{name} says {shown.get('addresses')} addresses, the rows give {addresses}"))
        if abs(float(shown.get("btc") or 0) - amount) > BITCOIN_EXPOSURE_BTC_TOLERANCE:
            problems.append(error(f"{where}#by_type[{index}]",
                                  f"{name} says {shown.get('btc')} BTC, the rows sum to {amount:,.2f}"))
    listed = {str(shown.get("type", "")) for shown in by_type if isinstance(shown, dict)}
    problems += [error(f"{where}#by_type", f"type {name!r} has address rows but no line")
                 for name in sorted(counted) if name not in listed]
    return problems


# --- v3: assumptions page and signature sizes (pq-roadmap-site-v3#D29, #D37, §4) ----------------


def _check_assumptions(site: Site) -> list[Problem]:
    """data/assumptions.json: each row names a classical algorithm once; no cell is empty (cited, or a dated none)."""
    data = site.assumptions
    if not data:
        return []
    problems = []
    for key in ("intro", "note"):
        if not (isinstance(data.get(key), list) and data[key] and all(isinstance(item, str) and item for item in data[key])):
            problems.append(error(f"assumptions.json#{key}", "must be a non-empty list of paragraphs"))
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        return problems + [error("assumptions.json", "rows is not a non-empty list")]
    seen: set[str] = set()
    for index, row in enumerate(rows):
        algo_id = row.get("algorithm") if isinstance(row, dict) else None
        where = f"assumptions.json#{algo_id or index}"
        if not isinstance(row, dict):
            problems.append(error(where, "row is not an object"))
            continue
        if algo_id not in site.algorithms:
            problems.append(error(where, f"algorithm {algo_id!r} is not an id of algorithms.json"))
        elif not site.algorithms[algo_id].get("classical"):
            problems.append(error(where, f"algorithm {algo_id!r} is not a classical scheme"))
        if algo_id in seen:
            problems.append(error(where, "algorithm listed twice"))
        seen.add(algo_id)
        for cell_key in ASSUMPTION_CELLS:
            problems += _check_assumption_cell(row.get(cell_key), f"{where} {cell_key}")
    return problems


def _check_assumption_cell(cell: object, where: str) -> list[Problem]:
    if not isinstance(cell, dict):
        return [error(where, "missing cell: {text, refs} or {none_searched: YYYY-MM-DD}")]
    if "none_searched" in cell:
        if set(cell) != {"none_searched"} or not (isinstance(cell["none_searched"], str) and FULL_ISO_DATE.match(cell["none_searched"])):
            return [error(where, "a none cell is exactly {none_searched: YYYY-MM-DD}")]
        return []
    if not (isinstance(cell.get("text"), str) and cell["text"].strip()):
        return [error(where, "empty cell: no text")]
    if not (isinstance(cell.get("refs"), list) and cell["refs"]):
        return [error(where, "a figure cell must cite at least one reference")]
    return []


def _check_signature_sizes(site: Site) -> list[Problem]:
    """An algorithm's optional `signature_sizes`: integer byte sizes > 0, a category or classical level, cited."""
    problems = []
    for algo_id, algorithm in site.algorithms.items():
        rows = algorithm.get("signature_sizes")
        if rows is None:
            continue
        where = f"algorithms.json#{algo_id} signature_sizes"
        if not isinstance(rows, list) or not rows:
            problems.append(error(where, "is not a non-empty list"))
            continue
        for index, row in enumerate(rows):
            problems += _check_size_row(row, f"{where}[{index}]", site)
    return problems


KEM_KINDS = ("classical", "post-quantum", "hybrid")


def _check_kem_sizes(site: Site) -> list[Problem]:
    """An algorithm's optional `kem_sizes`: integer byte sizes > 0 (key, ciphertext, shared secret), a level, cited.

    A classical or hybrid row names its scheme (`scheme`); a hybrid's level may be "not stated" by its source."""
    problems = []
    for algo_id, algorithm in site.algorithms.items():
        rows = algorithm.get("kem_sizes")
        if rows is None:
            continue
        where = f"algorithms.json#{algo_id} kem_sizes"
        if not isinstance(rows, list) or not rows:
            problems.append(error(where, "is not a non-empty list"))
            continue
        for index, row in enumerate(rows):
            here = f"{where}[{index}]"
            if not isinstance(row, dict):
                problems.append(error(here, "not an object"))
                continue
            kind = row.get("kind", "post-quantum")
            if kind not in KEM_KINDS:
                problems.append(error(here, f"kind {kind!r} is not one of {KEM_KINDS}"))
            if kind != "post-quantum" and not (isinstance(row.get("scheme"), str) and row["scheme"].strip()):
                problems.append(error(here, "a classical or hybrid row must name its scheme"))
            if not (isinstance(row.get("set"), str) and row["set"].strip()):
                problems.append(error(here, "no parameter set name"))
            category = row.get("category")
            if not ((isinstance(category, int) and not isinstance(category, bool) and category in SIGNATURE_CATEGORIES)
                    or (isinstance(category, str) and CLASSICAL_LEVEL.match(category))
                    or (kind == "hybrid" and category == "not stated")):
                problems.append(error(here, f"category {category!r} is not 1, 2, 3, 5 or a level such as '128 bits'"))
            for key in ("public_key", "ciphertext", "shared_secret"):
                if not _is_positive_int(row.get(key)):
                    problems.append(error(here, f"{key} is not an integer number of bytes > 0: {row.get(key)!r}"))
            refs = row.get("refs")
            if not (isinstance(refs, list) and refs):
                problems.append(error(here, "cites no reference"))
            else:
                problems += [error(here, f"reference {ref_id!r} is not in references/algorithms.json")
                             for ref_id in refs if ref_id in site.refs and site.ref_files[ref_id] != "algorithms"]
    return problems


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _check_size_row(row: object, where: str, site: Site) -> list[Problem]:
    if not isinstance(row, dict):
        return [error(where, "not an object {set, category, public_key, signature, per_key?, refs}")]
    problems = []
    if not (isinstance(row.get("set"), str) and row["set"].strip()):
        problems.append(error(where, "no parameter set name"))
    category = row.get("category")
    if category is None:
        searched = row.get("level_searched")
        if not (isinstance(searched, str) and FULL_ISO_DATE.match(searched)):
            problems.append(error(where, "category is null without a level_searched YYYY-MM-DD date"))
    elif isinstance(category, bool) or not (category in SIGNATURE_CATEGORIES if isinstance(category, int)
                                             else isinstance(category, str) and CLASSICAL_LEVEL.match(category)):
        problems.append(error(where, f"category {category!r} is neither 1, 2, 3, 5 nor a level such as '128 bits'"))
    for key in ("public_key", "signature"):
        if row.get(key) == "not printed":  # the standard gives only a formula; the note cites it (D27)
            if not (isinstance(row.get("note"), str) and "[[" in row["note"]):
                problems.append(error(where, f"{key} is 'not printed' but no note cites the formula"))
            continue
        if not _is_positive_int(row.get(key)):
            problems.append(error(where, f"{key} is not an integer number of bytes > 0: {row.get(key)!r}"))
    if "per_key" in row and not _is_positive_int(row["per_key"]):
        problems.append(error(where, f"per_key is not an integer > 0: {row['per_key']!r}"))
    if "stateful" in row and not isinstance(row["stateful"], bool):
        problems.append(error(where, "stateful is not true or false"))
    refs = row.get("refs")
    if not (isinstance(refs, list) and refs):
        problems.append(error(where, "cites no reference"))
    else:
        problems += [error(where, f"reference {ref_id!r} is not in references/algorithms.json")
                     for ref_id in refs if ref_id in site.refs and site.ref_files[ref_id] != "algorithms"]
    return problems


# --- diagrams (v3.1) -------------------------------------------------------------------------


def diagram_placements(site: Site, page: str, slot: str) -> list[str]:
    """The ids of the diagrams placed at `slot` of `page`, in the order of `data/diagrams.json`."""
    return [
        diagram_id for diagram_id, diagram in site.diagrams.items()
        if any(isinstance(place, dict) and place.get("page") == page and place.get("slot") == slot
               for place in diagram.get("placements") or [])
    ]


def svg_size(path: Path) -> tuple[int, int] | None:
    """An SVG's (width, height) from its `viewBox="0 0 w h"`, or None when it has none."""
    match = SVG_SIZE.search(path.read_text(encoding="utf-8", errors="replace"))
    return (int(match.group(1)), int(match.group(2))) if match else None


def svg_text_nodes(path: Path) -> list[str]:
    """Everything a drawing says, one entry per `<text>` element, in document order."""
    source = path.read_text(encoding="utf-8", errors="replace")
    return [html.unescape(node) for node in SVG_TEXT_NODE.findall(source)]


def _number_split_across_nodes(nodes: list[str]) -> tuple[str, str] | None:
    """A number broken across two adjacent text nodes, which would leave the figure check reading two fragments
    instead of the number and so silently blind. PlantUML emits one `<text>` per line of a label and has never
    split one here, so this fails loudly rather than letting the check quietly stop working (D424)."""
    for first, second in zip(nodes, nodes[1:]):
        if first and second and first[-1].isdigit() and second[0].isdigit():
            return first[-12:], second[:12]
    return None


def _drawn_magnitudes(nodes: list[str]) -> dict[str, str]:
    """The magnitudes a drawing states: {the number, separators stripped: the phrase it sits in}.

    Stripping a thousands separator changes no fact, and nothing else is normalised. In particular **a unit is
    never normalised**: a rule that maps "B" to "bytes" is the same rule that can map bytes to bits, and so could
    normalise two different facts into agreement. The check therefore compares how many, and never of what -- a
    drawing reading "80 bits" against a description reading "80 bytes" passes it (D424)."""
    text = " ".join(nodes)
    found: dict[str, str] = {}
    for match in DRAWN_NUMBER.finditer(text):
        token = match.group(1).replace(",", "")
        if float(token) < SMALLEST_DRAWN_MAGNITUDE:
            continue
        phrase = " ".join(text[max(0, match.start() - 30):match.end() + 20].split())
        found.setdefault(token, phrase)
    return found


def _stated_numbers(prose: str, standards: dict[str, dict]) -> set[str]:
    """Every number a figure's caption and description state, with `[[std:…]]` resolved to the document's own name
    so a drawing naming "FIPS 203" is satisfied by a description citing `[[std:fips-203]]`."""
    shown = STD_MARKER.sub(lambda match: f" {standards.get(match.group(1), {}).get('name') or match.group(1)} ", prose)
    shown = ANY_MARKER.sub(" ", shown)
    return {match.group(1).replace(",", "") for match in STATED_NUMBER.finditer(shown)}


def _check_diagrams(site: Site) -> list[Problem]:
    """Each diagram: a title, a caption and a prose description, an SVG whose size matches the data (and its
    portrait variant, if any), and at least one placement on a page that exists; a lesson's `[[fig:id]]`
    markers and the "marker" placements agree."""
    problems = []
    lesson_markers = {f"learn/{lesson['slug']}.html": set(FIG_MARKER.findall(lesson["html"])) for lesson in site.lessons}
    for diagram_id, diagram in site.diagrams.items():
        where = f"diagrams.json#{diagram_id}"
        for key in ("title", "caption"):
            if not isinstance(diagram.get(key), str) or not diagram[key].strip():
                problems.append(error(where, f"{key} missing"))
        if not is_prose(diagram.get("description")):
            problems.append(error(where, "description missing or not prose (paragraphs and bulleted lists)"))
        stated = _stated_numbers(plain_join([diagram.get("caption") or "", diagram.get("description") or ""]), site.standards)
        variants = [("", diagram)] + ([("-portrait", diagram["portrait"])] if isinstance(diagram.get("portrait"), dict) else [])
        for suffix, size in variants:
            path = DIAGRAM_DIR / f"{diagram_id}{suffix}.svg"
            if not path.is_file():
                problems.append(error(where, f"static/diagrams/{path.name} missing"))
                continue
            if svg_size(path) != (size.get("width"), size.get("height")):
                problems.append(error(where, f"{path.name} is {svg_size(path)}, the data says {size.get('width')} x {size.get('height')}"))
            # Every magnitude the drawing states, its description states too. A portrait variant is read as well:
            # it is a third place the same fact is written (D424).
            nodes = svg_text_nodes(path)
            split = _number_split_across_nodes(nodes)
            if split:
                problems.append(error(where, f"{path.name}: a number is split across two text nodes "
                                             f"({split[0]!r} then {split[1]!r}), so the figure check cannot read it"))
            for number, phrase in sorted(_drawn_magnitudes(nodes).items(), key=lambda item: float(item[0])):
                if number not in stated:
                    problems.append(error(where, f"{path.name} draws {number}, which its caption and description do "
                                                 f'not state: "{phrase}"'))
        placements = diagram.get("placements") or []
        if not placements:
            problems.append(error(where, "no placement: the diagram is on no page"))
        for place in placements:
            problems += _check_placement(diagram_id, place if isinstance(place, dict) else {}, site, lesson_markers, where)
    for page, found in lesson_markers.items():
        for diagram_id in found:
            if diagram_id not in site.diagrams:
                problems.append(error(page, f"[[fig:{diagram_id}]]: unknown diagram id"))
            elif page not in [place.get("page") for place in site.diagrams[diagram_id].get("placements") or [] if place.get("slot") == "marker"]:
                problems.append(error(page, f"[[fig:{diagram_id}]] without a 'marker' placement for this page in diagrams.json"))
    return problems


def _check_placement(diagram_id: str, place: dict, site: Site, lesson_markers: dict[str, set[str]], where: str) -> list[Problem]:
    page, slot = str(place.get("page", "")), str(place.get("slot", ""))
    label = f"placement {page} / {slot}"
    if slot == "summary":
        algo_id = page.removeprefix("algorithms/").removesuffix(".html")
        ok = page.startswith("algorithms/") and algo_id in site.algorithms
    elif slot == "intro":
        # A category page's intro, or a dedicated chain page's one diagram slot (D381): that page has one picture
        # and it stands at the top, so it needs no slot name of its own.
        ok = page.removesuffix(".html") in site.categories or page in CHAIN_PAGES.values()
    elif slot.startswith("entry:"):
        entries = (site.categories.get(page.removesuffix(".html")) or {}).get("entries", [])
        ok = any(entry.get("id") == slot.removeprefix("entry:") for entry in entries)
    elif slot == "marker":
        ok = diagram_id in lesson_markers.get(page, set())
        if not ok:
            return [error(where, f"{label}: the lesson has no [[fig:{diagram_id}]] marker")]
    else:
        return [error(where, f"{label}: unknown slot (one of {', '.join(DIAGRAM_SLOTS)} or entry:<id>)")]
    return [] if ok else [error(where, f"{label}: no such page or entry")]
