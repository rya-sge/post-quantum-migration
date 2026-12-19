"""The Quantum computers page, `quantum.html` (pq-roadmap-site-v3 US15, D34; pq-plan73#D36 lets it use more than tables).

Everything comes from `data/quantum.json` and its `QC-` references; the page adds no forecast and no
classification of its own (D27): each row carries the kind of source it rests on, as the data states it.
"""

from __future__ import annotations

import calendar
from datetime import date

from ..sitedata import Site
from . import charts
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
PHYSICAL_MODEL_COLUMN = ("physical_model", "Physical model")  # shown once any estimate carries it (pq-plan73#D23)
EARLIER_RESULTS_MONTHS = 12  # hardware results whose date ends this long before `checked` fold (pq-plan73#D22, #D51)



def _qubit_count(value: object) -> str:
    """A qubit count as the chart writes it: grouped in thousands, so the table and the
    figure above it never give the same number two different ways (w18's F18-3)."""
    if isinstance(value, bool) or value is None:
        return ""
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return str(value)

def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    quantum = site.quantum
    if not quantum:
        return {ctx.path: page(TITLE, '<p class="notice">The quantum-computer data is coming.</p>', site, ctx)}
    checked = quantum.get("checked", "")
    sections = [
        _intro(checked, site, ctx),
        _scope_notes(quantum.get("notes", []), site, ctx),
        _progress(quantum.get("progress", []), quantum.get("progress_notes", []), site, ctx),
        _milestones(quantum.get("milestones", []), site, ctx),
        _hardware(quantum.get("hardware", []), checked, site, ctx),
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
    standards_dates = ctx.link("algorithms/index.html") + "#standards-dates"
    return (
        prose(notes, site, ctx)
        + f'\n<p>What each classical scheme rests on, with its published classical security levels, is on the '
        f'<a href="{assumptions}">assumptions page</a>.</p>'
        # The standards news (HAWK's withdrawal, RFC 10024) lives in the Algorithms page's strip (pq-plan73#D56).
        + f'\n<p>Standards news, such as a candidate withdrawn or a new RFC, is in the '
        f'<a href="{standards_dates}">standards dates</a> of the Algorithms page.</p>'
    )


def _table(head: tuple[str, ...], rows: list[list[str]], css_class: str, label: str, row_header: int = 1) -> str:
    """A table whose cells each carry their column's heading in `data-label`, so that below 40rem each row reads as a
    labelled card (pq-plan73#D6, as log D149's status tables). Each row is its cells' HTML; cell `row_header` is the
    row's `<th>`."""
    cells = "".join(f'<th scope="col">{esc(heading)}</th>' for heading in head)
    body = "\n".join(
        "<tr>" + "".join(
            f'<th scope="row" data-label="{esc(heading)}">{cell}</th>' if position == row_header
            else f'<td data-label="{esc(heading)}">{cell}</td>'
            for position, (heading, cell) in enumerate(zip(head, row))
        ) + "</tr>"
        for row in rows
    )
    return (
        table_scroll(label) + f'<table class="{css_class}">\n<thead><tr>{cells}</tr></thead>\n'
        f"<tbody>\n{body}\n</tbody>\n</table></div>"
    )


HARDWARE_HEAD = ("Date", "Who", "Approach", "Result", "Source")


PROGRESS_FIGURES = (
    # kind, chart caption, table label, the column after the count: (its key, its heading)
    ("demonstrated", "Demonstrated: logical qubits in published results (some with post-selection; see the table)", "Demonstrated logical qubits",
     ("code", "Error-correcting code")),
    ("needed", "Needed by the estimates: logical qubits to solve a 256-bit elliptic-curve discrete logarithm",
     "Logical qubits needed by the estimates", ("error_model", "Error model (as stated)")),
)


def _progress(items: list[dict], caption_notes: list[str], site: Site, ctx: PageContext) -> str:
    """Demonstrated logical qubits beside those the estimates need for 256-bit elliptic curves: two bar charts, each
    followed by a table of its figures and references, under a caption that rules out a forecast and the data's own
    caption lines, `progress_notes` (pq-plan73#D18, #D39). Left out while the data has no figures (#D38)."""
    if not items:
        return ""
    parts = [
        '<h2 id="progress">Logical qubits: demonstrated and needed</h2>',
        '<p class="notice">The two figures come from different models: a demonstrated count is one experiment\'s, '
        "under its own code, and a needed count is one paper's, under its own error model. "
        "Each figure has its own scale, and neither is a forecast of when a key could be broken.</p>",
    ]
    if caption_notes:
        parts.append(prose(caption_notes, site, ctx))
    for kind, caption, label, (detail_key, detail_heading) in PROGRESS_FIGURES:
        chosen = sorted((item for item in items if item.get("kind") == kind), key=lambda item: str(item.get("date", "")))
        if not chosen:
            continue
        bars = [charts.Bar(str(item.get("label", "")), [charts.Segment("count", int(item.get("logical_qubits", 0)), "logical qubits")])
                for item in chosen]
        rows = [
            [esc(item.get("label", "")), time_tag(str(item.get("date", ""))), esc(_qubit_count(item.get("logical_qubits", ""))),
             text(str(item.get(detail_key, "")), site, ctx), text_with_refs({"text": "", "refs": item.get("refs", [])}, site, ctx)]
            for item in chosen
        ]
        parts.append(charts.bar_chart(caption, bars, "logical qubits"))
        parts.append(_table(("Figure", "Date", "Logical qubits", detail_heading, "References"), rows, "quantum-table", label,
                            row_header=0))
    return "\n".join(parts)


def _milestones(items: list[dict], site: Site, ctx: PageContext) -> str:
    """The measures to watch, each with its latest cited figure and no predicted date (pq-plan73#D19); left out while
    the data has none (#D38)."""
    if not items:
        return ""
    lines = "".join(
        f"<li><strong>{esc(item.get('measure', ''))}</strong>: "
        f"{text_with_refs({'text': item.get('latest', ''), 'refs': item.get('refs', [])}, site, ctx)}</li>"
        for item in items
    )
    return (
        '<section class="milestones" aria-labelledby="milestones">\n<h2 id="milestones">Milestones to watch</h2>\n'
        "<p>The latest cited figure for each measure; none of them is a date.</p>\n"
        f"<ul>{lines}</ul>\n</section>"
    )


def _hardware_cells(row: dict, site: Site, ctx: PageContext) -> list[str]:
    return [
        time_tag(str(row.get("date", ""))),
        esc(row.get("who", "")),
        esc(row.get("modality", "")),
        text_with_refs({"text": row.get("finding", ""), "refs": row.get("refs", [])}, site, ctx),
        kind_label(str(row.get("kind", ""))),
    ]


def period_end(when: str) -> str:
    """The last day of a full or partial ISO date's period: 2025 -> 2025-12-31, 2025-02 -> 2025-02-28 (pq-plan73#D51)."""
    parts = when.split("-")
    if len(parts) == 1:
        return f"{int(parts[0]):04d}-12-31"
    if len(parts) == 2:
        year, month = int(parts[0]), int(parts[1])
        return f"{year:04d}-{month:02d}-{calendar.monthrange(year, month)[1]:02d}"
    return when


def earlier_results_cut(checked: str) -> str:
    """`checked` minus EARLIER_RESULTS_MONTHS, as an ISO date; a 29 February becomes the 28th."""
    day = date.fromisoformat(checked)
    month_index = day.year * 12 + day.month - 1 - EARLIER_RESULTS_MONTHS
    year, month = divmod(month_index, 12)
    month += 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1])).isoformat()


def _is_earlier_result(row: dict, cut: str) -> bool:
    """A result whose date's period ends before the cut: more than 12 months before the page was checked (#D22)."""
    when = str(row.get("date", ""))
    return bool(cut and when) and period_end(when) < cut


def _hardware(rows: list[dict], checked: str, site: Site, ctx: PageContext) -> str:
    ordered = sorted(rows, key=lambda row: str(row.get("date", "")), reverse=True)
    cut = earlier_results_cut(checked) if checked else ""
    recent = [row for row in ordered if not _is_earlier_result(row, cut)]
    earlier = [row for row in ordered if _is_earlier_result(row, cut)]
    intro = text(
        "Published results, newest first. A {{physical-qubit|physical-qubit}} count says little on its own: an attack consumes "
        "{{logical-qubit|logical qubits}}, which {{quantum-error-correction|quantum error correction}} can build only when "
        "the physical error rate is below the code's {{error-threshold|error threshold}} [[AL-0022]].",
        site, ctx,
    )
    return (
        '<h2 id="hardware">Where the hardware is</h2>\n'
        f"<p>{intro}</p>\n"
        + (_table(HARDWARE_HEAD, [_hardware_cells(row, site, ctx) for row in recent], "quantum-table", "Demonstrations")
           if recent else "")
        + _earlier_results(earlier, cut, site, ctx)
    )


def _earlier_results(rows: list[dict], cut: str, site: Site, ctx: PageContext) -> str:
    """The hardware results older than the cut, in a closed fold after the recent ones (pq-plan73#D22)."""
    if not rows:
        return ""
    count = f"{len(rows)} result{'s' if len(rows) != 1 else ''}"
    return (
        f'\n<details class="earlier-results"><summary>Earlier results: {count} dated before {time_tag(cut)}</summary>\n'
        + _table(HARDWARE_HEAD, [_hardware_cells(row, site, ctx) for row in rows], "quantum-table", "Earlier demonstrations")
        + "\n</details>"
    )


def _targets(rows: list[dict], site: Site, ctx: PageContext) -> str:
    lines = [
        [esc(row.get("year", "")), esc(row.get("who", "")),
         text_with_refs({"text": row.get("target", ""), "refs": row.get("refs", [])}, site, ctx)]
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
    columns = ESTIMATE_COLUMNS
    if any(isinstance(row, dict) and row.get(PHYSICAL_MODEL_COLUMN[0]) for row in rows):
        columns = (*ESTIMATE_COLUMNS[:-1], PHYSICAL_MODEL_COLUMN, ESTIMATE_COLUMNS[-1])
    for target, anchor, heading in ESTIMATE_TABLES:
        chosen = sorted((row for row in rows if row.get("target") == target), key=lambda row: str(row.get("date", "")))
        if not chosen:
            continue
        lines = []
        for row in chosen:
            paper = text_with_refs({"text": row.get("paper", ""), "refs": row.get("refs", [])}, site, ctx)
            figures = [esc(row[key]) if row.get(key) else NOT_GIVEN for key, _label in columns]
            lines.append([time_tag(str(row.get("date", ""))), paper, *figures])
        parts.append(f'<h3 id="{anchor}">{esc(heading)}</h3>')
        parts.append(_table(("Date", "Paper", *(label for _key, label in columns)), lines, "quantum-table", heading))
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
