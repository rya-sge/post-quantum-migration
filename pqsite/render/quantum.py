"""The Quantum computers page, `quantum.html` (pq-roadmap-site-v3 US15, D34): tables only, no chart (Q3 a).

Everything comes from `data/quantum.json` and its `QC-` references; the page adds no forecast and no
classification of its own (D27): each row carries the kind of source it rests on, as the data states it.
"""

from __future__ import annotations

from ..sitedata import Site
from .base import PageContext, esc, table_scroll, page, prose, ref_list, text, text_with_refs, time_tag

PAGE_PATH = "quantum.html"
TITLE = "Quantum computers: where they stand"
NOT_GIVEN = '<span class="muted" title="not given in the source">–</span>'
ESTIMATE_TABLES = (
    ("RSA-2048", "rsa-2048", "Breaking RSA-2048"),
    ("ECC-256", "ecc-256", "Breaking 256-bit elliptic curves (secp256k1, P-256)"),
)
ESTIMATE_COLUMNS = (
    ("logical_qubits", "Logical qubits"),
    ("toffoli", "Toffoli gates"),
    ("physical_qubits", "Physical qubits"),
    ("runtime", "Runtime"),
    ("error_model", "Error model (as stated)"),
)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    quantum = site.quantum
    if not quantum:
        return {ctx.path: page(TITLE, '<p class="notice">The quantum-computer data is coming.</p>', site, ctx)}
    checked = quantum.get("checked", "")
    sections = [
        _intro(checked, site, ctx),
        _scope_notes(quantum.get("notes", []), site, ctx),
        _hardware(quantum.get("hardware", []), site, ctx),
        _targets(quantum.get("targets", []), site, ctx),
        _estimates(quantum.get("estimates", []), quantum.get("estimate_notes") or {}, site, ctx),
        _survey(quantum.get("survey") or {}, site, ctx),
        _deadlines(quantum.get("deadlines", []), site, ctx),
        f'<p class="as-of" id="checked">Page last checked: {time_tag(checked)}.</p>' if checked else "",
        ref_list(site, ctx),
    ]
    return {ctx.path: page(TITLE, "\n".join(part for part in sections if part), site, ctx)}


def kind_label(kind: str) -> str:
    return f'<span class="kind kind-{esc(kind.replace(" ", "-"))}">{esc(kind)}</span>'


def _intro(checked: str, site: Site, ctx: PageContext) -> str:
    when = f" It was last checked on {time_tag(checked)}." if checked else ""
    lead = text(
        "How far quantum computers are from breaking today's public-key cryptography: the published hardware results, "
        "the vendors' roadmap promises, the published {{resource-estimate|resource estimates}} for breaking RSA-2048 and "
        "256-bit elliptic curves, an expert survey and the official deadlines. "
        "This page gathers what its sources state and makes no forecast of its own.",
        site, ctx,
    )
    kinds = (
        "<p>Each row names the kind of source it rests on: "
        f"{kind_label('paper')} a paper (arXiv or a journal); "
        f"{kind_label('vendor')} the company's own announcement, not independently checked; "
        f"{kind_label('vendor paper')} a technical report hosted by the company; "
        f"{kind_label('university')} a university's own news; "
        f"{kind_label('official')} a government agency; "
        f"{kind_label('media')} press coverage, where no primary source is cited.</p>"
    )
    return f"<p>{lead}{when}</p>\n{kinds}"


def _scope_notes(notes: list[str], site: Site, ctx: PageContext) -> str:
    """What the page leaves out (the 2026-12-13 review triage, §2.2 #1 and #7): its `notes` paragraphs after the intro."""
    if not notes:
        return ""
    assumptions = ctx.link("algorithms/assumptions.html")
    return (
        prose(notes, site, ctx)
        + f'\n<p>What each classical scheme rests on, with its published classical security levels, is on the '
        f'<a href="{assumptions}">assumptions page</a>.</p>'
    )


def _table(head: tuple[str, ...], rows: list[str], css_class: str, label: str) -> str:
    cells = "".join(f'<th scope="col">{esc(heading)}</th>' for heading in head)
    body = "\n".join(rows)
    return (
        table_scroll(label) + f'<table class="{css_class}">\n<thead><tr>{cells}</tr></thead>\n'
        f"<tbody>\n{body}\n</tbody>\n</table></div>"
    )


def _hardware(rows: list[dict], site: Site, ctx: PageContext) -> str:
    ordered = sorted(rows, key=lambda row: str(row.get("date", "")), reverse=True)
    lines = [
        "<tr>"
        f'<td>{time_tag(str(row.get("date", "")))}</td>'
        f'<th scope="row">{esc(row.get("who", ""))}</th>'
        f'<td>{esc(row.get("modality", ""))}</td>'
        f'<td>{text_with_refs({"text": row.get("finding", ""), "refs": row.get("refs", [])}, site, ctx)}</td>'
        f'<td>{kind_label(str(row.get("kind", "")))}</td>'
        "</tr>"
        for row in ordered
    ]
    intro = text(
        "Published results, newest first. A {{physical-qubit|physical-qubit}} count says little on its own: an attack consumes "
        "{{logical-qubit|logical qubits}}, which {{quantum-error-correction|quantum error correction}} can build only when "
        "the physical error rate is below the code's {{error-threshold|error threshold}} [[AL-022]].",
        site, ctx,
    )
    return (
        '<h2 id="hardware">Where the hardware is</h2>\n'
        f"<p>{intro}</p>\n"
        + _table(("Date", "Who", "Approach", "Result", "Source"), lines, "quantum-table", "Demonstrations")
    )


def _targets(rows: list[dict], site: Site, ctx: PageContext) -> str:
    lines = [
        "<tr>"
        f'<td>{esc(row.get("year", ""))}</td>'
        f'<th scope="row">{esc(row.get("who", ""))}</th>'
        f'<td>{text_with_refs({"text": row.get("target", ""), "refs": row.get("refs", [])}, site, ctx)}</td>'
        "</tr>"
        for row in rows
    ]
    return (
        '<h2 id="targets">Roadmap targets: promises, not results</h2>\n'
        "<p>What vendors say they will build, in their own words. None of these is a result.</p>\n"
        + _table(("Year", "Who", "Promised"), lines, "quantum-table", "Roadmap targets")
    )


def _estimates(rows: list[dict], notes_by_target: dict, site: Site, ctx: PageContext) -> str:
    intro = text(
        "What a {{crqc}} would need, as each paper estimates it: {{logical-qubit|logical qubits}}, "
        "{{toffoli-gate|Toffoli gates}}, {{physical-qubit|physical qubits}} and runtime. Each estimate holds only under the "
        "error model its paper states, given in the last column; a dash means the source does not give the figure.",
        site, ctx,
    )
    parts = ['<h2 id="estimates">What breaking RSA and elliptic curves would take</h2>', f"<p>{intro}</p>"]
    for target, anchor, heading in ESTIMATE_TABLES:
        chosen = sorted((row for row in rows if row.get("target") == target), key=lambda row: str(row.get("date", "")))
        if not chosen:
            continue
        lines = []
        for row in chosen:
            cells = "".join(f"<td>{esc(row[key]) if row.get(key) else NOT_GIVEN}</td>" for key, _label in ESTIMATE_COLUMNS)
            paper = text_with_refs({"text": row.get("paper", ""), "refs": row.get("refs", [])}, site, ctx)
            lines.append(f'<tr><td>{time_tag(str(row.get("date", "")))}</td><th scope="row">{paper}</th>{cells}</tr>')
        parts.append(f'<h3 id="{anchor}">{esc(heading)}</h3>')
        parts.append(_table(("Date", "Paper", *(label for _key, label in ESTIMATE_COLUMNS)), lines, "quantum-table", heading))
        if notes_by_target.get(target):
            parts.append(prose(notes_by_target[target], site, ctx))
    return "\n".join(parts)


def _survey(survey: dict, site: Site, ctx: PageContext) -> str:
    if not survey:
        return ""
    source = text_with_refs({"text": survey.get("name", ""), "refs": survey.get("refs", [])}, site, ctx)
    published = f", published {time_tag(survey['published'])}" if survey.get("published") else ""
    authors = f" by {esc(survey['authors'])}" if survey.get("authors") else ""
    experts = f" It asked {esc(survey['experts'])} experts:" if survey.get("experts") else ""
    question = f" &ldquo;{esc(survey['question'])}&rdquo;" if survey.get("question") else ""
    findings = "".join(f"<li>{text_with_refs(item, site, ctx)}</li>" for item in survey.get("findings", []))
    framing = f'<p class="notice">{text(survey.get("framing", ""), site, ctx)}</p>' if survey.get("framing") else ""
    return (
        '<h2 id="survey">What experts say: an opinion survey</h2>\n'
        f"<p>The <cite>{source}</cite>{authors}{published}, is a survey of opinions.{experts}{question}</p>\n"
        f"{framing}\n<ul>{findings}</ul>"
    )


def _deadlines(items: list[dict], site: Site, ctx: PageContext) -> str:
    if not items:
        return ""
    lines = "".join(f"<li><strong>{esc(item.get('who', ''))}</strong>: {text_with_refs(item, site, ctx)}</li>" for item in items)
    return (
        '<h2 id="deadlines">What the deadlines say</h2>\n'
        f"<ul>{lines}</ul>\n"
        f'<p>Other authorities and their documents are on the <a href="{ctx.link("guidance.html")}">guidance page</a>.</p>'
    )
