"""Check public chapter-end comparisons and regeneration in both scripts."""
import re
from pathlib import Path
import unittest
import build_hongloumeng_reading as hans
import build_hongloumeng_reading_traditional as hant
from hongloumeng_chapter_endnotes import NOTES, EXISTING, SOURCE, chapter

ROOT = Path(__file__).resolve().parents[1] / "classics/hongloumeng"


class ChapterEndnotesTest(unittest.TestCase):
    def test_installed_and_generated_notes(self):
        for folder, lang, module in (("", "zh-Hans", hans), ("zh-hant", "zh-Hant", hant)):
            data, manifest = module.load()
            pages = module.render(data, manifest, mode="release", assets={}, bilingual=False)
            draft = module.render(data, manifest, mode="draft", assets={}, bilingual=False)
            for n in range(1, 81):
                name = f"ch{n:03d}.html"
                live = (ROOT / folder / name).read_text()
                ref = NOTES.get(str(n))
                if ref is None:
                    self.assertNotIn(SOURCE, live, (lang, n))
                    continue
                for page in (live, pages[name]):
                    self.assertEqual(page.count(SOURCE + str(ref["rev"])), 1)
                    self.assertEqual(chapter(page, n, lang), page)
                    note_id = EXISTING.get(n, f"ch{n:03d}-comparison-note")
                    self.assertEqual(page.count(f'id="{note_id}"'), 1)
                    self.assertLess(page.index("</article>"), page.index(f'id="{note_id}"'))
                    self.assertLess(page.index(f'id="{note_id}"'), page.index('<nav class="chapter-nav"'))
                self.assertNotIn(SOURCE, draft[name])
            self.assertNotIn("蘆雪庵", NOTES["50"][lang])
            self.assertNotIn("芦雪庵", NOTES["50"][lang])
            self.assertNotIn("括", NOTES["78"][lang])
            for guide in (pages["edition.html"], (ROOT / folder / "edition.html").read_text()):
                self.assertIn("一百一十回均可", guide)
                self.assertRegex(guide, r'維基文庫|维基文库')
                self.assertNotRegex(guide, r'第一至九十回八[語语]正文')
