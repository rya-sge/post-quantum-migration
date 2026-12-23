# Changelog

What changed on the Post-quantum migration tracker: what the site now claims that it did not claim before, the pages that show it, and the program that builds them.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The version numbers follow [Semantic Versioning](https://semver.org/spec/v2.0.0/), read as the Versioning section reads it for a site that publishes data rather than software anyone installs.

This is one document for both audiences, and the site's changelog page shows all of it. Each release lists the data first, then the program, the tests and the documentation, so a reader who follows the subject can stop where `Build` begins.

## What earns an entry

The data moves far more often than the program. If every edit became an entry this file would drown, so an entry is earned when the site's **answer** changes, not when the site's **paperwork** changes.

An entry is written when one of these changes:

- a **level** on any layer of any row;
- a **row, category, layer, column, page or lesson** added or removed;
- a **published figure** a reader could quote: a count, an amount, a rank, a deadline;
- a **rule the site states about itself**: what a level requires, what a page counts, which sources count.

No entry is written when only these change:

- the `as_of` or search date of a row whose levels and figures are unchanged, because the row already shows its own date;
- a source added to, or swapped on, a cell whose level and figures stay as they were;
- the wording of a cell that claims the same thing in other words;
- styling, layout, accessibility, tests and refactoring that leave every claim identical.

The one-line test: **would a reader who has already read the page read it differently?** If yes, it earns an entry. If the page says the same thing in other words, or says it as of a newer date, it does not.

A release with many level moves is grouped rather than flattened: one bullet per category, one sub-bullet per row that moved. Sixty one-line changes stay readable that way; sixty top-level bullets do not.

## Versioning

Nobody installs this project. It is a set of JSON data files and a program that renders them into static pages, so what a version can promise is about the pages and the figures on them, not about an API or a storage layout.

- **MAJOR** — a published address stops working, or a level stops meaning what it meant. A page URL retired or renamed, a category folded into another, the site moved to another host, or the nine-level scale redefined. These are the changes that break a reader's bookmark, another site's link, or a quotation somebody published with an access date.
- **MINOR** — the site covers something it did not cover. A page, a category, a row, a layer or a column of a table, a lesson, a glossary term, an algorithm page, or a feature a reader can use, such as the search page or a chart.
- **PATCH** — the site's answer about something it already covers changed. A level moved, a figure was corrected against its source, a rule was restated, or a defect was fixed.

The test to apply, in one line: **does the change add something to count, or change the answer of something already counted?** Something added is MINOR; a changed answer is PATCH.

A level moving from planned to testing is the most interesting thing that happens here, and it is still a PATCH. The version number ranks what a change breaks, not how much a reader cares; the entry itself is what carries the interest.

While the version is `0.x`, the scale and the page set are still settling, so a change the MAJOR rule describes may arrive in a MINOR release. The first `1.0.0` is the promise that it will not.

## Change types

Each bullet names its subject first, which is the category, the page or the row it is about.

- `Added` — a page, a category, a row, a layer, a lesson, a term, a feature.
- `Changed` — the subject moved. A project published something, and the site now says what the new sources say. What the site said before was right when it was written.
- `Fixed` — the site was wrong. A level, a figure or a statement was not right when it was published, and the entry says what the site said before as well as what it says now.
- `Removed` — a row, a page or a column taken out, with the reason.
- `Security` — the content security policy, browser storage, or anything a page would load from another host.
- `Build` — the program, the tests, the data checks and the publishing workflow, where no page changes.
- `Documentation` — the README, this file, or the decision log.

`Changed` and `Fixed` answer different questions, and a reader needs to be able to tell them apart: one says the world moved, the other says this site was wrong. That is why a `Fixed` entry states the old claim and a `Changed` entry does not.

A level entry names the row, the layer, and the level it left and the level it reached. It carries no source of its own: the row it names is where the sources live, and the entry is written in the same change as the row, so it can never describe a level the row's own sources do not support.

Every release heading carries its date, written `YYYY-MM-DD` as every date in the data is. Dates inside an entry are written in words, because the page shows an entry as prose.

## Unreleased

### Changed

- Blockchains:
  - Zcash — accounts, live to in production, on a count of version 7 transactions measured on Mainnet.
  - Sei — consensus, no plan to planned, after SIP-5 was rewritten to cover validator keys and set to Final; the accounts cell now says the proposal is Final rather than a draft, and both cells say the implementation still generates Ed25519 keys only.
  - Hyperliquid — accounts, no plan to testing, on a testnet key that signs beside an address's existing one, with a reference client in Hyperliquid's own GitHub organisation. Consensus keeps no plan: a technical proposal is promised for the first quarter of 2027 and names no scheme.
  - XDC — accounts, no plan to research, after XDC said seven signature approaches run on eight devnets, ML-DSA-44 for wallets among them. No devnet could be reached and the project's own branch puts wallet signatures outside its scope, so the row records the claim and says what was not confirmed.
- Privacy protocols:
  - RAILGUN — a reported move from BN254 to the BLS12 family is now in the row, with the staker vote not held and no timeline published. Both layers keep no plan: BLS12 curves are pairing-based, so the move changes the curve and not the quantum exposure.

### Fixed

- Blockchains — four rows said no post-quantum plan was found on a date after the plan had been published. In each case the plan was on a channel the search did not open, and the row now says so.
  - Filecoin — accounts and consensus, both no plan to planned. The row said "no post-quantum plan or FIP found (searched 2026-12-13)"; Filecoin had committed on 11 December 2026 to being fully quantum safe by the end of 2027, with accounts in the first phase.
  - Fraxtal — accounts, no plan to planned. The row said "no Fraxtal post-quantum plan was found (searched 2026-12-18)"; Frax had committed on 7 December 2026 to adopting Ethereum's frame transactions as soon as they are ready.
  - Pharos — accounts and consensus, both no plan to research. The row said no plan or proof of concept was found; Pharos had reported on 4 December 2026 a proof of concept that passed internal validation in November, with a devnet still to launch.
  - Mantle — accounts, no plan to research. The row said "no Mantle post-quantum source found" and cited a news report instead; Mantle's own article of 3 December 2026 says the same things the report did, and is now the source.
- Blockchains — three consensus cells said no post-quantum plan was found when the project had published one that leaves these keys out. They move to not covered, the first use of a level the site has always defined, and each cell now names the plan and says which layer it excludes. Not covered sits in the same no plan band as none, so the bands, the colours and the Gaps figures are unchanged; what is new on the page is a Not covered segment of three in the table's overview.
  - QANplatform — consensus, no plan to not covered. QAN settled its consensus client by selecting Lighthouse and chose to keep its post-quantum logic outside it, in XLINK; its validators are enrolled and started on BLS keys.
  - Mantle — consensus, no plan to not covered. Mantle's plan stages the multisig that controls contract upgrades and names no key that posts blocks.
  - Fraxtal — consensus, no plan to not covered. Frax's plan names the accounts, the upgrade multisig and the DVN attestations, and not the sequencer or batcher keys.
- Blockchains — Pharos, the scheme of each validator key. The row said the documentation names no signature scheme for either key. It does, in the tool the validator pages point to: the domain key is Prime256v1 and the stabilizing key is BLS12381.
- Blockchains and Gaps — Zcash's ZIP 2005: the site said funds left in the Sprout, Sapling and Orchard pools become "permanently unspendable" once those protocols are switched off. The ZIP is conditional, and the pages now use its words: those funds "would not be" recoverable and "would be inaccessible after their respective protocols are disabled".

## [0.1.0] - 2026-12-22

### Summary

The first published version is the site as it stands on 22 December 2026, two weeks after the first commit of 9 December. It publishes 69 static pages built from the JSON data: 21 status categories holding 321 rows, with every level cited from one of 1,922 sources. Nothing was released before it, so this entry is an inventory of what the site contains, and every later release is read against it.

### Added

- **Status tables for 21 categories, 321 rows in all.** Each row rates one project per layer on a nine-level scale, and every level other than none, not covered and n/a cites a published source.
  - Networks: Blockchains (90 rows), Bitcoin layers (6), Rollup proofs (12), Permissioned ledgers (3), Privacy protocols (9).
  - Cross-chain and data: Bridges (23), Oracles (5).
  - Assets and staking: Stablecoins (7), Wrapped assets (6), Staking (17), Staking providers (5).
  - Wallets: Hardware wallets (16), Software wallets (18), Smart-contract wallets (10).
  - Custody, keys and exchanges: Custody (20), MPC wallets (10), HSM and cloud KMS (17), Software key management (4), Enclaves (14), Exchanges (19).
  - Transport and edge: CDNs and cloud edges (10).
- **The nine-level scale and the rules for reading it**, set out on the About page: what each level requires, how a level is assigned per layer, and why a dated "none" is a search that found nothing rather than a claim that no work exists.
  - Four colour bands, each level carrying a shape and a word as well as a colour, and its own texture in a chart, so no level is ever told apart by colour alone.
- **Home page:** where every category stands, a count per layer, and a "Dates to watch" list of the milestones closest ahead.
- **Guidance**, 15 rows of what standards bodies and governments have published, each deadline marked required, proposed or encouraged.
- **Timeline**, 209 dated announcements.
- **Gaps**, 18 gaps that cross categories, beside the gaps and takeaways each category table carries of its own.
- **References**, the 1,922 sources the rows cite, each with its publisher, its own publication date and the day it was read.
- **Search**, over the rows, the algorithms, the glossary, the lessons, the gaps, the guidance and the timeline.
- **Node upgrades**, the released and scheduled node versions that carry each chain's post-quantum work.
- **Bitcoin exposed keys**, the coins whose public key is already on the chain, counted from a dated chain read.
- **Learn:** seven lessons for readers without a cryptography background, a glossary of 102 terms offered as "?" help wherever a term appears, 24 algorithm pages with their security research, a page on what the classical schemes rest on, and a page tracking quantum hardware, estimates and deadlines.
- **About, Terms of use and Privacy policy**, and this changelog, with its own page in the About menu.
- 12 diagrams, each a static SVG with a caption and a text description.

### Security

- Every page carries a content security policy, and loads its styles, images, diagrams and both scripts from this site alone. It uses no web fonts and asks for nothing from another host.
- No cookies, no analytics, no tracking pixels, no form. The one thing kept in a browser is the theme a reader picks, under a single local-storage key, and choosing "Auto (system)" again deletes it.

### Build

- `build.py` turns `data/` and `content/` into the pages with the Python 3 standard library only, and then checks what it wrote: every internal link and fragment, every shipped file, every reference marker, and the policy on every page.
- `sitemap.xml` and `robots.txt` are written from the pages the build produced, never by hand. A page's `<lastmod>` comes from the data, never from the build day, so a rebuild that changed nothing moves no date.
- A test suite covers the data rules, the level rules, the page layout and the built pages, and the build refuses to write into a folder it did not produce.

### Documentation

- A README saying where each kind of data lives, and how to change a status, a level or a reference.
- A decision log recording every important choice with its date and who made it: the maintainer, an assistant default the maintainer accepted, or an assistant ruling under delegated authority.
