#!/usr/bin/env python3
"""Regression checks for the active search-engine indexing scope."""
from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from seo_index_scope import (
    PRUNED_LANGUAGES,
    ROBOTS_NOINDEX_TAG,
    ROOT,
    apply_robots_policy,
    ensure_noindex_meta,
    should_noindex_relpath,
    should_noindex_url,
)


class SeoIndexScopeTests(unittest.TestCase):
    def test_pruned_languages_and_first80_chapters_are_noindexed(self) -> None:
        self.assertTrue(should_noindex_relpath("essays/everyday/relationships/de/02-for-your-own-good.html"))
        self.assertTrue(should_noindex_relpath("essays/fr/index.html"))
        self.assertTrue(should_noindex_relpath("originals/hongloumeng/es/ch081.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/ch008.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/ja/ch080.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/en/ch001.html"))

    def test_core_zh_en_hant_ja_and_continuation_remain_indexable(self) -> None:
        self.assertFalse(should_noindex_relpath("index.html"))
        self.assertFalse(should_noindex_relpath("essays/mingren/edison.html"))
        self.assertFalse(should_noindex_relpath("essays/mingren/zh-hant/charlottebronte.html"))
        self.assertFalse(should_noindex_relpath("essays/mingren/ja/edison.html"))
        self.assertFalse(should_noindex_relpath("essays/art/en/index.html"))
        self.assertFalse(should_noindex_relpath("classics/hongloumeng/index.html"))
        self.assertFalse(should_noindex_relpath("classics/hongloumeng/edition.html"))
        self.assertFalse(should_noindex_relpath("classics/hongloumeng/ja/edition.html"))
        self.assertFalse(should_noindex_relpath("originals/hongloumeng/ch081.html"))
        self.assertFalse(should_noindex_relpath("originals/hongloumeng/ja/ch081.html"))

    def test_ensure_noindex_meta_is_idempotent_and_preserves_charset_first(self) -> None:
        sample = '<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Test</title></head><body></body></html>'
        updated = ensure_noindex_meta(sample)
        self.assertIn('<meta charset="utf-8">' + ROBOTS_NOINDEX_TAG, updated)
        self.assertEqual(ensure_noindex_meta(updated), updated)
        redirect = '<!doctype html><html><head><meta http-equiv="refresh" content="0; url=/"></head><body></body></html>'
        self.assertEqual(ensure_noindex_meta(redirect), redirect)
        kept = apply_robots_policy(Path("essays/mingren/ja/edison.html"), sample)
        self.assertNotIn("noindex", kept)

    def test_sitemap_excludes_pruned_urls_and_retains_core_editions(self) -> None:
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [
            node.text
            for node in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)
            if node.text
        ]
        self.assertGreater(len(urls), 6000)
        self.assertLess(len(urls), 8000)
        for url in urls:
            self.assertFalse(should_noindex_url(url), f"Pruned URL still in sitemap.xml: {url}")
            parts = url.removeprefix("https://nondubito.net/").split("/")
            self.assertFalse(set(parts[:-1]) & PRUNED_LANGUAGES, url)
        url_set = set(urls)
        self.assertIn("https://nondubito.net/", url_set)
        self.assertIn("https://nondubito.net/essays/ja/", url_set)
        self.assertIn("https://nondubito.net/essays/zh-hant/", url_set)
        self.assertIn("https://nondubito.net/classics/hongloumeng/", url_set)
        self.assertIn("https://nondubito.net/originals/hongloumeng/ch081.html", url_set)


if __name__ == "__main__":
    unittest.main()
