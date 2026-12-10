"""The Algorithms section (plan D5): `algorithms/index.html` grouped by family, and one page per algorithm id.

"Who uses it" is derived from the category data through `Site.users_of`, never typed by hand. The families,
their order and descriptions come from `data/families.json` (pq-roadmap-site-v2#D8).
"""

from __future__ import annotations

from ..sitedata import CATEGORY_TITLES, Site
from .base import PageContext, esc, human_date, page, ref_list, text, text_with_refs

SECURITY_KIND_LABELS = {"paper": "paper", "blog": "blog post", "news": "news", "advisory": "advisory", "standard": "standard"}
FACT_LABELS = (
    ("aka", "Also known as"),
    ("standard", "Standard"),
    ("status", "Status"),
    ("use", "Used for"),
)


def render(site: Site) -> dict[str, str]:
    pages = {"algorithms/index.html": _index_page(site)}
    for algo_id, algorithm in site.algorithms.items():
        pages[f"algorithms/{algo_id}.html"] = _algorithm_page(algo_id, algorithm, site)
    return pages


# --- the index -------------------------------------------------------------------------------


def _index_page(site: Site) -> str:
    ctx = PageContext("algorithms/index.html")
    post_quantum = {algo_id: a for algo_id, a in site.algorithms.items() if not a.get("classical")}
    classical = {algo_id: a for algo_id, a in site.algorithms.items() if a.get("classical")}
    sections = [
        "<p>The post-quantum schemes the projects on this site use or plan to use, grouped by the mathematics "
        "their security rests on, then the classical schemes they replace. Each page gives the standard, the sizes, "
        "what a quantum computer does to the scheme, and which projects use it, taken from the status data.</p>",
        "<h2>Post-quantum</h2>",
        _family_groups(post_quantum, site, ctx),
        '<h2 id="classical">Classical schemes being replaced</h2>',
        "<p>These rest on factoring or on discrete logarithms, which Shor's algorithm solves on a large enough "
        "quantum computer.</p>",
        _family_groups(classical, site, ctx),
    ]
    return page("Algorithms", "\n".join(sections), site, ctx)


def _family_groups(algorithms: dict[str, dict], site: Site, ctx: PageContext) -> str:
    """One heading per family, in `families.json` order, with its description; a family it lacks comes last."""
    families = {family["id"]: family for family in site.families if isinstance(family, dict) and family.get("id")}
    unknown = sorted({a.get("family", "") for a in algorithms.values()} - set(families))
    groups = []
    for family_id in list(families) + unknown:
        members = [(algo_id, a) for algo_id, a in algorithms.items() if a.get("family", "") == family_id]
        if not members:
            continue
        family = families.get(family_id, {})
        title = _family_name(family_id, site)
        description = f'<p class="family-description">{text(family["description"], site, ctx)}</p>' if family.get("description") else ""
        items = "".join(_index_item(algo_id, a, site, ctx) for algo_id, a in members)
        groups.append(f'<h3 id="family-{esc(family_id or "other")}">{esc(title)}</h3>\n{description}<ul class="algorithm-list">{items}</ul>')
    return "\n".join(groups)


def _family_name(family_id: str, site: Site) -> str:
    for family in site.families:
        if isinstance(family, dict) and family.get("id") == family_id and family.get("name"):
            return family["name"]
    return family_id.replace("-", " ").capitalize() if family_id else "Other"


def _index_item(algo_id: str, algorithm: dict, site: Site, ctx: PageContext) -> str:
    name = esc(algorithm.get("name", algo_id))
    aka = f" ({esc(algorithm['aka'])})" if algorithm.get("aka") else ""
    standard = f": {text(algorithm['standard'], site, ctx)}" if algorithm.get("standard") else ""
    user_count = len(site.users_of(algo_id))
    used = f' <span class="muted">used by {user_count} {"entry" if user_count == 1 else "entries"}</span>' if user_count else ""
    return f'<li><a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{name}</a>{aka}{standard}{used}</li>'


# --- one algorithm ---------------------------------------------------------------------------


def _algorithm_page(algo_id: str, algorithm: dict, site: Site) -> str:
    ctx = PageContext(f"algorithms/{algo_id}.html")
    group = "classical scheme being replaced" if algorithm.get("classical") else "post-quantum scheme"
    family = _family_name(algorithm.get("family", ""), site) if algorithm.get("family") else ""
    sections = [
        f'<p class="kind-of">{esc(group.capitalize())}{": " + esc(family) if family else ""}. '
        f'<a href="{ctx.link("algorithms/index.html")}">All algorithms</a></p>',
        _facts(algorithm, site, ctx),
        _security_research(algorithm, site, ctx),
        _summary(algorithm, site, ctx),
        _sizes(algorithm),
        _users(algo_id, algorithm, site, ctx),
        ref_list(site, ctx),
    ]
    return page(algorithm.get("name", algo_id), "\n".join(section for section in sections if section), site, ctx)


def _facts(algorithm: dict, site: Site, ctx: PageContext) -> str:
    # The standard may hold `[[std:id]]` markers (pq-roadmap-site-v2 §3.2); the other facts are plain text.
    rows = "".join(
        f'<tr><th scope="row">{esc(label)}</th><td>{text(algorithm[key], site, ctx) if key == "standard" else esc(algorithm[key])}</td></tr>'
        for key, label in FACT_LABELS
        if algorithm.get(key)
    )
    if not rows:
        return ""
    # Every table needs the scroll wrapper: the stylesheet gives tables a
    # min-width, so a bare table widens the whole page on a phone.
    return f'<div class="table-scroll"><table class="facts"><tbody>{rows}</tbody></table></div>'


def _security_research(algorithm: dict, site: Site, ctx: PageContext) -> str:
    """What published research says about the scheme's security, newest first (pq-roadmap-site-v2#D9)."""
    entries = sorted(algorithm.get("security") or [], key=lambda item: str(item.get("date", "")), reverse=True)
    heading = '<h2 id="security-research">Security research</h2>'
    if entries:
        items = "".join(
            f'<li><time datetime="{esc(item.get("date", ""))}">{human_date(str(item.get("date", "")))}</time> '
            f'<span class="kind">{esc(SECURITY_KIND_LABELS.get(item.get("kind", ""), item.get("kind", "")))}</span> '
            f'{text_with_refs({"text": item.get("finding", ""), "refs": item.get("refs", [])}, site, ctx)}</li>'
            for item in entries
        )
        return f'{heading}\n<ul class="security-research">{items}</ul>'
    if algorithm.get("security_searched"):
        return f'{heading}\n<p>No published security result found (searched {esc(algorithm["security_searched"])}).</p>'
    return ""


def _summary(algorithm: dict, site: Site, ctx: PageContext) -> str:
    if not algorithm.get("summary"):
        return ""
    return f"<h2>In short</h2>\n<p>{text_with_refs({'text': algorithm['summary'], 'refs': algorithm.get('refs', [])}, site, ctx)}</p>"


def _sizes(algorithm: dict) -> str:
    sizes = algorithm.get("sizes") or {}
    if not sizes:
        return ""
    rows = "".join(f'<tr><th scope="row">{esc(label)}</th><td>{esc(value)}</td></tr>' for label, value in sizes.items())
    return (
        '<h2>Sizes</h2>\n<div class="table-scroll"><table class="sizes">'
        '<thead><tr><th scope="col">Parameter set or item</th><th scope="col">Size</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></div>"
    )


def _users(algo_id: str, algorithm: dict, site: Site, ctx: PageContext) -> str:
    users = site.users_of(algo_id)
    how = "use it today" if algorithm.get("classical") else "use it, test it or plan to use it"
    heading = "<h2>Who uses it</h2>"
    if not users:
        return f'{heading}\n<p class="muted">No project on this site lists it.</p>'
    by_category: dict[str, list[dict]] = {}
    for category_id, entry in users:
        by_category.setdefault(category_id, []).append(entry)
    groups = []
    for category_id in [c for c in CATEGORY_TITLES if c in by_category] + [c for c in by_category if c not in CATEGORY_TITLES]:
        category_title = (site.categories.get(category_id) or {}).get("title") or CATEGORY_TITLES.get(category_id, category_id)
        items = "".join(_user_item(category_id, entry, ctx) for entry in by_category[category_id])
        groups.append(
            f'<h3><a href="{ctx.link(f"{esc(category_id)}.html")}">{esc(category_title)}</a></h3>\n<ul>{items}</ul>'
        )
    count = len(users)
    intro = f"<p>{count} {'entry' if count == 1 else 'entries'} on this site {how}, from the status data.</p>"
    return "\n".join([heading, intro] + groups)


def _user_item(category_id: str, entry: dict, ctx: PageContext) -> str:
    target = ctx.link(f"{esc(category_id)}.html") + f"#e-{esc(entry.get('id', ''))}"
    params = f' <span class="params">{esc(entry["params"])}</span>' if entry.get("params") else ""
    return f'<li><a href="{target}">{esc(entry.get("name", entry.get("id", "")))}</a>{params}</li>'
