#!/usr/bin/env python3
"""All 110 chapters of 红楼梦 are declared CC BY-SA 4.0 (site declarations and edition pages)."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BYSA = 'https://creativecommons.org/licenses/by-sa/4.0/'
EDITIONS = ['classics/hongloumeng/edition.html'] + [f'classics/hongloumeng/{l}/edition.html' for l in ('zh-hant', 'en', 'de', 'es', 'fr', 'ja', 'ko')]
GUIDES = [f'data/hongloumeng/chapter-endnotes/guide.{l}.html.inc' for l in ('zh-Hans', 'zh-Hant')]


class HongloumengLicenseTests(unittest.TestCase):
    def test_edition_pages_carry_one_bysa_licence_section(self):
        for rel in EDITIONS + GUIDES:
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertEqual(text.count('id="license"'), 1, rel)
            self.assertEqual(text.count(BYSA), 1, rel)
            self.assertIn('CC BY-SA 4.0', text, rel)
            self.assertIn('zh.wikisource.org', text, rel)
            self.assertNotIn('licenses/by/4.0', text, rel)

    def test_live_zh_edition_matches_builder_guide(self):
        for rel, guide in zip(EDITIONS[:2], GUIDES):
            live = (ROOT / rel).read_text(encoding='utf-8')
            block = (ROOT / guide).read_text(encoding='utf-8')
            start = block.index('<h2 id="license">')
            self.assertIn(block[start:block.rindex('</section>')], live, rel)

    def test_llms_and_robots_declare_the_exception(self):
        llms = (ROOT / 'llms.txt').read_text(encoding='utf-8')
        self.assertIn('CC BY 4.0', llms)
        self.assertIn('## Licensing exception: *Dream of the Red Chamber* (CC BY-SA 4.0)', llms)
        self.assertIn(BYSA, llms)
        self.assertIn('https://nondubito.net/classics/hongloumeng/', llms)
        self.assertIn('https://nondubito.net/originals/hongloumeng/', llms)
        robots = (ROOT / 'robots.txt').read_text(encoding='utf-8')
        self.assertIn('Dream of the Red Chamber (/classics/hongloumeng/, /originals/hongloumeng/)', robots)
        self.assertIn('CC BY-SA 4.0', robots)


if __name__ == '__main__':
    unittest.main()
