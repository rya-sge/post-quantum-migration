"""Every reference citing an X post names its author with the handle, "Name (@handle)", in its publisher (the
person, 2026-12-11): with no Accounts page (D51), the reference is where the account shows on the site."""

import json
import unittest
from pathlib import Path
from urllib.parse import urlsplit

REFERENCES = Path(__file__).resolve().parents[1] / "data" / "references"
X_HOSTS = {"x.com", "www.x.com", "twitter.com", "www.twitter.com", "mobile.x.com", "mobile.twitter.com"}


def x_status_handle(url: str) -> str | None:
    parts = urlsplit(url or "")
    path = parts.path.strip("/").split("/")
    if (parts.hostname or "").lower() in X_HOSTS and len(path) >= 3 and path[1] == "status":
        return path[0]
    return None


class XPublisherTest(unittest.TestCase):
    def test_every_x_status_reference_names_its_handle(self):
        found = 0
        for ref_file in sorted(REFERENCES.glob("*.json")):
            for ref in json.loads(ref_file.read_text(encoding="utf-8")):
                handle = x_status_handle(ref.get("url", ""))
                if handle is None:
                    continue
                found += 1
                with self.subTest(ref=ref["id"]):
                    self.assertIn(f"(@{handle})", ref.get("publisher", ""))
        self.assertGreater(found, 0)


if __name__ == "__main__":
    unittest.main()
