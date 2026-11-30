"""Check source correspondence, reviewed bodies and the two reading routes."""
import hashlib
import json
import unittest

from build_reader_series import ROOT, registry, load_items, render
from prepare_action_sources import Document, one
from refresh_reader_discovery import render as discover


STEMS = {
    'death-treatise': ['sae-death-treatise'] * 3,
    'counterbalance': [f'sae-counterbalance-theory-{n}' for n in (*range(1, 8), 0)],
}


class ReaderEditions(unittest.TestCase):
    def test_reviewed_bodies_and_source_mapping(self):
        for slug, stems in STEMS.items():
            series = next(s for s in registry() if s['slug'] == slug)
            items = load_items(series)
            self.assertEqual(len(items), len(stems))
            paths = render(slug)
            for n, (item, stem) in enumerate(zip(items, stems), 1):
                with self.subTest(series=slug, essay=n):
                    self.assertEqual(item['source_url'], f'https://self-as-an-end.net/papers/{stem}.html')
                    original = ROOT.parent/'self-as-an-end'/item['editorial']['source_path']
                    # An author checkout may not be present in CI, and may be
                    # revised after release; do not make it a build dependency.
                    self.assertEqual(original.name, stem + '.html')
                    source = paths[ROOT/f'essays/{slug}/ep{n:02d}.html']
                    page = Document(source)
                    for lang, native in (('zh','zh-Hans'), ('hant','zh-Hant'), ('en','en')):
                        body = item['body_'+lang]
                        digest = hashlib.sha256(json.dumps(body, ensure_ascii=False).encode()).hexdigest()
                        self.assertEqual(digest, item['review']['edition_sha256'][lang])
                        node = one(page.root.walk(), lambda e: e.has('lw-prose', 'lang-'+lang), (slug,n,lang))
                        self.assertEqual(node.attrs['lang'], native)
                        self.assertEqual([('## ' if e.tag=='h2' else '') + e.text()
                                          for e in node.walk() if e.tag in ('h2','p')], body)

    def test_living_shelf_neighbours(self):
        groups = json.loads((ROOT/'data/sae-reading-map.json').read_text())['groups']
        living = next(g for g in groups if g['id']=='living')
        urls = [entry[0] for entry in living['items']]
        self.assertEqual(urls[urls.index('essays/action/index.html')+1], 'essays/death-treatise/index.html')
        self.assertEqual(urls[urls.index('essays/cooperation/index.html')+1], 'essays/counterbalance/index.html')

    def test_optional_guide_is_separate_and_main_path_complete(self):
        path = ROOT/'essays/counterbalance/index.html'
        page = Document(path.read_text())
        for group, nums in (('on-the-street',range(1,8)), ('reading-guide',[8])):
            section = one(page.root.walk(), lambda e:e.attrs.get('id')==group, group)
            self.assertEqual([e.attrs['href'] for e in section.walk() if e.has('lw-card')],
                             [f'ep{n:02d}.html' for n in nums])
        essay = json.loads((ROOT/'data/counterbalance/ep07.json').read_text())
        self.assertIn('到这里可以读完', ' '.join(essay['body_zh']))
        self.assertIn('not a condition of stopping here', ' '.join(essay['body_en']))

    def test_scoped_search_and_sitemap(self):
        for slug in STEMS:
            for path, expected in discover(slug).items():
                self.assertEqual(expected, path.read_text(), str(path))
        for lang in ('zh-hans','zh-hant','en'):
            records = json.loads((ROOT/f'data/search/{lang}.json').read_text())['records']
            for slug, stems in STEMS.items():
                items = [r for r in records if r['u'].startswith(f'essays/{slug}/')]
                self.assertEqual(len(items), len(stems)+1)
                self.assertTrue(all(r['d']=='sae-philosophy' and r['x'] for r in items))


if __name__ == '__main__':
    unittest.main(verbosity=2)
