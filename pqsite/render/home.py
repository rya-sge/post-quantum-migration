"""The overview page, `index.html`: where each category stands, counted from the data, never typed by hand."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date

from ..sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, LEGEND, Site
from .base import (
    HOME_CATEGORIES_ANCHOR, SITE_NAME, PageContext, esc, human_date, legend_line, table_scroll, page, ref_list,
    status_badge, text_with_refs, time_tag,
)
from .category import LAYER_LABELS, SECONDARY_LAYERS
from .charts import Bar, Segment, stacked_chart
from .timeline import (
    DATES_TO_WATCH_ID, DATES_TO_WATCH_TITLE, dates_to_watch, dates_to_watch_list, event_anchor, event_date,
    event_date_words,
)

# LEGEND's order runs from most to least advanced; an entry is counted once, at its most advanced layer.
LEVEL_RANK = {level: rank for rank, level in enumerate(LEGEND)}
NOT_RECORDED = "not-recorded"
# The two lists of pq-plan73#D26 and #D70: the newest events, and the soonest announced dates.
WHAT_CHANGED_COUNT = 8
DATES_TO_WATCH_COUNT = 8
# Blockchains are counted once per layer, one row for accounts and one for consensus (N7, review §5.1),
# instead of once at the better of the two.
PER_LAYER_CATEGORIES = {"chains": ("accounts", "consensus")}


def render(site: Site, today: date | None = None) -> dict[str, str]:
    ctx = PageContext("index.html")
    sections = [
        _intro(site, ctx),
        # The anchor the Categories panel's last row links to (pq-plan74#D233). It is written here and not left to
        # `contents_list`, which only puts ids on the pages of PAGES_WITH_CONTENTS and does not reach this one.
        f'<h2 id="{HOME_CATEGORIES_ANCHOR}">Where each category stands</h2>',
        "<p>Each entry is counted once, at the most advanced status of its layers; a TLS transport layer is not counted. "
        "Blockchains are counted per layer: one row for accounts and one for consensus. The category page gives every layer.</p>",
        # The legend is the key to the bars below as well as to the table's columns (log D211); it carries the
        # "levels can be hard to tell apart" link the paragraph above used to repeat.
        legend_line(ctx),
        _overview_chart(site, ctx),
        _overview_table(site, ctx),
        _what_changed(site, ctx),
        _dates_to_watch(site, ctx, today or date.today()),
        _more_links(ctx),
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


OVERVIEW_CAPTION = "Entries per status, by category"


@dataclass(frozen=True)
class CountedRow:
    """One row of the home table, counted once and shown twice: in the table and as a bar above it."""
    category_id: str
    title: str
    layer: str | None  # the layer a per-layer row counts ("accounts"), None for a category counted once
    entries: int
    counts: Counter | None  # entries per level, NOT_RECORDED included; None while the category has no data

    @property
    def layer_words(self) -> str:
        return LAYER_LABELS.get(self.layer, self.layer).lower() if self.layer else ""

    @property
    def label(self) -> str:
        """The row in plain words: "Custody", "Blockchains: accounts"."""
        return f"{self.title}: {self.layer_words}" if self.layer else self.title


def counted_rows(site: Site) -> list[tuple[str, str, list[CountedRow]]]:
    """The home table's rows grouped as CATEGORY_SECTIONS lists them: (section id, section title, rows)."""
    return [(section_id, section_title, [row for category_id in categories for row in _category_rows(category_id, site)])
            for section_id, section_title, categories in CATEGORY_SECTIONS]


def _category_rows(category_id: str, site: Site) -> list[CountedRow]:
    category = site.categories.get(category_id)
    title = (category or {}).get("title") or CATEGORY_TITLES[category_id]
    if category is None:
        return [CountedRow(category_id, title, None, 0, None)]
    entries = category.get("entries", [])
    layers = PER_LAYER_CATEGORIES.get(category_id)
    if layers:
        return [CountedRow(category_id, title, layer, len(entries), Counter(layer_level(entry, layer) for entry in entries))
                for layer in layers]
    return [CountedRow(category_id, title, None, len(entries), Counter(entry_level(entry) for entry in entries))]


def _overview_chart(site: Site, ctx: PageContext) -> str:
    """One stacked bar per table row, its entries per level, the numbers in text as the table gives them
    (pq-readability-nav#D10).

    Its segments name no filter group, deliberately: the segment-to-filter control of log D241 belongs on a category
    page, where the table it would filter is. Here each bar already carries an `href` to its category, and the hero's
    two buttons answer "where do I start", so a third kind of control on this screen would compete with both. A
    `Segment(..., group=...)` in this function would be a mistake; `tests/test_table_filter.py` guards against one."""
    bars = [
        Bar(label=row.label, href=ctx.link(f"{row.category_id}.html"),
            segments=[Segment(level, row.counts[level], LEGEND[level].word) for level in LEGEND]
            + [Segment(NOT_RECORDED, row.counts[NOT_RECORDED], "not recorded")])
        for _, _, rows in counted_rows(site) for row in rows if row.counts is not None
    ]
    return stacked_chart(OVERVIEW_CAPTION, bars, "entries")


ENTRIES_HEADING = "Entries"


def _overview_table(site: Site, ctx: PageContext) -> str:
    head = f'<th scope="col">Category</th><th scope="col">{ENTRIES_HEADING}</th>'
    head += "".join(f'<th scope="col">{status_badge(level)}</th>' for level in LEGEND)
    groups = "\n".join(_section_body(section_id, section_title, rows, ctx) for section_id, section_title, rows in counted_rows(site))
    return (
        table_scroll(OVERVIEW_CAPTION) + '<table class="overview-table">\n'
        f"<caption>{OVERVIEW_CAPTION}</caption>\n"
        f"<thead><tr>{head}</tr></thead>\n{groups}\n</table></div>"
    )


def _section_body(section_id: str, section_title: str, rows: list[CountedRow], ctx: PageContext) -> str:
    """A section's rows in their own `<tbody>`, opened by a heading row the breadcrumbs link to (#D8)."""
    heading = (f'<tr class="section-row" id="s-{esc(section_id)}">'
               f'<th scope="rowgroup" colspan="{len(LEGEND) + 2}">{esc(section_title)}</th></tr>')
    return f"<tbody>\n{heading}\n" + "\n".join(_overview_row(row, ctx) for row in rows) + "\n</tbody>"


def layer_level(entry: dict, layer: str) -> str:
    """The level of one layer of an entry; "not-recorded" when the layer has no known level."""
    level = ((entry.get("layers") or {}).get(layer) or {}).get("level")
    return level if level in LEVEL_RANK else NOT_RECORDED


def _overview_row(row: CountedRow, ctx: PageContext) -> str:
    link = f'<a href="{ctx.link(f"{row.category_id}.html")}">{esc(row.title)}</a>'
    heading = f"{link}: {esc(row.layer_words)}" if row.layer else link
    if row.counts is None:
        return (f'<tr><th scope="row">{link}</th>'
                f'<td data-label="{ENTRIES_HEADING}" colspan="{len(LEGEND) + 1}" class="muted">data coming</td></tr>')
    return _count_row(heading, row.entries, row.counts)


def _count_row(heading: str, entries: int, counts: Counter) -> str:
    """One row of the table; every cell carries the `data-label` its card needs below the phone breakpoint (#D47)."""
    cells = "".join(_count_cell(counts[level], LEGEND[level].word) for level in LEGEND)
    unrecorded = f' <span class="muted">({counts[NOT_RECORDED]} not recorded)</span>' if counts[NOT_RECORDED] else ""
    return (f'<tr><th scope="row">{heading}</th>'
            f'<td data-label="{ENTRIES_HEADING}">{entries}{unrecorded}</td>{cells}</tr>')


def _count_cell(count: int, word: str) -> str:
    if not count:
        return f'<td data-label="{esc(word)}" class="muted" aria-label="0 {esc(word)}">0</td>'
    return f'<td data-label="{esc(word)}" aria-label="{count} {esc(word)}"><strong>{count}</strong></td>'


def _more_links(ctx: PageContext) -> str:
    links = (
        ("guidance.html", "Guidance and regulation", "what standards bodies and governments ask for, and by when"),
        ("timeline.html", "Timeline",
         "the dates that were ahead when the page was built, then the announcements and advisories, newest first"),
        ("gaps.html", "Gaps", "what each category still lacks"),
        ("algorithms/index.html", "Algorithms", "the post-quantum schemes and the classical ones they replace"),
    )
    items = "".join(f'<li><a href="{ctx.link(target)}">{esc(label)}</a>: {esc(what)}</li>' for target, label, what in links)
    return f"<h2>Also on this site</h2>\n<ul>{items}</ul>"


def _what_changed(site: Site, ctx: PageContext) -> str:
    """The newest timeline events, each date linking its group on the Timeline (pq-plan73#D26)."""
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)[:WHAT_CHANGED_COUNT]
    if not events:
        return ""
    items = "".join(_event_line(event, site, ctx) for event in events)
    return (f"<h2>What changed</h2>\n<ul class=\"timeline\">{items}</ul>\n"
            f'<p><a href="{ctx.link("timeline.html")}">The whole timeline</a></p>')


def _event_line(event: dict, site: Site, ctx: PageContext) -> str:
    when = str(event.get("date", ""))
    on_timeline = ctx.link(f"timeline.html#{event_anchor(when)}")
    dated = (f'<a href="{esc(on_timeline)}" aria-label="{esc(event_date_words(when))} on the timeline">'
             f"{event_date(when)}</a>")
    what = text_with_refs({"text": event.get("what", ""), "refs": event.get("refs", [])}, site, ctx)
    return f'<li>{dated} <strong>{esc(event.get("who", ""))}</strong>: {what}</li>'


def _dates_to_watch(site: Site, ctx: PageContext, build_day: date) -> str:
    """The soonest announced dates, the whole list living on the Timeline (pq-plan73#D70)."""
    items = dates_to_watch(site, build_day)
    if not items:
        return ""
    shown = items[:DATES_TO_WATCH_COUNT]
    rest = (f' <a href="{ctx.link(f"timeline.html#{DATES_TO_WATCH_ID}")}">All {len(items)} dates to watch</a>.'
            if len(items) > len(shown) else "")
    return (
        f"<h2>{esc(DATES_TO_WATCH_TITLE)}</h2>\n"
        f"<p>The {len(shown)} soonest dates a source has set, as they stood on "
        f"{human_date(build_day.isoformat())}: network upgrades and migrations, and the deadlines "
        f"standards bodies have set. A company's own target for its products is not here.{rest}</p>\n"
        + dates_to_watch_list(shown, site, ctx)
    )
