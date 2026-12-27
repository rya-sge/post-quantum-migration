"""The news timeline: dated events, newest first, in four periods (pq-roadmap-site-v3 D36, timeline.md §6).

Each period is an `<h2>`; inside it the events are grouped by month (`<h3 id="m-YYYY-MM">`), except before 2025,
where they are grouped by year (`<h3 id="y-YYYY">`). `event_anchor(date)` gives the group anchor of an event; the
Search page uses it too, so its links and the page's anchors cannot drift apart.

Every event shows its topic after its date (pq-readability-nav#D15). A month with more than `SPLIT_ABOVE` events is
grouped by day, under one `<h4 id="m-YYYY-MM-dDD">` per day with entries, newest first, with a day index and a
by-topic fold above them (log D321); the month anchor stays. This replaces the topic split of #D16, which left a
busy month with no date-ordered way in: December 2026's 76 entries sat in four topic lists. A chart of events per
month since January 2025 sits between the intro and the period nav (#D20).

The page opens with "Dates to watch" (pq-plan73#D70), the other direction in time: every date still ahead that a
source has set, grouped by year. `dates_to_watch` builds that list and the home page shows its first items
(`render/home.py`), so the two cannot drift apart. Periods older than the build day's year are folded (#D27).

Inside that section, "Within 30 days" highlights the few imminent blockchain dates as cards (log D236). It chooses
from `dates_to_watch`'s own list and adds the one thing the list cannot give: how far off each date is, counted from
the build day the section has just named (log D222). A source that set only a month, a quarter or a year counts to
the end of its period and says so, so a period is never dressed up as a day.
"""

from __future__ import annotations

from dataclasses import dataclass
from calendar import monthrange
from datetime import date, timedelta
from itertools import groupby

from ..sitedata import CATEGORY_SECTIONS, CATEGORY_TITLES, TIMELINE_TOPICS, Site, iso_date_fault, period_end
from .base import PageContext, esc, external_link, human_date, page, ref_list, text_with_refs, time_tag
from .charts import Bar, Segment, bar_chart
from .node_upgrades import CHAINS_CATEGORY, PAGE_PATH as NODE_UPGRADES_PAGE, TITLE as NODE_UPGRADES_TITLE

TITLE = "Timeline"

# Before this date, events are grouped by year; from it on, by month (a timeline date from 2025 on carries a month).
MONTHS_FROM = "2025"

# A month with more events than this is too long to scan as one list, and is grouped by day (log D321). It was split
# by topic instead (pq-readability-nav#D16); the threshold is the same one, so a single rule decides both that a month
# is busy and how it is then grouped.
SPLIT_ABOVE = 15

# The day group of a month-only entry inside a busy month: it has no day to sit under, so it heads its month.
NO_DAY_KEY = "nd"
NO_DAY_HEADING = "no day given"
MONTH_PRECISION = len("2026-12")

# (anchor, heading, first date in the period, first date after it), newest first. ISO dates, full or partial,
# compare correctly as strings: "2026-06-30" < "2026-07" <= "2026-07-01".
PERIODS = (
    ("p-2026-h2", "July–December 2026", "2026-07", "2027"),
    ("p-2026-h1", "January–June 2026", "2026", "2026-07"),
    ("p-2025", "2025", "2025", "2026"),
    ("p-before-2025", "Before 2025", "", "2025"),
)

# --- Dates to watch (pq-plan73#D70, #D51) -------------------------------------------------------

DATES_TO_WATCH_TITLE = "Dates to watch"
DATES_TO_WATCH_ID = "dates-to-watch"

# D70's first kind, "network upgrades and migrations": the rows of this section of CATEGORY_SECTIONS are networks, so
# a dated milestone on one of them is a date that network announced. Every other section holds companies and their
# products, whose milestone is that company's own target and is left out.
NETWORK_SECTION = "networks"

# A networks-section row whose dated milestone is nonetheless one person's or one company's own target, which D70
# leaves out, with the wording that makes it one. Keyed by (category id, row id), so the exclusion is visible and
# can be undone when the project itself announces a date.
TARGETS_NOT_NETWORK_DATES: dict[tuple[str, str], str] = {
    ("chains", "tron"): "“Q1 2027 (founder target)”: one person's stated intention, not a date the network announced",
}

# The Algorithms page's standards strip (page, anchor), where a standards deadline is shown in full
# (`render/algorithms.py`); the link test of the suite fails if either ever moves.
STANDARDS_DATES = ("algorithms/index.html", "standards-dates")

# The idea for this list, credited here and in the decision log (pq-plan73#D71). The post could not be read on
# 16 December 2026, so it is linked and never quoted.
IDEA_SOURCE = ("https://x.com/hosseeb/status/2133048367219691619", "a post on X by hosseeb")

# --- "Within 30 days": the imminent few, highlighted above the list (log D236) --------------------

# The maintainer's rule: "Within 30 days and top 5 blockchains". A date enters the band when its period ends within
# BAND_WITHIN_DAYS days of the build day, and at most BAND_MOST of them are shown.
#
# When no blockchain date falls in those 30 days the band widens to BAND_WIDER_MONTHS calendar months rather than
# disappearing (the maintainer, 2026-12-22: "30 days if nothing => add 3 months"). It vanished on 22 December when
# its one card, Aptos' 21 December proposal, aged out, and a reader who saw it the day before got no explanation.
# The heading and the paragraph always name the window actually used, so the page never implies 30 days when it
# is showing three months.
BAND_WITHIN_DAYS = 30
BAND_WIDER_MONTHS = 3
BAND_MOST = 5
BAND_TITLE = f"Within {BAND_WITHIN_DAYS} days"
BAND_WIDER_TITLE = f"Within {BAND_WIDER_MONTHS} months"
# The anchor names neither window, so it stays put when the band widens or narrows between builds.
BAND_ID = "dates-ahead"

# What counts as a blockchain date, by the page the item links. The Blockchains category's rows are blockchains, and
# every Node upgrades row is a chain of that same category (`_scheduled_upgrades` reads its names from it), so a
# scheduled activation is a blockchain date too. A rollup proof system, a Bitcoin layer and a standards deadline are
# not, so they stay in the list below and never enter the band.
BAND_PAGES = (f"{CHAINS_CATEGORY}.html", NODE_UPGRADES_PAGE)

# A date the source gives to the day: `period_end` is the day itself, so the countdown counts to the event.
DAY_PRECISION = len("2026-12-19")


@dataclass(frozen=True)
class DateToWatch:
    """One date still ahead that a source has set (pq-plan73#D70), ready for the home page and the Timeline.

    A row milestone's text already opens with its date in the source's own words (log D153), so `when` stays empty
    for one; an item whose text carries no date of its own has the build write it from `when`.

    `date` is that same date for every item, written or not: the band needs to know whether the source set a day or
    only a period, and `when` cannot say, being empty exactly when the text carries the date itself (log D236).
    """

    period_end: str  # the last day of the date's period, which orders the list (#D51)
    who: str  # who set the date: the network, the chain whose client it is, or the standards body
    where: str  # the category or page it belongs to, named so one milestone on two rows reads apart (#D51)
    page: str  # the page holding its detail
    anchor: str  # its anchor on that page
    text: str  # the source's own wording, markers not yet rendered
    refs: tuple[str, ...] = ()
    when: str = ""  # the date for the build to write, when the text does not open with it
    date: str = ""  # the source's own date, full or partial: "2026-12-19", "2026-12", "2026"

    @property
    def year(self) -> str:
        return self.period_end[:4]

    @property
    def to_the_day(self) -> bool:
        """Whether the source set a day. A month, a quarter or a year gives only the end of a period."""
        return len(self.date) == DAY_PRECISION


def dates_to_watch(site: Site, today: date | None = None) -> list[DateToWatch]:
    """Every announced date whose period has not ended on the build day, soonest period end first (#D70, #D51).

    `today` stands for the build day, as the checks of `sitedata` take it, so a test or a scratch check can pass one.
    """
    build_day = (today or date.today()).isoformat()
    milestones = _network_milestones(site)
    items = milestones + _scheduled_upgrades(site, milestones) + _standards_deadlines(site)
    ahead = [item for item in items if item.period_end >= build_day]
    return sorted(ahead, key=lambda item: (item.period_end, item.who, item.where))


def network_categories() -> tuple[str, ...]:
    """The category ids whose rows are networks, read from CATEGORY_SECTIONS rather than listed again."""
    for section_id, _title, categories in CATEGORY_SECTIONS:
        if section_id == NETWORK_SECTION:
            return categories
    raise KeyError(f"CATEGORY_SECTIONS has no {NETWORK_SECTION!r} section, which {DATES_TO_WATCH_TITLE} reads")


def _period_end_or_blank(when: object) -> str:
    """A date's period end, or "" for one the checks refuse, so a faulty date drops out instead of raising."""
    return "" if iso_date_fault(when) else period_end(str(when))


def _network_milestones(site: Site) -> list[DateToWatch]:
    """The dated milestones of the rows in the networks section, a person's or company's own target left out."""
    items = []
    for category_id in network_categories():
        for entry in (site.categories.get(category_id) or {}).get("entries", []):
            milestone = entry.get("milestone") or {}
            ends = _period_end_or_blank(milestone.get("date"))
            if not ends or (category_id, entry.get("id")) in TARGETS_NOT_NETWORK_DATES:
                continue
            items.append(DateToWatch(
                period_end=ends,
                who=str(entry.get("name") or entry.get("id", "")),
                where=CATEGORY_TITLES[category_id],
                page=f"{category_id}.html",
                anchor=f"row-{entry.get('id', '')}",
                text=str(milestone.get("text") or ""),
                refs=tuple(milestone.get("refs") or ()),
                date=str(milestone.get("date") or ""),
            ))
    return items


def _scheduled_upgrades(site: Site, milestones: list[DateToWatch]) -> list[DateToWatch]:
    """Every `scheduled` Node upgrades entry, except one a row milestone already shows: the same chain and the same
    period end say the same thing twice (the orchestrator's answer on T15's Q3, 2026-12-17)."""
    already_shown = {(item.anchor, item.period_end) for item in milestones}
    chain_names = {entry.get("id"): entry.get("name") or entry.get("id")
                   for entry in (site.categories.get(CHAINS_CATEGORY) or {}).get("entries", [])}
    items = []
    for entry in site.node_upgrades_newest_first():
        ends = _period_end_or_blank(entry.get("date"))
        chain_id = str(entry.get("chain", ""))
        anchor = f"chain-{chain_id}"
        if entry.get("status") != "scheduled" or not ends or (f"row-{chain_id}", ends) in already_shown:
            continue
        release = " ".join(part for part in (entry.get("client"), entry.get("version")) if part)
        items.append(DateToWatch(
            period_end=ends,
            who=f"{chain_names.get(chain_id, chain_id)} — {release}" if release else str(chain_names.get(chain_id, chain_id)),
            where=NODE_UPGRADES_TITLE,
            page=NODE_UPGRADES_PAGE,
            anchor=anchor,
            text=str(entry.get("enables") or ""),
            refs=tuple(entry.get("refs") or ()),
            when=str(entry.get("date") or ""),
            date=str(entry.get("date") or ""),
        ))
    return items


def _standards_deadlines(site: Site) -> list[DateToWatch]:
    """D70's second kind: the planned items of the standards timeline, each a deadline a standards body has set."""
    items = []
    for item in site.standards_timeline:
        ends = _period_end_or_blank(item.get("date"))
        if item.get("state") != "planned" or not ends:
            continue
        items.append(DateToWatch(
            period_end=ends,
            who=_standards_body(item, site),
            where="Standards",
            page=STANDARDS_DATES[0],
            anchor=STANDARDS_DATES[1],
            text=str(item.get("text") or ""),
            refs=tuple(item.get("refs") or ()),
            when=str(item.get("date") or ""),
            date=str(item.get("date") or ""),
        ))
    return items


def _standards_body(item: dict, site: Site) -> str:
    """Who set a standards deadline: the body behind the first standard the item cites."""
    for ref_id in item.get("refs", ()):
        standard = site.standards.get(str(ref_id).removeprefix("std:"))
        if standard and standard.get("body"):
            return str(standard["body"])
    return "Standards bodies"


def dates_to_watch_list(items: list[DateToWatch], site: Site, ctx: PageContext) -> str:
    """The items as one list, each naming who set the date and linking its row, its releases or its standard."""
    return '<ul class="dates-to-watch">\n' + "\n".join(_date_to_watch(item, site, ctx) for item in items) + "\n</ul>"


def _date_to_watch(item: DateToWatch, site: Site, ctx: PageContext) -> str:
    who = f'<a href="{esc(ctx.link(item.page))}#{esc(item.anchor)}">{esc(item.who)}</a>'
    when = f"{event_date(item.when)}: " if item.when else ""
    what = text_with_refs({"text": item.text, "refs": list(item.refs)}, site, ctx)
    return f'<li>{who} <span class="muted">· {esc(item.where)}</span>: {when}{what}</li>'


def dates_to_watch_by_year(items: list[DateToWatch], site: Site, ctx: PageContext) -> str:
    """The whole list grouped under one `<h3>` per year (#D70), soonest first. The years carry no anchor: the
    section's own `dates-to-watch` is what the home page and the menus link."""
    return "\n".join(
        f"<h3>{esc(year)}</h3>\n" + dates_to_watch_list(list(of_that_year), site, ctx)
        for year, of_that_year in groupby(items, key=lambda item: item.year)
    )


def dates_to_watch_band(items: list[DateToWatch], build_day: date) -> list[DateToWatch]:
    """The few imminent blockchain dates highlighted above the list (log D236), soonest first.

    `items` is `dates_to_watch`'s own list, so the band can hold nothing the list does not: it only chooses from it.
    A date qualifies when it links a blockchain page (BAND_PAGES) and its period ends within BAND_WITHIN_DAYS days
    of the build day; at most BAND_MOST are kept. Returns [] when none qualifies, and the band is then not drawn.

    The sort is the same one `dates_to_watch` applies, repeated here rather than assumed: the cap keeps the first
    few, so a caller that handed the items over in another order would silently change which dates are highlighted.
    """
    return _band_near(items, band_window(items, build_day)[0])


def months_ahead(day: date, months: int) -> date:
    """The same day-of-month `months` later, clamped to the month's length (31 Dec + 2 months is 28 or 29 Feb)."""
    whole = day.month - 1 + months
    year, month = day.year + whole // 12, whole % 12 + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def _band_near(items: list[DateToWatch], last_day: str) -> list[DateToWatch]:
    """The blockchain dates whose period ends by `last_day`, soonest first, at most BAND_MOST of them."""
    near = [item for item in items if item.page in BAND_PAGES and item.period_end <= last_day]
    near.sort(key=lambda item: (item.period_end, item.who, item.where))
    return near[:BAND_MOST]


def band_window(items: list[DateToWatch], build_day: date) -> tuple[str, str, str]:
    """The window the band uses: its last day, its heading, and the words its paragraph gives for it.

    Thirty days normally; BAND_WIDER_MONTHS calendar months when no blockchain date falls inside those thirty, so
    the band widens instead of vanishing. Both are returned together because the heading must name the window the
    cards were actually chosen by: a reader cannot tell three months from thirty days by looking at the cards.
    """
    close = (build_day + timedelta(days=BAND_WITHIN_DAYS)).isoformat()
    if _band_near(items, close):
        return close, BAND_TITLE, f"within {BAND_WITHIN_DAYS} days"
    return (months_ahead(build_day, BAND_WIDER_MONTHS).isoformat(), BAND_WIDER_TITLE,
            f"within {BAND_WIDER_MONTHS} months")


def band_countdown(item: DateToWatch, build_day: date) -> str:
    """How soon a date is, in days from the build day, which the band's own paragraph names (log D222, D236).

    A date set to the day counts to that day ("In 3 days"); a month, quarter or year counts to the end of the period
    the source named ("Within 13 days"), which is all such a source says.
    """
    days = (date.fromisoformat(item.period_end) - build_day).days
    if item.to_the_day:
        return "On the build day" if days == 0 else f"In {days} day{'' if days == 1 else 's'}"
    return "By the end of the build day" if days == 0 else f"Within {days} days"


def band_precision(item: DateToWatch) -> str:
    """The honest marker of what the source set: a day, or a period that it gives no day inside."""
    if item.to_the_day:
        return f"A day the source has set: {event_date(item.date)}."
    return f"No day is set: the source gives a period ending {event_date(item.period_end)}."


def dates_to_watch_band_block(items: list[DateToWatch], site: Site, ctx: PageContext, build_day: date) -> str:
    """The band: its heading, the rule it applies, and one card per date. "" when nothing qualifies."""
    _, title, window = band_window(items, build_day)
    band = dates_to_watch_band(items, build_day)
    if not band:
        return ""
    cards = "\n".join(_band_card(item, site, ctx, build_day) for item in band)
    return (
        f'<h3 id="{esc(BAND_ID)}">{esc(title)}</h3>\n'
        f"<p>Of those, the blockchain dates whose period ends {window} of that same build "
        f"day, soonest first, at most {BAND_MOST} of them. "
        "Each says how far off it is, which the list further down does not."
        + (f" No blockchain date in this list falls within {BAND_WITHIN_DAYS} days of this build, so the window is "
           "the wider one."
           if title == BAND_WIDER_TITLE else "")
        + "</p>\n"
        f'<ol class="watch-band">\n{cards}\n</ol>'
    )


def _band_card(item: DateToWatch, site: Site, ctx: PageContext, build_day: date) -> str:
    """One card: how soon, who, what happens, and what the source actually set.

    Where the date belongs is named only when it is not the Blockchains category, which the band's own paragraph has
    just said every card is. A node upgrade carries it, because "Node upgrades" says the link goes to the releases
    page rather than to the chain's row.
    """
    who = f'<a href="{esc(ctx.link(item.page))}#{esc(item.anchor)}">{esc(item.who)}</a>'
    where = ("" if item.where == CATEGORY_TITLES[CHAINS_CATEGORY]
             else f' <span class="muted">· {esc(item.where)}</span>')
    when = f"{event_date(item.when)}: " if item.when else ""
    what = text_with_refs({"text": item.text, "refs": list(item.refs)}, site, ctx)
    return (
        "<li>\n"
        f'<p class="watch-countdown">{esc(band_countdown(item, build_day))}</p>\n'
        f'<p class="watch-who">{who}{where}</p>\n'
        f'<p class="watch-what">{when}{what}</p>\n'
        f'<p class="watch-precision">{band_precision(item)}</p>\n'
        "</li>"
    )


def event_anchor(iso: str) -> str:
    """The anchor of an event's group on timeline.html: `m-YYYY-MM` from 2025 on, `y-YYYY` before."""
    iso = str(iso or "")
    return f"y-{iso[:4]}" if iso < MONTHS_FROM else f"m-{iso[:7]}"


def period_of(iso: str) -> str:
    """The anchor of the period an event belongs to; ValueError if it falls in none."""
    for anchor, _heading, start, end in PERIODS:
        if start <= iso < end:
            return anchor
    raise ValueError(f"timeline date {iso!r} falls in no period of PERIODS")


def group_label(iso: str) -> str:
    """'December 2026' for a month group, '2024' for a year group."""
    return iso[:4] if iso < MONTHS_FROM else _month_year(iso)


def render(site: Site, today: date | None = None) -> dict[str, str]:
    ctx = PageContext("timeline.html")
    if not site.timeline:
        return {ctx.path: page(TITLE, '<p class="notice">The timeline data is coming.</p>', site, ctx)}
    build_day = today or date.today()
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)
    by_period: dict[str, list[dict]] = {}
    for event in events:
        by_period.setdefault(period_of(str(event.get("date", ""))), []).append(event)
    present = [(anchor, heading, first_after) for anchor, heading, _start, first_after in PERIODS if by_period.get(anchor)]
    sections = []
    for anchor, heading, first_after in present:
        groups = []
        for group, group_events in groupby(by_period[anchor], key=lambda event: event_anchor(str(event.get("date", "")))):
            group_events = list(group_events)
            label = group_label(str(group_events[0].get("date", "")))
            groups.append(f'<h3 id="{esc(group)}">{esc(label)}</h3>\n'
                          + _group_body(group, group_events, site, ctx, build_day))
        sections.append(_period_section(anchor, heading, first_after, len(by_period[anchor]), "\n".join(groups), build_day))
    links = " · ".join(f'<a href="#{esc(anchor)}">{esc(heading)}</a>' for anchor, heading, _ in present)
    intro = (
        "<p>Announcements, standards and advisories on the post-quantum migration: first the dates that were "
        "still ahead when the page was built, "
        "then what has already happened, newest first. “Before 2025” keeps only the history needed to read the "
        f"present, and periods older than {build_day.year} open on demand.</p>"
    )
    past = (
        f"{_months_chart(events)}"
        f'<nav class="timeline-periods" aria-label="Periods"><p>{links}</p></nav>'
    )
    body = [intro, _dates_to_watch_section(site, ctx, build_day), past, *sections, ref_list(site, ctx)]
    return {ctx.path: page(TITLE, "\n".join(part for part in body if part), site, ctx)}


def _period_section(anchor: str, heading: str, first_after: str, events: int, groups: str, build_day: date) -> str:
    """A period's heading and its groups; a period wholly before the build day's year folds closed (#D27)."""
    heading_html = f'<h2 id="{esc(anchor)}">{esc(heading)}</h2>'
    if first_after > f"{build_day.year:04d}":
        return f"{heading_html}\n{groups}"
    count = f'<span class="muted">{events} event{"" if events == 1 else "s"}</span>'
    return f'<details class="timeline-period">\n<summary>{heading_html} {count}</summary>\n{groups}\n</details>'


def _dates_to_watch_section(site: Site, ctx: PageContext, build_day: date) -> str:
    """"Dates to watch" (#D70): the whole list grouped by year, with its intro and the credit of #D71."""
    items = dates_to_watch(site, build_day)
    credit = (f"<p>The idea of a list of dates to watch comes from "
              f'{external_link(IDEA_SOURCE[0], esc(IDEA_SOURCE[1]))}.</p>')
    if not items:
        return (f'<section id="{DATES_TO_WATCH_ID}">\n<h2>{esc(DATES_TO_WATCH_TITLE)}</h2>\n'
                f'<p class="muted">No announced date was still ahead on '
                f'{human_date(build_day.isoformat())}, when the page was built.</p>\n' + credit + "\n</section>")
    band = dates_to_watch_band_block(items, site, ctx, build_day)
    return (
        f'<section id="{DATES_TO_WATCH_ID}">\n<h2>{esc(DATES_TO_WATCH_TITLE)}</h2>\n'
        f"<p>The dates a source has set that were still ahead on {human_date(build_day.isoformat())}, when "
        f"the page was built: {len(items)} of them, soonest first. "
        "It holds network upgrades and migrations, and the deadlines standards bodies have set. "
        "Dates a company has set for its own products, such as a wallet's planned release, are left out, and so "
        "are the deadlines regulators "
        f'and supervisors have set, which the <a href="{esc(ctx.link("guidance.html"))}">Guidance</a> page '
        "gives authority by authority, in the words each one used.</p>\n"
        + (f"{band}\n" if band else "")
        + "<p>Each entry names who set the date and links the row or the page that gives it in full. "
        "A year or a quarter is kept as its source gives it, and ordered by the end of that period.</p>\n"
        f"{credit}\n"
        f"{dates_to_watch_by_year(items, site, ctx)}\n</section>"
    )


def _group_body(group: str, group_events: list[dict], site: Site, ctx: PageContext, build_day: date) -> str:
    """A group's events as one list; a busy month grouped by day instead (log D321)."""
    if len(group_events) <= SPLIT_ABOVE or not group.startswith("m-"):
        return _event_list(group_events, site, ctx)
    return _by_day(group, group_events, site, ctx, build_day)


# --- A busy month, grouped by day (log D321, replacing the topic split of pq-readability-nav#D16) ----------------


def day_group_key(iso: str) -> str:
    """The day-group suffix of an event inside a busy month: `d03` for a date set to the day, `nd` for a month-only
    one, which has no day to sit under.

    Any other precision raises, rather than returning a key no group is drawn for. A busy month's groups, its day
    index and its by-topic fold are all built from this one function, so an entry the build cannot place fails the
    build instead of leaving the month's lists and its own counts disagreeing by one. A row vanished from a section
    on 22 December 2026 because a date format was refused without a warning; this is that hazard one page over, and
    no month-only entry falls in a busy month today, so only `tests/test_timeline_days_74.py` exercises `nd`.
    """
    if len(iso) == DAY_PRECISION:
        return f"d{iso[8:10]}"
    if len(iso) == MONTH_PRECISION:
        return NO_DAY_KEY
    raise ValueError(f"timeline date {iso!r} is in a month grouped by day, and is neither a day nor a month")


def day_groups(group_events: list[dict]) -> list[tuple[str, list[dict]]]:
    """A busy month's events in day groups: the month-only ones first, then the days newest first.

    The month-only entries head the month because an entry with no day cannot be ordered among the days: it is
    declared before them rather than buried after the last one.
    """
    by_day: dict[str, list[dict]] = {}
    for event in group_events:
        by_day.setdefault(day_group_key(str(event.get("date", ""))), []).append(event)
    days = sorted((key for key in by_day if key != NO_DAY_KEY), reverse=True)
    keys = ([NO_DAY_KEY] if NO_DAY_KEY in by_day else []) + days
    return [(key, by_day[key]) for key in keys]


def day_group_label(key: str, month: str) -> str:
    """A day group's heading: "3 December 2026", or "December 2026, no day given"."""
    if key == NO_DAY_KEY:
        return f"{_month_year(month)}, {NO_DAY_HEADING}"
    return event_date_words(f"{month}-{key[1:]}")


def day_index_label(key: str, month: str) -> str:
    """How a day reads in the month's own indexes: "3 December", or "No day given".

    The year is left out because the month's own `<h3>` carries it two lines above. The month is not: a bare "3" is
    a link of about nine pixels, under the 24 by 24 a target needs, and extracts as a numeral with nothing to say
    what it is.
    """
    if key == NO_DAY_KEY:
        return NO_DAY_HEADING.capitalize()
    return f"{int(key[1:])} {date(int(month[:4]), int(month[5:7]), 1).strftime('%B')}"


def _by_day(group: str, group_events: list[dict], site: Site, ctx: PageContext, build_day: date) -> str:
    """A busy month: how much is in it, the day index, the by-topic fold, then one `<h4>` and list per day."""
    month = group.removeprefix("m-")
    groups = day_groups(group_events)
    parts = [
        _day_count_line(group_events, groups, month, build_day),
        _day_index(group, groups, month),
        _topic_index(group, group_events, month),
    ]
    for key, events in groups:
        parts.append(f'<h4 id="{esc(group)}-{esc(key)}">{esc(day_group_label(key, month))}</h4>\n'
                     + _event_list(events, site, ctx))
    return "\n".join(parts)


def _day_count_line(group_events: list[dict], groups: list[tuple[str, list[dict]]], month: str, build_day: date) -> str:
    """How much the month holds, and — for the month the page was built in — that it was not over.

    A month still running empties out towards its end for a reason that is not "nothing happened", and a reader
    cannot tell the two apart from the index alone. The page already names the day it was built on for the same
    reason (log D222).
    """
    days = [key for key, _ in groups if key != NO_DAY_KEY]
    no_day = sum(len(events) for key, events in groups if key == NO_DAY_KEY)
    said = (f"{len(group_events)} entries on {len(days)} day{'' if len(days) == 1 else 's'} of "
            f"{_month_year(month)}, newest first")
    if no_day:
        said += f", and {no_day} with no day given"
    unfinished = ("" if month != build_day.isoformat()[:MONTH_PRECISION] else
                  f" The month was not over on {human_date(build_day.isoformat())}, when the page was built.")
    return (f'<p class="timeline-day-count">{esc(said)}. '
            f"The number after a day is how many entries fall on it.{unfinished}</p>")


def _day_index(group: str, groups: list[tuple[str, list[dict]]], month: str) -> str:
    """The month's days as a list of links, each with its count: the date-ordered way into a month whose list is too
    long to scan. A list and not one line of prose, because the parallel items of a paragraph belong in bullets and a
    month of 31 days would otherwise run past the 80 words a paragraph of this site keeps to."""
    items = "\n".join(
        f'<li><a href="#{esc(group)}-{esc(key)}">{esc(day_index_label(key, month))}</a> ({len(events)})</li>'
        for key, events in groups
    )
    return f'<ul class="timeline-day-index">\n{items}\n</ul>'


def _topic_index(group: str, group_events: list[dict], month: str) -> str:
    """The same entries by topic, as a fold: the summary gives each topic's count, which is what #D16's jump line
    gave, and inside it each topic lists the days it falls on, linking the same day groups.

    Grouping by day costs the ability to read one topic's entries together, so the topic survives as an index over
    the days rather than as a second copy of the entries. No entry text is repeated: these are links only.
    """
    by_topic = {topic: [event for event in group_events if event.get("topic") == topic] for topic in TIMELINE_TOPICS}
    present = [(topic, events) for topic, events in by_topic.items() if events]
    counts = ", ".join(f"{TIMELINE_TOPICS[topic]} ({len(events)})" for topic, events in present)
    lines = []
    for topic, events in present:
        keys = {day_group_key(str(event.get("date", ""))) for event in events}
        ordered = ([NO_DAY_KEY] if NO_DAY_KEY in keys else []) + sorted(keys - {NO_DAY_KEY}, reverse=True)
        days = ", ".join(f'<a href="#{esc(group)}-{esc(key)}">{esc(day_index_label(key, month))}</a>'
                         for key in ordered)
        lines.append(f"<li>{esc(TIMELINE_TOPICS[topic])} ({len(events)}): {days}</li>")
    items = "\n".join(lines)
    return ('<details class="timeline-topics">\n'
            f"<summary>By topic: {esc(counts)}</summary>\n"
            f"<ul>\n{items}\n</ul>\n</details>")


def _event_list(events: list[dict], site: Site, ctx: PageContext) -> str:
    items = "\n".join(_event(event, site, ctx) for event in events)
    return f'<ol class="timeline">\n{items}\n</ol>'


def _months_chart(events: list[dict]) -> str:
    """Events per month from January 2025 to the newest month, oldest first, zero months included (#D20). A month
    with events links to its heading; a month with none is plain text."""
    per_month: dict[str, int] = {}
    for event in events:
        when = str(event.get("date", ""))
        if when >= MONTHS_FROM:
            per_month[when[:7]] = per_month.get(when[:7], 0) + 1
    if not per_month:
        return ""
    newest = max(per_month)
    year, month, rows = int(MONTHS_FROM), 1, []
    while f"{year:04d}-{month:02d}" <= newest:
        key = f"{year:04d}-{month:02d}"
        count = per_month.get(key, 0)
        rows.append(Bar(label=_month_year(key), segments=[Segment("count", count, "events")],
                        href=f"#{event_anchor(key)}" if count else None))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    chart = bar_chart(f"Events per month since {_month_year(MONTHS_FROM + '-01')}", rows, "")
    return f'<div class="timeline-months">{chart}</div>\n'


def event_date_words(iso: str) -> str:
    """A full or partial date in words, with no tag around it: "9 December 2026", "November 1994", "2018"."""
    if len(iso) == 7:
        return _month_year(iso)
    return iso if len(iso) == 4 else human_date(iso)


def event_date(iso: str) -> str:
    """A `<time>` tag; a partial date reads "November 1994" or "2018"."""
    if len(iso) in (4, 7):
        return f'<time datetime="{esc(iso)}">{esc(event_date_words(iso))}</time>'
    return time_tag(iso)


def _month_year(iso: str) -> str:
    return f"{date(int(iso[:4]), int(iso[5:7]), 1).strftime('%B')} {iso[:4]}"


def _event(event: dict, site: Site, ctx: PageContext) -> str:
    what = text_with_refs({"text": event.get("what", ""), "refs": event.get("refs", [])}, site, ctx)
    categories = ", ".join(
        f'<a href="{ctx.link(f"{category_id}.html")}">{esc(CATEGORY_TITLES[category_id])}</a>'
        for category_id in event.get("categories", [])
        if category_id in CATEGORY_TITLES
    )
    about = f' <span class="muted">· {categories}</span>' if categories else ""
    topic = TIMELINE_TOPICS.get(event.get("topic", ""), "")
    topic_word = f' <span class="event-topic">{esc(topic)}</span>' if topic else ""
    return f'<li>{event_date(str(event.get("date", "")))}{topic_word} <strong>{esc(event.get("who", ""))}</strong>: {what}{about}</li>'
