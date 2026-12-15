"""The "Ready for users" checklist of a chain row (pq-readability-nav#D17, #D18): a block in the row's details and an
"n of m" badge in its accounts cell that links to it. A cited checklist beside the levels, never a level, a rating or
a recommendation (pq-readability-nav M2); the schema is checked by `sitedata._check_ready`."""

from __future__ import annotations

from ..sitedata import READY_CRITERIA, Site
from .base import PageContext, esc, text_with_refs, time_tag

READY_CRITERION_LABELS = {
    "wallet": "Wallet",
    "explorer": "Explorer",
    "migration": "Migration path",
    "custody": "Exchange or custody",
}
# The one sentence that keeps the checklist apart from the levels (M1, M2).
READY_NOT_A_LEVEL = ("This checklist sits beside the levels: it says what a user can find on mainnet today, "
                     "and it is not a level, a rating or a recommendation.")


def ready_anchor(row: dict) -> str:
    return f'e-{row.get("id", "")}-ready'


def ready_counts(ready: dict) -> tuple[int, int]:
    """(n, m): n criteria are `yes`, m criteria apply (every one but `not-needed`, #D18)."""
    states = [(ready.get(criterion) or {}).get("state") for criterion in READY_CRITERIA]
    return states.count("yes"), sum(state != "not-needed" for state in states)


def _state_words(cell: dict) -> str:
    state = cell.get("state", "")
    if state == "not-found":
        return f'not found (searched {time_tag(cell.get("searched", ""))})'
    if state == "not-needed":
        return "not needed"
    return esc(state)


def ready_badge(row: dict, ctx: PageContext) -> str:
    """The accounts cell's line "Ready for users: n of m", linking to the row's block; "" for a row without one."""
    ready = row.get("ready")
    if not ready:
        return ""
    met, applicable = ready_counts(ready)
    return (f'<a class="ready-badge" href="#{esc(ready_anchor(row))}">Ready for users: {met} of {applicable}'
            f'<span class="visually-hidden">: {esc(row.get("name", row.get("id", "")))}, checklist</span></a>')


def ready_block(row: dict, site: Site, ctx: PageContext) -> str:
    """The row's checklist as an item of its details: the four criteria, each with its state and cited sentence."""
    ready = row.get("ready")
    if not ready:
        return ""
    items = []
    for criterion in READY_CRITERIA:
        cell = ready.get(criterion) or {}
        state = cell.get("state", "")
        items.append(f'<li><strong>{esc(READY_CRITERION_LABELS[criterion])}:</strong> '
                     f'<span class="ready-state ready-{esc(state)}">{_state_words(cell)}</span>. '
                     f'{text_with_refs(cell, site, ctx)}</li>')
    met, applicable = ready_counts(ready)
    return (f'<li class="ready-check" id="{esc(ready_anchor(row))}"><strong>Ready for users: {met} of {applicable}</strong> '
            f'(checked {time_tag(ready.get("as_of", ""))})'
            f'<p>{esc(READY_NOT_A_LEVEL)}</p>'
            f'<ul>{"".join(items)}</ul></li>')
