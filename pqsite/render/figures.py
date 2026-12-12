"""The v3.1 diagrams: one `<figure>` per placement in `data/diagrams.json`.

Each figure is an `<img>` of its SVG under `diagrams/` (an SVG loaded as an image runs no script, fetches nothing
and is outside the page's CSP, so its own presentation attributes stay as PlantUML wrote them). A diagram with a
portrait variant gets a `<picture>` that serves it below 40rem, the stylesheet's phone breakpoint. Under the image:
the title and a short caption with the figure's references, then the full text description in a `<details>`
element, which needs no script.
"""

from __future__ import annotations

from ..sitedata import FIG_MARKER, Site, diagram_placements
from .base import PageContext, esc, markers, prose, text

DIAGRAM_PATH = "diagrams"
PHONE_MEDIA = "(max-width: 40rem)"  # the breakpoint static/style.css already uses


def figure(diagram_id: str, site: Site, ctx: PageContext) -> str:
    diagram = site.diagrams.get(diagram_id)
    if diagram is None:
        return f'<p class="ref-missing">[diagram {esc(diagram_id)}?]</p>'
    title = diagram.get("title", diagram_id)
    src = ctx.link(f"{DIAGRAM_PATH}/{diagram_id}.svg")
    img = (
        f'<img src="{esc(src)}" width="{int(diagram["width"])}" height="{int(diagram["height"])}" '
        f'alt="Diagram: {esc(title)}. Described in the text below." loading="lazy" decoding="async">'
    )
    portrait = diagram.get("portrait")
    if isinstance(portrait, dict):
        portrait_src = ctx.link(f"{DIAGRAM_PATH}/{diagram_id}-portrait.svg")
        img = (
            f'<picture><source media="{PHONE_MEDIA}" srcset="{esc(portrait_src)}" '
            f'width="{int(portrait["width"])}" height="{int(portrait["height"])}">{img}</picture>'
        )
    caption = f'<p class="fig-caption"><strong>{esc(title)}.</strong> {text(diagram.get("caption", ""), site, ctx)}</p>'
    description = (
        '<details class="fig-description"><summary>Text description of the diagram</summary>\n'
        f'{prose(diagram.get("description", ""), site, ctx)}\n</details>'
    )
    return f'<figure class="diagram" id="fig-{esc(diagram_id)}">\n{img}\n<figcaption>\n{caption}\n{description}\n</figcaption>\n</figure>'


def figures_at(page: str, slot: str, site: Site, ctx: PageContext) -> str:
    """Every diagram placed at `slot` of `page`, in data order; empty when there is none (or no site data, as in
    unit tests that render one fragment)."""
    if site is None:
        return ""
    return "\n".join(figure(diagram_id, site, ctx) for diagram_id in diagram_placements(site, page, slot))


def with_figures(safe_html: str, site: Site, ctx: PageContext) -> str:
    """A lesson fragment with its markers rendered and each `[[fig:id]]` replaced by the figure, in document order,
    so that the references are numbered as they appear."""
    parts = FIG_MARKER.split(safe_html)
    return "".join(
        markers(part, site, ctx) if position % 2 == 0 else figure(part, site, ctx) for position, part in enumerate(parts)
    )
