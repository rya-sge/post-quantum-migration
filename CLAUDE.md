# Working on this repository

## Sitemap: keep `docs/sitemap.xml` in step with the pages

`docs/sitemap.xml` tells search engines which pages the site has (D115). `build.py` writes it from the pages it builds, so never edit it by hand.

- **A page added or removed** (a category, an algorithm page, a lesson, a static page): rebuild `docs/` in the same change, so the sitemap gains or loses that URL. The build fails if the sitemap and the pages disagree.
- **A page updated:** the sitemap's `<lastmod>` comes from the data, never from the build date. A category page takes the newest `as_of` of the category and its rows, so update `as_of` when you change a row. Other pages have no `<lastmod>`.
- **A page that should not be indexed:** leave it out in `pqsite/render/sitemap.py` with a reason, and record the choice as a decision.
- **The site moves** (another repository name or a custom domain): change `SITE_URL` in `pqsite/render/sitemap.py`.
- After a rebuild, check that `docs/sitemap.xml` is in the commit with the pages.

## Decisions: record every important one

Every important decision or choice made for this project goes into `decisions/DECISIONS.md`, in the same change that applies it. This covers decisions taken by the maintainer, choices made in a review, and defaults proposed by an assistant and accepted.

What counts as important:

- a level, a criterion or a rule shown on the site (the About page, the legend, a category's notes);
- the scope: a category, layer or entry added, removed or deliberately left out;
- a source policy, such as which sources count and how they are cited;
- design, accessibility, privacy or security choices for the site (storage, scripts, CSP);
- the build, tests, publishing and commit workflow;
- a review finding that was rejected or only partly applied, with the reason.

How to record a decision:

- Add an entry under the matching theme, with the next free number: `### D<n> — <short title> (<YYYY-MM-DD>)`.
- Then regenerate the contents list between the `<!-- toc -->` markers with `gen_toc.py` (the generate-toc-markdown skill), so every entry has its line.
- Give **Decision**, **Why**, **Alternatives considered** (when known) and, for a later change, **Status** with a link to the entry that replaces it. Never delete an old entry; mark it superseded.
- Say who decided: the maintainer, or an assistant default that the maintainer accepted.
- Never invent a reason. If none was given, write "Why: not recorded" and ask.
- When a decision is made in a conversation, add it before the work is reported as done.

## Decisions: no secret, confidential or personal information

This repository is public, even though `decisions/` is not part of the site (GitHub Pages serves only `docs/`). Anything written in the decision log can be read by anyone and stays in the git history after it is deleted. Never write:

- **secrets:** API keys, tokens, passwords, private keys, seed phrases, the contents of `.env` or credential files, or even where such a secret is stored;
- **confidential information:** security reports not yet disclosed, private messages with maintainers or companies, information shared under embargo or agreement, and third-party material that is not public;
- **personal information about the maintainer:** email address, contact details, employer, location, accounts, health, schedule, and anything said in a conversation that is about the person rather than the project;
- **the maintainer's own setup:** local paths outside the repository, the machine, its antivirus or security tools, and the assistant's own tools and configuration;
- **private individuals** named or described.

How to record a decision whose reason is private: state the decision, and write "Why: private reason, not recorded here". When unsure whether something is private, leave it out and ask. Before committing, read the diff of `decisions/` for these items. If a secret was committed anyway, tell the maintainer at once: it must be revoked or rotated, since removing the line does not remove it from the history.

Style: short paragraphs (at most three sentences), lists as bullets, and one line per paragraph.
