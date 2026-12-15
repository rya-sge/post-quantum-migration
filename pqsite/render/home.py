"""The overview page, `index.html`: where each category stands, counted from the data, never typed by hand."""

from __future__ import annotations

from collections import Counter

from ..sitedata import CATEGORY_TITLES, LEGEND, Site
from .base import SITE_NAME, PageContext, esc, table_scroll, page, ref_list, status_badge, text_with_refs, time_tag
from .category import LAYER_LABELS, SECONDARY_LAYERS

# LEGEND's order runs from most to least advanced; an entry is counted once, at its most advanced layer.
LEVEL_RANK = {level: rank for rank, level in enumerate(LEGEND)}
NOT_RECORDED = "not-recorded"
LATEST_NEWS_COUNT = 5
# Blockchains are counted once per layer, one row for accounts and one for consensus (N7, review §5.1),
# instead of once at the better of the two.
PER_LAYER_CATEGORIES = {"chains": ("accounts", "consensus")}


def render(site: Site) -> dict[str, str]:
    ctx = PageContext("index.html")
    sections = [
        _intro(site, ctx),
        "<h2>Where each category stands</h2>",
        "<p>Each entry is counted once, at the most advanced status of its layers; a TLS transport layer is not counted. "
        "Blockchains are counted per layer: one row for accounts and one for consensus. The category page gives every layer. "
        f'Levels can be hard to tell apart: <a href="{ctx.link("about.html#levels-note")}">see About</a>.</p>',
        _overview_table(site, ctx),
        _more_links(ctx),
        _latest_news(site, ctx),
        ref_list(site, ctx),
    ]
    return {ctx.path: page(SITE_NAME, "\n".join(section for section in sections if section), site, ctx)}


def _intro(site: Site, ctx: PageContext) -> str:
    snapshot = f"Snapshot of {time_tag(site.snapshot)}." if site.snapshot else "No data yet."
    return (
        "<p>This site tracks how blockchains, oracles, bridges, wallets, stablecoin issuers, custody providers and "
        "rollup proof systems are moving to post-quantum cryptography: which algorithm, by when, and what is still "
        "missing.</p>\n"
        "<p>Every status other than none, not covered and n/a cites at least one source; a &ldquo;none&rdquo; status gives "
        "the date of the search that found nothing. It gathers published sources and adds no hypotheses of its own; "
        f'see <a href="{ctx.link("about.html")}#what-this-site-is">About</a>. It is a snapshot prepared with Claude, '
        "not investment advice and not a security audit of any project.</p>\n"
        f'<p class="as-of">{snapshot} New to the topic? Start with <a href="{ctx.link("learn/index.html")}">Learn</a>. '
        f'Other sites track the same migration: <a href="{ctx.link("about.html#other-trackers")}">other trackers</a>.</p>'
    )


def entry_level(entry: dict) -> str:
    """The most advanced level among an entry's counted layers, SECONDARY_LAYERS skipped (pq-provider-split-paths#D4);
    "not-recorded" when it has none."""
    levels = [cell.get("level") for layer, cell in (entry.get("layers") or {}).items()
              if layer not in SECONDARY_LAYERS and cell.get("level") in LEVEL_RANK]
    return min(levels, key=LEVEL_RANK.__getitem__, default=NOT_RECORDED)


def _overview_table(site: Site, ctx: PageContext) -> str:
    head = '<th scope="col">Category</th><th scope="col">Entries</th>'
    head += "".join(f'<th scope="col">{status_badge(level)}</th>' for level in LEGEND)
    rows = "\n".join(_overview_row(category_id, title, site, ctx) for category_id, title in CATEGORY_TITLES.items())
    return (
        table_scroll("Entries per status, by category") + '<table class="overview-table">\n'
        "<caption>Entries per status, by category</caption>\n"
        f"<thead><tr>{head}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n</table></div>"
    )


def layer_level(entry: dict, layer: str) -> str:
    """The level of one layer of an entry; "not-recorded" when the layer has no known level."""
    level = ((entry.get("layers") or {}).get(layer) or {}).get("level")
    return level if level in LEVEL_RANK else NOT_RECORDED


def _overview_row(category_id: str, title: str, site: Site, ctx: PageContext) -> str:
    category = site.categories.get(category_id)
    link = f'<a href="{ctx.link(f"{category_id}.html")}">{esc((category or {}).get("title") or title)}</a>'
    if category is None:
        return f'<tr><th scope="row">{link}</th><td colspan="{len(LEGEND) + 1}" class="muted">data coming</td></tr>'
    entries = category.get("entries", [])
    layers = PER_LAYER_CATEGORIES.get(category_id)
    if layers:
        return "\n".join(
            _count_row(f"{link}: {esc(LAYER_LABELS.get(layer, layer).lower())}", entries,
                       Counter(layer_level(entry, layer) for entry in entries))
            for layer in layers
        )
    return _count_row(link, entries, Counter(entry_level(entry) for entry in entries))


def _count_row(heading: str, entries: list, counts: Counter) -> str:
    cells = "".join(_count_cell(counts[level], LEGEND[level].word) for level in LEGEND)
    unrecorded = f' <span class="muted">({counts[NOT_RECORDED]} not recorded)</span>' if counts[NOT_RECORDED] else ""
    return f'<tr><th scope="row">{heading}</th><td>{len(entries)}{unrecorded}</td>{cells}</tr>'


def _count_cell(count: int, word: str) -> str:
    if not count:
        return f'<td class="muted" aria-label="0 {esc(word)}">0</td>'
    return f'<td aria-label="{count} {esc(word)}"><strong>{count}</strong></td>'


def _more_links(ctx: PageContext) -> str:
    links = (
        ("guidance.html", "Guidance and regulation", "what standards bodies and governments ask for, and by when"),
        ("timeline.html", "Timeline", "announcements and advisories, newest first"),
        ("gaps.html", "Gaps", "what each category still lacks"),
        ("algorithms/index.html", "Algorithms", "the post-quantum schemes and the classical ones they replace"),
    )
    items = "".join(f'<li><a href="{ctx.link(target)}">{esc(label)}</a>: {esc(what)}</li>' for target, label, what in links)
    return f"<h2>Also on this site</h2>\n<ul>{items}</ul>"


def _latest_news(site: Site, ctx: PageContext) -> str:
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)[:LATEST_NEWS_COUNT]
    if not events:
        return ""
    items = "".join(
        f'<li>{time_tag(str(event.get("date", "")))} <strong>{esc(event.get("who", ""))}</strong>: '
        f'{text_with_refs({"text": event.get("what", ""), "refs": event.get("refs", [])}, site, ctx)}</li>'
        for event in events
    )
    return f'<h2>Latest news</h2>\n<ul class="timeline">{items}</ul>\n<p><a href="{ctx.link("timeline.html")}">The whole timeline</a></p>'
