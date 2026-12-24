"""Data to HTML: the registry of page groups and the one call that writes them all (plan §3.2, §3.7).

Each page-group module exposes `render(site) -> {output path: html}`; P2 seats each own one or two.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from ..sitedata import Site
from . import (
    algorithms, bitcoin_exposure, category, chain_pages, changelog, gaps, guidance, home, learn, node_upgrades,
    quantum, references, search, static_pages, terms, timeline,
)

PAGES: dict[str, Callable[[Site], dict[str, str]]] = {
    "home": home.render,
    "category": category.render,
    "guidance": guidance.render,
    "timeline": timeline.render,
    "learn": learn.render,
    "quantum": quantum.render,  # pq-roadmap-site-v3#D34
    "node-upgrades": node_upgrades.render,  # pq-plan73#D12
    "bitcoin-exposure": bitcoin_exposure.render,  # D258
    "chain-pages": chain_pages.render,  # D381: one dedicated page per chain of CHAIN_PAGES
    "algorithms": algorithms.render,
    "terms": terms.render,
    "gaps": gaps.render,
    "references": references.render,
    "search": search.render,
    "static": static_pages.render,
    "changelog": changelog.render,  # D325
}


def render_site(site: Site, out_dir: Path) -> list[Path]:
    """Write every page of every group under `out_dir`; two groups claiming one path is a bug, raised."""
    written: dict[str, str] = {}
    for group, render_group in PAGES.items():
        for relative, page_html in render_group(site).items():
            if relative in written:
                raise ValueError(f"{relative} written by both {written[relative]} and {group}")
            written[relative] = group
            path = Path(out_dir) / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(page_html, encoding="utf-8")
    return [Path(out_dir) / relative for relative in written]
