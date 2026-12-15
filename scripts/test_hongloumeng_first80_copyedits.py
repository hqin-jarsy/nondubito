"""Check that approved copyedits survive regeneration of public reader text."""

import html
from pathlib import Path
import re
import unittest

import build_hongloumeng_reading as simplified
import build_hongloumeng_reading_traditional as traditional
from hongloumeng_first80_copyedits import CHAPTERS, TRANSLATIONS, TRANSLATION_EDITS, ZH_EDITS, apply

READER = Path(__file__).resolve().parents[1] / 'classics/hongloumeng'


def body(page):
    return page.split('<div class="novel-text">', 1)[1].split('</div></article>', 1)[0]


class CopyeditsTest(unittest.TestCase):
    def test_chinese_release_render_matches_installed_text(self):
        for renderer, directory, lang in ((simplified, '', 'zh-Hans'), (traditional, 'zh-hant', 'zh-Hant')):
            reading, manifest = renderer.load()
            pages = renderer.render(reading, manifest, mode='release', assets={}, bilingual=False)
            for n in CHAPTERS | {3, 33}:
                with self.subTest(language=lang, chapter=n):
                    name = f'ch{n:03d}.html'
                    installed = (READER / directory / name).read_text(encoding='utf-8')
                    if n == 5:
                        # The installed reader has a separate, hand-set layout for later songs.
                        index = ('zh-Hans', 'zh-Hant').index(lang)
                        for chapter, *phrases in ZH_EDITS:
                            if chapter == 5:
                                for page in (pages[name], installed):
                                    self.assertNotIn(phrases[index], body(page))
                                    self.assertEqual(body(page).count(phrases[index + 2]), 1)
                    else:
                        self.assertEqual(body(pages[name]), body(installed))
                    self.assertEqual(apply(installed, n, lang), installed)

    def test_no_ascii_dialogue_quotes_remain_in_chinese_reader(self):
        for directory in ('', 'zh-hant'):
            for n in range(1, 81):
                with self.subTest(directory=directory, chapter=n):
                    page = (READER / directory / f'ch{n:03d}.html').read_text(encoding='utf-8')
                    text = html.unescape(re.sub(r'<[^>]+>', '', body(page)))
                    self.assertNotIn('"', text)

    def test_translated_character_and_age_corrections(self):
        for lang, edits in TRANSLATION_EDITS.items():
            for n, old, new in edits:
                with self.subTest(language=lang, chapter=n):
                    page = (READER / lang / f'ch{n:03d}.html').read_text(encoding='utf-8')
                    self.assertNotIn(old, page)
                    self.assertEqual(page.count(new), 1)
                    self.assertEqual(apply(page, n, lang), page)

    def test_ch33_keeps_lai_xing_distinct_from_xinger(self):
        readings = {
            '': ('贾琏、赖大、兴儿', '贾琏、赖大、来兴'),
            'zh-hant': ('賈璉、賴大、興兒', '賈璉、賴大、來興'),
            'en': ('Jia Lian, Lai Da and Joker', 'Jia Lian, Lai Da and Lai Xing'),
            'ja': ('賈璉、頼大、興児', '賈璉、頼大、来興'),
            'fr': ('Jia Lian, Lai Da et Xing’er', 'Jia Lian, Lai Da et Lai Xing'),
            'de': ("Jia Lian, Lai Da und Xing'er", 'Jia Lian, Lai Da und Lai Xing'),
            'es': ('Jia Lian, Lai Da y Xinger', 'Jia Lian, Lai Da y Lai Xing'),
            'ko': ('가련과 뇌대, 흥아', '가련과 뇌대, 내흥'),
        }
        for directory, (rejected, expected) in readings.items():
            with self.subTest(language=directory or "zh-Hans"):
                page = (READER / directory / "ch033.html").read_text(encoding="utf-8")
                self.assertEqual(page.count(expected), 1)
                self.assertNotIn(rejected, page)

    def test_translations_with_duplicate_phrase_are_corrected(self):
        for directory, (old, new) in TRANSLATIONS.items():
            with self.subTest(language=directory):
                page = (READER / directory / 'ch006.html').read_text(encoding='utf-8')
                self.assertNotIn(old, page)
                self.assertEqual(page.count(new), 1)
                self.assertEqual(apply(page, 6, directory), page)


if __name__ == '__main__':
    unittest.main()
