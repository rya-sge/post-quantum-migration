"""The committed rank and price fixtures, and the switch that hands them to the suites that build the real site.

The real rank and price files live outside the repository (`sitedata.DEFAULT_RANK_FILE`, `DEFAULT_PRICE_FILE`), so a
fresh checkout such as CI's has neither. Setting `PQ_FIXTURE_RANKS=1` passes these made-up fixtures instead
(plan pq-improvement-report#D28). Without the variable nothing changes: a local run reads the real files and is as
strict as before.
"""

from __future__ import annotations

import os
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
# Keyed by CoinMarketCap id, made-up ranks; test_data_v2 keeps it in step with the chains that carry a cmc_id.
FIXTURE_RANK_FILE = FIXTURES_DIR / "market-rank-72.json"
# A made-up bitcoin price: no real market data is committed.
FIXTURE_PRICE_FILE = FIXTURES_DIR / "bitcoin-price-made-up.json"
FIXTURE_SWITCH = "PQ_FIXTURE_RANKS"


def fixtures_requested() -> bool:
    return os.environ.get(FIXTURE_SWITCH) == "1"


def build_market_args() -> list[str]:
    """The `build.py` arguments that point at the fixtures when they are requested; none otherwise."""
    if not fixtures_requested():
        return []
    return ["--rank-file", str(FIXTURE_RANK_FILE), "--price-file", str(FIXTURE_PRICE_FILE)]


def load_market_kwargs() -> dict[str, Path]:
    """The `sitedata.load` keyword arguments that point at the fixtures when they are requested; none otherwise."""
    if not fixtures_requested():
        return {}
    return {"rank_file": FIXTURE_RANK_FILE, "price_file": FIXTURE_PRICE_FILE}
