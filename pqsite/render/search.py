"""The Search page, `search.html`: one list of everything on the site, ranked in place by `site.js` (pq-roadmap-site-v2#D3).

The list is built from the loaded site, never written by hand (§3.2). Without the script the whole list shows, each
item with its link. The build writes what the script matches on, folded once here so that the page and the "Filter
rows" boxes forgive the same things (pq-plan73#D65, `fold_for_filter`):

- `data-search-name`, the item's own name;
- `data-search-aliases`, the names it may also be found under, one per `ALIAS_SEPARATOR` (#D66);
- `data-search-text`, its kind and the snippet shown beneath it;
- `data-search-type`, the word the type filter groups it under, which is also the order within a rank (#D65).

Only what an item displays is indexed, so every match can be shown to the reader; an alias is matched and never
printed, so no result can read as a claim that two schemes are the same (#M6).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, html_plain_text, page, plain_text
from .category import fold_for_filter
from .node_upgrades import CHAINS_CATEGORY, PAGE_PATH as NODE_UPGRADES_PATH
from .timeline import event_anchor

PAGE_PATH = "search.html"
SNIPPET_LENGTH = 160
ALIAS_SEPARATOR = "|"  # between folded aliases in data-search-aliases; fold_for_filter leaves no other separator
GAPS_PAGE = "gaps.html"

# Punctuation that joins two letters, as "post-quantum", "CRYSTALS-Dilithium" and "alt_bn128" do. A digit on either
# side keeps the parts together, so a version ("2.13.0") and a parameter set ("ML-DSA-65") stay one word.
JOINED_LETTERS = re.compile(r"(?<=[A-Za-z])(?:[^\w\s]|_)+(?=[A-Za-z])")

# The type filter's words, in the order the page lists them, which is also the order within one rank (#D65):
# a project before a timeline event. A type is named here once and read everywhere from the item's attribute.
PROJECT_TYPE = "Projects"
GUIDANCE_TYPE = "Guidance"
ALGORITHM_TYPE = "Algorithms"
TERM_TYPE = "Terms"
LESSON_TYPE = "Lessons"
NODE_UPGRADE_TYPE = "Node upgrades"
GAP_TYPE = "Gaps"
TIMELINE_TYPE = "Timeline"


@dataclass(frozen=True)
class SearchItem:
    title: str
    kind: str  # the label shown beside the title: a category, "Algorithm", "Term"...
    snippet: str  # plain text, cut at SNIPPET_LENGTH
    target: str  # output path from the site root, with its #fragment
    type_word: str  # the type filter's word for it, and its order within a rank
    aliases: tuple[str, ...] = field(default=())  # other names it answers to, from the data alone (#D66)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    items = search_items(site)
    listing = "\n".join(_list_item(item, ctx) for item in items)
    body = (
        f"<p>Everything on this site, {len(items)} items: projects, algorithms, terms, lessons, gaps, guidance, node "
        "upgrades and timeline events. Type a name or a word; the closest names come first, and a letter out of place "
        "is forgiven when nothing else matches.</p>\n"
        "<p>Your words stay in the address bar of your own browser, so a search can be linked or bookmarked; they "
        "reach this site's host in no request.</p>\n"
        '<p class="muted">Without JavaScript, the whole list shows; use your browser\'s find in page.</p>\n'
        f'<ul id="search-list" class="search-list" data-gaps-page="{esc(ctx.link(GAPS_PAGE))}">\n{listing}\n</ul>'
    )
    return {ctx.path: page("Search", body, site, ctx)}


def search_items(site: Site) -> list[SearchItem]:
    """One item per project, guidance item, algorithm, term, lesson, node upgrade, gap and timeline event.

    The order is the type filter's order, so the script reads each type's rank from the page itself (#D65).
    """
    return [
        *_entity_items(site),
        *_guidance_items(site),
        *_algorithm_items(site),
        *_term_items(site),
        *_lesson_items(site),
        *_node_upgrade_items(site),
        *_gap_items(site),
        *_timeline_items(site),
    ]


def searchable(words: str) -> str:
    """What the script matches on, folded by `fold_for_filter` so that the page and the row filters forgive the same
    things (#D181), with one addition of its own: punctuation between two letters is read as a word break as well.

    The script writes a typed query the same way. Without it "post-quantum" offers the one word "postquantum", so a
    reader typing "quantum" misses every row that says it, and "CRYSTALS-Dilithium" cannot be found by either half,
    which #D66 asks for. The joined word is still offered, since the script joins each pair of adjacent words: "ML
    DSA" gives "ml", "dsa" and "mldsa" alike.
    """
    return fold_for_filter(JOINED_LETTERS.sub(" ", words))


def _snippet(words: str) -> str:
    return words if len(words) <= SNIPPET_LENGTH else words[: SNIPPET_LENGTH - 1].rstrip() + "…"


def _aliases(source: dict) -> tuple[str, ...]:
    """The names an item may also be found under (#D66), from the data and nothing else.

    `aliases` is the list the data gives it, each one from the row's own source; `aka` is the submission or spelled-out
    name an algorithm already carries ("CRYSTALS-Dilithium", "SPHINCS+"), several of them separated by commas.
    """
    listed = (alias for alias in source.get("aliases", []) if isinstance(alias, str))
    spelled = str(source.get("aka", "")).split(",")
    return tuple(dict.fromkeys(filter(None, (alias.strip() for alias in (*listed, *spelled)))))


def _entity_items(site: Site) -> list[SearchItem]:
    items = []
    for category_id in CATEGORY_TITLES:
        category = site.categories.get(category_id) or {}
        kind = category.get("title") or CATEGORY_TITLES[category_id]
        for entry in category.get("entries", []):
            cells = " ".join(plain_text((cell or {}).get("text", ""), site) for cell in (entry.get("layers") or {}).values())
            summary = " ".join(part for part in (entry.get("kind", ""), cells) if part)
            items.append(SearchItem(entry.get("name", entry.get("id", "")), kind, _snippet(summary),
                                    f"{category_id}.html#row-{entry.get('id', '')}", PROJECT_TYPE, _aliases(entry)))
    return sorted(items, key=lambda item: item.title.casefold())


def _algorithm_items(site: Site) -> list[SearchItem]:
    return sorted(
        (SearchItem(algorithm.get("name", algo_id), "Algorithm",
                    _snippet(" ".join(part for part in (algorithm.get("aka", ""), plain_text(algorithm.get("summary", ""), site)) if part)),
                    f"algorithms/{algo_id}.html", ALGORITHM_TYPE, _aliases(algorithm))
         for algo_id, algorithm in site.algorithms.items()),
        key=lambda item: item.title.casefold(),
    )


def _term_items(site: Site) -> list[SearchItem]:
    return sorted(
        (SearchItem(term.get("term", term_id), "Term", _snippet(plain_text(term.get("short", ""), site)),
                    f"terms.html#{term_id}", TERM_TYPE, _aliases(term))
         for term_id, term in site.terms.items()),
        key=lambda item: item.title.casefold(),
    )


def _lesson_items(site: Site) -> list[SearchItem]:
    return [
        SearchItem(lesson["title"], "Lesson", _snippet(html_plain_text(lesson["html"], site).removeprefix(lesson["title"]).strip()),
                   f"learn/{lesson['slug']}.html", LESSON_TYPE)
        for lesson in site.lessons
    ]


def _gap_items(site: Site) -> list[SearchItem]:
    items = []
    for category_id in CATEGORY_TITLES:
        category = site.categories.get(category_id) or {}
        title = category.get("title") or CATEGORY_TITLES[category_id]
        for gap in category.get("gaps", []):
            items.append(SearchItem(f"Gap: {title}", "Gap", _snippet(plain_text(gap.get("text", ""), site)),
                                    f"{GAPS_PAGE}#g-{category_id}", GAP_TYPE))
    for gap in site.gaps:
        items.append(SearchItem("Gap across categories", "Gap", _snippet(plain_text(gap.get("text", ""), site)),
                                f"{GAPS_PAGE}#cross-category", GAP_TYPE))
    return items


def _guidance_items(site: Site) -> list[SearchItem]:
    return [
        SearchItem(item.get("authority", item.get("id", "")), "Guidance",
                   _snippet(plain_text((item.get("latest") or {}).get("text", ""), site)),
                   f"guidance.html#g-{item.get('id', '')}", GUIDANCE_TYPE, _aliases(item))
        for item in site.guidance
    ]


def _chain_names(site: Site) -> dict[str, str]:
    """Each chains row's own name by its id: what a release is listed under on the Node upgrades page (#D48)."""
    entries = (site.categories.get(CHAINS_CATEGORY) or {}).get("entries", [])
    return {entry["id"]: entry.get("name", entry["id"]) for entry in entries if entry.get("id")}


def _node_upgrade_items(site: Site) -> list[SearchItem]:
    """One item per node or client release (#D12), so that a client name or a version reaches its releases."""
    chain_names = _chain_names(site)
    items = []
    for entry in site.node_upgrades_newest_first():
        chain_id = str(entry.get("chain", ""))
        chain = chain_names.get(chain_id, chain_id)
        release = " ".join(part for part in (str(entry.get("client", "")), str(entry.get("version", ""))) if part)
        summary = " ".join(part for part in (
            plain_text(str(entry.get("enables", "")), site), str(entry.get("network", "")), str(entry.get("status", "")),
            str(entry.get("date", "")),
        ) if part)
        items.append(SearchItem(f"{chain}: {release}" if release else chain, "Node upgrade", _snippet(summary),
                                f"{NODE_UPGRADES_PATH}#chain-{chain_id}", NODE_UPGRADE_TYPE, _aliases(entry)))
    return items


def _timeline_items(site: Site) -> list[SearchItem]:
    events = sorted(site.timeline, key=lambda event: str(event.get("date", "")), reverse=True)
    return [
        SearchItem(f"{event.get('who', '')}, {event.get('date', '')}", "Timeline",
                   _snippet(plain_text(event.get("what", ""), site)),
                   f"timeline.html#{event_anchor(str(event.get('date', '')))}", TIMELINE_TYPE, _aliases(event))
        for event in events
    ]


def _list_item(item: SearchItem, ctx: PageContext) -> str:
    aliases = ALIAS_SEPARATOR.join(folded for folded in (searchable(alias) for alias in item.aliases) if folded)
    snippet = f'<br><span class="search-snippet">{esc(item.snippet)}</span>' if item.snippet else ""
    fields = (
        f' data-search-name="{esc(searchable(item.title))}"',
        f' data-search-aliases="{esc(aliases)}"' if aliases else "",
        f' data-search-text="{esc(searchable(f"{item.kind} {item.snippet}"))}"',
        f' data-search-type="{esc(item.type_word)}"',
    )
    return (
        f"<li{''.join(fields)}><a href=\"{esc(ctx.link(item.target))}\">{esc(item.title)}</a> "
        f'<span class="kind-of">{esc(item.kind)}</span>{snippet}</li>'
    )
