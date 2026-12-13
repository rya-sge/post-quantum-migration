# Decisions

This folder holds the decision log of the Post-quantum migration tracker: every important decision or choice made for the project, and why.

- [DECISIONS.md](DECISIONS.md) is the log, grouped by theme and dated.
- The rule for adding to it is in [CLAUDE.md](../CLAUDE.md) at the root of the repository, under "Decisions: record every important one".

## Not part of the site

The folder is committed with the rest of the repository, but it is not published. GitHub Pages serves only the `docs/` folder of `main`, and `build.py` reads `data/`, `content/`, `static/` and `templates/`, never `decisions/`.

The repository is public, so anyone can still read these files on GitHub. Write them for that reader: no personal details, no local paths, no security report that is not yet disclosed.

## How to add an entry

1. Pick the theme the decision belongs to and add the entry at the end of that theme, so each theme stays in date order.
2. Give it the next free number, after the highest number used anywhere in the log.
3. Add a line for it in the table of contents at the top of DECISIONS.md, or regenerate the table with a tool that follows GitHub's anchor rules.

Each entry has this shape:

```markdown
### D<n> — <short title> (<YYYY-MM-DD>)

- **Decision:** what was decided, in one or two sentences.
- **Decided by:** the maintainer, or an assistant default that the maintainer accepted.
- **Why:** the reason given at the time, or "not recorded".
- **Alternatives considered:** the options that were turned down, when known.
- **Status:** only when a later entry changes or replaces it, with a link to that entry.
```

Rules:

- Never invent a reason. If none was given, write "Why: not recorded".
- Never delete an old entry. Mark it superseded and link the entry that replaced it.
- Short paragraphs (at most three sentences), lists as bullets, one line per paragraph.

## Numbering

The numbers D1 to D63 are those of the project plan from its second version on, which the commit messages also cite (for example "Rebuild docs/ (D19)"). The first version of the plan had its own D1 to D28, which clash with them: those decisions got new numbers from D64 on, and each says "first plan, Dn" for traceability.

Decisions that were never numbered in the plan (taken in review rounds or in conversation) also got numbers from D64 on.
