"""The Bitcoin exposed-keys page, `bitcoin-exposure.html`: which Bitcoin holdings already have their public key
readable on-chain, and so which coins a quantum computer able to break secp256k1 could reach first.

This is a page and not a category (D258). The nine levels of the legend describe how far a project has carried its
migration; an address has no migration state, so no level could be assigned to a row here and no home-page count
could be made from one. It is wired like the Node upgrades page instead (pq-plan73#D48): its own data file, its own
renderer, and one link in the Networks column of the Categories menu.

Everything shown comes from `data/bitcoin-exposure.json` through the loader and checks of `sitedata`; this module
reads the data and validates nothing of its own. The one rule it enforces in code is the one that matters most:
**no row names an owner.** The data holds addresses, balances and spend counts, and there is no field for a name.

Three groups of the file carry addresses and only two of them are drawn (D300). `addresses` is the exposed side of
the hundred and `exposed_outside_top100` the handful that have since dropped out of it, both shown. `not_exposed`
is the never-spent remainder of the hundred: it is stored so that the build can hold `not_exposed_btc` to real
rows instead of trusting the figure, and it is deliberately not drawn, because a table of addresses that have
published no key is not what a reader comes to this page for.
"""

from __future__ import annotations

import re

from ..sitedata import BitcoinPrice, Site
from .base import (
    PageContext, breadcrumb_to, esc, external_link, item_html, page, ref_list, ref_marker,
    table_scroll, time_tag,
)
from .category import CMC_ATTRIBUTION_URL, fold_for_filter

PAGE_PATH = "bitcoin-exposure.html"
TITLE = "Bitcoin: exposed public keys"
SECTION = ("networks", "Networks")  # the breadcrumb's middle crumb, and the menu column the link sits in
BITCOIN_LAYERS_PAGE = "bitcoin-layers.html"
CHAINS_PAGE = "chains.html"
LESSON_WHAT_IS_EXPOSED = "learn/what-is-exposed.html"
LIST_ID = "exposed-addresses"  # the filter box is built for the element with this id (pq-plan73#D37)
FILTER_NOUN = "addresses"

# Why an address of the table is exposed, in the words the cell shows. The data carries the short key so that the
# wording can change here without rewriting 49 rows.
WHY_WORDS = {
    "spent": "Spent before",
    "taproot": "Taproot output",
}
RULE_COLUMNS = (
    ("type", "Output type"),
    ("address_form", "What it looks like"),
    ("when", "When the key becomes visible"),
    ("exposed", "Exposed"),
)
ADDRESS_COLUMNS = (
    ("address", "Address"),
    ("type", "Type"),
    ("balance_btc", "Balance (BTC)"),
    ("spent_outputs", "Spends"),
    ("why", "Why exposed"),
)
# Where the dollar column goes when there is a price to build it from: after the balance it is derived from.
USD_COLUMN = ("value_usd", "Value (USD)")
USD_AFTER = "balance_btc"
PROOF_COLUMNS = (
    ("type", "Type"),
    ("address", "Address"),
    ("where", "Where to look"),
    ("revealed", "What it reveals"),
)
SAMPLE_COLUMNS = (
    ("blocks", "Blocks read"),
    ("coinbases", "Mining rewards"),
    ("p2pk", "Of those, P2PK"),
    ("unspent", "Still unspent"),
    ("btc", "BTC still unspent"),
)
COMPARISON_COLUMNS = (
    ("source", "Source"),
    ("source_as_of", "Its date"),
    ("figure", "What it publishes"),
    ("difference", "How the method differs"),
)


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    if not site.bitcoin_exposure:
        body = '<p class="notice">This page has no data yet.</p>'
        return {ctx.path: page(TITLE, body, site, ctx, above_title=breadcrumb_to(ctx, *SECTION, TITLE, PAGE_PATH))}
    data = site.bitcoin_exposure
    body = "\n".join((
        _intro(data, ctx),
        _rules(data),
        _figures(data, site.bitcoin_price),
        _addresses(data, site.bitcoin_price),
        _left_the_hundred(data, site.bitcoin_price),
        _proofs(data),
        _early_rewards(data),
        _comparison(data, site, ctx),
        _method(data, site, ctx),
        _caveats(data, site, ctx),
        ref_list(site, ctx),
    ))
    return {ctx.path: page(TITLE, body, site, ctx, above_title=breadcrumb_to(ctx, *SECTION, TITLE, PAGE_PATH))}


def as_of(site: Site) -> str:
    """The day the chain was read, which is this page's `<lastmod>` (D115): a date from the data, never the build
    day. "" when the data is absent or carries no full date."""
    when = (site.bitcoin_exposure or {}).get("as_of", "")
    return when if isinstance(when, str) and len(when) == 10 else ""


def _btc(value: object, places: int = 2) -> str:
    """An amount of bitcoin, grouped in thousands; a value that is not a number is shown as given."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{value:,.{places}f}"
    return esc(value)


def _millions(value: object) -> str:
    """An amount of bitcoin in millions, for a figure that is an estimate: "1.6 million" claims the precision the
    estimate has, where "1,600,000" claims six digits of it."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{value / 1_000_000:.1f} million"
    return esc(value)


def _share_of_supply(amount: float, supply: float) -> str:
    return f"{100 * amount / supply:.1f}%" if supply else ""


def _usd(balance: object, price: BitcoinPrice | None) -> str:
    """A balance in dollars at the page's one price, to the nearest dollar and never to the cent.

    A balance carried to eight decimals times a price quoted to the dollar does not make a meaningful cent, and
    printing one would claim a precision the price has not got. The nearest dollar is a figure a reader can check
    against the stated price themselves, which rounding to the thousand would not be."""
    if price is None or not isinstance(balance, (int, float)) or isinstance(balance, bool):
        return ""
    return f"${balance * price.price_usd:,.0f}"


def _address_columns(price: BitcoinPrice | None) -> tuple[tuple[str, str], ...]:
    """The address table's columns, with the dollar one only when a price was loaded.

    No price file means no column, rather than an empty column or a zero: the site builds without the file, as it
    builds unranked without the rank file, and that is the path an ordinary build takes."""
    if price is None:
        return ADDRESS_COLUMNS
    at = [key for key, _ in ADDRESS_COLUMNS].index(USD_AFTER) + 1
    return ADDRESS_COLUMNS[:at] + (USD_COLUMN,) + ADDRESS_COLUMNS[at:]


def _priced_at(fetched_at: str) -> str:
    """The instant a price was read: the day as a `<time>`, the minute as words beside it.

    A date alone does not date a price, so the stored value carries the minute. The minute stays out of the
    `datetime` attribute, because every `<time>` this build writes carries a plain date there and reads in the one
    format (D28, D44): a `2026-12-22T15:45Z` here would be the site's only timestamp, and the rule that keeps one
    date format is worth more than a machine-readable minute on a figure that is stale by the next build anyway.
    So the day is machine-readable and the minute is for the reader. An instant in any other shape is printed as
    it stands rather than guessed at."""
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})Z", fetched_at or "")
    if not match:
        return esc(fetched_at)
    day, minute = match.groups()
    return f"{time_tag(day)} at {esc(minute)} UTC"


def _price_note(price: BitcoinPrice | None, data: dict) -> str:
    """What the dollar figures are, and which of the page's numbers stays true.

    The balances are pinned to a block and do not move. The price is pinned to nothing and is wrong within the
    hour, and a reader cannot tell the two apart unless the page says which is which."""
    if price is None:
        return ""
    height = data.get("chain_height")
    supply = data.get("supply_btc")
    at_block = f" at block {height:,}" if isinstance(height, int) else ""
    # The supply is older than the balances, so it is dated from the data rather than assumed to share `as_of`.
    # A date written into this renderer would go stale silently the next time the supply is refreshed.
    supply_when = data.get("supply_as_of")
    supply_line = (
        f"<p>The share of all bitcoin issued is measured against {_btc(supply, 0)} BTC, a figure read on "
        f"{time_tag(supply_when)} and not refreshed with the balances.</p>\n"
        if isinstance(supply, (int, float)) and isinstance(supply_when, str) and len(supply_when) == 10 else ""
    )
    return (
        f"<p>Every dollar figure here is a balance multiplied by one bitcoin price, "
        f"${price.price_usd:,.0f}, read from {esc(price.source)} on {_priced_at(price.fetched_at)} and rounded to the "
        f"nearest dollar. The balances were read once{at_block} and stay true; the price is fixed to nothing and "
        "will be out of date within the hour.</p>\n"
        + supply_line
        + f'<p class="attribution">{external_link(CMC_ATTRIBUTION_URL, "Data provided by CoinMarketCap.com")}</p>'
    )


def _intro(data: dict, ctx: PageContext) -> str:
    """What the page is, and the two things a reader has to know before the numbers mean anything: when a key
    becomes readable, and that an address is not an owner."""
    top = data.get("top100", {})
    height = data.get("chain_height")
    lesson = esc(ctx.link(LESSON_WHAT_IS_EXPOSED))
    layers = esc(ctx.link(BITCOIN_LAYERS_PAGE))
    chains = esc(ctx.link(CHAINS_PAGE))
    return (
        "<p>A quantum computer able to break secp256k1 would not reach every bitcoin at once. It would reach "
        "first the coins whose public key is already written on the chain, because recovering a private key needs "
        f'the public one. <a href="{lesson}">What is exposed</a> explains why.</p>\n'
        "<p>This page lists those holdings. Two output types publish the key from the moment they are funded, and "
        "the rest publish it the first time the address spends; an address that has spent and still holds coins "
        "keeps them behind a key anyone can read.</p>\n"
        f"<p>The 100 largest addresses were read from the chain on {time_tag(data.get('as_of', ''))}"
        f"{f', at about block {height:,}' if isinstance(height, int) else ''}. "
        f"Of those 100, {top.get('exposed_addresses', 0)} are exposed and hold "
        f"{_btc(top.get('exposed_btc', 0), 0)} BTC.</p>\n"
        '<p class="notice"><strong>An address is not an owner.</strong> This page publishes addresses, balances '
        "and spend counts, and names nobody. Large addresses are often held by exchanges and custodians for other "
        "people, and an explorer&rsquo;s label is a guess, not a verification.</p>\n"
        f'<p>Where Bitcoin itself stands on post-quantum work is on the <a href="{chains}">Blockchains page</a>, '
        f'and its sidechains and rollups are on the <a href="{layers}">Bitcoin layers page</a>.</p>'
    )


def _table(columns: tuple[tuple[str, str], ...], rows: str, css_class: str, caption: str) -> str:
    """A table inside the sideways-scroll region, with the heading row every cell repeats as its `data-label`."""
    cells = "".join(f'<th scope="col">{esc(heading)}</th>' for _, heading in columns)
    return (
        table_scroll(caption)
        + f'<table class="{esc(css_class)}">\n<thead><tr>{cells}</tr></thead>\n<tbody>\n{rows}\n</tbody>\n'
        "</table></div>"
    )


def _row(cells: dict[str, str], columns: tuple[tuple[str, str], ...], row_header: str, attributes: str = "") -> str:
    """One row whose cells each carry their column's name, which is what names the value once the row reads as a
    card below 40rem (log D149). A cell's class, where it has one, rides on `<key>#class` beside its value."""
    written = "".join(
        f'<th scope="row" data-label="{esc(heading)}"{cells.get(key + "#class", "")}>{cells[key]}</th>'
        if key == row_header
        else f'<td data-label="{esc(heading)}"{cells.get(key + "#class", "")}>{cells[key]}</td>'
        for key, heading in columns
    )
    return f"<tr{attributes}>{written}</tr>"


def _rules(data: dict) -> str:
    """The exposure rules themselves. Without them the numbers below mean nothing, so they come before the
    results and not in a note at the foot."""
    rows = "\n".join(
        _row(
            {
                "type": f'<code>{esc(rule.get("type", ""))}</code> <span class="type-spelled-out">'
                        f'{esc(rule.get("name", ""))}</span>',
                "address_form": esc(rule.get("address_form", "")),
                "when": esc(rule.get("when", "")),
                "exposed": esc(rule.get("exposed", "")),
            },
            RULE_COLUMNS,
            "type",
        )
        for rule in data.get("rules", [])
    )
    return (
        '<section id="rules">\n<h2>When a Bitcoin public key becomes visible</h2>\n'
        "<p>A Bitcoin address is usually a hash of a public key, so funding one publishes no key at all. Spending "
        "from it is what publishes the key, because the input has to carry the key the signature is checked "
        "against.</p>\n"
        "<p>Two types are the exception. A pay-to-public-key output is the key, and a Taproot output carries a "
        "tweaked key, so both are readable from the moment they are funded and no spend is needed.</p>\n"
        + _table(RULE_COLUMNS, rows, "exposure-rules", "When a Bitcoin public key becomes visible")
        + "\n</section>"
    )


def _figures(data: dict, price: BitcoinPrice | None = None) -> str:
    """The headline figures, and the same total split by output type."""
    top = data.get("top100", {})
    supply = data.get("supply_btc", 0)
    exposed = top.get("exposed_btc", 0)
    checked = top.get("checked_btc", 0)
    facts = [
        ("Addresses read from the chain", f"{top.get('checked', 0)}"),
        ("Bitcoin they hold", f"{_btc(checked, 0)} BTC"),
        ("Exposed addresses", f"{top.get('exposed_addresses', 0)}"),
        ("Bitcoin at exposed addresses",
         f"{_btc(exposed, 0)} BTC" + (f" ({_usd(exposed, price)})" if price else "")),
        ("Share of the 100 addresses", _share_of_supply(exposed, checked)),
        ("Share of all bitcoin issued", _share_of_supply(exposed, supply)),
        # A dollar figure for the not-exposed total, and none per row: those rows are stored and not drawn.
        ("Not exposed: never spent, hash only",
         f"{top.get('not_exposed_addresses', 0)} addresses, {_btc(top.get('not_exposed_btc', 0), 0)} BTC"
         + (f" ({_usd(top.get('not_exposed_btc', 0), price)})" if price else "")),
    ]
    fact_rows = "".join(
        f'<tr><th scope="row">{esc(label)}</th><td>{esc(value)}</td></tr>' for label, value in facts
    )
    type_rows = "\n".join(
        _row(
            {
                "type": f'<code>{esc(row.get("type", ""))}</code>',
                "addresses": f'{row.get("addresses", 0)}',
                "btc": _btc(row.get("btc", 0), 0),
                "btc#class": ' class="num"',
            },
            (("type", "Type"), ("addresses", "Exposed addresses"), ("btc", "BTC")),
            "type",
        )
        for row in data.get("by_type", [])
    )
    return (
        '<section id="figures">\n<h2>The 100 largest addresses, read from the chain</h2>\n'
        f"<p>Just under half of the bitcoin held by the 100 largest addresses sits behind a published key. That "
        f"is {_share_of_supply(exposed, supply)} of every bitcoin ever issued, from 100 addresses alone, which is "
        "why this is a floor and not a total.</p>\n"
        + table_scroll("Headline figures")
        + '<table class="facts"><caption>Headline figures</caption><tbody>'
        f"{fact_rows}</tbody></table></div>\n"
        + _price_note(price, data)
        + "\n<p>Script addresses carry the most of it. A multi-signature script publishes every key in it on the "
        "first spend, not one, so a single spend by a large custodial wallet exposes a whole key set.</p>\n"
        + _table((("type", "Type"), ("addresses", "Exposed addresses"), ("btc", "BTC")), type_rows,
                 "exposure-by-type", "Exposed bitcoin by output type")
        # The table above has no P2PK row, and cannot have one: a pay-to-public-key output carries no address, so
        # it reaches no address-derived list by construction. The reader meets that absence here, where the five
        # types are in front of them, rather than discovering it in the method. The note describes the coins by
        # what makes them reachable and attributes them to nobody: the holding is a fact about a script format,
        # and an owner would be a claim about a person this project cannot support (D258).
        + "\n<p>The largest exposed holdings of all are not on this list. Mining rewards from 2009 and 2010 were "
        "paid to pay-to-public-key outputs, which have no address &mdash; so none of the hundred largest is one "
        "&mdash; and which carry the key in the output script, exposed from the day they were mined. Moving "
        "those coins to a fresh address today would publish nothing new, because the key has been readable all "
        "along.</p>"
        + "\n</section>"
    )


def _addresses(data: dict, price: BitcoinPrice | None = None) -> str:
    """Every exposed address of the hundred, largest balance first.

    The order is the balance this project read from the chain, not the rank of the list the addresses were drawn
    from: that list chose which addresses to check and is not a source for anything shown (D258)."""
    rows = []
    for row in data.get("addresses", []):
        address = str(row.get("address", ""))
        cells = {
            "address": f"<code>{esc(address)}</code>",
            "address#class": ' class="btc-address"',
            "type": f'<code>{esc(row.get("type", ""))}</code>',
            "balance_btc": _btc(row.get("balance_btc", 0)),
            "balance_btc#class": ' class="num"',
            "value_usd": _usd(row.get("balance_btc", 0), price),
            "value_usd#class": ' class="num"',
            "spent_outputs": f'{row.get("spent_outputs", 0):,}',
            "spent_outputs#class": ' class="num"',
            "why": esc(WHY_WORDS.get(str(row.get("why", "")), row.get("why", ""))),
        }
        words = fold_for_filter(" ".join((address, str(row.get("type", "")),
                                          WHY_WORDS.get(str(row.get("why", "")), ""))))
        rows.append(_row(cells, _address_columns(price), "address",
                         f' data-filter-item data-filter-text="{esc(words)}"'))
    top = data.get("top100", {})
    holding = top.get("exposed_still_holding", 0)
    exposed = top.get("exposed_addresses", 0)
    empty = exposed - holding if isinstance(exposed, int) and isinstance(holding, int) else 0
    note = (
        f"<p>{exposed} addresses, largest balance first. {holding} of them still hold coins; the other "
        f"{empty} had spent everything by the day the chain was read, and stay listed because a published key "
        "stays published.</p>\n" if empty else f"<p>{exposed} addresses, largest balance first.</p>\n"
    )
    return (
        '<section id="addresses">\n<h2>The exposed addresses</h2>\n'
        + note
        + "<p>The Spends column is how many outputs the address has spent, which is also how many times it has "
        "published a key. One is enough.</p>\n"
        f'<div id="{LIST_ID}" data-filter-list data-filter-noun="{esc(FILTER_NOUN)}">\n'
        + _table(_address_columns(price), "\n".join(rows), "exposed-addresses",
                 "Exposed addresses among the 100 largest")
        + "\n</div>\n</section>"
    )


def _left_the_hundred(data: dict, price: BitcoinPrice | None = None) -> str:
    """The exposed addresses that have dropped out of the hundred largest.

    They are kept because the page's own principle says a published key stays published whatever the balance is,
    and dropping them would make the headline fall for a reason that has nothing to do with exposure. They are
    outside the hundred, so they count towards none of the figures above."""
    rows = data.get("exposed_outside_top100") or []
    if not rows:
        return ""
    written = []
    for row in rows:
        address = str(row.get("address", ""))
        written.append(_row(
            {
                "address": f"<code>{esc(address)}</code>",
                "address#class": ' class="btc-address"',
                "type": f'<code>{esc(row.get("type", ""))}</code>',
                "balance_btc": _btc(row.get("balance_btc", 0)),
                "balance_btc#class": ' class="num"',
                "value_usd": _usd(row.get("balance_btc", 0), price),
                "value_usd#class": ' class="num"',
                "spent_outputs": f'{row.get("spent_outputs", 0):,}',
                "spent_outputs#class": ' class="num"',
                "why": esc(WHY_WORDS.get(str(row.get("why", "")), row.get("why", ""))),
            },
            _address_columns(price),
            "address",
        ))
    empty = sum(1 for row in rows if not (row.get("balance_btc") or 0))
    return (
        '<section id="left-the-hundred">\n<h2>Exposed, and no longer among the hundred largest</h2>\n'
        f"<p>These {len(rows)} addresses were in the hundred largest when this page was first read and are not "
        "any more, so they count towards none of the figures above. They are still listed, because the point of "
        "the page is the key and not the balance.</p>\n"
        + (f"<p>{empty} of them hold nothing at all, having spent everything they ever received. Their keys are "
           "on the chain all the same, and a quantum attacker would not need them to hold anything today: coins "
           "paid to one of these addresses tomorrow would arrive behind a key that is already public.</p>\n"
           if empty else "")
        + _table(_address_columns(price), "\n".join(written), "exposed-addresses",
                 "Exposed addresses that have left the hundred largest")
        + "\n</section>"
    )


def _proofs(data: dict) -> str:
    """One worked example per output type, so a reader can check the claim rather than take it."""
    rows = "\n".join(
        _row(
            {
                "type": f'<code>{esc(proof.get("type", ""))}</code>',
                "address": f'<code>{esc(proof.get("address", ""))}</code>',
                "address#class": ' class="btc-address"',
                "where": esc(proof.get("where", "")),
                "revealed": esc(proof.get("revealed", "")),
            },
            PROOF_COLUMNS,
            "type",
        )
        for proof in data.get("proofs", [])
    )
    return (
        '<section id="proofs">\n<h2>Proof that the keys are readable</h2>\n'
        "<p>One example per output type, each read from the chain. The point of the table is that &ldquo;exposed"
        "&rdquo; is not a model or an estimate: the key is a string of hexadecimal anyone can fetch.</p>\n"
        + _table(PROOF_COLUMNS, rows, "exposure-proofs", "Where each kind of key appears on the chain")
        + "\n</section>"
    )


def _early_rewards(data: dict) -> str:
    """The P2PK sample and what can honestly be extrapolated from it."""
    rows = "\n".join(
        _row(
            {
                "blocks": esc(band.get("blocks", "")),
                "coinbases": f'{band.get("coinbases", 0)}',
                "coinbases#class": ' class="num"',
                "p2pk": f'{band.get("p2pk", 0)}',
                "p2pk#class": ' class="num"',
                "unspent": f'{band.get("unspent", 0)}',
                "unspent#class": ' class="num"',
                "btc": _btc(band.get("btc", 0), 0),
                "btc#class": ' class="num"',
            },
            SAMPLE_COLUMNS,
            "blocks",
        )
        for band in data.get("p2pk_sample", [])
    )
    estimate = data.get("p2pk_estimate", {})
    low, high = estimate.get("low_btc", 0), estimate.get("high_btc", 0)
    return (
        '<section id="early-rewards">\n<h2>Early mining rewards, still unspent</h2>\n'
        "<p>The oldest coins are the most exposed of all. Mining rewards from 2009 and 2010 were paid to "
        "pay-to-public-key outputs, which publish the key with no spend at all, and they have no address, so no "
        "rich list shows them.</p>\n"
        f"<p>Blocks were therefore read directly. {estimate.get('sampled_blocks', 0)} were sampled in six bands, "
        "and in each the first transaction's output type was read along with whether that output has ever been "
        "spent.</p>\n"
        + _table(SAMPLE_COLUMNS, rows, "p2pk-sample", "Early mining rewards sampled block by block")
        + "\n<p>The pattern is clear: nearly every 2009 reward is untouched, and by block 150,000 nearly none "
        "is. Extrapolating across blocks "
        f"{esc(estimate.get('over_blocks', ''))} puts somewhere between {_millions(low)} and {_millions(high)} "
        "bitcoin in early pay-to-public-key outputs.</p>\n"
        "<p>Treat that range as an order of magnitude. Most of its weight lies between blocks 10,000 and 50,000, "
        "where only 80 blocks were read and the unspent share falls from 90% to 12.5%.</p>\n</section>"
    )


def _comparison(data: dict, site: Site, ctx: PageContext) -> str:
    """The other published counts beside ours, with what each one actually measures."""
    rows = "\n".join(
        _row(
            {
                "source": esc(row.get("source", ""))
                          + "".join(ref_marker(ref_id, site, ctx) for ref_id in row.get("refs", [])
                                    if isinstance(ref_id, str)),
                "source_as_of": time_tag(row.get("source_as_of", "")),
                "figure": esc(row.get("figure", "")),
                "difference": esc(row.get("difference", "")),
            },
            COMPARISON_COLUMNS,
            "source",
        )
        for row in data.get("comparison", [])
    )
    return (
        '<section id="comparison">\n<h2>How this compares with other counts</h2>\n'
        "<p>Three published figures for the same question disagree, and the disagreement is the useful part. One "
        "counts the whole chain, one counts dollars that moved, and this page counts 100 addresses by hand.</p>\n"
        + _table(COMPARISON_COLUMNS, rows, "exposure-comparison", "Published counts of exposed Bitcoin supply")
        + "\n<p>None of the three contradicts another. A whole-chain share, a floor from a short list and an "
        "amount moved in a month are three different measurements, and a reader who takes one of them as "
        "&ldquo;the&rdquo; number will misread the other two.</p>\n"
        "<p>The shares are also falling, which is easy to misread. DefiLlama puts the drop at about seven "
        "percentage points over thirty days, but no key becomes private again: the share falls only because "
        "coins move to addresses that have never spent.</p>\n</section>"
    )


def _method(data: dict, site: Site, ctx: PageContext) -> str:
    items = "".join(f"<li>{item_html(item, site, ctx)}</li>" for item in data.get("method", []))
    return (
        '<section id="method">\n<h2>How to reproduce this</h2>\n'
        "<p>Every figure above can be read again from the chain. The list of addresses came from a third-party "
        "rich list, and that is the only thing it was used for.</p>\n"
        f"<ul>{items}</ul>\n</section>"
    )


def _caveats(data: dict, site: Site, ctx: PageContext) -> str:
    items = "".join(f"<li>{item_html(item, site, ctx)}</li>" for item in data.get("caveats", []))
    return (
        '<section id="caveats">\n<h2>What this page does not tell you</h2>\n'
        f"<ul>{items}</ul>\n</section>"
    )
