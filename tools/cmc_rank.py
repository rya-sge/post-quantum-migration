#!/usr/bin/env python3
"""Turn a CoinMarketCap listings file into the site's rank file (pq-roadmap-site-v2 §3.2, #D5).

    python3 -I tools/cmc_rank.py <listings file> [--out <rank file>] [--data <data dir>]

The listings file is what `cmc.py listings --limit 200 --out <file>` (the crypto-market-data skill) writes:
{source, endpoint, keyless, fetched_at, api_timestamp, credit_count, coins: [{rank, id, name, symbol, slug, platform}]}.
This tool makes no network call and reads no key. It writes `{"source", "as_of", "ranks": {"<cmc_id>": rank}}`
for the chains' `cmc_id` only, never the listings themselves, to `~/.cache/pq-roadmap/market-rank.json` by
default: outside the repository, never committed. Then it prints the top-50 coins that are a chain's own currency
(no `platform`) and have no chain row yet. Run by hand when the data is refreshed, never by `build.py`.
"""

import sys
from pathlib import Path

# -I puts neither this folder nor the cwd on sys.path.
REPO_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_DIR))

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402

from pqsite import sitedata  # noqa: E402

TOP_COINS = 50


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        listings = json.loads(args.listings.read_text(encoding="utf-8"))
        coins = listings["coins"]
        as_of = str(listings["fetched_at"])[:10]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {args.listings} is not a cmc.py listings file: {exc}", file=sys.stderr)
        return 1
    if listings.get("keyless"):
        print("error: a keyless listings file may not be published; run cmc.py with the key", file=sys.stderr)
        return 1
    chains = _chains_with_cmc_id(args.data)
    rank_by_cmc_id = {coin["id"]: coin["rank"] for coin in coins if coin.get("id") is not None and coin.get("rank") is not None}
    ranks = {str(cmc_id): rank_by_cmc_id[cmc_id] for cmc_id in sorted(chains) if cmc_id in rank_by_cmc_id}
    rank_file = {"source": listings.get("source") or "CoinMarketCap", "as_of": as_of, "ranks": ranks}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(rank_file, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {len(ranks)} of {len(chains)} chains with a cmc_id ranked, as of {as_of}")
    for cmc_id in sorted(set(chains) - set(rank_by_cmc_id)):
        print(f"not in the listings: {chains[cmc_id]} (cmc_id {cmc_id})")
    _print_missing_top_chains(coins, chains)
    return 0


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write the site's market-cap rank file from a cmc.py listings file.")
    parser.add_argument("listings", type=Path, help="the listings file cmc.py wrote")
    parser.add_argument("--out", type=Path, default=sitedata.DEFAULT_RANK_FILE,
                        help=f"rank file to write (default: {sitedata.DEFAULT_RANK_FILE})")
    parser.add_argument("--data", type=Path, default=REPO_DIR / "data", help="data folder (default: data)")
    return parser.parse_args(argv)


def _chains_with_cmc_id(data_dir: Path) -> dict[int, str]:
    """cmc_id -> chain entry id, read through `sitedata.load`, the one entry to the data."""
    site = sitedata.load(data_dir, data_dir.parent / "content", rank_file=Path(os.devnull))
    entries = (site.categories.get("chains") or {}).get("entries", [])
    return {entry["cmc_id"]: entry.get("id", "?") for entry in entries if isinstance(entry.get("cmc_id"), int)}


def _print_missing_top_chains(coins: list[dict], chains: dict[int, str]) -> None:
    missing = [coin for coin in coins
               if coin.get("rank") is not None and coin["rank"] <= TOP_COINS and coin.get("platform") is None and coin.get("id") not in chains]
    print(f"top-{TOP_COINS} own-currency coins with no chain row: {len(missing)}")
    for coin in sorted(missing, key=lambda coin: coin["rank"]):
        print(f"  {coin['rank']:>3}  {coin.get('name')} ({coin.get('symbol')}), cmc_id {coin.get('id')}, slug {coin.get('slug')}")


if __name__ == "__main__":
    sys.exit(main())
