# Working on this repository

## Sitemap: keep `docs/sitemap.xml` in step with the pages

`docs/sitemap.xml` tells search engines which pages the site has (D115). `build.py` writes it from the pages it builds, so never edit it by hand.

- **A page added or removed** (a category, an algorithm page, a lesson, a static page): rebuild `docs/` in the same change, so the sitemap gains or loses that URL. The build fails if the sitemap and the pages disagree.
- **A page updated:** the sitemap's `<lastmod>` comes from the data, never from the build date. A category page takes the newest `as_of` of the category and its rows, so update `as_of` when you change a row. Other pages have no `<lastmod>`.
- **A page that should not be indexed:** leave it out in `pqsite/render/sitemap.py` with a reason, and record the choice as a decision.
- **The site moves** (another repository name or a custom domain): change `SITE_URL` in `pqsite/render/sitemap.py`.
- After a rebuild, check that `docs/sitemap.xml` is in the commit with the pages.

## Questions: always interview mode, always with a recommendation

Every question put to the maintainer goes through interview mode (the `AskUserQuestion` tool), never as
prose in a reply. At most four questions per round, each one self-contained — it must make sense on its
own, because the dialog may be all the maintainer sees, without the message that led to it.

**Every question carries a recommendation, and the recommended option comes first**, marked as such.
Saying which option is better, and why, is the work; a question that lists options without a view hands
the thinking back. Name the decision or rule that governs the choice where one does.

What counts as a question for the maintainer:

- a scope change: a row, category or layer added, removed or deliberately left out;
- a level rule, a source policy, or anything that changes what a figure on the site claims;
- a change to what a page counts or shows;
- anything a seat flags as "needs a decision" rather than settling itself.

Look up first what can be looked up: read the data, the code, the decision log and the sources before
asking, and say in the question what was established. A question whose answer is already in the
repository is a question that should not be asked.

Added 2026-12-22 at the maintainer's request.

## Data files: read a file's own indentation before writing it

The JSON files do not share one indent. `data/categories/*.json` and `data/references/*.json` are two
spaces; `data/bitcoin-exposure.json` is one. A `json.load` then `json.dump` round-trip with a fixed
indent silently renormalises whichever file does not match, and the real change disappears into a
thousand lines of reformatting.

So read the file's own indentation first and write it back the same way, or edit the text in place. After
any scripted edit, check `git diff --stat`: a one-sentence change that reports hundreds of lines has
reformatted the file, and the fix is to restore the indentation rather than to commit the noise.

Added 2026-12-22, after a one-sentence edit to `data/bitcoin-exposure.json` reformatted all of it.

**Scan for duplicate JSON keys before committing.** Load every file under `data/` with `json.loads` and an
`object_pairs_hook` that rejects a repeated key. Python keeps the last of a duplicate pair, so no page is
wrong and no check complains — but a parser that errors on duplicates, or takes the first, reads the file
differently from the site.

This is the same failure mode as the indent: a scripted edit that leaves the file parseable and wrong. It
happens when a replacement starts at one key and inserts another above it, leaving the old one in place.

Added 2026-12-23, after a stale `"level": "none"` above a `"level": "testing"` reached a commit. It happened
twice that day and was caught once.

## Verifying a change: what each check can and cannot see

Three checks run on this repository and none of them subsumes another. Running the wrong one and reporting
its result is how a defect lands.

- **`build.py --check` validates the data, not the rendered output.** A change can pass it with zero errors
  and still fail the build. It cannot see a chart that draws a level the page's legend does not key, and it
  cannot see a sentence that refers to another sentence someone removed.
- **So build a change that alters what a page renders, and read the page.** A new level, a chart segment, a
  legend, a column, a badge, or a rewritten cell: build to a scratch directory and read the rendered row.
  Every sentence can be valid on its own and the paragraph still nonsense.
- **Targeted suites passing is not the suite passing.** The tests that catch a structural change are often
  in files the change never touches — a hardcoded count, or a check that reads the built pages. Report the
  full suite green **before** staging, not while staging.
- **A suite run that overlaps a landing is unreliable in both directions.** `unittest` reads each module's
  data at `setUpClass`, so a module that loaded before an edit tests the old file. Such a run can go green
  on stale data as easily as red, and **a failure list from one cannot be partitioned by who owns the test**.
  Re-run before attributing a failure to anyone.

Added 2026-12-23. Each of these was earned the same day: a design passed `--check` and failed the build; a
commit landed red because targeted suites were green; and of four failures in one run, two were real and two
were writes in flight.

**A pinned citation hides a retirement, so re-searching a row means reading the project's current tree.** A
reference pinned to a commit resolves cleanly for ever, and nothing about opening it shows that the project
has since deleted the file, the module or the mechanism it describes. Checking the pins is therefore not a
check that the row is still true.

So a re-search reads the project's own current head — its README, its specification index, its proposals and
its release notes — and not only the sources the row already cites. This is the counterpart for sources of
the rule that an absence check reads the project's own blog and account, not just its repository.

Added 2026-12-23, after a row was re-searched on 22 December and restated as current a proof system the
project had deleted on 14 December. The citation was pinned to a commit where the document still existed, so
the re-search found nothing wrong, and the published site named a deleted enclave and verifier for nine days.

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
- Give **Decision**, **Why**, **Alternatives considered** (when known) and, for a later change, **Status** with a link to the entry that replaces it.
- **A decision that changed is superseded, never deleted.** Keep the old entry and mark it, so the change of mind stays visible: that a question was answered one way and then another is often the most useful thing the log holds.
- **A factual error inside an entry is rewritten clean**, with one dated correction line at the foot of it. An entry that misstates a source is not a change of mind, so there is no reasoning to preserve, and keeping the error in the body puts a retraction in the paragraph a seat reads to know what it may write. Added 2026-12-22, after D284 asked rows to cite a page that does not mention its subject.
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
