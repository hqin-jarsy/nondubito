#!/usr/bin/env python3
"""Unit tests for IndexNow key verification file and URL selection."""
from __future__ import annotations

import re
import unittest

from push_indexnow import (
    HOST,
    INDEXNOW_KEY,
    KEY_FILE,
    KEY_LOCATION,
    build_payload,
    load_allowed_urls,
    relpath_to_canonical_url,
)


class IndexNowTests(unittest.TestCase):
    def test_key_file_exists_and_matches_protocol(self) -> None:
        self.assertTrue(KEY_FILE.is_file())
        self.assertRegex(INDEXNOW_KEY, r"^[0-9a-f]{32}$")
        self.assertEqual(KEY_FILE.read_text(encoding="utf-8").strip(), INDEXNOW_KEY)
        self.assertEqual(KEY_LOCATION, f"https://{HOST}/{INDEXNOW_KEY}.txt")

    def test_allowed_urls_exclude_noindex_sections_and_include_ko_when_enabled(self) -> None:
        primary_only = set(load_allowed_urls(include_ko=False))
        with_ko = set(load_allowed_urls(include_ko=True))
        self.assertIn("https://nondubito.net/", primary_only)
        self.assertNotIn("https://nondubito.net/search.html", with_ko)
        self.assertNotIn("https://nondubito.net/essays/humor/", with_ko)
        self.assertNotIn("https://nondubito.net/essays/jiaoyi/shiyan/", with_ko)
        self.assertNotIn("https://nondubito.net/essays/fr/", with_ko)
        self.assertNotIn("https://nondubito.net/classics/hongloumeng/ko/ch001.html", primary_only)
        self.assertIn("https://nondubito.net/classics/hongloumeng/ko/ch001.html", with_ko)

    def test_relpath_to_canonical_and_payload_shape(self) -> None:
        self.assertEqual(relpath_to_canonical_url("index.html"), "https://nondubito.net/")
        self.assertEqual(relpath_to_canonical_url("essays/ja/index.html"), "https://nondubito.net/essays/ja/")
        self.assertIsNone(relpath_to_canonical_url("style.css"))
        payload = build_payload(["https://nondubito.net/"])
        self.assertEqual(payload["host"], "nondubito.net")
        self.assertEqual(payload["key"], INDEXNOW_KEY)
        self.assertEqual(payload["keyLocation"], KEY_LOCATION)
        self.assertEqual(payload["urlList"], ["https://nondubito.net/"])


if __name__ == "__main__":
    unittest.main()
