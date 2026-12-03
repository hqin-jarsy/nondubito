#!/usr/bin/env python3
"""Read-only structural and preservation checks for the Red Chamber entrance."""
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import unittest
from urllib.parse import urlsplit, unquote
from build_hongloumeng_hub import CH087_TITLE_ZH, ROOT, TARGET, CATALOG, EDITIONS, render
from hongloumeng_translations import ch087_multilingual


class Nodes(HTMLParser):
    def __init__(self, source):
        super().__init__(); self.nodes=[]; self.feed(source)
    def handle_starttag(self,tag,attrs): self.nodes.append((tag,dict(attrs)))


class HubTests(unittest.TestCase):
    def test_first80_preview_keeps_original_and_continuation_separate(self):
        pages = render(include_first80=True, first80_date='2026-11-10', include_traditional=False,
                       include_ch087=False, include_first80_translations=False)
        for lang, (directory, _, _) in EDITIONS.items():
            source = pages[TARGET/directory/'index.html']
            section = source.split('<section id="first80">')[1].split('</section>')[0]
            links = [attrs['href'] for tag, attrs in Nodes(section).nodes if tag == 'a']
            self.assertEqual(len(links), 3)
            self.assertEqual([Path(href).name for href in links], ['index.html', 'ch001.html', 'edition.html'])
            self.assertTrue(all('classics/hongloumeng/' in href for href in links))
            self.assertNotIn('/en/', ''.join(links))
            self.assertNotIn('/zh-hant/', ''.join(links))
            self.assertIn('Simplified Chinese only' if lang == 'en' else ('僅提供簡體中文正文' if lang == 'zh-hant' else '仅提供简体中文正文'), section)
            self.assertIn('Translations are not yet published' if lang == 'en' else ('外語翻譯尚未發佈' if lang == 'zh-hant' else '外语翻译尚未发布'), section)
            self.assertIn('edited by Han Qin' if lang == 'en' else ('由秦漢校正整理' if lang == 'zh-hant' else '由秦汉校正整理'), section)
            continuation = source.split('<section id="continuation">')[1].split('</section>')[0]
            self.assertEqual(continuation.count('<a '), 7)
            self.assertNotIn('classics/hongloumeng/', continuation)

    def test_bilingual_preview_routes_and_continuation_stay_separate(self):
        pages = render(include_first80=True, first80_date='2026-11-10', include_traditional=True,
                       include_ch087=False, include_first80_translations=False)
        for lang, (directory, _, _) in EDITIONS.items():
            source = pages[TARGET/directory/'index.html']
            section = source.split('<section id="first80">')[1].split('</section>')[0]
            links = [attrs['href'] for tag, attrs in Nodes(section).nodes if tag == 'a']
            self.assertEqual(len(links), 5)
            self.assertEqual('/zh-hant/' in links[0], lang == 'zh-hant')
            self.assertTrue(links[-2].endswith('classics/hongloumeng/index.html'))
            self.assertTrue(links[-1].endswith('classics/hongloumeng/zh-hant/index.html'))
            self.assertNotIn('Simplified Chinese only', section)
            self.assertNotIn('classics/hongloumeng/en/', source)
            continuation = source.split('<section id="continuation">')[1].split('</section>')[0]
            self.assertEqual(continuation.count('<a '), 7)
            self.assertNotIn('classics/hongloumeng/', continuation)

    def test_explicit_first80_preview_requires_date(self):
        with self.assertRaises(ValueError):
            render(include_first80=True)

    def test_language_trigger_describes_project_edition(self):
        for lang, (directory, _, label) in EDITIONS.items():
            path = TARGET/directory/'index.html'
            trigger = re.search(r'<details class="language-menu"><summary>([^<]+)', path.read_text())
            self.assertIsNotNone(trigger, lang)
            self.assertEqual(html.unescape(trigger[1]).strip(), label, lang)

    def test_generated_current(self):
        for path,source in render().items(): self.assertEqual(source,path.read_text())

    def test_catalog_and_original_articles(self):
        groups=json.loads(CATALOG.read_text())
        cards=[e for g in groups for e in g['essays']]
        self.assertEqual(len(groups),10)
        self.assertEqual(len(cards),48)
        self.assertEqual(len({e['url'] for e in cards}),48)
        # Baseline before the entrance redesign, not a mutable HEAD comparison.
        previous=subprocess.check_output(['git','show','bda67f8:essays/literature/hlm/index.html'],cwd=ROOT,text=True)
        self.assertEqual([e['url'] for e in cards],re.findall(r'<a href="([^"]+)" class="essay-card">',previous))
        for e in cards:
            file=TARGET/e['url']
            original=subprocess.check_output(['git','show','bda67f8:'+str(file.relative_to(ROOT))],cwd=ROOT)
            self.assertEqual(file.read_bytes(),original,e['url'])

    def test_links_metadata_and_scope(self):
        ch087_foreign = ch087_multilingual(json.loads((ROOT/'data/originals/hongloumeng/publication.json').read_text()))
        for lang,(directory,code,_) in EDITIONS.items():
            path=TARGET/directory/'index.html';source=path.read_text();nodes=Nodes(source).nodes
            ids=[a['id'] for _,a in nodes if 'id' in a]
            self.assertEqual(len(ids),len(set(ids)))
            self.assertEqual(sum(tag=='h1' for tag,_ in nodes),1)
            self.assertIn(('html',{'lang':code,'data-lang':lang,'data-editions':code}),nodes)
            self.assertEqual(sum(tag=='details' and a.get('class')=='character-group' for tag,a in nodes),10)
            legacy=[a for tag,a in nodes if tag=='a' and 'data-legacy-language' in a]
            self.assertEqual(len(legacy),51)
            self.assertEqual({a['data-legacy-language'] for a in legacy},{'en' if lang=='en' else 'zh'})
            papers=[a['href'] for tag,a in nodes if tag=='a' and a.get('href','').startswith('https://self-as-an-end.net/papers/')]
            self.assertEqual(papers,[f'https://self-as-an-end.net/papers/sae-hongloumeng-{i}.html' for i in range(4)])
            for tag,a in nodes:
                url=a.get('href',a.get('src',''))
                if not url or urlsplit(url).scheme: continue
                parsed=urlsplit(html.unescape(url))
                if parsed.path.startswith('/'):
                    target = ROOT / unquote(parsed.path).lstrip('/')
                else:
                    target = (path.parent/unquote(parsed.path)).resolve() if parsed.path else path
                self.assertTrue(target.exists(),str(target))
                if parsed.fragment and target==path: self.assertIn(parsed.fragment,ids)
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',source,re.S)[1])
            self.assertEqual(schema['@type'],'CollectionPage')
            self.assertEqual(schema['inLanguage'],code)
            self.assertNotIn('恢复曹雪芹原稿',source)
            section=source.split('<section id="continuation">')[1].split('</section>')[0]
            self.assertEqual(section.count('<a '),11)
            self.assertIn('ch081.html',section)
            self.assertIn('ch082.html',section)
            self.assertIn('ch083.html',section)
            self.assertIn('ch084.html',section)
            self.assertIn('ch085.html',section)
            self.assertIn('ch086.html',section)
            self.assertIn('original fiction by Han Qin' if lang=='en' else ('秦漢的原創小說' if lang=='zh-hant' else '秦汉的原创小说'),section)
            self.assertIn('Chapters 81–90 published in eight languages' if lang=='en' else '第八十一至九十回定稿已發佈' if lang=='zh-hant' else '第八十一至九十回定稿已发布',section)
            chapter_links = [a for tag,a in Nodes(section).nodes if tag=='a' and a['href'].endswith('ch087.html')]
            self.assertEqual(len(chapter_links), 1)
            chapter_dir = 'zh-hant/' if lang=='zh-hant' else ('en/' if lang=='en' and ch087_foreign else '')
            chapter_lang = 'zh-Hant' if lang=='zh-hant' else ('en' if lang=='en' and ch087_foreign else 'zh-Hans')
            chapter_target = 'originals/hongloumeng/' + chapter_dir + 'ch087.html'
            self.assertEqual((path.parent/chapter_links[0]['href']).resolve(), ROOT/chapter_target)
            self.assertEqual(chapter_links[0]['hreflang'], chapter_lang)
            ch088_link, = [a for tag,a in Nodes(section).nodes if tag=='a' and a['href'].endswith('ch088.html')]
            self.assertEqual(ch088_link['hreflang'], chapter_lang)
            self.assertEqual((path.parent/ch088_link['href']).resolve(), ROOT/chapter_target.replace('ch087','ch088'))
            ch090_link, = [a for tag,a in Nodes(section).nodes if tag=='a' and a['href'].endswith('ch090.html')]
            self.assertEqual(ch090_link['hreflang'], chapter_lang)
            self.assertEqual((path.parent/ch090_link['href']).resolve(), ROOT/chapter_target.replace('ch087','ch090'))
            self.assertIn('Chapters 91–110 remain unpublished' if lang=='en' else '第九十一至第一百一十回', section)
            self.assertNotRegex(section, r'ch(?:09[1-9]|10[0-9]|110)\.html')
            if lang=='en':
                self.assertIn('Read chapter 87 · English text' if ch087_foreign else 'Read chapter 87 · Chinese text', section)
            elif lang=='zh':
                self.assertIn(CH087_TITLE_ZH, section)

    def test_existing_first80_links_preserved(self):
        for directory, _, _ in EDITIONS.values():
            path = TARGET/directory/'index.html'
            source = path.read_text().split('<section id="first80">')[1].split('</section>')[0]
            for code, marker in (('de','GERMAN'), ('es','SPANISH'), ('ko','KOREAN')):
                self.assertIn(f'<!-- {marker}-ENTRY:START --><a href="/classics/hongloumeng/{code}/index.html" lang="{code}">', source)
                self.assertIn(f'<!-- {marker}-ENTRY:END -->', source)



if __name__=='__main__': unittest.main()
