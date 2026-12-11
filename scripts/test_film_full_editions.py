#!/usr/bin/env python3
import hashlib
import html
import json
import re
import subprocess
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import build_film_full_editions as b

class Nodes(HTMLParser):
    def __init__(self):super().__init__();self.nodes=[];self.depth=0;self.body=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs);self.nodes.append((tag,a))
        if tag=='div':
            if self.depth:self.depth+=1
            elif 'essay-body' in a.get('class','').split():self.depth=1
    def handle_endtag(self,tag):
        if tag=='div' and self.depth:self.depth-=1
    def handle_data(self,s):
        if self.depth:self.body.append(s)

class Films(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=b.outputs();cls.receipts=b.RECEIPTS
    def test_reproducible_and_local_links(self):
        for p,s in self.pages.items():
            self.assertEqual(p.read_text(),s,p)
            parser=Nodes();parser.feed(s);ids={a['id'] for _,a in parser.nodes if 'id' in a}
            for tag,a in parser.nodes:
                if tag not in ('a','link','script'):continue
                href=a.get('href',a.get('src',''));u=urlsplit(html.unescape(href))
                if not href or u.scheme:continue
                target=(p.parent/unquote(u.path)).resolve() if u.path else p
                self.assertTrue(target.exists(),(p,href))
                if not u.path and u.fragment:self.assertIn(unquote(u.fragment),ids,(p,href))
    def test_sources_and_legacy_bodies(self):
        for receipt in self.receipts:
            for name,r in receipt['files'].items():
                self.assertEqual(hashlib.sha256((b.DATA/name).read_bytes()).hexdigest(),r['sha256'],name)
            for name,digest in receipt['protected'].items():
                p=b.ROOT/name
                if p.suffix=='.js':
                    if receipt.get('scope') and p.name=='index.js':
                        old=subprocess.check_output(['git','show',receipt['baseline_commit']+':'+name],cwd=b.ROOT).decode()
                        x=json.loads(re.search(r'var variants\s*=\s*(\{.*?\});',old,re.S)[1]);y=json.loads(re.search(r'var variants\s*=\s*(\{.*?\});',p.read_text(),re.S)[1])
                        self.assertTrue(all(y.get(k)==v for k,v in x.items()),name)
                    elif receipt.get('scope') and name in json.loads((b.DATA/'review/approved-traditional.json').read_text())['files']:
                        self.assertEqual(b.targeted.approved_traditional_outputs()[p],p.read_text(),name)
                    else:self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),digest,name)
                elif p.suffix=='.html':
                    old=subprocess.check_output(['git','show',receipt['baseline_commit']+':'+name],cwd=b.ROOT).decode()

                    if receipt.get('scope'):
                        from prepare_action_sources import Document,one
                        x=Document(old);y=Document(p.read_text())
                        bx=one(x.root.walk(),lambda n:n.tag=='div' and n.has('essay-body','lang-zh'),'Chinese body')
                        by=one(y.root.walk(),lambda n:n.tag=='div' and n.has('essay-body','lang-zh'),'Chinese body')
                        if p.name!='index.html':self.assertEqual(b.targeted.revised_chinese_body(x.raw(bx),p.parent.name,int(p.name[0])),y.raw(by),name)
                        else:self.assertEqual(re.findall(r'[\u3400-\u9fff]',bx.text()),re.findall(r'[\u3400-\u9fff]',by.text()),name)
                    else:
                        x=Nodes();x.feed(old);y=Nodes();y.feed(p.read_text());self.assertEqual(x.body,y.body,name)
    def test_full_editions_and_seo(self):
        fresh=[(p,s) for p,s in self.pages.items() if p.parent.name in b.LANGS]
        self.assertEqual(len(fresh),len(b.FILMS)*20+5)
        for p,s in fresh:
            self.assertEqual(len(re.findall('<h1[ >]',s)),1,p)
            self.assertEqual(len(re.findall('hreflang=',s)),9 if p.parent.parent.name in b.targeted.SLUGS else 6,p)
            self.assertNotIn('.md)',s,p)
            self.assertNotIn('href="EP',s,p)
            self.assertEqual(s.count('class="lang-btn'),8,p)
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)[1])
            self.assertEqual(schema['inLanguage'],p.parent.name)
        for film in b.FILMS:
            for lang in b.LANGS:
                index=self.pages[b.ROOT/'essays/film'/film['slug']/lang/'index.html']
                for slug in film['chapters']:
                    self.assertIn(f'href="{slug}.html"',index,(film['slug'],lang,slug))
                for ep,slug in enumerate(film['chapters'],1):
                    s=b.article_source(film,lang,ep).read_text()
                    page=self.pages[b.ROOT/'essays/film'/film['slug']/lang/(slug+'.html')]
                    expected=len(re.findall(r'^## ',s,re.M))
                    self.assertEqual(page.count('<h2'),expected,(film['slug'],lang,ep))
                    self.assertGreater(len(b.plain(b.split_copy(film,lang,ep)['body'])),len(b.plain(s))*.85)

    def test_recorded_editorial_corrections(self):
        for path in sorted(b.DATA.glob('batch*-corrections.json')):
            audit=json.loads(path.read_text())
            for change in audit['changes']:
                text=(b.ROOT/change['path']).read_text()
                self.assertIn(change['after'],text,change['path'])
                self.assertNotIn(change['before'],text,change['path'])

    def test_discovery_coverage(self):
        import xml.etree.ElementTree as ET
        ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
        urls=[node.find(ns+'loc').text for node in ET.parse(b.ROOT/'sitemap.xml').getroot()]
        self.assertEqual(len(urls),len(set(urls)))
        for lang in b.LANGS:
            chunk=json.loads((b.ROOT/'data/search'/f'{lang}.json').read_text())
            records={r['u'] for r in chunk['records']}
            for film in b.FILMS:
                for name in ['index',*film['chapters']]:
                    route=f'essays/film/{film["slug"]}/{lang}/{name}.html'
                    self.assertTrue(route in records,route)
                    from seo_index_scope import should_noindex_url
                    canonical='https://nondubito.net/'+(route[:-10] if name=='index' else route)
                    if should_noindex_url(canonical):
                        self.assertNotIn(canonical,urls)
                    else:
                        self.assertIn(canonical,urls)

if __name__=='__main__':unittest.main()
