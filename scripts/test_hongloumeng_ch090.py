import copy
import html
import json
import re
import unittest
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

import build_hongloumeng_original as build
from hongloumeng_translations import DATA, ch090_multilingual, edition


class Chapter90Tests(unittest.TestCase):
    def test_publication_is_atomic(self):
        self.assertTrue(ch090_multilingual(build.PUBLICATION))
        partial = copy.deepcopy(build.PUBLICATION)
        partial['chapter_publications']['ch090']['languages'].remove('ko')
        with self.assertRaises(ValueError):
            ch090_multilingual(partial)
        partial['chapter_publications']['ch090']['languages'] = ['zh-Hans']
        self.assertFalse(ch090_multilingual(partial))

    def test_eight_readers_with_reciprocal_links_and_verse(self):
        r57 = build.PUBLICATION.get('edition_revision') in ('r57','r58')
        base = 'originals/hongloumeng/'
        targets = {c: base+d+'ch090.html' for d,c,_ in build.EDITIONS.values()}
        sitemap = ET.parse(build.ROOT/'sitemap.xml')
        locs = {n.text for n in sitemap.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
        for lang,(directory,code,_) in build.EDITIONS.items():
            with self.subTest(lang=lang):
                path = build.ROOT / targets[code]
                page = path.read_text()
                menu = page.split('<details class="language-menu">', 1)[1].split('</details>', 1)[0]
                self.assertEqual(dict((c, urljoin(targets[code], u)) for u,c in re.findall(r'href="([^"]+)" lang="([^"]+)"', menu)), targets)
                self.assertEqual(dict(re.findall(r'rel="alternate" hreflang="([^"]+)" href="https://nondubito.net/([^"]+)"', page)), {**targets, 'x-default': targets['zh-Hans']})
                self.assertIn('href="ch089.html"', page)
                if r57:
                    self.assertIn('rel="next" href="ch091.html"', page)
                else:
                    self.assertNotIn('href="ch091.html"', page)
                self.assertIn('href="ch090.html"', path.with_name('ch089.html').read_text())
                self.assertIn('href="ch090.html"', path.with_name('index.html').read_text())
                self.assertEqual('https://nondubito.net/'+targets[code] in locs, code in {'zh-Hans', 'zh-Hant', 'en', 'ja'})
                records = json.loads((build.ROOT/f'data/search/{code.lower()}.json').read_text())['records']
                self.assertEqual(sum(r['u']==targets[code] for r in records), 1)
                body = page.split('<div class="novel-text">',1)[1].split('</article>',1)[0]
                if r57:
                    self.assertEqual(re.findall(r'<div data-source-unit="(\d+)" class="verse"', body), ['54','55'])
                    self.assertEqual(len(re.findall('data-source-unit=', body)), 96)
                    continue
                if lang in ('zh', 'zh-hant'):
                    p = DATA.parent / ('ch090.zh.txt' if lang=='zh' else 'ch090.zh-hant.txt')
                    self.assertEqual([html.unescape(x) for x in re.findall(r'<p data-source-line="\d+">(.*?)</p>', body)], [x for x in p.read_text().splitlines() if x][1:])
                    self.assertEqual(len(re.findall(r'<div class="verse">\s*<p data-source-line="109">.*?</p>\s*<p data-source-line="111">.*?</p>',body,re.S)),1)
                else:
                    _, units, notes = edition('ch090',lang)
                    self.assertFalse(notes)
                    self.assertEqual([i for i,_ in units], list(range(1,97)))
                    self.assertEqual(re.findall(r'<div data-source-unit="(\d+)" class="verse"',body), ['54','55'])
                    if lang == 'en':
                        self.assertIn('‘That shortfall is yours.’', html.unescape(body))
