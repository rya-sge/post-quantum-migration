"""Tests of the Accounts page: every account shown under a topic says why to follow it for that topic
(user story US5, fix-1 F2, plan pq-roadmap-site #D27)."""

import html
import re
import unittest
from pathlib import Path

from pqsite import sitedata
from pqsite.render import accounts

REPO_ROOT = Path(__file__).resolve().parents[1]
TOPIC_SECTION = re.compile(r'<section id="topic-([^"]+)">(.*?)</section>', re.DOTALL)
ACCOUNT_ITEM = re.compile(r"<li>(.*?)</li>", re.DOTALL)
PROFILE_HANDLE = re.compile(r'href="https://x\.com/([^"]+)"')


def topic_sections(page_html: str) -> dict[str, dict[str, str]]:
    """Topic id -> {handle: the account's list item} as rendered on the page."""
    sections = {}
    for topic, section_html in TOPIC_SECTION.findall(page_html):
        items = {}
        for item in ACCOUNT_ITEM.findall(section_html):
            handle = PROFILE_HANDLE.search(item)
            if handle:
                items[handle.group(1)] = item
        sections[topic] = items
    return sections


class AccountsWhyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.site = sitedata.load(REPO_ROOT / "data", REPO_ROOT / "content")
        cls.sections = topic_sections(accounts.render(cls.site)[accounts.PAGE_PATH])

    def test_every_account_with_a_topic_is_shown_under_it(self):
        for account in self.site.accounts:
            for topic in account.get("topics", []):
                with self.subTest(handle=account["handle"], topic=topic):
                    self.assertIn(account["handle"], self.sections.get(topic, {}))

    def test_every_account_shown_under_a_topic_shows_its_why_for_that_topic(self):
        by_handle = {account["handle"]: account for account in self.site.accounts}
        shown = 0
        for topic, items in self.sections.items():
            for handle, item in items.items():
                with self.subTest(handle=handle, topic=topic):
                    why = by_handle[handle].get("why", {}).get(topic, "")
                    self.assertTrue(why, "the account list gives no why for this topic")
                    self.assertIn(f'<span class="why">Why follow: {html.escape(why, quote=True)}</span>', item)
                    shown += 1
        self.assertGreater(shown, 0)


if __name__ == "__main__":
    unittest.main()
