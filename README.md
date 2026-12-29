# Post-quantum migration tracker

A static website that follows the post-quantum migration of blockchains, oracles,
cross-chain bridges, hardware, software and smart-contract wallets, stablecoin issuers,
custody providers and rollup proof systems. Every status cites its source.

The site is built from JSON data files by `build.py` (Python 3 standard library
only, no other dependency) into `docs/`, which GitHub Pages serves.

## How to update

### Where the data lives

| What | File |
|---|---|
| One category (entries, gaps, takeaways) | `data/categories/<category>.json` |
| The sources a section cites | `data/references/<section>.json` |
| Guidance and regulation | `data/guidance.json` |
| News timeline | `data/timeline.json` |
| Cross-category gaps | `data/gaps.json` |
| Algorithms, with their security research | `data/algorithms.json` |
| Algorithm families | `data/families.json` |
| What the classical schemes rest on (`algorithms/assumptions.html`) | `data/assumptions.json` |
| Standards that become links | `data/standards.json` |
| Terms (the "?" help) | `data/terms.json` |
| Lessons | `content/learn/<nn>-<slug>.html` |
| Diagrams: caption, description, placements | `data/diagrams.json` (SVG in `static/diagrams/`, PlantUML source in `diagrams/`) |
| A dedicated chain page's own prose | `data/chain-pages/<chain>.json` (see below) |

The twenty-two categories are `bitcoin-layers`, `bridges`, `cdn`, `chains`,
`custody`, `enclaves`, `exchanges`, `hardware-wallets`, `hsm-kms`,
`mpc-wallets`, `oracles`, `passkey-authenticators`, `permissioned-ledgers`,
`privacy-protocols`, `rollup-proofs`, `smart-wallets`, `software-kms`,
`software-wallets`, `stablecoins`, `staking`, `staking-providers` and
`wrapped-assets`. The list
on disk is `data/categories/*.json`; the tests count it, so read it there
rather than from this paragraph. Pages never read the JSON themselves:
`pqsite/sitedata.py` loads and validates it.

### Finding what changed

Each tracked project is watched in three layers:

1. **Blogs and RSS feeds.** The `pqc-migration` skill's manifest
   (`~/.claude/skills/resources/pqc-migration/manifest.yaml`) holds 32
   project feeds, generated from the X-account graph, next to its standards
   and regulator pages (NIST, CISA, NCSC, IETF and others). Check them with the
   `resource-watch` skill:

   ```bash
   W=~/.claude/skills/resource-watch/scripts/watch_all.py
   python3 -I $W check --out <scratch folder> --only pqc
   ```

   It writes `REPORT.md` in that folder with the new items. To regenerate
   the feed list from the account graph:

   ```bash
   X=~/.claude/skills/x-twitter/scripts/xaccounts.py
   python3 -I $X watch-feeds --write
   ```

2. **X accounts**, read on demand with the `x-twitter` skill. Whom to
   follow for each topic is kept in that skill's account graph, not on the
   site: an account appears on the site only as the author of a cited
   reference.
3. **GitHub releases.** This watch type does not exist yet. Until it does,
   check a project's repository by hand when its row cites one.

Most projects have no watch page of their own yet, so a periodic search
for each one is still needed.

### Changing a status

1. Edit the entry in `data/categories/<category>.json`: the layer's `level`
   (`live`, `partial`, `planned`, `none`, `not-covered` or `na`), its `text`
   and `refs`, and `milestone`, `schemes`, `today` or `details` as needed.
2. Add each new source to `data/references/<category>.json` with the next free
   id of that file's prefix (`CH` chains, `OR` oracles, `BR` bridges, `HW`
   hardware wallets, `ST` stablecoins, `SW` software wallets, `SA`
   smart-contract wallets, `CU` custody, `RP` rollup proofs, `GU` guidance,
   `TL` timeline, `AL` algorithms, `LE` learn, `TE` terms, `PR` privacy
   protocols, `QC` quantum computers; the Quantum computers page reads
   `data/quantum.json`).
3. Cite it inside the text as `[[CH-0012]]`, and list it in the cell's `refs`.
   `{{ml-dsa}}` adds the "?" help of a term from `data/terms.json`.
4. Set the entry's `as_of` to the date you checked it (see below).

### Rollup stage (rollup proofs only)

The live/partial/planned/none levels stay the only post-quantum scale. The
rollup-proofs page adds a "Rollup stage (ETHBEAT)" column: each row carries
`"rollup_stage": {"stage": 0|1|2, "label": "...", "project": "...",
"as_of": "YYYY-MM-DD", "refs": ["RP-…"]}`, with the label and project name as
https://ethbeat.org/layer2s/summary shows them (Stage 0 "Full training
wheels", 1 "Limited training wheels", 2 "No training wheels"), or
`{"not_listed": "YYYY-MM-DD"}` when ETHBEAT does not list it. The category's
`stage_note` (`text`, `refs`) is shown under the table and must contain
"Decentralisation stage, not post-quantum readiness." A category without
`stage_note` gets no column; `build.py --check` enforces the rest.

### Upgrade path (blockchains only)

A row of `data/categories/chains.json` may carry a `path`: the ordered steps
of a migration that the chain's own project published (its core team, its
foundation or its improvement-proposal process). A path needs two or more
steps, kept in the order the project gives them.

- Each step is `{"text", "layer", "level", "date", "refs"}`. `layer` is
  `accounts`, `consensus` or `other` (a step that changes neither; its text
  says what it changes). `level` uses the same levels as a layer. `date` is
  `""` (shown as "No date"), `YYYY`, `YYYY-Qn` or `YYYY-MM`. Every step cites
  at least one reference.
- A row with a `path` also carries `old_keys`, `{"text", "refs"}`: what the
  plan does with keys that never move, cited, or `"Not stated"` with no refs.

The path renders as a numbered "Upgrade path" block in the row's details,
linked from the milestone cell. `build.py --check` rejects a malformed path,
a path on another page, and `old_keys` without a path.

### A dedicated chain page (blockchains only)

A chain listed in `CHAIN_PAGES` (`pqsite/sitedata.py`) gets a page of its own
at `chains/<chain>.html`, which gathers everything the site holds about it.
The Blockchains row keeps its summary and gains one link, the first item of
its details (D381, D382, D383).

**The page states no fact of its own.** Every level, date, byte size, count
and quoted proposal on it is rendered from the chain's row, from the
`algorithms.json` entries that row names, from `data/bitcoin-exposure.json`
and from `data/standards.json`. A correction to the row corrects the page in
the same build, and there is no second copy of any figure.

So `data/chain-pages/<chain>.json` holds the page's **prose only**:
`{"id", "title", "lead", "sections"}`, where `sections` is one prose lead per
section the page draws. The loader refuses two things in a lead, and both
refusals are the point:

- **a reference**, inline or in a `refs` key. Every factual claim on this site
  cites its source, so a block that may hold none cannot carry one. A claim
  the page needs belongs in the row, which cites.
- **a digit**, outside a `[[std:…]]` marker. A figure, date, version, byte
  size or parameter set typed here would be a copy of something the row
  states. The number inside a standard marker comes from `standards.json`.

Which sections a page draws is decided from the row by
`sitedata.chain_page_sections`, so one page shape fits a chain that has
shipped and a chain that is migrating: a section whose data the chain has not
got is absent, heading and lead included, and a lead written for such a
section is a build error rather than prose nobody reads. Adding a chain is
therefore: one entry in `CHAIN_PAGES`, one prose file, and a rebuild so the
sitemap gains the URL.

### Keys and transport (provider pages)

The provider pages (custody, MPC & wallet infrastructure, exchanges, HSM &
cloud KMS, secure enclaves, software key management) use the layers `keys`,
`chain-support` and `transport`, in that order (software key management has
`certificates` in place of `chain-support`).

Three provider categories do not follow that shape. **Staking providers** uses
`validator-keys`, `registration` and `chain-support`, because what a staking
provider holds is a validator key, not a customer's spending key (D260).
**CDN & edge** uses four transport legs of its own and sits in its own
navigation section, because a row there says what a connection is protected
by and never what a key is (D261). **Passkey authenticators** uses
`passkey-signing`, `smart-card-keys` and `attestation`, because it rates the
authenticator that holds a passkey, never the account the passkey controls
(D442).

- `keys`: the post-quantum algorithms a product uses for its keys (signing,
  key generation, storage, wrapping, backups). A key exchange never counts
  here; the key-technology label (`key_tech`) starts this cell.
- `transport`: a post-quantum or hybrid key exchange on the provider's own
  connections (TLS, SSH, its API). When nothing is found, the cell is `none`
  and its text ends "(searched YYYY-MM-DD)"; `na` only for a product with no
  network connection of its own, with the reason.
- `transport` is shown but never counted: it does not set a row's summary or
  the home page counts. A `uses` item whose purpose is key exchange belongs
  with a `transport` cell; the build warns otherwise.

### Short paragraphs

One idea per paragraph, at most about 3 sentences or 60 words; a run of
parallel items (risks, schemes, conditions, steps) becomes a lead sentence
and a list. `tests/test_paragraph_length.py` fails on any paragraph of the
built site over 80 words. Long prose fields take a list: a category `intro`
of plain strings is a lead paragraph and a bulleted list; a category `intro`
that holds a nested list, and a term's `long`, an algorithm's `summary`, a
family's `description`, a category's `legend_note` and the `stage_note`
`text`, are paragraphs (strings) and bulleted lists (nested lists of
strings).

### Diagrams

Each diagram in `data/diagrams.json` has a title, a short `caption`, a
`description` (prose: paragraphs and bulleted lists, the full text
alternative, shown in a `<details>` element) and its `placements`: an
algorithm page's `summary` slot, a category page's `intro` or
`entry:<id>` slot, or a lesson's `marker` slot, where the lesson holds
`[[fig:<id>]]` on its own line. Every box restates a cited source (D27); the
caption and description cite the references.

The SVGs are rendered by hand from `diagrams/<id>.puml` (all include
`_style.iuml`, the Okabe-Ito palette): `plantuml -tsvg <id>.puml`, then add
the font fallback (replace `font-family="'DejaVu Sans'"` with
`font-family="'DejaVu Sans', Verdana, sans-serif"`) and copy the file to
`static/diagrams/`. A `*-portrait.puml` variant is served below 40rem. The
build refuses an SVG whose size differs from the data, and any SVG with a
script, an event handler, an external font or a reference to another host
(`tests/test_diagrams.py`).

### Standards are links

Write a standard as a marker, never as plain text: `[[std:fips-204]]`
renders as a link to the standard's own page, with the standard's name as
its text. The id must be a row of `data/standards.json`
(`{id, name, url, body}`); add a row for a new standard, with the issuing
body's page as its `url`. This covers FIPS, NIST SP and IR, RFCs, IETF
drafts, EIPs, ERCs, BIPs, SIMDs, CIPs, CPSs, TIPs, NEPs and CAPs. A standard
marker is not a reference: a `live`, `partial` or `planned` cell still needs
a `[[CH-…]]`-style reference.

### Security research on an algorithm

Each entry of `data/algorithms.json` has a `security` list of
`{date, kind, finding, refs}`. `kind` is `paper`, `blog`, `news`, `advisory`
or `standard`. `finding` is one sober sentence on what the work shows, and
`refs` holds at least one `AL-…` reference. When nothing is found, leave the
list empty and set `security_searched` to the date of the search.

An entry may also carry `signature_sizes`, a list of
`{set, category, public_key, signature, per_key?, stateful?, note?, refs}`:
sizes are integers in bytes, copied from the cited standard; `category` is a
NIST category (1, 2, 3 or 5) or a level as its source states it, such as
`"128 bits"`, or `null` with `level_searched` set to the date of the search.
These rows fill the "Signature sizes compared" table of `algorithms/index.html`
and the "Sizes" section of the algorithm's page.

`data/assumptions.json` holds the rows of the assumptions page, one per
classical algorithm: each of `rests_on`, `designed`, `classical`, `pitfall`,
`quantum` and `exposes` is `{text, refs}` or, when nothing is published,
`{none_searched: "YYYY-MM-DD"}`.

### Reference rules

- **Primary sources first**: the organisation's own blog, docs, security
  page, press release, GitHub repository or official X account.
- Each reference has a `kind`: `official`, `x` (a post on X), `code`,
  `paper`, `media` or `third-party`. Media and third-party analyses are leads
  to a primary source, never the only basis of a status.
- A `live`, `partial` or `planned` cell must cite at least one reference.
- When nothing is found, set the level to `none` and end the text with
  "no published plan found (searched YYYY-MM-DD)", using the date of the
  search. The build checks that ending.
- Copy cryptographic claims (schemes, parameter sets, sizes) as the source
  states them, never inferred.
- Read X posts as plain links or quotes. The site never embeds them.

### Refreshing the dates

Every category file and every entry has an `as_of` date (YYYY-MM-DD). When you
re-check an entry, set its `as_of` to that day, even if nothing changed, and
set the category's `as_of` to the newest date in the file. The snapshot date
in the footer is the newest category `as_of`. References keep the date
published (`date`) and the date you read them (`accessed`).

### Listing what is out of date

```bash
python3 -I build.py --stale
```

This lists every row of every category whose `as_of` is more than 14 days
old, and every None cell whose "(searched YYYY-MM-DD)" date is. It reads the
data, writes nothing and always exits 0.

Pass `--days N` for another threshold, and `--today YYYY-MM-DD` to count from
another day. It runs only by hand: no scheduled job and no issue is made.

### Refreshing the market-cap ranks

The chains table can show each chain's CoinMarketCap rank. Only the rank is
used, never a price, market cap or volume. The rank file lives outside the
repository, at `~/.cache/pq-roadmap/market-rank.json`, and is never
committed. Without it the site builds unranked, sorted by name. To refresh
it:

1. Fetch the listings, one API call. The key is read from the
   `crypto-market-data` skill's `keys.init`, never from this repository:

   ```bash
   C=~/.claude/skills/crypto-market-data/scripts/cmc.py
   python3 -I $C listings --limit 200 --out <listings file>
   ```

   Keep the listings file outside the repository, for example as
   `~/.cache/pq-roadmap/listings-YYYY-MM-DD.json`.
2. Write the rank file from it:

   ```bash
   R=~/.claude/skills/crypto-market-data/scripts/cmc_rank.py
   python3 -I $R <listings file> --chains data/categories/chains.json
   ```

   It reads each chain's `cmc_id`, writes the rank file, and prints the
   top-50 coins that have no chain row yet.
3. Rebuild the site (next section). `build.py` stops with an error when a
   chain has a `cmc_id` and the rank file is missing or has no rank for it.

### Build and check

```bash
python3 -I build.py --check
python3 -I -m unittest discover -s tests -t .
```

The first validates the data and exits non-zero on any error. Warnings
(such as the same URL listed in two reference files) are printed but do not
stop the build. The second runs the test suite. Then build the site:

```bash
python3 -I build.py
```

This empties and rewrites `docs/`, then checks the result: internal links,
the CSP meta tag, no request to another host, and `docs/sitemap.xml`, which
the build writes from the pages it built and which must list each of them
once. To build elsewhere for a
look, pass `--out <folder>`. To preview it locally:

```bash
python3 -m http.server --bind 127.0.0.1 --directory docs
```

### Checks on GitHub

`.github/workflows/check.yml` runs on every push and pull request, on
Python 3.12, with a read-only token. It runs the three checks above: the data
check, a full build into a temporary folder, and the test suite. It publishes
nothing.

CI has no real rank or price file, so it passes two committed fixtures with
made-up values: `tests/fixtures/market-rank-72.json` and
`tests/fixtures/bitcoin-price-made-up.json`. Setting `PQ_FIXTURE_RANKS=1`
makes the suites that build the real site read them too. Without it, a local
run reads the real files and is as strict as before.

Every action is pinned by its full commit hash, with the release in a comment
beside it. GitHub's workflow lockfile is a possible later replacement for this
pinning; it is not used yet.

To run what CI runs, locally:

```bash
F=tests/fixtures
python3 -I build.py --check --rank-file $F/market-rank-72.json \
  --price-file $F/bitcoin-price-made-up.json
PQ_FIXTURE_RANKS=1 python3 -I -m unittest discover -s tests -t .
```

### Publishing

GitHub Pages serves the `main` branch, folder `/docs`, as committed; it
builds nothing and calls no API. Rebuild `docs/` only as the last commit
before a push that has been approved, so the published pages match the data
at that commit and carry the current ranks.

## Data files and the feed

Each build also writes the data behind the pages, listed on the site's Data
page (`data.html`):

- `docs/data/<category>.json` and `docs/data/<category>.csv`, one pair per
  category;
- `docs/data/references.json`, the references the rows cite;
- `docs/changelog.atom`, a feed of the changelog's releases.

They are written from the same data as the pages, so never edit them by hand.

## Corrections

A reader reports a mistake on X or through the correction form,
`.github/ISSUE_TEMPLATE/correction.yml`, linked from the About page. The form
asks for the category and row, the claim, and a primary source with its date.
Issues must be enabled on the repository for the link to work.

## Licence

- **Code, MIT** (see `LICENSE`): `pqsite/`, `build.py`, `tests/`,
  `templates/`, `static/*.js`, `static/*.css` and `diagrams/*.puml`.
- **Text and data,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**: `data/`, the
  page text in `docs/`, `static/diagrams/*.svg` and `decisions/`.
- Quotes and names from cited sources stay their owners'.
- The site's Terms of use page (`terms-of-use.html`) gives the same licences
  and a line to cite the site.

## Privacy

The site sets no cookie, has no comment section and no form, and makes no request to any
third-party host: fonts, styles, images and both scripts come from the site itself, and a
Content Security Policy in every page tells the browser to block anything else.

It runs two small local scripts, `site.js` (search, table sorting, the "Sort by"
control, row filters, the folded level filters on phones and the menus' keyboard
behaviour) and `theme.js` (the theme menu). Neither sends anything, and
every page reads and works without them. The only browser storage is the theme you pick
yourself. Words typed on the search page go into the address bar as `#q=...` so a search
can be linked, and the part after the `#` is never sent in a request.

It is served by GitHub Pages, which logs visitor IP addresses for security (see GitHub's
privacy statement). The site's own [Privacy policy](https://rya-sge.github.io/post-quantum-migration/privacy.html)
is the full version of this summary.

## Author

- X: [@ADCDIII](https://x.com/ADCDIII)
- LinkedIn: [ryan-sge](https://www.linkedin.com/in/ryan-sge)
