"""Full-series r57 contract. Historical release tests remain in their own suite."""
import html
import json
import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET
import build_hongloumeng_original as build

@unittest.skipUnless(build.PUBLICATION.get('edition_revision')=='r57','r57 has not been adopted')
class R57Continuation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=build.render()
        cls.records=json.loads((build.ROOT/'data/originals/hongloumeng/r57/chapters.json').read_text())

    def test_complete_reproducible_eight_language_release(self):
        self.assertEqual(len(self.pages),248)
        self.assertEqual(build.PUBLICATION['published_chapters'],list(range(81,111)))
        for path,source in self.pages.items():
            self.assertEqual(path.read_text(),source,str(path))
            self.assertNotIn('noindex,nofollow',source,str(path))
            for href in re.findall(r'href="([^"]+)"',source):
                u=urlsplit(html.unescape(href))
                if u.scheme or not u.path:continue
                dest=build.ROOT/unquote(u.path).lstrip('/') if u.path.startswith('/') else path.parent/unquote(u.path)
                self.assertTrue(dest.resolve().exists(),(path,href))

    def test_source_structure_original_dates_and_ending(self):
        total=0
        for lang,(directory,code,_) in build.EDITIONS.items():
            for n in range(81,111):
                stem=f'ch{n:03d}'
                text=self.pages[build.TARGET/directory/(stem+'.html')]
                record=self.records[stem]
                parts=re.findall(r'<div data-source-unit="(\d+)"(?: class="[^"]*")?>(.*?)</div>',text,re.S)
                source=record['numbered_source']
                self.assertEqual([i for i,_ in parts],list(source),(lang,n))
                self.assertEqual(len(re.findall('class="chapter-couplet"',text)),2,(lang,n))
                total+=len(parts)
                plain=lambda t:html.unescape(re.sub('<[^>]*>','',t))
                if lang=='zh':
                    for i,fragment in parts:
                        expected=source[i]
                        for a,b in record.get('approved_display_spelling_overrides',{}).items():
                            expected=expected.replace(a,b)
                        self.assertEqual(plain(fragment),expected,(n,i))
                else:
                    mapped=record['locale_proofs'][lang]['numbered_html']
                    for i,fragment in parts:
                        self.assertEqual(plain(fragment),plain(mapped[i]),(lang,n,i))
                schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',text)[1])
                self.assertEqual(schema['position'],n)
                self.assertEqual(schema['inLanguage'],code)
                if n<=90:
                    self.assertEqual(schema['datePublished'],record['original_site_metadata_by_locale'][lang]['datePublished'])
                self.assertEqual('rel="next"' in text,n<110)
                if n==110:
                    self.assertRegex(text,r'data-source-unit="125"[\s\S]*?<aside class="novel-text author-colophon">[\s\S]*?data-source-unit="126"')
        self.assertEqual(total,23800)

    def test_all_new_chapters_discoverable_without_widening_crawler_scope(self):
        def urls(path):
            ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
            return {n.text for n in ET.parse(build.ROOT/path).findall('s:url/s:loc',ns)}
        g=urls('sitemap.xml');ko=urls('sitemap-ko.xml')
        for _lang,(directory,code,_) in build.EDITIONS.items():
            first='originals/hongloumeng/'+directory
            indexed={q['u'] for q in json.loads((build.ROOT/f'data/search/{code.lower()}.json').read_text())['records']}
            for r in range(91,111):
                path=first+f'ch{r:03d}.html'
                self.assertIn(path,indexed)
                self.assertEqual('https://nondubito.net/'+path in g, code in {'zh-Hans','zh-Hant','en','ja'})
                self.assertEqual('https://nondubito.net/'+path in ko, code=='ko')
        self.assertIn('Nota 1.',(build.TARGET/'es/ch081.html').read_text())

if __name__=='__main__':
    unittest.main()
