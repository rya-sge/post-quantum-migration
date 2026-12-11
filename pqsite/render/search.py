"""The Search page, `search.html`: one list of everything on the site, filtered in place by `site.js` (pq-roadmap-site-v2#D3).

The list is built from the loaded site, never written by hand (§3.2). Without the script the whole list shows,
each item with its link; the script reads only each item's `data-search` attribute.
"""

from __future__ import annotations

from dataclasses import dataclass
from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, html_plain_text, page, plain_text
from .timeline import event_anchor

PAGE_PATH = "search.html"
SNIPPET_LENGTH = 160


@dataclass(frozen=True)
class SearchItem:
    title: str
    kind: str  # the label shown beside the title: a category, "Algorithm", "Term"...
    snippet: str  # plain text, cut at SNIPPET_LENGTH
    target: str  # output path from the site root, with its #fragment


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    items = search_items(site)
    listing = "\n".join(_list_item(item, ctx) for item in items)
    body = (
        f"<p>Everything on this site, {len(items)} items: projects, algorithms, terms, lessons, gaps, guidance and "
        "timeline events. Type a name or a word to narrow the list; every word must match.</p>\n"
        '<p class="muted">Without JavaScript, the whole list shows; use your browser\'s find in page.</p>\n'
        f'<ul id="search-list" class="search-list">\n{listing}\n</ul>'
    )
    return {ctx.path: page("Search", body, site, ctx)}


def search_items(site: Site) -> list[SearchItem]:
    """One item per entity, algorithm, term, lesson, gap, guidance item and timeline event, in that order."""
    return [
        *_entity_items(site),
        *_algorithm_items(site),
        *_term_items(site),
        *_lesson_items(site),
        *_gap_items(site),
        *_guidance_items(site),
        *_timeline_items(site),
    ]


def _snippet(words: str) -> str:
    return words if len(words) <= SNIPPET_LENGTH else words[: SNIPPET_LENGTH - 1].rstrip() + "…"


def _entity_items(site: Site) -> list[SearchItem]:
    items = []
    for category_id in CATEGORY_TITLES:
        category = site.categories.get(category_id) or {}
        kind = category.get("title") or CATEGORY_TITLES[category_id]
        for entry in category.get("entries", []):
            cells = " ".join(plain_text((cell or {}).get("text", ""), site) for cell in (entry.get("layers") or {}).values())
            summary = " ".join(part for part in (entry.get("kind", ""), cells) if part)
            items.append(SearchItem(entry.get("name", entry.get("id", "")), kind, _snippet(summary),
                                    f"{category_id}.html#row-{entry.get('id', '')}"))
    return sorted(items, key=lambda item: item.title.casefold())


def _algorithm_items(site: Site) -> list[SearchItem]:
    return sorted(
        (SearchItem(algorithm.get("name", algo_id), "Algorithm",
                    _snippet(" ".join(part for part in (algorithm.get("aka", ""), plain_text(algorithm.get("summary", ""), site)) if part)),
                    f"algorithms/{algo_id}.html")
         for algo_id, algorithm in site.algorithms.items()),
        key=lambda item: item.title.casefold(),
    )


def _term_items(site: Site) -> list[SearchItem]:
    return sorted(
        (SearchItem(term.get("term", term_id), "Term", _snippet(plain_text(term.get("short", ""), site)), f"terms.html#{term_id}")
         for term_id, term in site.terms.items()),
        key=lambda item: item.title.casefold(),
    )


def _lesson_items(site: Site) -> list[SearchItem]:
    return [
        SearchItem(lesson["title"], "Lesson", _snippet(html_plain_text(lesson["html"], site).removeprefix(lesson["title"]).strip()),
                   f"learn/{lesson['slug']}.html")
        for lesson in site.lessons
    ]


def _gap_items(site: Site) -> list[SearchItem]:
    items = []
    for category_id in CATEGORY_TITLES:
        category = site.categories.get(category_id) or {}
        title = category.get("title") or CATEGORY_TITLES[category_id]
        for gap in category.get("gaps", []):
            items.append(SearchItem(f"Gap: {title}", "Gap", _snippet(plain_text(gap.get("text", ""), site)), f"gaps.html#g-{category_id}"))
    for gap in site.gaps:
        items.append(SearchItem("Gap across categories", "Gap", _snippet(plain_text(gap.get("text", ""), site)), "gaps.html#cross-category"))
    return items


def _guidance_items(site: Site) -> list[SearchItem]:
    return [
        SearchItem(item.get("authority", item.get("id", "")), "Guidance",
                   _snippet(plain_text((item.get("latest") or {}).get("text", ""), site)), f"guidance.html#g-{item.get('id', '')}")
        for item in site.guidance
    ]


def _timeline_items(site: Site) -> list[SearchItem]:
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)
    return [
        SearchItem(f"{event.get('who', '')}, {event.get('date', '')}", "Timeline",
                   _snippet(plain_text(event.get("what", ""), site)), f"timeline.html#{event_anchor(str(event.get('date', '')))}")
        for event in events
    ]


def _list_item(item: SearchItem, ctx: PageContext) -> str:
    haystack = " ".join((item.title, item.kind, item.snippet)).lower()
    snippet = f'<br><span class="search-snippet">{esc(item.snippet)}</span>' if item.snippet else ""
    return (
        f'<li data-search="{esc(haystack)}"><a href="{esc(ctx.link(item.target))}">{esc(item.title)}</a> '
        f'<span class="kind-of">{esc(item.kind)}</span>{snippet}</li>'
    )
