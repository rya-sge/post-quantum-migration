"""The privacy, terms of use and about pages (pq-roadmap-site#D2, #D9, #D15; pq-roadmap-site-v2#D2, #D15, #D20;
pq-readability-nav#D2-#D5)."""

from __future__ import annotations

from ..sitedata import ACCOUNTS_VIA, CATEGORY_TITLES, LEGACY_KEYS_LABELS, LEGEND, LEVEL_BANDS, TESTING_WHERE, Site
from .base import AUTHOR_LINKS, CONTACT_URL, LOGO_LINK, SITE_NAME, PageContext, contact_note, esc, external_link, page, status_badge, time_tag
from .category import USABLE_TODAY_LABELS
from .changelog import FEED_PATH
from .export import CSV_LAYER_FIELDS, CSV_ROW_FIELDS, DATA_FOLDER, REFERENCES_FILE, USABLE_TODAY_FIELD
from .sitemap import SITE_URL

DATA_PAGE_PATH = "data.html"  # the Data page (D459, pq-improvement-report#D9)

# The status legend's columns on About. Each heading is printed in the heading row and repeated in every cell's
# `data-label`, which is what names the value once the row reads as a card below 40rem (pq-plan73#D47).
COLOUR_BAND_HEADING = "Colour band"
STATUS_HEADING = "Status"
MEANING_HEADING = "Meaning"
# The author's other projects, on About only; the footer is unchanged.
OTHER_PROJECTS = (
    (
        "https://t.me/CryptoAlertHack",
        "CryptoAlertHack (Telegram)",
        "a public channel whose bot follows crypto hacks and major black-swan events such as stablecoin depegs "
        "and large liquidations.",
    ),
)
# Other sites that track the migration (the person, 2026-12-11; pq-roadmap-site-v3#D57). Not references:
# no status cites them (D27). The line is each site's own title or description.
OTHER_TRACKERS = (
    (
        "https://defillama.com/quantum-readiness",
        "DefiLlama, Quantum Readiness by Chain",
        "per chain: the signing curve, key exposure, key rotation, a post-quantum stage, the scheme and whether "
        "it is usable today.",
    ),
    (
        "https://www.certik.com/post-quantum/migration",
        "CertiK, Blockchain PQC Migration",
        "compares post-quantum work across blockchains, from signatures and networking to privacy and "
        "existing-key migration.",
    ),
    (
        "https://www.alchemy.com/quantum-readiness",
        "Alchemy, Post-Quantum Readiness by Chain",
        "post-quantum migration status for the networks Alchemy supports and the largest blockchains: the stage, "
        "the next milestone, migration targets and signature schemes.",
    ),
    (
        "https://pqtracker.xyz/",
        "PQ Tracker",
        "post-quantum upgrade progress across blockchains, with eight layers per chain \u2014 accounts, consensus, "
        "old keys, apps, data, proofs, bridges and network \u2014 each graded, plus a next milestone "
        "and the value each chain secures.",
    ),
    (
        "https://qrindex.org/",
        "Blockchain Quantum Readiness Index",
        "a static index of blockchain quantum-readiness reports generated through a repeatable multi-model "
        "evaluation pipeline, scoring 126 projects from 0 to 100 over five readiness stages; the site says it "
        "is still being reviewed and refined, and that its reports may include incomplete or incorrect coverage.",
    ),
)
# The licences of the repository (pq-readability-nav#D2); the page names them, never links the repository (log D42).
# The one exception: the correction form, linked from About's corrections paragraph alone (pq-improvement-report#D35).
CORRECTION_FORM_URL = "https://github.com/rya-sge/post-quantum-migration/issues/new?template=correction.yml"
ARCHIVO_URL = "https://github.com/Omnibus-Type/Archivo"  # the typeface this site serves itself (log D400)
MIT_LICENCE_URL = "https://opensource.org/license/mit"
CC_BY_LICENCE_URL = "https://creativecommons.org/licenses/by/4.0/"
# The ready citation line of pq-readability-nav US9 (#D3), "<date>" left for the reader to fill.
CITATION_AUTHOR = "Ryan S. (@ADCDIII on X)"
GITHUB_PRIVACY_STATEMENT = "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"
GITHUB_PAGES_DATA_COLLECTION = (
    "https://docs.github.com/en/pages/getting-started-with-github-pages/about-github-pages#data-collection"
)


def render(site: Site) -> dict[str, str]:
    return {"privacy.html": _privacy(site), "terms-of-use.html": _terms_of_use(site), "about.html": _about(site),
            DATA_PAGE_PATH: _data(site)}


def _author_list() -> str:
    return "<ul>" + "".join(f"<li>{external_link(url, esc(label))}</li>" for url, label in AUTHOR_LINKS) + "</ul>"


def _privacy(site: Site) -> str:
    ctx = PageContext("privacy.html")
    body = f"""<p>This site is a set of static pages. It collects nothing about you.</p>
<h2>What the site does not do</h2>
<ul>
<li>No cookies.</li>
<li>No browser storage, except one setting you choose yourself: see <a href="#theme">the theme menu</a>.</li>
<li>No analytics, no tracking pixels, no advertising.</li>
<li>No request to any other host: fonts, styles, images and the two scripts all come from this site.
A Content Security Policy in every page tells your browser to block anything else.</li>
<li>No comment section and no form.</li>
</ul>
<h2>The two scripts</h2>
<p>The pages run two small scripts, served by this site. Neither makes a network request, and every page reads
and works without them.</p>
<ul>
<li><code>site.js</code> filters the list on the search page, sorts the status tables when you click a
heading, shows one group of rows when you pick a "Show only" button, and hides the rows that lack the words you type
in a "Filter rows" box. On a category page it shows the rows as a list beside one row's details, and "Full table"
puts the whole table back; on the home page it lights the squares of the total you pick.</li>
<li><code>site.js</code> also answers the search field in the header of every page, and the
<code>/</code> key that puts the cursor in it. The menus at the top of the page are the browser's own: it opens and
closes them, and the script does nothing for them.</li>
<li><code>site.js</code> stores nothing. A chosen group, and a category page's choice between the list and the full
table, are kept in the page address alone (<code>#show-privacy</code>, <code>#full-table</code>), so either can be
linked to or bookmarked.</li>
<li>The words you type in the header's field, or on the search page, are put in your browser's address bar as well
(<code>#q=dilithium</code>, for example), so a search can be linked or bookmarked. Typed words stay in the address bar
only: the part after the <code>#</code> is never sent in a request, so this site's host never receives them and they
appear in no log. That is also why the field is not a form: a form would put your words in the request itself.</li>
<li><code>theme.js</code> adds the theme menu to the site menu on each page, and marks the page as one where the
scripts run, which is how the search field and the theme menu are drawn on a scripted page only.</li>
</ul>
<h2 id="theme">The theme menu</h2>
<p>The site follows your system's light or dark setting by default, and then stores nothing. If you pick Light or
Dark in the theme menu, your browser keeps that one word in its local storage, under the key
<code>pq-theme</code>, so the next page opens in the same theme.</p>
<p>The choice stays in your browser and is never sent to this site or anyone else. Picking &ldquo;Auto
(system)&rdquo; again deletes it, and so does clearing this site's data in your browser.</p>
<h2>The host</h2>
<p>The pages are served by GitHub Pages, run by GitHub, Inc. As the host, GitHub receives the data every web
request carries, including your IP address, and logs visitors' IP addresses for security purposes.
See {external_link(GITHUB_PAGES_DATA_COLLECTION, "GitHub Pages: data collection")} and
{external_link(GITHUB_PRIVACY_STATEMENT, "the GitHub General Privacy Statement")}.</p>
<h2>Links to other sites</h2>
<p>Links to sources and profiles are plain links: nothing is loaded from those sites until you follow one,
and your browser is asked to send them no referrer. Once there, their own privacy policy applies.</p>
<h2>Contact</h2>
<p>Write to the author through their profiles:</p>
{_author_list()}"""
    # "Privacy policy" in the page title, the <h1> and the footer link; the URL stays privacy.html (pq-plan73#D49).
    return page("Privacy policy", body, site, ctx)


def citation_line() -> str:
    """How to cite the site (pq-readability-nav US9, #D3): name, author, address, and a date the reader fills in."""
    return f"{SITE_NAME}, by {CITATION_AUTHOR}, {SITE_URL}, accessed <date>"


def _terms_of_use(site: Site) -> str:
    """Five short paragraphs (pq-readability-nav#D5): licences, citation, no warranty, not advice, corrections."""
    ctx = PageContext("terms-of-use.html")
    body = f"""<p>The code that builds this site is under the {external_link(MIT_LICENCE_URL, "MIT licence")}.
The text and data of the pages, diagrams included, are under the
{external_link(CC_BY_LICENCE_URL, "Creative Commons Attribution 4.0 licence (CC BY 4.0)")}: you may share and
adapt them, also commercially, if you credit the source, link the licence and say what you changed. Quotes and names from the cited sources stay their owners&rsquo;.</p>
<p>When you reuse part of the content, please cite the site and its author, for example:
<code>{esc(citation_line())}</code></p>
<p>The content is given as is, with no warranty. It may be incomplete or out of date: check the cited sources
before relying on it.</p>
<p>Nothing on this site is investment or legal advice, and neither is this page.</p>
<p>Corrections are welcome on X: {external_link(CONTACT_URL, "@ADCDIII")}.</p>"""
    return page("Terms of use", body, site, ctx)


def _about(site: Site) -> str:
    ctx = PageContext("about.html")
    categories = "".join(
        f'<li><a href="{ctx.link(f"{category_id}.html")}">{esc(title)}</a></li>'
        for category_id, title in CATEGORY_TITLES.items()
    )
    legend_rows = "".join(
        f'<tr><td data-label="{esc(COLOUR_BAND_HEADING)}">{esc(band.name)}</td>'
        f'<td data-label="{esc(STATUS_HEADING)}">{status_badge(level)}</td>'
        f'<td data-label="{esc(MEANING_HEADING)}">{esc(LEGEND[level].meaning)}</td></tr>'
        for band in LEVEL_BANDS for level in band.levels
    )
    snapshot = f"The data is a snapshot as of {time_tag(site.snapshot)}; " if site.snapshot else ""
    body = f"""<p>This site tracks who is moving to post-quantum cryptography, with which algorithm, and by when,
and what is still missing. It covers:</p>
<ul>{categories}</ul>
<p>It also follows <a href="{ctx.link("guidance.html")}">guidance from standards bodies and governments</a> and
keeps a <a href="{ctx.link("timeline.html")}">timeline</a> of announcements.</p>
<h2 id="what-this-site-is">What this site is</h2>
<p>This site gathers and links what others have published: projects, standards bodies, governments and
researchers. It does not put forward assumptions or hypotheses of its own. Summaries and gaps restate what the
cited sources say, and takeaways turn them into practical checks; when sources disagree, the page shows each with
its reference.</p>
<p id="contract-sources">Smart-contract source code is linked on Sourcify, which holds verified sources. Where Sourcify does not hold a
contract, the link goes to a Blockscout explorer page, or to an Etherscan explorer when no other explorer covers the chain.
Values read on chain come from a public node such as PublicNode, by a direct call at the block the reference names.</p>
<h2 id="legend">Status legend</h2>
<p>Each status is shown by a shape and a word as well as a colour.</p>
<p id="bands">The nine levels share four colour bands: green for in use (in production, live, partly live), yellow for
testing, blue-violet for planned or research, and grey for no plan (none, not covered, n/a). Inside a band, the shape, the word
and the border tell the levels apart. In a chart, each level also carries its own texture, keyed in the legend beside
its word, so no level is ever told apart by colour alone.</p>
<div class="table-scroll" tabindex="0" role="region" aria-label="Status legend"><table class="legend-table">
<thead><tr><th scope="col">{esc(COLOUR_BAND_HEADING)}</th><th scope="col">{esc(STATUS_HEADING)}</th><th scope="col">{esc(MEANING_HEADING)}</th></tr></thead>
<tbody>{legend_rows}</tbody>
</table></div>
<h3 id="reading-tables">Reading a category table</h3>
<p id="summary-line">Under each table, a line per layer counts the rows at each level, from the same data as the table.
It is a count, not a verdict on any row.</p>
<p id="short-lines">A long cell shows its level and one short line. The &ldquo;more&rdquo; link opens the cell&rsquo;s
full text in the row&rsquo;s details, with its sources.</p>
<p>A short line restates that text in fewer words: it adds no fact, no number and no source of its own. A cell that is already
short shows its full text and sources in the table, except on the Blockchains page, where every Accounts and Consensus
cell shows a short line.</p>
<p id="levels-note">The line between two levels is not always sharp. A pilot with real funds, a testnet that is
&ldquo;partly live&rdquo;, or an announcement with a date can each sit near a boundary.</p>
<p>A level is assigned from what
the cited sources say; the assignment can be debated, and it may change as projects publish more. The text in each
cell and its sources carry the detail: check them before relying on a level, and send a correction if you read them
differently.</p>
<h3 id="criteria">How levels are assigned</h3>
<p>A level is assigned per layer (a column of a category table), from the cell&rsquo;s cited sources.</p>
<ul>
<li><strong>In production</strong>: in use now, with cited proof beyond the provider&rsquo;s own announcement or press
release: a named client or user confirming production use; a post-quantum transaction, account or key on mainnet that
anyone can check, such as an explorer link, a dated on-chain read, or the chain&rsquo;s own data or code; or public
documentation, an API or SDK, or a released product that anyone can use now (dated release notes or a download
page). On mainnet, the chain must check the account&rsquo;s or transaction&rsquo;s authorisation with a post-quantum
signature. Opt-in is enough: the scheme must be available on mainnet to anyone, and at least one post-quantum
account or transaction there must be checkable; a chain&rsquo;s own code counts when it is the released mainnet node
with the scheme switched on. The use must also be real: users or customers relying on it, not a single demonstration
account made by the project or a vendor. A
FIPS 140-3 (CMVP) certificate listing the algorithms counts for a vendor&rsquo;s module; a CAVP algorithm validation
counts only together with a released product. For a vendor (HSM, cloud KMS, chip), the level means available to
anyone; for a custodian or an exchange, used in its own operations.</li>
<li><strong>Live (announced)</strong>: the provider itself says it is available now, or its released code has it
switched on, but no proof of real use was found: for example a chain where post-quantum accounts can be opened on
mainnet but the only one found is a demonstration. Only cited sources count, never our own tests.</li>
<li><strong>Partly live</strong>: in real use on mainnet or in a shipped product, but limited: an optional or
experimental feature, only some accounts, or only some of the layer&rsquo;s keys or signing paths migrated (one part
still classical).</li>
<li><strong>Testing</strong>: something users or customers can try, but not in real use yet: a public testnet or
devnet, a pilot with chosen customers, or released software behind an experimental flag or not yet switched on by any
network. On the Blockchains page a tag says which: testnet, devnet, or released, not enabled. A proof of concept or a
benchmark alone is not enough.</li>
<li><strong>Planned</strong>: a commitment published by the project, its core contributors or its governance that names at
least one concrete element: a scheme, a specific component named more narrowly than the product as a whole (for example checkpoint signatures or firmware updates), a date or milestone, or a formal proposal submitted to the project&rsquo;s own improvement
process (an EIP, BIP, SIMD, CIP or similar), even while it is a draft.</li>
<li><strong>Research</strong>: the project itself (or its core contributors) built or published a proof of concept,
experiment, benchmark, prototype or paper on post-quantum cryptography, but nothing users or customers can use, and no
commitment that would make it planned: for example an unmerged pull request, an internal or private testnet, an
invite-only demonstration, a simulation, or a single demonstration transaction made by the project itself. A
commitment is a public statement that the project will ship, with a date or a named deliverable; a cell with both a
commitment and a proof of concept is planned.</li>
<li><strong>None (searched date)</strong>: nothing of the above found on the date given. This covers statements of intent
that name no scheme, component or date, general awareness posts, and proposals made outside the project&rsquo;s own
process, such as a paper or a vendor design, and outside work the project has not taken up, such as a proof of concept or a benchmark by another team. A search that finds nothing is not a claim that no work exists.</li>
<li><strong>Not covered</strong> and <strong>n/a</strong>: as in the table above.</li>
</ul>
<p id="chains-rule">For blockchains, a feature flag or released tools alone give live (announced). In production
needs real use, or a running mainnet of a chain that is post-quantum by design.</p>
<p id="via-tags">On the Blockchains page, an Accounts badge can carry one of two tags after the level.</p>
<ul>
<li><strong>Contracts only</strong>: a cell gets &ldquo;contracts only&rdquo; when the chain&rsquo;s default account
type still signs classically and post-quantum verification is reachable only through a contract the holder must deploy
or move to, on a chain whose ordinary accounts are not themselves contracts.</li>
<li><strong>Backup key only</strong>: a post-quantum key can be registered on chain, but it cannot sign a spend yet.</li>
</ul>
<p id="usable-today">Under each chain&rsquo;s name, &ldquo;Usable today&rdquo; answers whether a holder can use
post-quantum keys on mainnet now, read from the Accounts cell alone.</p>
<ul>
<li><strong>Yes</strong>: in production, live or partly live, with no tag.</li>
<li><strong>Via a smart account</strong>: the same levels, tagged &ldquo;contracts only&rdquo;.</li>
<li><strong>Not yet</strong>: testing or below, testnets included, or tagged &ldquo;backup key only&rdquo;.</li>
<li><strong>n/a</strong>: the Accounts cell is n/a.</li>
</ul>
<p id="old-keys-labels">A chain row&rsquo;s &ldquo;Old keys&rdquo; line says what migrating does to an account&rsquo;s
classical key. &ldquo;No migration yet&rdquo; means the project has published no plan or path, so the classical key is
still the only one an account has.</p>
<p id="upgrade-paths">A blockchain row shows an upgrade path only when the chain&rsquo;s own project published two or more
ordered steps of its migration. Each step is rated by the same levels as a layer, from its cited source. &ldquo;Keys that
never move&rdquo; says what the plan does with keys that are never migrated, or &ldquo;Not stated&rdquo; when it is silent.</p>
<p id="search-dates">A &ldquo;none&rdquo; cell&rsquo;s date is the date of its last search. Cells are re-checked
when news arrives.</p>
<p>A cell covers one layer: post-quantum key exchange (hybrid TLS, for example) does not count for a signature layer,
and the reverse. A level measures deployment, not the strength of the scheme: a custom or pre-standard scheme in
production is still in production.</p>
<p>A row&rsquo;s summary, as counted on the home page, is its most advanced counted layer; blockchains are counted per
layer instead, one line for accounts and one for consensus. Some categories add a note under their legend where a level needs a word more for that kind
of product (for example, what &ldquo;live&rdquo; means for a chip).</p>
<p id="provider-columns">Provider pages rate keys and transport apart: custody, MPC, exchanges, HSM and cloud KMS,
enclaves and software key management. Keys covers what protects the provider&rsquo;s keys: signing, key
generation, storage, wrapping and backups; a key exchange never counts for it. TLS transport covers a post-quantum key
exchange on the provider&rsquo;s own connections: it is shown, but not counted in the row&rsquo;s summary.</p>
<p id="providers-note">For providers (wallets, custodians, MPC, HSM, enclave and exchange providers), both the level
and the category a provider is placed in are assigned from its published material.</p>
<p>A provider may describe its own
products differently: a &ldquo;production&rdquo; feature in its words may be partly live or testing here, or it may see itself in
another category. Providers are welcome to send corrections with a source; see <a href="#contact">Corrections</a>.</p>
<h2>Sources</h2>
<ul>
<li>Every status other than none, not covered and n/a cites at least one source; the numbers in brackets link to the
page's reference list.</li>
<li>Primary sources come first: the project's own announcements, specifications, code and governance forums.</li>
<li>Media reports are marked &ldquo;media&rdquo;; posts on X are marked &ldquo;on X&rdquo;.</li>
<li>&ldquo;No published plan found&rdquo; means a search on the date given found nothing; it is not a claim that
no work exists.</li>
<li>{snapshot}each entry shows its own &ldquo;as of&rdquo; date.</li>
</ul>
<h2 id="other-trackers">Other trackers</h2>
<p>Other sites follow the same migration with their own methods; comparing them is a good check.
They are not used as sources here.</p>
<ul>{"".join(f"<li>{external_link(url, esc(label))}: {esc(note)}</li>" for url, label, note in OTHER_TRACKERS)}</ul>
<h2 id="ideas-from-others">Ideas from others</h2>
<p>Four features here were somebody else&rsquo;s idea. The data behind each is built from every project&rsquo;s own
sources and is never copied from the site that gave the idea.</p>
<ul>
<li>The <a href="{ctx.link("node-upgrades.html")}">Node upgrades</a> page, from {external_link("https://www.alchemy.com/quantum-readiness", "Alchemy&rsquo;s Post-Quantum Readiness by Chain")}.</li>
<li>The upgrade-path steps on the chain rows, from {external_link("https://www.certik.com/post-quantum/migration", "CertiK&rsquo;s post-quantum migration tracker")}.</li>
<li>The &ldquo;Dates to watch&rdquo; list on the home page, from {external_link("https://x.com/hosseeb/status/2133048367219691619", "a post on X by @hosseeb")}.</li>
<li>The &ldquo;Old keys&rdquo; answer in the <a href="{ctx.link("chains.html")}">chain</a> rows, from {external_link("https://pqtracker.xyz/", "PQ Tracker")}, which carries it as one of its eight metrics.</li>
</ul>
<h2>How it is built</h2>
<p>The facts live in JSON data files. A short Python program using only the standard library checks every
reference and turns the data into these static pages, which GitHub Pages serves.</p>
<p>Headings are set in PQ Tracker Sans, a subset of {external_link(ARCHIVO_URL, "Archivo")} renamed as its SIL
Open Font License requires, in two files this site serves itself; the running text keeps your system&rsquo;s font.</p>
<p>The pages load nothing from another host; the &ldquo;?&rdquo; help
next to a term is a native browser popover. One small local
script filters the search page and sorts and filters the tables; it sends and stores nothing, and the pages work
without it.
See the <a href="{ctx.link("privacy.html")}">privacy page</a>.</p>
<h2 id="contact">Corrections</h2>
{contact_note(ctx)}
<p>Or use {external_link(CORRECTION_FORM_URL, "the correction form on GitHub")}: it asks for the row, the claim and a
primary source with its date.</p>
<h2>Disclaimer</h2>
<p>Prepared with Claude (Anthropic, one of the companies discussed on this site). Not investment advice.
Check the sources before relying on a status.</p>
<h2>Author</h2>
{_author_list()}
<h3>Other projects</h3>
<ul>{"".join(f"<li>{external_link(url, esc(label))}: {esc(note)}</li>" for url, label, note in OTHER_PROJECTS)}</ul>
<p class="muted">The logo is the author's, from {external_link(LOGO_LINK, "the access-denied blog")}.</p>"""
    return page("About", body, site, ctx)


# --- the Data page (D459, pq-improvement-report#D9, #D32) -------------------------------------------------------
#
# What a reuser needs to read the downloads `render/export.py` writes: the licence, the files, every field and the
# markers. The field lists are read from the same constants the data is checked against, so a level, a tag or an
# Old keys label added to the data model reaches this page without an edit here.

# A marker as a reader would type it, its brackets and braces written as character references. A built page that
# carries the raw characters is how the output checks and the suite catch a marker no pattern resolved (log D237);
# here the marker is the subject, quoted on purpose, and the reader sees the same characters.
MARKER_CHARACTERS = {"[": "&#91;", "]": "&#93;", "{": "&#123;", "}": "&#125;"}


def _marker(written: str) -> str:
    return "<code>" + "".join(MARKER_CHARACTERS.get(char, esc(char)) for char in written) + "</code>"


def _data(site: Site) -> str:
    ctx = PageContext(DATA_PAGE_PATH)
    files = "".join(
        f"<li>{esc(title)}: <a href=\"{ctx.link(f'{DATA_FOLDER}/{category_id}.json')}\">JSON</a> &middot; "
        f"<a href=\"{ctx.link(f'{DATA_FOLDER}/{category_id}.csv')}\">CSV</a></li>"
        for category_id, title in CATEGORY_TITLES.items() if category_id in site.categories
    )
    levels = "".join(f"<li><code>{esc(level)}</code>: {status_badge(level)}, {esc(entry.meaning)}</li>"
                     for level, entry in LEGEND.items())
    where_tags = ", ".join(f"<code>{esc(tag)}</code>" + (f" ({esc(shown)})" if shown != tag else "")
                           for tag, shown in TESTING_WHERE.items())
    usable = "".join(f"<li><code>{esc(value)}</code>: {esc(label)}</li>" for value, label in USABLE_TODAY_LABELS.items())
    old_keys = "".join(f"<li>{esc(label)}</li>" for label in LEGACY_KEYS_LABELS)
    row_columns = ", ".join(f"<code>{field}</code>" for field in CSV_ROW_FIELDS)
    layer_columns = ", ".join(f"<code>&lt;layer&gt;_{field}</code>" for field in CSV_LAYER_FIELDS)
    body = f"""<p>Every category of this site can be downloaded as JSON and as CSV. The files are written from the same data
as the pages, each time the site is rebuilt.</p>
<h2 id="licence">Licence and citation</h2>
<p>The data is under the {external_link(CC_BY_LICENCE_URL, "Creative Commons Attribution 4.0 licence (CC BY 4.0)")},
like the text of the pages. Credit the source, link the licence and say what you changed; the
<a href="{ctx.link("terms-of-use.html")}">Terms of use</a> give a citation line.</p>
<p>A file is a copy of this tracker, not a source. When you quote a level, cite the row&rsquo;s own sources, which
every cell lists by reference id.</p>
<h2 id="files">The files</h2>
<ul>{files}</ul>
<p>Every reference cited anywhere on the site is in <a href="{ctx.link(f"{DATA_FOLDER}/{REFERENCES_FILE}")}">{REFERENCES_FILE}</a>,
one object keyed by reference id. Each reference is given as stored, plus <code>category</code>: the category whose
file holds it, or, for a reference of another page, the name of its file, such as <code>timeline</code>.</p>
<h2 id="fields">What each field means</h2>
<p>A JSON file holds the category as the site reads it: its title, introduction, gaps and rows. Each row
(<code>entries</code>) carries these fields:</p>
<ul>
<li><code>id</code> and <code>name</code>: the row&rsquo;s identifier, which does not change, and the name shown.</li>
<li><code>as_of</code>: the day the row was last checked.</li>
<li><code>layers</code>: one cell per layer, a column of the category&rsquo;s table. The category&rsquo;s own
<code>layers</code> list gives them in the order the table shows.</li>
<li><code>level</code>: the cell&rsquo;s level, one of the nine below.</li>
<li><code>text</code>: the cell&rsquo;s full text, markers included; <code>short</code>: the one line the table shows
for a long cell, which adds no fact of its own.</li>
<li><code>refs</code>: the reference ids the cell cites.</li>
<li><code>where</code>: on a Testing cell, where the post-quantum signatures run: {where_tags}.</li>
<li><code>via</code>: on a Blockchains Accounts cell, how the post-quantum keys are reached, shown beside the badge.
<code>contracts</code> (&ldquo;{esc(ACCOUNTS_VIA["contracts"])}&rdquo;): only through a contract the holder must deploy or
move to. <code>backup</code> (&ldquo;{esc(ACCOUNTS_VIA["backup"])}&rdquo;): a post-quantum key can be registered on chain
but cannot sign a spend yet.</li>
<li><code>{USABLE_TODAY_FIELD}</code>: on a Blockchains row, in the JSON only, whether a holder can use post-quantum keys
today. It is derived from the Accounts level and <code>via</code>, never stored in the data.</li>
<li><code>legacy_keys</code>: on a Blockchains row, the &ldquo;Old keys&rdquo; answer: what migrating does to the
account&rsquo;s classical key, as a <code>label</code>, a <code>text</code> and its <code>refs</code>.</li>
</ul>
<p>The levels, as stored and as shown:</p>
<ul>{levels}</ul>
<p>The values of <code>{USABLE_TODAY_FIELD}</code>, as stored and as shown. A chain at In production, Live or Partly
live reads yes, or smart-account when its <code>via</code> is <code>contracts</code>. Testing and below, and
<code>via</code> <code>backup</code>, read not-yet.</p>
<ul>{usable}</ul>
<p>The labels of <code>legacy_keys</code>, which are not ranked:</p>
<ul>{old_keys}</ul>
<h2 id="csv">The CSV columns</h2>
<p>A CSV file has one line per row: {row_columns}, then for each layer {layer_columns}. Reference ids are separated
by spaces.</p>
<p>An empty cell means the row has no such layer, or the field is not set. The full texts are in the JSON only.</p>
<h2 id="markers">Reading the markers</h2>
<p>The texts keep the markers the pages turn into links:</p>
<ul>
<li>{_marker("[[CH-0001]]")}: a reference, by its id in {REFERENCES_FILE}. A page shows it as a numbered link to its
reference list.</li>
<li>{_marker("[[std:fips-204]]")}: a standard, by its id. A page shows its name; with <code>|title</code> after the id, its
title too.</li>
<li>{_marker("{{ml-dsa}}")} and {_marker("{{ml-dsa|ML-DSA-65}}")}: a term of the
<a href="{ctx.link("terms.html")}">glossary</a>, by its id. The words after the bar are the ones shown; without
them, the term&rsquo;s own name is.</li>
</ul>
<h2 id="feed">Following the changes</h2>
<p>The <a href="{ctx.link(FEED_PATH)}">Atom feed</a> has one entry per version of the
<a href="{ctx.link("changelog.html")}">changelog</a>, for a feed reader.</p>"""
    return page("Data", body, site, ctx)
