"""The Algorithms section (plan D5): `algorithms/index.html` grouped by family, and one page per algorithm id.

"Who uses it" is derived from the category data through `Site.users_of`, never typed by hand. The families,
their order and descriptions come from `data/families.json` (pq-roadmap-site-v2#D8).
"""

from __future__ import annotations

from dataclasses import dataclass

from ..sitedata import CATEGORY_TITLES, Site
from . import assumptions
from .base import PageContext, esc, table_scroll, human_date, page, prose, ref_list, standard_link, text, text_with_refs
from .charts import dated_strip
from .figures import figures_at

SECURITY_KIND_LABELS = {"paper": "paper", "blog": "blog post", "news": "news", "advisory": "advisory", "standard": "standard"}
FACT_LABELS = (
    ("aka", "Also known as"),
    ("standard", "Standard"),
    ("status", "Status"),
    ("use", "Used for"),
)


def render(site: Site) -> dict[str, str]:
    pages = {"algorithms/index.html": _index_page(site), assumptions.PATH: assumptions.render(site)}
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
        prose(
            "NIST's additional signature candidates (round 3, about two years of analysis) are on the timeline: nine "
            "advanced in May 2026 [[TL-0107]], and eight remain since the HAWK team withdrew in July [[TL-0214]]. No "
            "project on this site runs one in production; the XRP Ledger was reported on 9 December 2026 to have "
            "tested UOV, one of the eight, on its experimental AlphaNet [[TL-0094]]. What the agencies tell "
            "organisations to use is on the guidance page.",
            site,
            ctx,
        ),
        _assumptions_link(site, ctx, "What each classical scheme rests on, with its published security levels"),
        _standards_strip(site, ctx),
        _chart_patterns(),
        _sizes_compared(site, ctx),
        _kem_sizes_compared(site, ctx),
        "<h2>Post-quantum</h2>",
        _family_groups(post_quantum, site, ctx),
        '<h2 id="classical">Classical schemes being replaced</h2>',
        prose(
            [
                "These rest on factoring or on discrete logarithms, which Shor's algorithm solves on a large enough "
                "quantum computer.",
                "In December 2026, OpenAI and Anthropic said they had found weaknesses in some deployed cryptography "
                "without naming the algorithms [[TL-0034]].",
            ],
            site,
            ctx,
        ),
        _assumptions_link(site, ctx, "Their assumptions and security levels compared"),
        _family_groups(classical, site, ctx),
        ref_list(site, ctx),
    ]
    return page("Algorithms", "\n".join(section for section in sections if section), site, ctx)


def _standards_strip(site: Site, ctx: PageContext) -> str:
    """The dated standards milestones of data/standards-timeline.json (pq-readability-nav#D21), each with its
    standards linked; a ref the text does not name inline is linked after it. No data, no section."""
    items = []
    for item in site.standards_timeline:
        item_text = item.get("text", "")
        trailing = "".join(" " + standard_link(ref.removeprefix("std:"), site)
                           for ref in item.get("refs", []) if f"[[{ref}]]" not in item_text)
        items.append((str(item.get("date", "")), text(item_text, site, ctx) + trailing, item.get("state", "")))
    strip = dated_strip("Standards milestones, oldest first; planned dates are those the cited document sets for "
                        "the future", items)
    return f'<h2 id="standards-dates">Standards dates</h2>\n{strip}' if strip else ""


def _assumptions_link(site: Site, ctx: PageContext, label: str, algo_id: str = "") -> str:
    """A link to the assumptions page (pq-roadmap-site-v3#D29), to the algorithm's row when it has one."""
    rows = {row.get("algorithm") for row in (site.assumptions or {}).get("rows", []) if isinstance(row, dict)}
    if not rows or (algo_id and algo_id not in rows):
        return ""
    fragment = f"#{assumptions.anchor(algo_id)}" if algo_id else ""
    return f'<p class="see-also"><a href="{ctx.link(assumptions.PATH)}{esc(fragment)}">{esc(label)}</a></p>'


# --- signature sizes (pq-roadmap-site-v3#D37) -------------------------------------------------

ECDSA_SIGNATURE_BYTES = 64  # the baseline of the ratio column: ECDSA's 64-byte signature (US17)
# Each size column has its heading in one place: the heading row prints it, and every cell of the column repeats it in
# `data-label`, which is what names the value once the row reads as a card below 40rem (pq-plan73#D47).
SCHEME_HEADING = "Scheme"
PARAMETER_SET_HEADING = "Parameter set"
SECURITY_LEVEL_HEADING = "Security level"
PUBLIC_KEY_HEADING = "Public key (bytes)"
SIGNATURE_HEADING = "Signature (bytes)"
SIGNATURE_RATIO_HEADING = f"Signature vs ECDSA ({ECDSA_SIGNATURE_BYTES} B)"
QUANTUM_SAFE_HEADING = "Quantum-safe"
STATEFUL_HEADING = "Stateful (signatures per key)"


def _heading_cells(columns: tuple[str, ...]) -> str:
    """The heading row's cells, in the order the rows below write their own."""
    return "".join(f'<th scope="col">{esc(heading)}</th>' for heading in columns)


SIZES_INTRO = [  # paragraphs (#D60)
    "Public-key and signature sizes in bytes, each as the cited standard or specification gives it. The ratio compares "
    f"each signature with ECDSA's {ECDSA_SIGNATURE_BYTES}-byte signature [[AL-0027]].",
    "For post-quantum schemes the level is "
    "NIST's security category: 1 is as hard to break as a key search on AES-128, 2 as a collision search on SHA-256, "
    "3 as a key search on AES-192 and 5 as a key search on AES-256 [[AL-0024]].",
    "In a stateful scheme a private key is a "
    "large set of one-time keys, and none of them may ever sign twice [[AL-0011]]: the last column gives how many "
    "signatures one key allows.",
]


def _sizes_compared(site: Site, ctx: PageContext) -> str:
    """The "Signature sizes compared" table: classical schemes first, then post-quantum, in data order."""
    rows = signature_rows(site)
    if not rows:
        return ""
    head = _heading_cells((
        SCHEME_HEADING, PARAMETER_SET_HEADING, SECURITY_LEVEL_HEADING, PUBLIC_KEY_HEADING, SIGNATURE_HEADING,
        SIGNATURE_RATIO_HEADING, QUANTUM_SAFE_HEADING, STATEFUL_HEADING))
    body = "".join(_size_row(algo_id, algorithm, row, site, ctx) for algo_id, algorithm, row in rows)
    return (
        '<h2 id="signature-sizes">Signature sizes compared</h2>\n'
        + prose(SIZES_INTRO, site, ctx)
        + '\n' + table_scroll("Signature sizes compared") + '<table class="sizes-compared">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>\n"
        + _size_chart(SIGNATURE_CHART, [_signature_bar(algo_id, algorithm, row, "signature") for algo_id, algorithm, row in rows])
        + _size_chart(SIGNATURE_KEY_CHART, [_signature_bar(algo_id, algorithm, row, "public_key") for algo_id, algorithm, row in rows])
    )


def signature_rows(site: Site) -> list[tuple[str, dict, dict]]:
    """Every `signature_sizes` row as (algorithm id, algorithm, row): classical schemes first, then post-quantum."""
    ordered = sorted(site.algorithms.items(), key=lambda item: not item[1].get("classical"))
    return [(algo_id, algorithm, row) for algo_id, algorithm in ordered
            for row in algorithm.get("signature_sizes") or [] if isinstance(row, dict)]


# --- key-exchange (KEM) sizes (the person's "key sizes for the different algorithms", 2026-12-12) ----------

X25519_PUBLIC_KEY_BYTES = 32  # the baseline of the ratio column: X25519's 32-byte public value
KEM_KEY_HEADING = "Encapsulation (public) key (bytes)"
CIPHERTEXT_HEADING = "Ciphertext (bytes)"
SHARED_SECRET_HEADING = "Shared secret (bytes)"
KEM_RATIO_HEADING = f"Key vs X25519 ({X25519_PUBLIC_KEY_BYTES} B)"
# On one algorithm's own page the first column holds either a parameter set or, for a hybrid, a scheme name.
KEM_SET_HEADING = "Parameter set or scheme"
# The free-text "Notes on sizes" table on one algorithm's page.
SIZE_ITEM_HEADING = "Parameter set or item"
SIZE_HEADING = "Size"
KEM_KIND_ORDER = {"classical": 0, "post-quantum": 1, "hybrid": 2}
KEM_INTRO = [  # paragraphs (#D60)
    "Encapsulation (public) key, ciphertext and shared-secret sizes in bytes, as the cited standard or specification "
    "prints them. X25519 has no ciphertext: its row puts the other party's public value in that column. For the TLS "
    "hybrid, the client share is in the key column and the server share in the ciphertext column.",
    "In X25519 key exchange each side sends a 32-byte public value; the ratio compares each encapsulation key with "
    f"that {X25519_PUBLIC_KEY_BYTES}-byte value. For post-quantum schemes the level is the NIST security category "
    "claimed in the cited standard or specification, as above.",
]
KEM_QUANTUM_SAFE = {"classical": "No", "post-quantum": "Yes", "hybrid": "Hybrid"}


def kem_rows(site: Site) -> list[tuple[str, dict, dict]]:
    """Every `kem_sizes` row as (algorithm id, algorithm, row): classical first, then post-quantum, then hybrid."""
    rows = [(algo_id, algorithm, row) for algo_id, algorithm in site.algorithms.items()
            for row in algorithm.get("kem_sizes") or [] if isinstance(row, dict)]
    return sorted(rows, key=lambda item: KEM_KIND_ORDER.get(item[2].get("kind", "post-quantum"), 1))


def _kem_sizes_compared(site: Site, ctx: PageContext) -> str:
    rows = kem_rows(site)
    if not rows:
        return ""
    head = _heading_cells((
        SCHEME_HEADING, PARAMETER_SET_HEADING, SECURITY_LEVEL_HEADING, KEM_KEY_HEADING, CIPHERTEXT_HEADING,
        SHARED_SECRET_HEADING, KEM_RATIO_HEADING, QUANTUM_SAFE_HEADING))
    body = "".join(_kem_row(algo_id, algorithm, row, site, ctx, scheme_column=True) for algo_id, algorithm, row in rows)
    return (
        '<h2 id="kem-sizes">Key exchange (KEM) sizes</h2>\n'
        + prose(KEM_INTRO, site, ctx)
        + '\n' + table_scroll("Key exchange (KEM) sizes") + '<table class="sizes-compared">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>\n"
        + _size_chart(KEM_KEY_CHART, [_kem_bar(algo_id, algorithm, row) for algo_id, algorithm, row in rows])
    )


def kem_key_ratio(public_key: object) -> str:
    """An encapsulation key over X25519's 32 bytes, one decimal at most: the table's ratio column and the chart's."""
    if not isinstance(public_key, int) or isinstance(public_key, bool):
        return ""
    shown = f"{public_key / X25519_PUBLIC_KEY_BYTES:,.1f}"
    return "×" + (shown.rstrip("0").rstrip(".") if "." in shown else shown)


# --- size charts (pq-readability-hw-staking#D51–D54) -----------------------------------------------
# One figure per chart: HTML rows (label, kind, bar, value), each bar an inline SVG whose rectangle is a percentage
# of the row, to linear scale against the chart's largest value. No script, no `style`: theme colours come from
# classes in style.css, and each kind also has its own fill pattern, defined once per page (never colour alone,
# log D92, D14).
#
# The bar SVG has no viewBox, so its units stay CSS pixels and a pattern tile is the same size on every screen
# (log D224). With one, the tile was scaled with the row: the hybrid bar's white stripe measured 1.5 px at a
# 768 px window and 4.9 px at 1440 px, which left the kind's non-colour cue to the width of the browser.

CHART_WIDTH = 100  # the chart's largest value fills the row (#D52, #D53), as a percentage
CHART_BAR_HEIGHT = 12  # pixels, and the height of a pattern tile, so one tile covers a bar exactly
CHART_MIN_BAR = round(2 * CHART_WIDTH / 600, 4)  # a bar too short to see keeps the width it had in user units (#D52)
CHART_KINDS = ("classical", "post-quantum", "hybrid")


@dataclass(frozen=True)
class SizeChart:
    chart_id: str
    caption: str
    with_ratio: bool


@dataclass(frozen=True)
class ChartBar:
    """One row of a size chart; `value` is the table's byte count, or the reason it is not charted."""

    label: str
    kind: str
    value: object
    ratio: str = ""


SIGNATURE_CHART = SizeChart(
    "chart-sig",
    f"Signature sizes in bytes, linear scale, with each signature compared with ECDSA's {ECDSA_SIGNATURE_BYTES} bytes.",
    with_ratio=True,
)
SIGNATURE_KEY_CHART = SizeChart("chart-sig-pk", "Signature public-key sizes in bytes, linear scale. The two ECDSA keys use different encodings: secp256k1 at 33 B compressed, P-256 at 64 B as raw x and y (33 B when compressed).", with_ratio=False)
KEM_KEY_CHART = SizeChart(
    "chart-kem",
    f"Encapsulation (public) key sizes in bytes, linear scale, with each key compared with X25519's {X25519_PUBLIC_KEY_BYTES} bytes.",
    with_ratio=True,
)
TABLE_HOLDS_SOURCES = "The table above gives the same figures with their sources."


def _chart_patterns() -> str:
    """The fill patterns of the three kinds, once per page; the bars point at them with `fill="url(#…)"`."""
    return (
        '<svg class="chart-defs" aria-hidden="true" focusable="false"><defs>'
        '<pattern id="fill-pattern-classical" width="8" height="12" patternUnits="userSpaceOnUse">'
        '<rect class="fill-classical" width="8" height="12"/></pattern>'
        '<pattern id="fill-pattern-post-quantum" width="8" height="12" patternUnits="userSpaceOnUse">'
        '<rect class="fill-post-quantum" width="8" height="12"/><rect class="fill-stripe" y="5" width="8" height="2"/></pattern>'
        '<pattern id="fill-pattern-hybrid" width="8" height="12" patternUnits="userSpaceOnUse">'
        '<rect class="fill-hybrid" width="8" height="12"/><rect class="fill-stripe" x="5" width="3" height="12"/></pattern>'
        "</defs></svg>"
    )


def _signature_bar(algo_id: str, algorithm: dict, row: dict, size_key: str) -> ChartBar:
    kind = "classical" if algorithm.get("classical") else "post-quantum"
    value = row.get(size_key)
    ratio = signature_ratio(value) if size_key == "signature" else ""
    return ChartBar(f'{algorithm.get("name", algo_id)}, {row.get("set", "")}', kind, value, ratio)


def _kem_bar(algo_id: str, algorithm: dict, row: dict) -> ChartBar:
    kind = row.get("kind", "post-quantum")
    scheme = row.get("scheme") or algorithm.get("name", algo_id)
    value = row.get("public_key")
    return ChartBar(f'{scheme}, {row.get("set", "")}', kind, value, kem_key_ratio(value))


def _is_size(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def bar_width(value: int, largest: int) -> float:
    """A bar's width as a percentage of the row: to linear scale against the chart's largest value, at least
    CHART_MIN_BAR."""
    return max(CHART_MIN_BAR, round(value * CHART_WIDTH / largest, 4))


def _size_chart(chart: SizeChart, bars: list[ChartBar]) -> str:
    charted = [bar for bar in bars if _is_size(bar.value)]
    if not charted:
        return ""
    largest = max(bar.value for bar in charted)
    rows = "".join(_chart_row(bar, largest, chart.with_ratio) for bar in charted)
    left_out = [bar for bar in bars if not _is_size(bar.value)]
    not_charted = ""
    if left_out:
        names = "; ".join(esc(bar.label) for bar in left_out)
        not_charted = (f'<p class="chart-not-charted">Not charted, as the standard prints no number for this size '
                       f"(the table's note gives the formula): {names}.</p>")
    return (
        f'<figure class="size-chart" id="{chart.chart_id}"><figcaption>{esc(chart.caption)} Each bar is to scale with the '
        f'largest, {chart_bytes(largest)}. {TABLE_HOLDS_SOURCES}</figcaption>'
        f'<ul class="chart-rows">{rows}</ul>{not_charted}</figure>\n'
    )


def chart_bytes(value: int) -> str:
    return f"{value:,} bytes"


def _chart_row(bar: ChartBar, largest: int, with_ratio: bool) -> str:
    kind = bar.kind if bar.kind in CHART_KINDS else "post-quantum"
    width = bar_width(bar.value, largest)
    svg = (
        f'<svg class="chart-bar" aria-hidden="true" focusable="false">'
        f'<rect width="{width:g}%" height="100%" '
        f'fill="url(#fill-pattern-{kind})" data-bytes="{bar.value}"/></svg>'
    )
    ratio = f" {esc(bar.ratio)}" if with_ratio and bar.ratio else ""
    return (
        f'<li class="chart-row"><span class="chart-label">{esc(bar.label)} <span class="chart-kind">({esc(kind)})</span></span>'
        f'{svg}<span class="chart-value">{chart_bytes(bar.value)}{ratio}</span></li>'
    )


def _kem_row(algo_id: str, algorithm: dict, row: dict, site: Site, ctx: PageContext, scheme_column: bool) -> str:
    cells = []
    if scheme_column:
        if row.get("kind") == "classical":
            name = esc(row.get("scheme", ""))
        else:
            label = row.get("scheme") or algorithm.get("name", algo_id)
            name = f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(label)}</a>'
        cells.append(f'<th scope="row" data-label="{esc(SCHEME_HEADING)}">{name}</th>')
        cells.append(f'<td data-label="{esc(PARAMETER_SET_HEADING)}">{_set_cell(row, site, ctx)}</td>')
    else:
        cells.append(f'<th scope="row" data-label="{esc(KEM_SET_HEADING)}">{_set_cell(row, site, ctx)}</th>')
    public_key = row.get("public_key")
    cells += [
        f'<td data-label="{esc(SECURITY_LEVEL_HEADING)}">{level_text(row)}</td>',
        f'<td class="num" data-label="{esc(KEM_KEY_HEADING)}">{_bytes(public_key)}</td>',
        f'<td class="num" data-label="{esc(CIPHERTEXT_HEADING)}">{_bytes(row.get("ciphertext"))}</td>',
        f'<td class="num" data-label="{esc(SHARED_SECRET_HEADING)}">{_bytes(row.get("shared_secret"))}</td>',
        f'<td class="num" data-label="{esc(KEM_RATIO_HEADING)}">{kem_key_ratio(public_key)}</td>',
    ]
    if scheme_column:
        cells.append(f'<td data-label="{esc(QUANTUM_SAFE_HEADING)}">{KEM_QUANTUM_SAFE.get(row.get("kind", "post-quantum"), "")}</td>')
    return f"<tr>{''.join(cells)}</tr>"


def _size_row(algo_id: str, algorithm: dict, row: dict, site: Site, ctx: PageContext) -> str:
    name = f'<a href="{ctx.link(f"algorithms/{esc(algo_id)}.html")}">{esc(algorithm.get("name", algo_id))}</a>'
    cells = [
        f'<th scope="row" data-label="{esc(SCHEME_HEADING)}">{name}</th>',
        f'<td data-label="{esc(PARAMETER_SET_HEADING)}">{_set_cell(row, site, ctx)}</td>',
        f'<td data-label="{esc(SECURITY_LEVEL_HEADING)}">{level_text(row)}</td>',
        f'<td class="num" data-label="{esc(PUBLIC_KEY_HEADING)}">{_bytes(row.get("public_key"))}</td>',
        f'<td class="num" data-label="{esc(SIGNATURE_HEADING)}">{_bytes(row.get("signature"))}</td>',
        f'<td class="num" data-label="{esc(SIGNATURE_RATIO_HEADING)}">{signature_ratio(row.get("signature"))}</td>',
        f'<td data-label="{esc(QUANTUM_SAFE_HEADING)}">{"No" if algorithm.get("classical") else "Yes"}</td>',
        f'<td data-label="{esc(STATEFUL_HEADING)}">{stateful_text(row)}</td>',
    ]
    return f"<tr>{''.join(cells)}</tr>"


def _set_cell(row: dict, site: Site, ctx: PageContext) -> str:
    """The set's name with its references; a note, when the row has one, below it."""
    refs = row.get("refs", [])
    if not row.get("note"):
        return esc(row.get("set", "")) + text_with_refs({"text": "", "refs": refs}, site, ctx)
    note = text_with_refs({"text": row["note"], "refs": refs}, site, ctx)
    return f'{esc(row.get("set", ""))}<br><span class="size-note">{note}</span>'


def level_text(row: dict) -> str:
    category = row.get("category")
    if category is None:
        searched = str(row.get("level_searched", ""))
        return f'<span class="muted">none published (searched <time datetime="{esc(searched)}">{human_date(searched)}</time>)</span>'
    if isinstance(category, int):
        return f"Category {category}"
    return esc(category)


NOT_PRINTED = "not printed"  # a size the standard gives only as a formula (D27: we print no computed number)


def _bytes(value: object) -> str:
    if value == NOT_PRINTED:
        return '<span class="muted">not printed in the standard (see the note)</span>'
    return f"{value:,}" if isinstance(value, int) else ""


def signature_ratio(signature: object) -> str:
    """Signature size over ECDSA's 64 bytes: two decimals below 1, one above, a whole number without decimals."""
    if not isinstance(signature, int) or isinstance(signature, bool):
        return ""
    ratio = signature / ECDSA_SIGNATURE_BYTES
    shown = f"{ratio:.2f}" if ratio < 1 else f"{ratio:,.1f}"
    if "." in shown:
        shown = shown.rstrip("0").rstrip(".")
    return f"×{shown}"


def _power_of_two(value: int) -> str:
    """A power of two as `2^n`, not as a `<sup>` element: a superscript does not survive text extraction, so a screen
    reader, a search engine and a copy-paste all read "2<sup>10</sup>" as "210" — a factor of five the wrong way. The
    caret is this page's own notation for a power of two in prose ("at most 2^40 signatures per public key")."""
    exponent = value.bit_length() - 1
    return f"2^{exponent}" if value == 1 << exponent else f"{value:,}"


def stateful_text(row: dict) -> str:
    per_key = row.get("per_key")
    stateful = row.get("stateful", per_key is not None)
    if stateful:
        return f"Yes, {_power_of_two(per_key)} per key" if isinstance(per_key, int) else "Yes"
    return f"No; at most {_power_of_two(per_key)} per key" if isinstance(per_key, int) else "No"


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
        description = prose(family["description"], site, ctx, css="family-description") if family.get("description") else ""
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
        _assumptions_link(site, ctx, "What it rests on, compared with the other classical schemes", algo_id)
        if algorithm.get("classical") else "",
        _security_research(algorithm, site, ctx),
        _summary(algorithm, site, ctx),
        figures_at(ctx.path, "summary", site, ctx),
        _sizes(algorithm, site, ctx),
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
    return table_scroll(f"Facts about {algorithm.get('name', '')}") + f'<table class="facts"><tbody>{rows}</tbody></table></div>'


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
    return f"<h2>In short</h2>\n{prose(algorithm['summary'], site, ctx, refs=algorithm.get('refs', []))}"


def _sizes(algorithm: dict, site: Site, ctx: PageContext) -> str:
    """The structured `signature_sizes` (the same rows as the index table, D37), then the free-text notes."""
    sizes = algorithm.get("sizes") or {}
    structured = [row for row in algorithm.get("signature_sizes") or [] if isinstance(row, dict)]
    kem = [row for row in algorithm.get("kem_sizes") or [] if isinstance(row, dict)]
    if not sizes and not structured and not kem:
        return ""
    parts = ['<h2 id="sizes">Sizes</h2>']
    if kem:
        head = _heading_cells((
            KEM_SET_HEADING, SECURITY_LEVEL_HEADING, KEM_KEY_HEADING, CIPHERTEXT_HEADING, SHARED_SECRET_HEADING,
            KEM_RATIO_HEADING))
        body = "".join(_kem_row("", algorithm, row, site, ctx, scheme_column=False) for row in kem)
        link = f'<a href="{ctx.link("algorithms/index.html")}#kem-sizes">all key-exchange schemes compared</a>'
        parts.append(table_scroll(f"Key exchange sizes of {algorithm.get('name', '')}") + f'<table class="sizes-compared"><thead><tr>{head}</tr></thead>'
                     f"<tbody>{body}</tbody></table></div>\n<p>See also {link}.</p>")
        structured_or_kem = True
    else:
        structured_or_kem = bool(structured)
    if structured:
        head = _heading_cells((
            PARAMETER_SET_HEADING, SECURITY_LEVEL_HEADING, PUBLIC_KEY_HEADING, SIGNATURE_HEADING,
            SIGNATURE_RATIO_HEADING, STATEFUL_HEADING))
        body = "".join(
            f'<tr><th scope="row" data-label="{esc(PARAMETER_SET_HEADING)}">{_set_cell(row, site, ctx)}</th>'
            f'<td data-label="{esc(SECURITY_LEVEL_HEADING)}">{level_text(row)}</td>'
            f'<td class="num" data-label="{esc(PUBLIC_KEY_HEADING)}">{_bytes(row.get("public_key"))}</td>'
            f'<td class="num" data-label="{esc(SIGNATURE_HEADING)}">{_bytes(row.get("signature"))}</td>'
            f'<td class="num" data-label="{esc(SIGNATURE_RATIO_HEADING)}">{signature_ratio(row.get("signature"))}</td>'
            f'<td data-label="{esc(STATEFUL_HEADING)}">{stateful_text(row)}</td></tr>'
            for row in structured
        )
        link = f'<a href="{ctx.link("algorithms/index.html")}#signature-sizes">all schemes compared</a>'
        parts.append(table_scroll(f"Signature sizes of {algorithm.get('name', '')}") + f'<table class="sizes-compared"><thead><tr>{head}</tr></thead>'
                     f"<tbody>{body}</tbody></table></div>\n<p>See also {link}.</p>")
    if sizes:
        rows = "".join(
            f'<tr><th scope="row" data-label="{esc(SIZE_ITEM_HEADING)}">{text(label, site, ctx)}</th>'
            f'<td data-label="{esc(SIZE_HEADING)}">{text(value, site, ctx)}</td></tr>'
            for label, value in sizes.items())
        parts.append(
            ('<h3>Notes on sizes</h3>\n' if structured_or_kem else "")
            + table_scroll(f"Notes on sizes of {algorithm.get('name', '')}") + '<table class="sizes">'
            f"<thead><tr>{_heading_cells((SIZE_ITEM_HEADING, SIZE_HEADING))}</tr></thead>"
            f"<tbody>{rows}</tbody></table></div>"
        )
    return "\n".join(parts)


def _users(algo_id: str, algorithm: dict, site: Site, ctx: PageContext) -> str:
    users = site.users_of(algo_id)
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
    # The verb agrees with the count as well as the noun: "1 entry ... uses it", "2 entries ... use it".
    if algorithm.get("classical"):
        how = "uses it today" if count == 1 else "use it today"
    else:
        how = (
            "uses it, tests it or plans to use it" if count == 1
            else "use it, test it or plan to use it"
        )
    intro = f"<p>{count} {'entry' if count == 1 else 'entries'} on this site {how}, from the status data.</p>"
    return "\n".join([heading, intro] + groups)


def _user_item(category_id: str, entry: dict, ctx: PageContext) -> str:
    # The table row, not the details section: every row has a `row-` anchor, while a row with nothing to detail has
    # no `e-` section (#D286). It is also where the reader can read the status across every layer at once.
    target = ctx.link(f"{esc(category_id)}.html") + f"#row-{esc(entry.get('id', ''))}"
    params = f' <span class="params">{esc(entry["params"])}</span>' if entry.get("params") else ""
    return f'<li><a href="{target}">{esc(entry.get("name", entry.get("id", "")))}</a>{params}</li>'
