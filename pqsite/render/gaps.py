"""The Gaps page, `gaps.html`: what each category still lacks, then the gaps that cut across categories (pq-roadmap-site#D8).

One section per category, in the site's category order, from its file's `gaps`; then the cross-category gaps of
`data/gaps.json`. Each gap shows its references; each category section links back to the category page. A gap's
`text` is a string, or a prose list: a lead paragraph and bullets (pq-guidance-bridges#D57).
"""

from __future__ import annotations

from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, item_html, page, ref_list

TITLE = "Gaps"
CROSS_CATEGORY_ANCHOR = "cross-category"


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("gaps.html")
    intro = (
        "<p>What is still missing on the way to post-quantum security: projects with no published plan, "
        "layers left out of a plan, and dependencies that keep a migrated system exposed. "
        "Each gap cites its evidence; the category pages give the full status.</p>"
    )
    contents = " · ".join(
        [f'<a href="#g-{esc(category_id)}">{esc(_category_title(category_id, site))}</a>' for category_id in CATEGORY_TITLES]
        + [f'<a href="#{CROSS_CATEGORY_ANCHOR}">Across categories</a>']
    )
    sections = [_category_section(category_id, site, ctx) for category_id in CATEGORY_TITLES]
    sections.append(_cross_category_section(site, ctx))
    body = "\n".join([intro, f'<p class="gap-index">{contents}</p>', *sections, ref_list(site, ctx)])
    return {ctx.path: page(TITLE, body, site, ctx)}


def _category_title(category_id: str, site: Site) -> str:
    return (site.categories.get(category_id) or {}).get("title") or CATEGORY_TITLES[category_id]


def _category_section(category_id: str, site: Site, ctx: PageContext) -> str:
    title = esc(_category_title(category_id, site))
    gaps = (site.categories.get(category_id) or {}).get("gaps", [])
    back = f'<p class="to-category"><a href="{ctx.link(f"{category_id}.html")}">{title}: full status</a></p>'
    return f'<section id="g-{esc(category_id)}">\n<h2>{title}</h2>\n{_gap_list(gaps, site, ctx)}\n{back}\n</section>'


def _cross_category_section(site: Site, ctx: PageContext) -> str:
    return (
        f'<section id="{CROSS_CATEGORY_ANCHOR}">\n<h2>Across categories</h2>\n'
        f"<p>Gaps that only show when the categories are read together.</p>\n{_gap_list(site.gaps, site, ctx)}\n</section>"
    )


def _gap_list(gaps: list[dict], site: Site, ctx: PageContext) -> str:
    if not gaps:
        return '<p class="muted">No gap recorded yet.</p>'
    return "<ul>" + "".join(f"<li>{item_html(gap, site, ctx)}</li>" for gap in gaps) + "</ul>"
