#!/usr/bin/env python3
"""Regression checks for the active search-engine indexing scope and Naver ko feeds."""
from __future__ import annotations

import json

import email.utils
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from seo_index_scope import (
    NAVER_KO_ROBOTS_TAG,
    PRUNED_LANGUAGES,
    ROBOTS_NOINDEX_TAG,
    ROOT,
    apply_robots_policy,
    ensure_naver_ko_meta,
    ensure_noindex_meta,
    is_naver_ko_relpath,
    is_naver_ko_url,
    should_noindex_relpath,
    should_noindex_url,
    strip_managed_robots_tags,
)


class SeoIndexScopeTests(unittest.TestCase):
    def test_pruned_languages_and_first80_chapters_are_excluded_from_google(self) -> None:
        self.assertTrue(should_noindex_relpath("essays/everyday/relationships/de/02-for-your-own-good.html"))
        self.assertTrue(should_noindex_relpath("essays/fr/index.html"))
        self.assertTrue(should_noindex_relpath("originals/hongloumeng/es/ch081.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/ko/ch001.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/ch008.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/ja/ch080.html"))
        self.assertTrue(should_noindex_relpath("classics/hongloumeng/en/ch001.html"))
        self.assertTrue(should_noindex_relpath("search.html"))
        self.assertTrue(should_noindex_relpath("essays/humor/index.html"))
        self.assertTrue(should_noindex_relpath("essays/humor/zh-hant/05-settling-the-bill.html"))
        self.assertTrue(should_noindex_relpath("essays/jiaoyi/shiyan/index.html"))
        self.assertTrue(should_noindex_relpath("essays/jiaoyi/shiyan/2026-06-16.html"))

    def test_korean_paths_are_routed_to_naver_yeti_only(self) -> None:
        self.assertTrue(is_naver_ko_relpath("classics/hongloumeng/ko/ch001.html"))
        self.assertTrue(is_naver_ko_relpath("originals/ko/yuxiang-xinjing.html"))
        self.assertTrue(is_naver_ko_url("https://nondubito.net/essays/ko/"))
        self.assertFalse(is_naver_ko_relpath("classics/hongloumeng/ja/ch001.html"))
        self.assertFalse(is_naver_ko_relpath("essays/fr/index.html"))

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
        self.assertFalse(should_noindex_relpath("essays/jiaoyi/chanzhongshuo.html"))

    def test_ensure_noindex_and_naver_ko_meta_are_idempotent_and_reversible(self) -> None:
        sample = '<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Test</title></head><body></body></html>'
        updated = ensure_noindex_meta(sample)
        self.assertIn('<meta charset="utf-8">' + ROBOTS_NOINDEX_TAG, updated)
        self.assertEqual(ensure_noindex_meta(updated), updated)
        self.assertEqual(strip_managed_robots_tags(updated), sample)

        ko_updated = apply_robots_policy(Path("classics/hongloumeng/ko/ch001.html"), updated)
        self.assertIn('<meta charset="utf-8">' + NAVER_KO_ROBOTS_TAG, ko_updated)
        self.assertNotIn('name="robots"', ko_updated)
        self.assertEqual(ensure_naver_ko_meta(ko_updated), ko_updated)
        self.assertEqual(strip_managed_robots_tags(ko_updated), sample)

        redirect = '<!doctype html><html><head><meta http-equiv="refresh" content="0; url=/"></head><body></body></html>'
        self.assertEqual(ensure_noindex_meta(redirect), redirect)
        self.assertEqual(ensure_naver_ko_meta(redirect), redirect)
        kept = apply_robots_policy(Path("essays/mingren/ja/edison.html"), sample)
        self.assertNotIn("noindex", kept)

    def test_primary_sitemap_excludes_pruned_urls_and_retains_core_editions(self) -> None:
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        urls = [
            node.text
            for node in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)
            if node.text
        ]
        publication = json.loads((ROOT / 'data/originals/hongloumeng/publication.json').read_text())
        released = [n for n in publication['published_chapters'] if n > 90]
        self.assertEqual(len(urls), 6676 + 4 * len(released))
        self.assertEqual(len(urls), len(set(urls)))
        for n in released:
            for folder in ('', 'zh-hant/', 'en/', 'ja/'):
                self.assertIn(f'https://nondubito.net/originals/hongloumeng/{folder}ch{n:03d}.html', urls)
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
        self.assertIn("https://nondubito.net/essays/jiaoyi/chanzhongshuo.html", url_set)
        self.assertNotIn("https://nondubito.net/search.html", url_set)
        self.assertNotIn("https://nondubito.net/essays/humor/", url_set)
        self.assertNotIn("https://nondubito.net/essays/jiaoyi/shiyan/", url_set)

    def test_naver_sitemap_ko_and_rss_ko_are_valid_and_isolated_from_robots_txt(self) -> None:
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        ko_urls = [
            node.text
            for node in ET.parse(ROOT / "sitemap-ko.xml").findall("s:url/s:loc", ns)
            if node.text
        ]
        self.assertGreater(len(ko_urls), 2400)
        for url in ko_urls:
            self.assertTrue(is_naver_ko_url(url), f"Non-Korean URL in sitemap-ko.xml: {url}")
        ko_set = set(ko_urls)
        self.assertIn("https://nondubito.net/essays/ko/", ko_set)
        self.assertIn("https://nondubito.net/classics/hongloumeng/ko/ch001.html", ko_set)
        self.assertIn("https://nondubito.net/classics/hongloumeng/ko/ch080.html", ko_set)
        self.assertIn("https://nondubito.net/originals/hongloumeng/ko/ch081.html", ko_set)
        self.assertIn("https://nondubito.net/originals/ko/yuxiang-xinjing.html", ko_set)

        rss_root = ET.parse(ROOT / "rss-ko.xml").getroot()
        self.assertEqual(rss_root.tag, "rss")
        channel = rss_root.find("channel")
        self.assertIsNotNone(channel)
        assert channel is not None
        self.assertEqual(channel.findtext("language"), "ko")
        items = channel.findall("item")
        self.assertEqual(len(items), 50)
        for item in items:
            link = item.findtext("link") or ""
            guid = item.findtext("guid") or ""
            pub_date = item.findtext("pubDate") or ""
            self.assertTrue(link.startswith("https://nondubito.net/"))
            self.assertEqual(link, guid)
            parsed_dt = email.utils.parsedate_to_datetime(pub_date)
            self.assertIsNotNone(parsed_dt.tzinfo)

        robots_txt = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: Yeti\nAllow: /", robots_txt)
        self.assertNotIn("sitemap-ko.xml", robots_txt)

        home_html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('name="naver-site-verification" content="cad454789a0dbffa5b0dd65bce77b81552df81a7"', home_html)


if __name__ == "__main__":
    unittest.main()
