#!/usr/bin/env python3
import html
import json
import re
import unittest
from unittest.mock import patch
import hashlib
import subprocess
from urllib.parse import urlsplit,unquote
import build_hongloumeng_original as build
import build_search_index as search
from hongloumeng_translations import edition, FOREIGN, DATA, DATE, received_path

class OriginalTests(unittest.TestCase):
    CH083_PROCESSION_BEFORE = "When Master Rong's wife was buried over at the Ning mansion"
    CH083_PROCESSION_AFTER = "When the funeral procession for Master Rong's wife left the Ning mansion"

    def historical_pages(self):
        if build.PUBLICATION.get('edition_revision') in ('r57','r58'):
            return build.tracked_html(build.render_legacy)()
        return build.render()

    def expected_historical_body(self, path, prior):
        # Only the reviewed 2026-11-11 ch083 English correction may differ.
        if path == build.TARGET / 'en/ch083.html':
            before = html.escape(self.CH083_PROCESSION_BEFORE)
            after = html.escape(self.CH083_PROCESSION_AFTER)
            self.assertEqual(prior.count(before), 1)
            self.assertEqual(prior.count(after), 0)
            prior = prior.replace(before, after, 1)
        return prior

    def test_ch083_procession_correction_is_exact_and_reproducible(self):
        received = received_path('ch083', 'en').read_bytes()
        self.assertEqual(hashlib.sha256(received).hexdigest(),
                         '030e946fbd159b00cd85a09208b17df5c40cf27f6fe1e3e90cc44c095fa1dd19')
        self.assertEqual(received.decode().count(self.CH083_PROCESSION_BEFORE), 1)
        self.assertEqual(received.decode().count(self.CH083_PROCESSION_AFTER), 0)
        correction_path = DATA / 'corrections.json'
        fixes = json.loads(correction_path.read_text())
        at = next(i for i, f in enumerate(fixes) if f['chapter'] == 'ch083' and f['language'] == 'en' and f['before'] == self.CH083_PROCESSION_BEFORE)
        self.assertEqual(fixes[at], {
            'chapter': 'ch083', 'language': 'en',
            'before': self.CH083_PROCESSION_BEFORE,
            'after': self.CH083_PROCESSION_AFTER, 'count': 1,
            'reason': '出殡 denotes the funeral procession leaving the mansion, not burial there. Chapter 14 prepares the lodging of the coffin at Iron Threshold Temple; chapter 15 describes its arrival and placement there.'})
        # Removing this sole new entry must reproduce the frozen pre-correction data.
        previous_corrections = json.dumps(fixes[:at] + fixes[at+1:], ensure_ascii=False, indent=2) + '\n'
        original_predecessors = json.dumps(fixes[:at], ensure_ascii=False, indent=2) + '\n'
        self.assertEqual(hashlib.sha256(original_predecessors.encode()).hexdigest(),
                         '6b2d8f56d97a0e0307cfac9871d6a375071c311e75a56cc5fff58d407f3ad7bf')
        original_read_text = type(correction_path).read_text
        def without_procession_fix(path, *args, **kwargs):
            if path == correction_path:
                return previous_corrections
            return original_read_text(path, *args, **kwargs)
        with patch.object(type(correction_path), 'read_text', without_procession_fix):
            previous_pages = self.historical_pages()
        current_pages = self.historical_pages()
        target = build.TARGET / 'en/ch083.html'
        self.assertEqual(len(current_pages), 88 if build.ch090_multilingual(build.PUBLICATION) else 81 if build.ch089_multilingual(build.PUBLICATION) else 72 if build.ch088_multilingual(build.PUBLICATION) else 64 if build.ch087_multilingual(build.PUBLICATION) else 58)
        self.assertEqual(current_pages.keys(), previous_pages.keys())
        self.assertEqual([p for p in current_pages if current_pages[p] != previous_pages[p]], [target])
        before = html.escape(self.CH083_PROCESSION_BEFORE)
        after = html.escape(self.CH083_PROCESSION_AFTER)
        self.assertEqual(previous_pages[target].count(before), 1)
        self.assertEqual(previous_pages[target].count(after), 0)
        self.assertEqual(current_pages[target].count(before), 0)
        self.assertEqual(current_pages[target].count(after), 1)
        self.assertEqual(current_pages[target], previous_pages[target].replace(before, after, 1))
        if build.PUBLICATION.get('edition_revision') not in ('r57','r58'):
            for path, rendered in current_pages.items():
                self.assertEqual(path.read_text(), rendered, str(path))

    def test_author_revision_20261019(self):
        publication=json.loads((build.ROOT/'data/originals/hongloumeng/publication.json').read_text())
        self.assertEqual(publication['author_revision']['date'],'2026-10-19')
        self.assertEqual(publication['author_revision']['chapters'],[81,82])
        for stem in ('ch081','ch082'):
            record=publication['chapter_sources'][stem]
            self.assertEqual(record['source_sha256'],build.CHAPTERS[stem]['sha256'])
            self.assertEqual(record['source_bytes'],(build.ROOT/f'data/originals/hongloumeng/{stem}.zh.txt').stat().st_size)
            self.assertEqual(record['modified'],build.CHAPTERS[stem]['modified'])
            self.assertEqual(record['modified'],'2026-11-24')
            # The date retained above refers to the earlier author approval.
        ch81='\n'.join(build.manuscript('ch081'))
        self.assertIn('站了一站，心下想道',ch81)
        self.assertIn('隔了这几年，尚有一缕香气',ch81)
        ch82='\n'.join(build.manuscript('ch082'))
        for phrase in ('下孟还生些', '和尚的话，如何作得准', '拿门闩打过他一回',
                       '他外祖母原是大太太的陪房', '欠了我们铺子里两吊酱钱'):
            self.assertIn(phrase,ch82)
        self.assertEqual(build.CHAPTERS['ch081']['published'],'2026-10-05')
        self.assertEqual(build.CHAPTERS['ch082']['published'],'2026-10-07')

    def test_author_revision_20261012(self):
        source = '\n'.join(build.manuscript('ch081'))
        for phrase in ('他母亲的孝已满了', '竟是鱼眼睛了', '还是我替他说破的', '紫檀堡的房子，还是我当日说出来的', '忘不了灯前替我缝衣袖，', '说不出别样心思大马猴', '两人才笑了一时'):
            self.assertIn(phrase, source)
        self.assertNotIn('抛红豆，滴相思。', source)
        publication = json.loads((build.ROOT / 'data/originals/hongloumeng/publication.json').read_text())
        self.assertEqual(publication['source_sha256'], build.CHAPTERS['ch081']['sha256'])
        self.assertEqual(publication['source_bytes'], (build.ROOT / 'data/originals/hongloumeng/ch081.zh.txt').stat().st_size)

    def test_final_manuscript_and_generated_pages(self):
        for p,s in self.historical_pages().items():
            if build.PUBLICATION.get("edition_revision") not in ('r57','r58'):
                self.assertEqual(p.read_text(),s)
            if p.stem in build.CHAPTERS and p.parent.name not in FOREIGN:
                lines=build.manuscript(p.stem)
                actual=[(int(n),html.unescape(re.sub('<[^>]+>','',v))) for n,v in re.findall(r'<p data-source-line="(\d+)">(.*?)</p>',s)]
                self.assertEqual([n for n,v in actual],[i for i,v in enumerate(lines,1) if i>1 and v])
                verses = s.split('<div class="verse">')
                self.assertEqual(sum(len(re.findall('data-source-line=',v.split('</div>')[0])) for v in verses[1:]),{'ch081':8,'ch082':2,'ch083':1,'ch084':0,'ch085':36,'ch086':2,'ch087':0,'ch088':4,'ch089':0,'ch090':2}[p.stem])
                if p.parent==build.TARGET:
                    self.assertEqual(actual,[(i,v) for i,v in enumerate(lines,1) if i>1 and v])
                    self.assertEqual(html.unescape(re.sub('<[^>]+>','',re.search('<h1>(.*?)</h1>',s)[1])),lines[0])
                elif p.stem=='ch081':
                    for good in ('城東二十里','一干人','對不準針眼','我繫了送給'):self.assertIn(good,s)
                    for bad in ('城東二十裡','一乾人','對不准針眼'):self.assertNotIn(bad,s)
                elif p.stem=='ch082':
                    for good in ('腰繫青絲','繫一條淡','帕子鬆了','拿不準','參鬚','如何作得準'):self.assertIn(good,s)
                elif p.stem=='ch083':
                    for good in ('茶飯一發','方鬆開','紙紮','兩隻手','人數估準','桌几裡頭','餘下的銀封','準信'):self.assertIn(good,s)
                    for bad in ('茶飯一髮','桌幾裡頭','准信'):self.assertNotIn(bad,s)
                elif p.stem=='ch084':
                    for good in ('準信','準話','背著人','發黃','血症','繫了一條暗','沒精打采','捲了包','一干婆子','只餘幾件','挽著個纂兒','經摺裡'):self.assertIn(good,s)
                    for bad in ('一乾婆子','精打採','髮黃','准信','混唚','輓著個纂兒'):self.assertNotIn(bad,s)

    def test_navigation_and_metadata(self):
        for p,s in self.historical_pages().items():
            for href in re.findall(r'href="([^"]+)"',s):
                u=urlsplit(html.unescape(href))
                if u.scheme or not u.path:continue
                link = build.ROOT/unquote(u.path).lstrip('/') if u.path.startswith('/') else p.parent/unquote(u.path)
                self.assertTrue(link.resolve().exists(),href)
            self.assertNotIn('ch091.html',s)
            page_editions=build.page_editions(p.name)
            self.assertEqual(len(re.findall(r'rel="alternate" hreflang=',s)),1+len(page_editions))
            for directory,code,_ in page_editions.values():
                self.assertIn(f'hreflang="{code}" href="{build.ORIGIN+directory+(p.name if p.stem in build.CHAPTERS else "")}"',s)
            self.assertIn('<details class="language-menu">',s)
            self.assertEqual(s.count('aria-current="page"'),1)
            foreign=p.parent.name in FOREIGN
            if foreign:self.assertIn(html.escape(FOREIGN[p.parent.name][2]),s)
            else:self.assertIn('不是曹雪芹',s)
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',s)[1])
            self.assertEqual(schema['@type'],'Chapter' if p.stem in build.CHAPTERS else 'CollectionPage')
            self.assertEqual(schema['inLanguage'],p.parent.name if foreign else 'zh-Hant' if p.parent.name=='zh-hant' else 'zh-Hans')
            if p.stem in build.CHAPTERS:
                translation_date={'ch083':'2026-10-24','ch084':'2026-11-03','ch085':'2026-11-08','ch086':'2026-11-14','ch087':build.PUBLICATION['chapter_publications']['ch087'].get('foreign_published'),'ch088':build.PUBLICATION['chapter_publications']['ch088'].get('foreign_published'),'ch089':build.PUBLICATION['chapter_publications']['ch089'].get('foreign_published'),'ch090':build.PUBLICATION['chapter_publications']['ch090'].get('foreign_published')}.get(p.stem,DATE)
                self.assertEqual(schema['datePublished'],translation_date if foreign else build.CHAPTERS[p.stem]['published'])
                self.assertEqual(schema['dateModified'], build.CHAPTERS[p.stem].get('modified', build.DATE))
                if foreign:self.assertEqual(schema['translationOfWork']['url'],build.ORIGIN+p.stem+'.html')
                nav=s.split('<nav class="chapter-nav"')[1].split('</nav>')[0]
                page_lang = 'zh' if p.parent == build.TARGET else p.parent.name
                keys = [key for key in build.CHAPTERS if page_lang in build.page_editions(key+'.html')]
                position=keys.index(p.stem)
                for step in (-1,1):
                    if 0<=position+step<len(keys):self.assertIn(keys[position+step]+'.html',nav)
            else:
                page_lang = 'zh' if p.parent == build.TARGET else p.parent.name
                keys = [key for key in build.CHAPTERS if page_lang in build.page_editions(key+'.html')]
                self.assertEqual(len(schema['hasPart']),len(keys))
                self.assertEqual(schema['dateModified'],max(build.CHAPTERS[key]['modified'] for key in keys))

    def test_discovery(self):
        for lang,d in [('zh-hans',''),('zh-hant','zh-hant/'),*((lang,lang+'/') for lang in FOREIGN)]:
            records=json.loads((search.CHUNKS_DIR/f'{lang}.json').read_text())['records']
            for name in ('index.html',*(ch+'.html' for ch in build.CHAPTERS)):
                url=f'originals/hongloumeng/{d}{name}'
                expected=0 if name=='ch087.html' and lang in FOREIGN and not build.ch087_multilingual(build.PUBLICATION) else 1
                if name=='ch090.html':
                    expected=int(lang=='zh-hans' or build.ch090_multilingual(build.PUBLICATION))
                self.assertEqual(sum(r['u']==url for r in records),expected,url)

    def test_received_manuscripts_and_source_parity(self):
        publication=json.loads((build.ROOT/'data/originals/hongloumeng/publication.json').read_text())
        for path,sha in publication['multilingual_publication']['received_files'].items():
            self.assertEqual(hashlib.sha256((DATA.parent/path).read_bytes()).hexdigest(),sha,path)
        revision = publication['continuation_revision_20261124']
        self.assertEqual(list(revision['chapters']), [f'ch{n:03}' for n in range(81,87)])
        self.assertEqual(set(revision['translations']), {f'ch{n:03}/{lang}' for n in range(81,87) for lang in FOREIGN})
        for stem in build.CHAPTERS:
            published = publication['chapter_sources'][stem]
            raw=(DATA.parent/published['source']).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), published['source_sha256'], stem)
            self.assertEqual(len(raw), published['source_bytes'], stem)
            self.assertEqual(len([v for v in build.manuscript(stem)[1:] if v]), published['paragraphs'], stem)
            if stem in revision['chapters']:
                self.assertEqual(revision['chapters'][stem]['approved_sha256'], published['source_sha256'], stem)
        for key, record in revision['translations'].items():
            self.assertEqual(hashlib.sha256((DATA.parent/record['path']).read_bytes()).hexdigest(),record['sha256'],key)

    def test_complete_foreign_text_and_verse(self):
        normalize=lambda value: re.sub(r'\s+','',value.replace('*',''))
        historical = self.historical_pages() if build.PUBLICATION.get('edition_revision') in ('r57','r58') else None
        for lang in FOREIGN:
            for stem in build.CHAPTERS:
                if lang not in build.page_editions(stem+'.html'): continue
                title,units,notes=edition(stem,lang)
                path=build.TARGET/lang/(stem+'.html')
                page=historical[path] if historical is not None else path.read_text()
                body=page.split('<div class="novel-text">')[1].split('</article>')[0]
                # Reconstruct all source units, including the eight distinct song lines.
                pieces=re.split(r'<div data-source-unit="(\d+)"[^>]*>',body)[1:]
                actual=[(int(pieces[i]),html.unescape(re.sub('<[^>]*>','',pieces[i+1]))) for i in range(0,len(pieces),2)]
                self.assertEqual([n for n,_ in actual],list(range(1,1 + build.PUBLICATION['chapter_sources'][stem]['paragraphs'])))
                self.assertEqual([(n,normalize(v)) for n,v in actual],[(n,normalize(v)) for n,v in units])
                self.assertEqual(len(re.findall(r'data-source-unit="\d+" class="verse"',page)),{'ch081':8,'ch082':2,'ch083':1,'ch084':0,'ch085':36,'ch086':2,'ch087':0,'ch088':4,'ch089':0,'ch090':2}[stem])
                self.assertNotIn('<!-- P',body)
                if lang=='es' and stem=='ch081':
                    self.assertNotIn('Nota 1.',body)
                    self.assertIn('Nota 1.',page)

    def test_local_corrections_and_continuity(self):
        self.assertIn('elle n’était plus là.',edition('ch081','fr')[1][58][1])
        self.assertNotIn('niemand weiß',edition('ch081','de')[1][58][1])
        self.assertIn('einen Satz',edition('ch081','de')[1][86][1])
        self.assertIn('early',edition('ch081','en')[1][91][1])
        french='\n'.join(v for _,v in edition('ch082','fr')[1])
        self.assertNotIn('Ping-er',french)
        self.assertIn('Petite Quiète',french)
        self.assertNotIn('Grande Grande',french)
        japanese='\n'.join(v for _,v in edition('ch082','ja')[1])
        self.assertNotIn('玉釧児児',japanese)

    def test_ch084_immutable_author_text_and_local_fixes(self):
        source=(DATA.parent/'ch084.zh.txt').read_bytes()
        raw=received_path('ch084','zh-Hans').read_bytes()
        self.assertEqual(len(raw[2:].rstrip(b'\n')+b'\n'),20307)
        self.assertEqual(len(source),21385)
        self.assertEqual(len([v for v in build.manuscript('ch084')[1:] if v]),53)
        self.assertIn('是他才叠好的',source.decode())
        fixes=[f for f in json.loads((DATA/'corrections.json').read_text()) if f['chapter']=='ch084']
        self.assertEqual(len(fixes),9)
        revisions=build.PUBLICATION['continuation_revision_20261124']['translations']
        for lang in FOREIGN:
            path=DATA.parent/revisions[f'ch084/{lang}']['path']
            text=path.read_text()
            for fix in fixes:
                if fix['language']==lang:
                    self.assertEqual(text.count(fix['before']),1)
                    text=text.replace(fix['before'],fix['after'])
            _,units,notes=edition('ch084',lang)
            self.assertEqual(len(units),53)
            self.assertEqual(notes,[])
            blocks=re.split(r'\n\s*\n',text.strip())
            while blocks and blocks[0].startswith('#'):
                blocks.pop(0)
            self.assertEqual([v for _,v in units],blocks)
        for lang, phrase in {
            'de':'Kleider und Reisvorräte', 'en':'Word’s all over the place now:',
            'es':'Fuera ya corre la voz:', 'ja':'人目を避けて', 'ko':'남들 눈에 띄지 않게',
        }.items():
            self.assertIn(phrase,'\n'.join(v for _,v in edition('ch084',lang)[1]))

    def test_ch084_continuity_and_narrative_restraint(self):
        registry=json.loads((DATA/'continuity.json').read_text())['languages']
        for lang,rules in registry.items():
            title,units,_=edition('ch084',lang)
            text=title+'\n'+'\n'.join(v for _,v in units)
            for rule in rules:
                check=text.replace(rule['preferred'],'') if rule['retired'] in rule['preferred'] else text
                self.assertNotIn(rule['retired'],check,(lang,rule['identity']))
        # The final paragraph does not name the bride; do not insert a solution.
        names={'en':['Dai-yu','Bao-chai'],'de':['Blaujuwel','Pao Tschai'],
               'fr':['Jade Sombre','Grande Sœur Joyau'],'es':['Daiyu','Baochai'],
               'ja':['黛玉','宝釵'],'ko':['대옥','보채']}
        for lang,people in names.items():
            final=edition('ch084',lang)[1][-1][1]
            for name in people:self.assertNotIn(name,final)
        source='\n'.join(build.manuscript('ch084'))
        for phrase in ('旧日的一件藕合色绢衫','那件藕合色的绫袄','有的说回了南边，有的说病死在外省，没个准信',
                       '过了这三年再挪过去','只等过了百日扶柩回籍','如今七七未满','日子就在这百日里挑'):
            self.assertIn(phrase,source)

    def test_ch084_publication_preserves_previous_narratives(self):
        baseline='763c742'  # Before chapter 84; navigation and metadata may change.
        for directory,_,_ in build.EDITIONS.values():
            for stem in ('ch081','ch082','ch083'):
                path=build.TARGET/directory/(stem+'.html')
                prior=subprocess.check_output(['git','show',baseline+':'+str(path.relative_to(build.ROOT))],cwd=build.ROOT,text=True)
                body=lambda text:text.split('<div class="novel-text">')[1].split('</article>')[0]
                self.assertEqual(body(subprocess.check_output(['git','show','a0a3d5f:'+str(path.relative_to(build.ROOT))],cwd=build.ROOT,text=True)),body(prior),str(path))
        received=DATA/'received/ch084'
        files=[p for p in received.rglob('*') if p.is_file()]
        self.assertEqual(len(files),32)
        self.assertFalse(any(p.suffix=='.html' for p in files))

    def test_ch085_exact_attachment_and_previous_text(self):
        source=received_path('ch085','zh-Hans').read_bytes()
        self.assertEqual(hashlib.sha256(source).hexdigest(),'b398246de1a7ed12662eccca1f6a0cf3c336a36ec5d30e910fc174b9d6e495fb')
        self.assertEqual(len(source),25917)
        self.assertEqual(len([v for v in source.decode().splitlines()[1:] if v]),156)
        publication=json.loads((DATA.parent/'publication.json').read_text())
        ranges=publication['chapter_sources']['ch085']['verse_units']
        self.assertEqual(sum(b-a+1 for a,b in ranges),36)
        for directory,_,_ in build.EDITIONS.values():
            for stem in ('ch081','ch082','ch083','ch084'):
                path=build.TARGET/directory/(stem+'.html')
                prior=subprocess.check_output(['git','show','b5a4afb:'+str(path.relative_to(build.ROOT))],cwd=build.ROOT,text=True)
                body=lambda text:text.split('<div class="novel-text">')[1].split('</article>')[0]
                self.assertEqual(body(subprocess.check_output(['git','show','10bfd10:'+str(path.relative_to(build.ROOT))],cwd=build.ROOT,text=True)),body(prior),str(path))
        for lang in FOREIGN:
            title,units,notes=edition('ch085',lang)
            self.assertEqual(len(units),156)
            self.assertTrue(all(v.strip() for _,v in units))
            self.assertEqual(notes,[])
        traditional=(build.TARGET/'zh-hant/ch085.html').read_text()
        for phrase in ('剪髮','帶髮修行','三千里','萬里','挽天河','斗篷','繫上','又鬆了','又鬆開','兩隻竹篩','說明了'):
            self.assertIn(phrase,traditional)
        registry=json.loads((DATA/'continuity.json').read_text())['languages']
        for lang,rules in registry.items():
            text='\n'.join(v for _,v in edition('ch085',lang)[1])
            for rule in rules:
                check=text.replace(rule['preferred'],'') if rule['retired'] in rule['preferred'] else text
                self.assertNotIn(rule['retired'],check,(lang,rule['identity']))

    def test_ch085_reviewed_details_and_heading_markup(self):
        for lang in FOREIGN:
            title,units,_=edition('ch085',lang)
            self.assertNotIn('#',title)
            self.assertEqual(len(units),156)
        en=dict(edition('ch085','en')[1])
        self.assertNotIn('foreign ruler',en[78])
        self.assertIn('pale-blue cloak',en[45])
        self.assertIn('broadcloth cloak',en[102])
        self.assertNotIn('died young',en[31])
        de=dict(edition('ch085','de')[1])
        self.assertNotIn('mondwei',de[45])
        self.assertNotIn('Filz',de[102])
        ja=dict(edition('ch085','ja')[1])
        self.assertNotIn('蒲団',ja[94])
        self.assertNotIn('毛氈',ja[102])
        fr=dict(edition('ch085','fr')[1])
        self.assertNotIn('Ma quatrième fille',fr[131])
        self.assertNotIn('blanc de lune',fr[45])
        es=dict(edition('ch085','es')[1])
        self.assertNotIn('nadie más',es[82])
        ko=dict(edition('ch085','ko')[1])
        self.assertIn('양녀를',ko[78])
        self.assertIn('양녀가 되는',ko[79])
        self.assertNotIn('의붓딸',ko[78]+ko[79])


    def test_ch083_immutable_author_text(self):
        source=(DATA.parent/'ch083.zh.txt').read_bytes()
        received=(DATA/'received/ch083/ch083_zh-Hans.md').read_bytes()
        self.assertEqual(len([v for v in received.decode().splitlines()[1:] if v]),32)
        self.assertEqual(len([v for v in build.manuscript('ch083')[1:] if v]),33)
        for phrase in ('我的女儿没了。他的女儿就是我的心肝儿肉。命根子总要跟心肝儿肉在一处。',
                       '回去替我问你妈好', '百日里头就办', '那盏灯不必吹，留着'):
            self.assertIn(phrase,source.decode())

    def test_ch083_continuity_registry(self):
        registry=json.loads((DATA/'continuity.json').read_text())['languages']
        for lang,rules in registry.items():
            title,units,_=edition('ch083',lang)
            text=title+'\n'+'\n'.join(v for _,v in units)
            for rule in rules:
                # A short name can be a substring of the preferred full title.
                check=text.replace(rule['preferred'],'') if rule['retired'] in rule['preferred'] else text
                self.assertNotIn(rule['retired'],check,(lang,rule['identity']))
        preferred={'en':['Grandmother Jia','Sunshine','Lotus Pavilion'],
                   'de':['Blaujuwel','Phönix','Herr Tschong','Frau Tschong',"Ping'er",'Mingyan'],
                   'fr':['Petite Quiète','Cri de Coucou','Brume de Thé','Grande Sœur Phénix'],
                   'es':['Pinger','Anciana Dama','pabellón del Aroma de Loto'],
                   'ko':['희봉','노마님','왕부인','항서전']}
        for lang,names in preferred.items():
            for name in names:self.assertIn(name,'\n'.join(v for _,v in edition('ch083',lang)[1]))
        japanese='\n'.join(v for _,v in edition('ch083','ja')[1])
        self.assertIn('蒲草の円座',japanese);self.assertNotIn('蒲団',japanese)
        german='\n'.join(v for _,v in edition('ch083','de')[1])
        self.assertNotIn('Phönixs',german);self.assertIn('Phönix’ Hand',german)
        for phrase in ('ließ Herrn Tschong','an Herrn Tschong','zu Herrn Tschong','sah Herrn Tschong an',
                       'Herrn Tschong entglitt','Herrn Tschong blieb nichts anderes übrig'):
            self.assertIn(phrase,german)

    def test_ch083_private_message_and_couplet(self):
        phrases={
            'en':"My daughter is gone. Her daughter is my heart's own flesh. The one who is my very life must always be with my heart's own flesh.",
            'de':'Meine Tochter ist tot. Ihre Tochter ist mein Herzblut. Mein Ein und Alles muss stets mit meinem Herzblut vereint sein.',
            'fr':'Ma fille n’est plus. Sa fille est la chair même de mon cœur. L’être qui est toute ma vie doit toujours demeurer auprès de la chair de mon cœur.',
            'es':'Mi hija ha muerto. Su hija es la carne de mi corazón. Quien es mi vida ha de estar siempre junto a la carne de mi corazón',
            'ja':'わたしの娘はもういない。あの子の娘は、わたしの心肝にも等しいいとし子だ。命とも頼む子は、どうあってもその心肝にも等しいいとし子と一緒にいなくてはならない',
            'ko':'내 딸은 세상을 떠났다. 그 애의 딸이 바로 내 심장 같은 살붙이다. 목숨 같은 아이는 언제나 심장 같은 살붙이와 함께 있어야 한다.'}
        for lang,phrase in phrases.items():
            units=edition('ch083',lang)[1]
            self.assertIn(phrase,units[7][1]);self.assertIn(phrase,units[16][1])
            self.assertEqual('\n'.join(v for _,v in units).count(phrase),2)
            page=(build.TARGET/lang/'ch083.html').read_text()
            verse=page.split('data-source-unit="33" class="verse">')[1].split('</p>')[0]
            self.assertEqual(verse.count('<br>'),1)

if __name__=='__main__':unittest.main()
