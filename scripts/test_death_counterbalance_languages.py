"""Validate every generated edition, reciprocal controls and scoped discovery."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlsplit

from build_death_counterbalance_languages import LOCALES, ROOT, SERIES, read, render_all, verify_bundle
from build_content_registry import scan_page
from full_series_languages import inline_markdown, load_language
from prepare_action_sources import Document, one
from test_language_writing import Tags
from web_analytics import TOKEN


class LocalizedReaderEditions(unittest.TestCase):
    def setUp(self):
        self.keys = SERIES
        self.sitemap = {e.text for e in ET.fromstring((ROOT/'sitemap.xml').read_text()).findall('{*}url/{*}loc')}

    def test_reproducible_render_discovery(self):
        for key in self.keys:
            render_all(key, check=True)

    def local_destinations(self, path, text):
        for tag, attrs in Tags(text).items:
            raw = attrs.get('href' if tag in ('a','link') else 'src','')
            parts = urlsplit(raw)
            if not raw or parts.scheme or parts.netloc:
                continue
            parent = ROOT if parts.path.startswith('/') else path.parent
            target = parent/unquote(parts.path.lstrip('/')) if parts.path else path
            if target.is_dir():
                target /= 'index.html'
            self.assertTrue(target.is_file(), f'{path}: {raw}')
            if parts.fragment:
                self.assertRegex(target.read_text(),r'\bid=["\']'+re.escape(parts.fragment)+r'["\']')

    def test_all_localized_pages_match_approved_prose_and_routes(self):
        for key in self.keys:
            spec = verify_bundle(key)
            ledger = read(ROOT/'data/site-updates.json')['updates']
            update, = (x for x in ledger if x['id']==f'{spec["date"]}-{key}-eight-languages')
            self.assertEqual(set(update['languages']), {'en','zh','zh-hant', *LOCALES})
            root = ROOT/spec['directory']
            for code in LOCALES:
                _, data = load_language(key,code)
                catalog = ROOT/f'essays/{code}/index.html'
                self.assertIn(f'href="../{key}/{code}/index.html"', catalog.read_text())
                indexed = {r['u']:r for r in read(ROOT/f'data/search/{code}.json')['records']}
                hrefs = [f'{spec["directory"]}/{code}/{slug}.html' for slug in ['index',*spec['slugs']]]
                for url in hrefs:
                    self.assertEqual(indexed[url]['d'],'sae-philosophy')
                    self.assertTrue(indexed[url]['x'])
                series_path = root/code/'index.html'
                page = Document(series_path.read_text())
                if key=='counterbalance':
                    for group in spec['index_groups']:
                        node = one(page.root.walk(),lambda e:e.attrs.get('id')==group['id'],group['id'])
                        self.assertEqual([e.attrs['href'] for e in node.walk() if e.has('lw-card')],
                                         [s+'.html' for s in group['slugs']])
                for entry in [None,*data['articles']]:
                    slug = entry['slug'] if entry else 'index'
                    path = root/code/(slug+'.html')
                    with self.subTest(series=key, lang=code, page=slug):
                        text = path.read_text()
                        doc = Document(text)
                        tags = Tags(text).items
                        from seo_index_scope import should_noindex_url
                        canon = 'https://nondubito.net/'+path.relative_to(ROOT).as_posix().removesuffix('index.html')
                        self.assertEqual([a['href'] for t,a in tags if a.get('rel')=='canonical'],[canon])
                        if should_noindex_url(canon):
                            self.assertNotIn(canon,self.sitemap)
                        else:
                            self.assertIn(canon,self.sitemap)
                        self.assertEqual(set(a['hreflang'] for t,a in tags if a.get('rel')=='alternate'),
                                         {'x-default','en','zh-Hans','zh-Hant',*LOCALES})
                        for mode in ('en','zh','zh-hant'):
                            self.assertIn(f'href="../{slug}.html?lang={mode}"',text)
                            self.assertIn(f'href="{code}/{slug}.html" lang="{code}"',(root/(slug+'.html')).read_text())
                        beacon = [a for t,a in tags if t=='script' and 'cloudflareinsights.com/beacon.min.js' in a.get('src','')]
                        self.assertEqual(len(beacon),1)
                        self.assertEqual(json.loads(beacon[0]['data-cf-beacon'])['token'],TOKEN)
                        self.assertEqual(scan_page(ROOT,path)['languages'],[code])
                        schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',text,re.S)[1])
                        self.assertEqual(schema['inLanguage'],code)
                        if entry:
                            source = read(ROOT/'data'/key/(slug+'.json'))
                            self.assertEqual(schema['citation'],source['source_url'])
                            self.assertIn(f'href="{source["source_url"]}"', text)
                            body = one(doc.root.walk(),lambda e:e.has('essay-body'),path)
                            self.assertEqual(body.attrs['lang'],code)
                            actual = [e.text() for e in body.walk() if e.tag in ('p','h2')]
                            expected = [' '.join(Document('<p>'+inline_markdown(p.removeprefix('## '))+'</p>').root.text().split())
                                        for p in entry['body']]
                            self.assertEqual([' '.join(p.split()) for p in actual],expected)
                            self.assertEqual(len(actual),len(source['body_zh']))
                        self.local_destinations(path,text)


if __name__=='__main__':
    unittest.main(verbosity=2)
