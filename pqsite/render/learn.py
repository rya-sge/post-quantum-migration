"""The Learn section: `learn/index.html` and one page per lesson (pq-roadmap-site#D4).

A lesson is an HTML fragment from `content/learn/`; its `<h1>` becomes the page title, its markers are rendered
like those of the data, and the page ends with the lesson's own reference list.
"""

from __future__ import annotations

from ..sitedata import LESSON_TITLE, Site
from .base import PageContext, esc, page, ref_list
from .figures import with_figures


def render(site: Site) -> dict[str, str]:
    pages = {"learn/index.html": _index(site)}
    lessons = site.lessons
    for position, lesson in enumerate(lessons):
        previous = lessons[position - 1] if position > 0 else None
        following = lessons[position + 1] if position + 1 < len(lessons) else None
        ctx = PageContext(_lesson_path(lesson))
        body = "\n".join(
            part for part in (
                f'<p class="as-of">Lesson {position + 1} of {len(lessons)}</p>',
                _pager(previous, following, ctx, "top of page"),
                with_figures(LESSON_TITLE.sub("", lesson["html"], count=1), site, ctx),
                _pager(previous, following, ctx, "end of page"),
                ref_list(site, ctx),
            ) if part
        )
        pages[ctx.path] = page(lesson["title"], body, site, ctx)
    return pages


def _lesson_path(lesson: dict) -> str:
    return f"learn/{lesson['slug']}.html"


def _index(site: Site) -> str:
    ctx = PageContext("learn/index.html")
    if not site.lessons:
        return page("Learn", '<p class="notice">The lessons are coming.</p>', site, ctx)
    items = "".join(
        f'<li><a href="{ctx.link(_lesson_path(lesson))}">{esc(lesson["title"])}</a></li>' for lesson in site.lessons
    )
    body = (
        "<p>Short lessons for readers without a cryptography background, meant to be read in order. "
        "Each takes a few minutes; the &ldquo;?&rdquo; next to a term gives its definition, and the numbers in "
        "brackets link to the sources.</p>\n"
        f'<ol class="lessons">{items}</ol>\n'
        f'<p>Looking for one word? See the <a href="{ctx.link("terms.html")}">glossary</a>.</p>'
    )
    return page("Learn", body, site, ctx)


def _pager(previous: dict | None, following: dict | None, ctx: PageContext, where: str) -> str:
    """The lesson pager, rendered twice: once above the lesson and once below it.

    A reader who knows the lesson, or who has read it before, should not have to scroll past it to reach the
    next one. The two copies carry the same links, so `where` distinguishes their `aria-label`: two landmarks
    named alike are indistinguishable to anyone navigating by landmark, which would make the duplicate a cost
    rather than a convenience.
    """
    links = [f'<a href="{ctx.link("learn/index.html")}">All lessons</a>']
    if previous:
        links.insert(0, f'<a href="{ctx.link(_lesson_path(previous))}" rel="prev">Previous: {esc(previous["title"])}</a>')
    if following:
        links.append(f'<a href="{ctx.link(_lesson_path(following))}" rel="next">Next: {esc(following["title"])}</a>')
    return f'<nav class="pager" aria-label="Lessons, {esc(where)}">' + " · ".join(links) + "</nav>"
