"""The changelog page (D325, D326): the releases of `CHANGELOG.md`, rendered as a page in the About menu.

The file is the single source: there is no changelog data file and no second copy of the entries, because two
copies of a list six seats append to would drift within a day. This module reads `CHANGELOG.md` from the
repository root, the way `base` reads the page template, and renders the part of it from `## Unreleased` down.
Everything above that - what earns an entry, the versioning rule, the change types - is written for whoever
maintains the file; the page states in its own words what a reader needs.

Only a small, fixed slice of Markdown is accepted, and anything else is an error naming the line: a release
heading `## [v0.1.0] - 2026-12-22`, the `Commit: <hash>` line that may follow it (D408), a change-type heading
`### Added`, one-line paragraphs, and bullets one level deep. Links are refused in a release body, so no
half-rendered `[text](url)` can reach a page. A ValueError here fails the build; `tests/test_changelog.py` parses
the repository's own file, so the suite catches a malformed entry before a build ever runs.
"""

from __future__ import annotations

import re
from pathlib import Path

from xml.sax.saxutils import escape as xml_escape

from ..sitedata import Site
from .base import SITE_NAME, Feed, PageContext, esc, page, time_tag

PAGE_PATH = "changelog.html"
# The Atom feed of the numbered releases (D459, pq-improvement-report#D15, #D33), written by `build.py` beside the page.
FEED_PATH = "changelog.atom"
FEED = Feed(FEED_PATH, f"{SITE_NAME}: changelog")
# A feed's and an entry's `id` must never change, so it is written here once and not derived from the site's
# address: if the site moves, its readers keep the entries they have already read (pq-improvement-report#D33).
FEED_TAG = "tag:rya-sge.github.io,2026:post-quantum-migration/changelog"
FEED_LICENCE = "CC BY 4.0"
CHANGELOG_PATH = Path(__file__).resolve().parents[2] / "CHANGELOG.md"

# `## Unreleased` opens the part this module renders; everything above it is for whoever maintains the file.
UNRELEASED_HEADING = "## Unreleased"
# The heading a reader sees in its place: on a site rebuilt by the same change that edits a row, an entry under
# "Unreleased" is already published, and calling it unreleased would be false (D326).
UNRELEASED_TITLE = "Since the last version"
UNRELEASED_ID = "since-the-last-version"
UNRELEASED_NOTE = (
    "These changes are already on the site. They are numbered at the next version."
)
# `v` before the number, in the file and on the page (D379). The group keeps the bare semver, because that is what
# the Versioning rules reason about and what the anchor has always been built from; the `v` is how it is shown.
RELEASE_HEADING = re.compile(r"^## \[v(?P<version>\d+\.\d+\.\d+)\] - (?P<date>\d{4}-\d{2}-\d{2})$")
# The commit a release shipped at, written between the release heading and its first change type (D408). Short
# form, as the repository's own logs write it, and a hash is read as plain text: `git show <hash>` is the thing a
# reader does with it, not a click (D410).
#
# An em-dash clause may follow the hash, and v0.1.0 is why it exists (D411): four of the five hashes are release
# commits, and that one is the state its release records, because nothing cut it. Five identical lines would have
# claimed otherwise, and a note in the file's preamble alone would never reach the page, which renders from
# `## Unreleased` down.
COMMIT_LINE = re.compile(r"^Commit: (?P<commit>[0-9a-f]{7,40})(?: \u2014 (?P<note>\S.*))?$")
COMMIT_LABEL = "Commit:"
COMMIT_DASH = "&mdash;"
TYPE_HEADING = re.compile(r"^### (?P<heading>[A-Z][A-Za-z ]*)$")
BULLET = re.compile(r"^(?P<indent> *)- (?P<text>\S.*)$")
BULLET_INDENT = 2  # a sub-bullet is indented by exactly this much, and nothing is nested deeper
CODE_SPAN = re.compile(r"`([^`]+)`")
STRONG = re.compile(r"\*\*([^*]+)\*\*")
QUOTED = re.compile(r'"([^"]*)"')


class ChangelogError(ValueError):
    """A line of `CHANGELOG.md` the page cannot render, named by its number."""


def render(site: Site) -> dict[str, str]:
    return {PAGE_PATH: _page(site, read_releases())}


def newest_release_date(path: Path | None = None) -> str:
    """The date of the newest numbered release, for the page's `<lastmod>`; empty while there is none.

    Entries under "Since the last version" carry no date of their own, so they cannot move it: the sitemap's
    dates come from the data and never from the build day, and an undated entry would have to guess one.
    """
    dated = [release.date for release in read_releases(path) if release.date]
    return max(dated) if dated else ""


# --- reading the file -------------------------------------------------------------------------


class Release:
    """One `## ` section of the changelog: a numbered release, or the unreleased entries above them."""

    def __init__(self, version: str, date: str, anchor: str, title: str) -> None:
        self.version = version
        self.date = date
        self.anchor = anchor
        self.title = title
        self.commit = ""  # the commit it shipped at, empty where none is written (D408, D409)
        self.commit_note = ""  # the clause after the hash, where that commit is not a release commit (D411)
        self.sections: list[tuple[str, list]] = []  # (change type, its blocks)


def read_releases(path: Path | None = None) -> list[Release]:
    """`CHANGELOG.md` from `## Unreleased` down, newest first, as the page needs it."""
    text = (path or CHANGELOG_PATH).read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        start = lines.index(UNRELEASED_HEADING)
    except ValueError:
        raise ChangelogError(f"CHANGELOG.md: no '{UNRELEASED_HEADING}' heading, so no release can be read") from None

    releases: list[Release] = []
    blocks: list = []
    for number, line in enumerate(lines[start:], start=start + 1):
        where = f"CHANGELOG.md line {number}"
        if line == UNRELEASED_HEADING:
            releases.append(Release("", "", UNRELEASED_ID, UNRELEASED_TITLE))
            blocks = []
            continue
        release_heading = RELEASE_HEADING.match(line)
        if release_heading:
            version, date = release_heading.group("version"), release_heading.group("date")
            releases.append(Release(version, date, f"v{version.replace('.', '-')}", f"v{version}"))
            blocks = []
            continue
        if line.startswith("## "):
            raise ChangelogError(f"{where}: not a release heading '## [vx.y.z] - YYYY-MM-DD': {line!r}")
        type_heading = TYPE_HEADING.match(line)
        if type_heading:
            blocks = []
            releases[-1].sections.append((type_heading.group("heading"), blocks))
            continue
        if not line.strip():
            continue
        commit_line = COMMIT_LINE.match(line)
        if commit_line:
            _set_commit(releases[-1], commit_line.group("commit"), commit_line.group("note"), where)
            continue
        if not releases[-1].sections:
            if line.startswith(COMMIT_LABEL):
                raise ChangelogError(
                    f"{where}: a commit reads '{COMMIT_LABEL} <hash>' or '{COMMIT_LABEL} <hash> \u2014 <note>', "
                    f"with 7 to 40 lower-case hex digits and an em dash before any note: {line!r}"
                )
            raise ChangelogError(f"{where}: text before any '### <change type>' heading: {line!r}")
        _read_body_line(line, blocks, where)
    return releases


def _set_commit(release: Release, commit: str, note: str | None, where: str) -> None:
    """The commit a release shipped at: one line, under a numbered release, above its first change type (D408).

    The unreleased section is refused one because its commit does not exist yet, and a head that moved with every
    landing would be wrong within the hour (D409). The note, where there is one, says why that hash is not the
    commit that cut the release (D411); it is read as a release body line is, so it carries no link.
    """
    if not release.version:
        raise ChangelogError(f"{where}: the '{UNRELEASED_HEADING}' section carries no commit, because it has none yet")
    if release.sections:
        raise ChangelogError(
            f"{where}: a commit is written between the release heading and its first '### <change type>' heading"
        )
    if release.commit:
        raise ChangelogError(f"{where}: v{release.version} already carries the commit {release.commit}")
    release.commit = commit
    release.commit_note = _inline(note, where) if note else ""


def _read_body_line(line: str, blocks: list, where: str) -> None:
    """One line of a release body: a bullet, a sub-bullet of the bullet above it, or a one-line paragraph."""
    bullet = BULLET.match(line)
    if not bullet:
        if line.startswith(" "):
            raise ChangelogError(f"{where}: indented text that is not a '- ' bullet: {line!r}")
        blocks.append(_inline(line, where))
        return
    indent, text = len(bullet.group("indent")), bullet.group("text")
    if indent == 0:
        blocks.append([(_inline(text, where), [])])
        _merge_bullet(blocks)
        return
    if indent != BULLET_INDENT:
        raise ChangelogError(f"{where}: a sub-bullet is indented by {BULLET_INDENT} spaces, not {indent}")
    if not blocks or not isinstance(blocks[-1], list):
        raise ChangelogError(f"{where}: a sub-bullet with no bullet above it: {line!r}")
    blocks[-1][-1][1].append((_inline(text, where), []))


def _merge_bullet(blocks: list) -> None:
    """Keep one list block per run of bullets: the block just appended joins the run above it when there is one."""
    if len(blocks) > 1 and isinstance(blocks[-2], list):
        blocks[-2].extend(blocks.pop())


def _inline(text: str, where: str) -> str:
    """One line of the file as HTML: `**bold**`, `` `code` ``, the site's quotation marks, and nothing else."""
    if "[" in text or "]" in text:
        raise ChangelogError(f"{where}: a release body carries no link or bracket: {text!r}")
    for code in CODE_SPAN.findall(text):
        if '"' in code or "'" in code:
            raise ChangelogError(f"{where}: a quotation mark inside `{code}` would be turned into a typographic one")
    marked = QUOTED.sub("\u201c\\1\u201d", text).replace("'", "\u2019")
    starred = marked.count("*")
    if starred % 2 or (starred and not STRONG.search(marked)):
        raise ChangelogError(f"{where}: '*' is read only as a matched '**bold**' pair: {text!r}")
    rendered = STRONG.sub(lambda match: f"\u0000{match.group(1)}\u0001", marked)
    rendered = CODE_SPAN.sub(lambda match: f"\u0002{match.group(1)}\u0003", rendered)
    return (
        esc(rendered)
        .replace("\u0000", "<strong>").replace("\u0001", "</strong>")
        .replace("\u0002", "<code>").replace("\u0003", "</code>")
    )


# --- the page ---------------------------------------------------------------------------------


def _page(site: Site, releases: list[Release]) -> str:
    ctx = PageContext(PAGE_PATH)
    shown = [release for release in releases if release.sections or release.date]
    body = _intro(ctx) + "\n" + "\n".join(_release(release) for release in shown)
    return page("Changelog", body, site, ctx, feed=FEED)


def _intro(ctx: PageContext) -> str:
    """What the page is, and the two distinctions a reader needs to read an entry (D326)."""
    return f"""<p>What changed on this site: what it now claims that it did not claim before. Each entry names the
category, the page or the row it is about.</p>
<p>A level that moved, a row added, a figure corrected and a rule restated each earn an entry. A refreshed search
date, an added source or a reworded cell do not: the row already carries its own date, and the page says the same
thing in other words.</p>
<p>&ldquo;Changed&rdquo; means the subject moved, and the site now follows what its new sources say.
&ldquo;Fixed&rdquo; means this site was wrong, so the entry says what it claimed before as well as what it claims
now.</p>
<p>A version is cut from these entries. Nothing here is software anyone installs, so the number says what a change
breaks: a page or a row the site did not have before moves the middle number, and a changed answer about something
it already covered moves the last. See the <a href="{ctx.link("about.html")}">About page</a> for what the levels
themselves mean.</p>
<p>To follow new versions in a feed reader, subscribe to the <a href="{ctx.link(FEED_PATH)}">Atom feed</a>: one entry
per numbered version.</p>"""


def _release(release: Release) -> str:
    """One release: its number and date as a heading, the commit it shipped at, then one `<h3>` per change type."""
    if release.date:
        heading = f"{esc(release.title)} &mdash; {time_tag(release.date)}"
        note = ""
    else:
        heading = esc(release.title)
        note = f"<p>{esc(UNRELEASED_NOTE)}</p>\n"
    return f'<h2 id="{esc(release.anchor)}">{heading}</h2>\n{note}{_commit(release)}{_sections(release)}'


def _sections(release: Release) -> str:
    """A release's change types, each an `<h3>` over its entries: the page's body of a release, and the feed's."""
    return "\n".join(f"<h3>{esc(change_type)}</h3>\n{_blocks(blocks)}" for change_type, blocks in release.sections)


def _commit(release: Release) -> str:
    """The release's commit, as the file writes it: the label, the hash as code, and no link (D410).

    A release whose hash is not the commit that cut it says so here, in the clause the file wrote after the hash
    (D411), because this line is the only place a reader of the page meets either one.
    """
    if not release.commit:
        return ""
    note = f" {COMMIT_DASH} {release.commit_note}" if release.commit_note else ""
    return f'<p class="release-commit">{COMMIT_LABEL} <code>{esc(release.commit)}</code>{note}</p>\n'


def _blocks(blocks: list) -> str:
    return "\n".join(_bullets(block) if isinstance(block, list) else f"<p>{block}</p>" for block in blocks)


def _bullets(bullets: list) -> str:
    items = "".join(f"<li>{text}{_bullets(children) if children else ''}</li>" for text, children in bullets)
    return f"<ul>{items}</ul>"


# --- the Atom feed (D459, pq-improvement-report#D15, #D33) -------------------------------------------------------


def changelog_atom(releases: list[Release], site_url: str) -> str:
    """The Atom feed of `releases`, as `read_releases()` gives them: one entry per numbered release, newest first.

    The unreleased entries are left out: they have no date and no version, and an entry that changed under its id
    with every landing is what a feed reader cannot show. Each entry's body is the page's own HTML for that release,
    so the feed never says anything the page does not."""
    numbered = [release for release in releases if release.version]
    page_url = f"{site_url}{PAGE_PATH}"
    updated = _atom_time(max(release.date for release in numbered)) if numbered else ""
    entries = "".join(_atom_entry(release, page_url) for release in numbered)
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f"  <id>{FEED_TAG}</id>\n"
        f"  <title>{xml_escape(FEED.title)}</title>\n"
        f"  <updated>{updated}</updated>\n"
        f'  <link rel="alternate" type="text/html" href="{xml_escape(page_url)}"/>\n'
        f'  <link rel="self" type="application/atom+xml" href="{xml_escape(site_url + FEED_PATH)}"/>\n'
        f"  <author><name>{xml_escape(SITE_NAME)}</name></author>\n"
        f"  <rights>{FEED_LICENCE}</rights>\n"
        f"{entries}"
        "</feed>\n"
    )


def _atom_entry(release: Release, page_url: str) -> str:
    body = _commit(release) + _sections(release)
    return (
        "  <entry>\n"
        f"    <id>{FEED_TAG}/{release.version}</id>\n"
        f"    <title>{xml_escape(release.title)}</title>\n"
        f"    <updated>{_atom_time(release.date)}</updated>\n"
        f'    <link rel="alternate" type="text/html" href="{xml_escape(page_url)}#{release.anchor}"/>\n'
        f'    <content type="html">{xml_escape(body)}</content>\n'
        "  </entry>\n"
    )


def _atom_time(day: str) -> str:
    """A release date as Atom's date-time: the day itself, at midnight UTC, since the file dates releases by day."""
    return f"{day}T00:00:00Z"
