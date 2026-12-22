#!/usr/bin/env python3
"""Build the post-quantum roadmap site from `data/` and `content/` into `docs/` (plan pq-roadmap-site §3.3, §4).

    python3 -I build.py            validate, write the site, check what was written
    python3 -I build.py --check    validate only

The market-cap ranks come from `~/.cache/pq-roadmap/market-rank.json` (`--rank-file` to change it), written by
`python3 -I ~/.claude/skills/crypto-market-data/scripts/cmc_rank.py <listings> --chains data/categories/chains.json`;
without it the site builds unranked. A chain with a `cmc_id` the file lacks is an error
(pq-roadmap-site-v2 §3.2, #D5).

The bitcoin price behind the dollar column of the exposed-keys page comes from
`~/.cache/pq-roadmap/bitcoin-price.json` (`--price-file` to change it), outside the repository for the same
reason as the rank file. Without it the page builds with no dollar column, which is not an error.

Exits 1 on any error, from validation (nothing is written) or from the checks on the output (left for
inspection). Warnings are printed and the build goes on.
"""

import sys
from pathlib import Path

# -I puts neither this folder nor the cwd on sys.path (plan §3.3).
sys.path.insert(0, str(Path(__file__).resolve().parent))

import argparse  # noqa: E402
import shutil  # noqa: E402

from pqsite import checks, sitedata  # noqa: E402
from pqsite.render import render_site  # noqa: E402
from pqsite.render.sitemap import ROBOTS_NAME, SITEMAP_NAME, robots_txt, sitemap_xml  # noqa: E402

REPO_DIR = Path(__file__).resolve().parent
STATIC_DIR = REPO_DIR / "static"
# Written in every output; an existing non-empty folder without it is not ours to empty.
BUILD_OUTPUT_MARKER = ".nojekyll"


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    site = sitedata.load(args.data, args.content, rank_file=args.rank_file, price_file=args.price_file)
    if _report("validation", site.validate()):
        return 1
    if args.check:
        print("check: no error")
        return 0
    if not _empty_output_dir(args.out):
        return 1
    written = render_site(site, args.out)
    # The sitemap follows the pages written by this build (D115); checks.run fails if they ever disagree.
    pages = [path.relative_to(args.out).as_posix() for path in written]
    (args.out / SITEMAP_NAME).write_text(sitemap_xml(site, pages), encoding="utf-8")
    # robots.txt names that sitemap, so a crawler finds it without being told (pq-plan73#D16).
    (args.out / ROBOTS_NAME).write_text(robots_txt(), encoding="utf-8")
    (args.out / BUILD_OUTPUT_MARKER).write_text("", encoding="utf-8")
    shutil.copytree(STATIC_DIR, args.out, dirs_exist_ok=True)
    if _report("output checks", checks.run(args.out)):
        print(f"{args.out} left as written, for inspection")
        return 1
    print(f"wrote {len(written)} pages to {args.out}")
    return 0


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the post-quantum roadmap site.")
    parser.add_argument("--check", action="store_true", help="validate the data only; write nothing")
    parser.add_argument("--data", type=Path, default=REPO_DIR / "data", help="data folder (default: data)")
    parser.add_argument("--content", type=Path, default=REPO_DIR / "content", help="content folder (default: content)")
    parser.add_argument("--rank-file", type=Path, default=None,
                        help=f"market-cap rank file (default: {sitedata.DEFAULT_RANK_FILE})")
    parser.add_argument("--price-file", type=Path, default=None,
                        help=f"bitcoin price file (default: {sitedata.DEFAULT_PRICE_FILE})")
    parser.add_argument("--out", type=Path, default=REPO_DIR / "docs", help="output folder (default: docs)")
    return parser.parse_args(argv)


def _report(stage: str, problems: list[sitedata.Problem]) -> bool:
    """Print the problems; True when one of them is an error."""
    for problem in problems:
        print(problem, file=sys.stderr)
    errors = sum(problem.severity == "error" for problem in problems)
    if problems:
        print(f"{stage}: {errors} error(s), {len(problems) - errors} warning(s)", file=sys.stderr)
    return errors > 0


def _empty_output_dir(out_dir: Path) -> bool:
    """Empty the output folder, keeping nothing (plan §3.3); refuse a non-empty folder this build did not write."""
    out_dir.mkdir(parents=True, exist_ok=True)
    children = list(out_dir.iterdir())
    if children and not (out_dir / BUILD_OUTPUT_MARKER).is_file():
        print(f"error: {out_dir} is not empty and has no {BUILD_OUTPUT_MARKER}: not a build output, left alone", file=sys.stderr)
        return False
    for child in children:
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()
    return True


if __name__ == "__main__":
    sys.exit(main())
