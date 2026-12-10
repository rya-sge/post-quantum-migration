"""The Accounts page, `accounts.html`: X accounts that publish on post-quantum topics, grouped by topic.

Plain links only: no embed, no X script, no image, so the page loads nothing from another host
(plan pq-roadmap-site #D2, #D10). The list is the export of the x-twitter account graph (#D19).
"""

from __future__ import annotations

from urllib.parse import quote, urlsplit

from ..sitedata import Site
from .base import PageContext, esc, external_link, human_date, markers, page

PAGE_PATH = "accounts.html"
PARENT_TOPIC = "pq-general"

# The account graph's topics, in the plan's §3.7 order; the first is the parent of all the others.
TOPIC_TITLES: dict[str, str] = {
    PARENT_TOPIC: "Post-quantum and blockchains",
    "pq-standards": "Standards bodies and government agencies",
    "pq-cryptography-research": "Post-quantum cryptography research",
    "pq-ethereum": "Post-quantum Ethereum",
    "pq-bitcoin": "Post-quantum Bitcoin",
    "pq-solana": "Post-quantum Solana",
    "pq-other-chains": "Post-quantum on other chains",
    "pq-oracles-bridges": "Oracles, bridges and cross-chain messaging",
    "pq-wallets-custody": "Hardware wallets and custody",
}

KIND_LABELS = {"person": "person", "org": "organisation"}


# A `medium` handle is labelled, with the term's popover (pq-roadmap-site-v2#D21); `high` needs no label.
CONFIDENCE_LABEL = {"medium": "(medium confidence{{account-confidence|}})"}


def render(site: Site) -> dict[str, str]:
    ctx = PageContext(PAGE_PATH)
    handles = {account.get("handle") for account in site.accounts}
    body = [_intro(len(handles))]
    body += [_topic_section(topic, site, ctx) for topic in _topics_in_order(site)]
    return {ctx.path: page("Accounts", "\n".join(body), site, ctx)}


def _topics_in_order(site: Site) -> list[str]:
    """The known topics in order, then any topic the data uses that this page does not name yet."""
    used = {topic for account in site.accounts for topic in account.get("topics", [])}
    return list(TOPIC_TITLES) + sorted(used - set(TOPIC_TITLES))


def _intro(account_count: int) -> str:
    topics = " · ".join(f'<a href="#topic-{esc(topic)}">{esc(title)}</a>' for topic, title in TOPIC_TITLES.items())
    return (
        f"<p>{account_count} accounts on X that publish on post-quantum topics, grouped by topic. Each handle "
        "was confirmed on the organisation's own website (or the person's own site), with the date it was checked. "
        "Each account says why it is worth following for that topic. An account can appear under several topics.</p>\n"
        "<p>The handles are plain links: this page embeds nothing from X and loads nothing from another site. "
        "Following a link leaves this site, and X's own privacy terms then apply.</p>\n"
        f'<p class="sections">Topics: {topics}</p>'
    )


def _topic_section(topic: str, site: Site, ctx: PageContext) -> str:
    title = TOPIC_TITLES.get(topic, topic)
    accounts = sorted(site.accounts_for(topic), key=lambda account: account.get("name", "").casefold())
    if accounts:
        listing = "<ul class=\"accounts\">\n" + "\n".join(_account_item(account, topic, site, ctx) for account in accounts) + "\n</ul>"
    elif topic == PARENT_TOPIC:
        listing = "<p>The topic that groups all the others: every account below belongs to it.</p>"
    else:
        listing = '<p class="muted">No account listed yet.</p>'
    return f'<section id="topic-{esc(topic)}">\n<h2>{esc(title)}</h2>\n{listing}\n</section>'


def _account_item(account: dict, topic: str, site: Site, ctx: PageContext) -> str:
    """One account under one topic: name, profile link, facts, why it matters for this topic, evidence."""
    handle = account.get("handle", "")
    name = esc(account.get("name") or handle)
    profile = external_link(f"https://x.com/{quote(handle, safe='')}", f"@{esc(handle)}")
    label = CONFIDENCE_LABEL.get(account.get("confidence", ""))
    if label:
        profile += f' <span class="confidence">{markers(label, site, ctx)}</span>'
    facts = [f'<span class="kind-of">{esc(KIND_LABELS.get(account.get("kind"), account.get("kind", "")))}</span>']
    if account.get("role"):
        facts.append(esc(account["role"]))
    if account.get("orgs"):
        facts.append("organisations: " + ", ".join(esc(_org_name(org)) for org in account["orgs"]))
    evidence_url = account.get("evidence", "")
    evidence_site = urlsplit(evidence_url).hostname or evidence_url
    checked = f", checked {human_date(account['checked'])}" if account.get("checked") else ""
    evidence = f'<span class="evidence">handle confirmed on {external_link(evidence_url, esc(evidence_site))}{checked}</span>'
    why = (account.get("why") or {}).get(topic, "")
    why_line = f'<br><span class="why">Why follow: {esc(why)}</span>' if why else ""
    return f"<li><strong>{name}</strong> {profile} · {' · '.join(facts)}{why_line}<br>{evidence}</li>"


def _org_name(org_id: str) -> str:
    """'ethereum-foundation' -> 'Ethereum Foundation'."""
    return " ".join(word.capitalize() for word in org_id.split("-"))
