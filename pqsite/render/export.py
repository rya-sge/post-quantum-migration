"""The data downloads (pq-improvement-report#D9, #D32): every category as JSON and CSV, and the references as one JSON object.

`write_exports(site, out_dir)` is the one entry; `build.py` calls it after the pages, so a category that fails its
check has already stopped the build and never reaches a download. The files sit under `docs/data/`, served beside
the pages, and the Data page (`static_pages.py`) says what each field means. The sitemap lists the Data page and
not these files: they are downloads, not pages a search engine should index.

- `<category>.json`: the category as loaded, the `[[ref]]` and `{{term|label}}` markers kept as stored, plus
  `usable_today` on each Blockchains row that has an Accounts cell (pq-improvement-report#D6, #D41), derived by the one function that
  holds that rule, never re-derived here.
- `<category>.csv`: one row per entry, `id`, `name`, `as_of`, then per layer its level, `where`, `via`, `short` and
  its reference ids; an absent layer leaves its cells empty.
- `references.json`: one object keyed by reference id, each reference as stored plus `category`, the category its
  file belongs to (or the page, for a file no category owns).
"""

from __future__ import annotations

import copy
import csv
import io
import json
from pathlib import Path

from ..sitedata import CATEGORY_TITLES, Site
from .category import usable_today

DATA_FOLDER = "data"  # under the output folder: docs/data/
REFERENCES_FILE = "references.json"
USABLE_TODAY_FIELD = "usable_today"
USABLE_TODAY_CATEGORY = "chains"  # pq-improvement-report#D6: Blockchains rows only, read from their Accounts cell
USABLE_TODAY_LAYER = "accounts"
# Per layer, in this order (pq-improvement-report#D32); `refs` is joined by spaces, as ids never contain one.
CSV_LAYER_FIELDS = ("level", "where", "via", "short", "refs")
CSV_ROW_FIELDS = ("id", "name", "as_of")
# A reference file named otherwise than the category it serves; every other file is named after its category or
# after the page that cites it (guidance, timeline, learn, terms, ...).
REFERENCE_FILE_CATEGORY = {
    "permissioned": "permissioned-ledgers",
    "privacy": "privacy-protocols",
}


def write_exports(site: Site, out_dir: Path) -> list[Path]:
    """Write every download under `out_dir` (the data folder itself); return the paths written."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for category_id in CATEGORY_TITLES:
        category = site.categories.get(category_id)
        if category is None:
            continue
        written.append(_write(out_dir / f"{category_id}.json", _json_text(category_json(category_id, category))))
        written.append(_write(out_dir / f"{category_id}.csv", category_csv(category)))
    written.append(_write(out_dir / REFERENCES_FILE, _json_text(references_json(site))))
    return written


def category_json(category_id: str, category: dict) -> dict:
    """The category as loaded, with `usable_today` added to the Blockchains rows; the site's copy is not touched."""
    exported = copy.deepcopy(category)
    if category_id == USABLE_TODAY_CATEGORY:
        for entry in exported.get("entries", []):
            accounts = (entry.get("layers") or {}).get(USABLE_TODAY_LAYER)
            if accounts:
                entry[USABLE_TODAY_FIELD] = usable_today(accounts)
    return exported


def category_csv(category: dict) -> str:
    """One line per entry; per layer of the category, its level, `where`, `via`, `short` and reference ids."""
    layers = category.get("layers", [])
    header = list(CSV_ROW_FIELDS) + [f"{layer}_{field}" for layer in layers for field in CSV_LAYER_FIELDS]
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(header)
    for entry in category.get("entries", []):
        row = [entry.get(field, "") for field in CSV_ROW_FIELDS]
        for layer in layers:
            row += _layer_cells((entry.get("layers") or {}).get(layer))
        writer.writerow(row)
    return buffer.getvalue()


def references_json(site: Site) -> dict[str, dict]:
    """Every reference by id, in the order the files are loaded, each with the category its file belongs to."""
    return {
        ref_id: {**ref, "category": REFERENCE_FILE_CATEGORY.get(site.ref_files[ref_id], site.ref_files[ref_id])}
        for ref_id, ref in site.refs.items()
    }


def _layer_cells(cell: dict | None) -> list[str]:
    if not cell:
        return [""] * len(CSV_LAYER_FIELDS)
    return [" ".join(cell.get(field) or []) if field == "refs" else cell.get(field, "") for field in CSV_LAYER_FIELDS]


def _json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path
