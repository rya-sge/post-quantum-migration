# Post-quantum roadmap tracker

A static website that follows the post-quantum migration of blockchains, oracles,
cross-chain bridges, hardware and software wallets, stablecoin issuers, custody
providers and rollup proof systems. Every status cites its source.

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
| Algorithms | `data/algorithms.json` |
| Terms (the "?" help) | `data/terms.json` |
| X accounts | `data/accounts.json` (generated, see below) |
| Lessons | `content/learn/<nn>-<slug>.html` |

The categories are `chains`, `oracles`, `bridges`, `hardware-wallets`,
`stablecoins`, `software-wallets`, `custody` and `rollup-proofs`. Pages never
read the JSON themselves: `pqsite/sitedata.py` loads and validates it.

### Changing a status

1. Edit the entry in `data/categories/<category>.json`: the layer's `level`
   (`live`, `partial`, `planned`, `none`, `not-covered` or `na`), its `text`
   and `refs`, and `milestone`, `schemes`, `today` or `details` as needed.
2. Add each new source to `data/references/<category>.json` with the next free
   id of that file's prefix (`CH` chains, `OR` oracles, `BR` bridges, `HW`
   hardware wallets, `ST` stablecoins, `SW` software wallets, `CU` custody,
   `RP` rollup proofs, `GU` guidance, `TL` timeline, `AL` algorithms, `LE`
   learn, `TE` terms).
3. Cite it inside the text as `[[CH-012]]`, and list it in the cell's `refs`.
   `{{ml-dsa}}` adds the "?" help of a term from `data/terms.json`.
4. Set the entry's `as_of` to the date you checked it (see below).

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

### Regenerating the account list

`data/accounts.json` is an export of the curated X-account graph kept in the
`x-twitter` skill. Do not edit it by hand. Regenerate it with:

```bash
python3 -I ~/.claude/skills/x-twitter/scripts/xaccounts.py export data/accounts.json
```

### Build and check

```bash
python3 -I build.py --check
```

This validates the data and exits non-zero on any error. Warnings (such as
the same URL listed in two reference files) are printed but do not stop the
build. Then build the site:

```bash
python3 -I build.py
```

This empties and rewrites `docs/`, then checks the result: internal links,
the CSP meta tag, and no request to another host. To preview it locally:

```bash
python3 -m http.server --bind 127.0.0.1 --directory docs
```

### Publishing

GitHub Pages serves the `main` branch, folder `/docs`. Commit the rebuilt
`docs/` together with the data change that produced it.

## Privacy

The site sets no cookie, uses no browser storage, has no comment section and
makes no request to any third-party host. It is served by GitHub Pages, which
logs visitor IP addresses for security (see GitHub's privacy statement).

## Author

- X: [@ADCDIII](https://x.com/ADCDIII)
- LinkedIn: [ryan-sge](https://www.linkedin.com/in/ryan-sge)
