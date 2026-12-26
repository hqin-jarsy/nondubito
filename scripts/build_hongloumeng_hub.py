#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the Red Chamber project entrance; never rewrite character essays.

The initial --capture-catalog mechanically preserves the old index's links and
titles. Subsequent builds use that checked-in catalog, not generated HTML.
"""
import argparse
import html
import json
import re
from pathlib import Path
from import_fairy_tales import TraditionalConverter

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'essays/literature/hlm'
CATALOG = ROOT / 'data/hongloumeng/characters.json'
EDITIONS = {'zh': ('', 'zh-Hans', '简体中文'), 'en': ('en/', 'en', 'English'), 'zh-hant': ('zh-hant/', 'zh-Hant', '繁體中文')}
ORIGIN = 'https://nondubito.net/essays/literature/hlm/'
FIRST80_UPDATE_ID = 'hongloumeng-first80-reading'
CH087_UPDATE_ID = '2026-11-22-red-chamber-ch087'
CH087_EXPANSION_ID = '2026-11-22-red-chamber-ch087-eight-languages'
CH087_TITLE_ZH = '第八十七回　凤辣子失势尝世冷　痴公子有问立菱洲'
PAPERS = [
 ('人是有情的', 'People Have Qing', '缘起、方法与结论', 'Origins, method and conclusions',
  '为什么接着写，以及哪些依据、推断和创作选择需要分别交代。',
  'Why write beyond chapter eighty? The overview distinguishes textual evidence, interpretation and the author’s creative decisions.'),
 ('前八十回脂批前指审计：采与不采', 'An Audit of Forward References in the Zhiyan Zhai Commentary', '批语与取舍', 'Commentary and choices',
  '批语说了什么，本项目采了什么、没有采什么。记录的是自己的处理，不是替批语裁定真伪。',
  'What do the marginal notes anticipate, and what does this project adopt or leave aside? The audit makes its choices inspectable; it does not certify the notes as true or false.'),
 ('《红楼梦》的成书层累：证据与诸说', 'The Layered Composition of Dream of the Red Chamber', '成书与材料', 'Composition and sources',
  '把文本留下的痕迹、研究者的解释和本项目的联想分开。介绍诸说，不把猜测写成已经查明的成书史。',
  'Traces in the text, scholars’ explanations and this project’s conjectures are kept distinct. Theories of composition are presented without turning them into established history.'),
 ('癸酉本：公开记录、诸说与本项目的采择', 'The Guiyou Version: The Public Record, Theories, and What This Project Adopted', '借鉴与来路', 'Borrowing and provenance',
  '交代借了什么、不取什么。写作素材与历史证据分开；工作假说不是已经考定的版本身世。',
  'What was borrowed, and what was rejected? Creative material is distinguished from historical evidence; a working hypothesis is not an authenticated provenance.')]


def load_readings():
    return [json.loads(p.read_text()) for p in sorted((ROOT/'data/hongloumeng/readings').glob('[0-9][0-9].json'))]


def capture_catalog():
    if CATALOG.exists():
        raise SystemExit('Catalog already exists; refusing to replace it.')
    source = (TARGET / 'index.html').read_text()
    groups = []
    def field(block, cls):
        m = re.search(r'<(?:span|div) class="'+re.escape(cls)+r'(?: [^"]*)?"[^>]*>(.*?)</(?:span|div)>', block, re.S)
        assert m, cls
        return html.unescape(re.sub('<[^>]+>', '', m[1])).strip()
    for anchor, block in re.findall(r'<section class="register-section" id="([^"]+)">(.*?)</section>', source, re.S):
        cards = []
        for href, card in re.findall(r'<a href="([^"]+)" class="essay-card">(.*?)</a>', block, re.S):
            assert (TARGET / href).is_file()
            people={}
            for language in ['zh','en']:
                description=field(card,'essay-card-desc lang-'+language)
                people[language]=description.split(' · ')[0] if ' · ' in description else ''
            cards.append({'url':href, 'zh':field(card,'essay-card-title-zh'), 'en':field(card,'essay-card-title-en'), 'people':people})
        groups.append({'id':anchor,'zh':field(block,'register-name-zh'),'en':field(block,'register-name-en'),'essays':cards})
    assert len(groups) == 10
    CATALOG.parent.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps(groups, ensure_ascii=False, indent=2)+'\n')
    print('Captured', sum(len(g['essays']) for g in groups), 'existing essay links.')


def first80_publication_date():
    """The published ledger, not the presence of private preview files, opts in."""
    ledger = json.loads((ROOT/'data/site-updates.json').read_text())
    return next((item['date'] for item in ledger['updates']
                 if item['id'] == FIRST80_UPDATE_ID), None)


def first80_traditional_published():
    ledger = json.loads((ROOT/'data/site-updates.json').read_text())
    return any(item['id'] == FIRST80_UPDATE_ID and 'zh-hant' in item.get('languages', [])
               for item in ledger['updates'])


def ch087_publication_date():
    ledger = json.loads((ROOT/'data/site-updates.json').read_text())
    entry = next((item for item in ledger['updates'] if item['id'] == CH087_UPDATE_ID), None)
    if entry is None:
        return None
    if set(entry['languages']) != {'zh', 'zh-hant'} or entry['url'] != 'originals/hongloumeng/ch087.html':
        raise ValueError('The chapter 87 release record must describe only the two Chinese editions')
    return entry['date']


def render(*, include_first80=None, first80_date=None, include_traditional=None,
           include_ch087=None, include_first80_translations=True):
    ch087_date = ch087_publication_date() if include_ch087 is not False else None
    if include_ch087 and ch087_date is None:
        raise ValueError('Chapter 87 needs a Chinese publication record')
    include_ch087 = ch087_date is not None
    from hongloumeng_translations import ch087_multilingual, ch088_multilingual, ch089_multilingual, ch090_multilingual
    pub = json.loads((ROOT/'data/originals/hongloumeng/publication.json').read_text())
    has_ch087_translations = include_ch087 and ch087_multilingual(pub)
    if has_ch087_translations:
        ledger = json.loads((ROOT/'data/site-updates.json').read_text())
        expansion = next((item for item in ledger['updates'] if item['id'] == CH087_EXPANSION_ID), None)
        if expansion is None or set(expansion['languages']) != {'zh', 'zh-hant', 'en', 'fr', 'de', 'es', 'ja', 'ko'}:
            raise ValueError('Missing full Chapter 87 multilingual release record')
        ch087_date = max(ch087_date, expansion['date'])
    has_ch088_translations = include_ch087 and ch088_multilingual(pub)
    ch088_date = None
    if has_ch088_translations:
        ledger = json.loads((ROOT/'data/site-updates.json').read_text())
        chapter = pub['chapter_publications']['ch088']
        rows = [i for i in ledger['updates'] if i['url'] == 'originals/hongloumeng/ch088.html']
        if len(rows) != 1 or rows[0]['date'] != chapter['published'] or set(rows[0]['languages']) != {'zh', 'zh-hant', 'en', 'fr', 'de', 'es', 'ja', 'ko'}:
            raise ValueError('Missing full Chapter 88 release record')
        ch088_date = chapter['published']
    has_ch089_translations = has_ch088_translations and ch089_multilingual(pub)
    ch089_date = None
    if has_ch089_translations:
        chapter = pub['chapter_publications']['ch089']
        rows = [i for i in ledger['updates'] if i['url'] == 'originals/hongloumeng/ch089.html']
        if len(rows) != 1 or rows[0]['date'] != chapter['published'] or set(rows[0]['languages']) != {'zh', 'zh-hant', 'en', 'fr', 'de', 'es', 'ja', 'ko'}:
            raise ValueError('Missing full Chapter 89 release record')
        ch089_date = chapter['published']
    has_ch090_translations = has_ch089_translations and ch090_multilingual(pub)
    ch090_date = None
    if has_ch089_translations and 90 in pub['published_chapters']:
        chapter = pub['chapter_publications']['ch090']
        rows = [i for i in ledger['updates'] if i['url'] == 'originals/hongloumeng/ch090.html']
        languages = {'zh', 'zh-hant', 'en', 'fr', 'de', 'es', 'ja', 'ko'} if has_ch090_translations else {'zh'}
        if len(rows) != 1 or rows[0]['date'] != chapter['published'] or set(rows[0]['languages']) != languages:
            raise ValueError('Chapter 90 release ledger must match the published languages')
        ch090_date = chapter['published']
    if include_traditional is None:
        include_traditional = first80_traditional_published()
    if include_first80 is None:
        first80_date = first80_date or first80_publication_date()
        include_first80 = first80_date is not None
    if include_first80 and not first80_date:
        raise ValueError('The first-eighty-chapter entrance needs a publication date')
    groups = json.loads(CATALOG.read_text())
    count = sum(len(g['essays']) for g in groups)
    readings = load_readings()
    converter = TraditionalConverter()
    translations_enabled = include_first80 and include_first80_translations
    from hongloumeng_japanese_availability import japanese_published
    japanese_available = translations_enabled and japanese_published(ROOT)
    from hongloumeng_french_availability import french_published
    french_available = translations_enabled and french_published(ROOT)
    from hongloumeng_german_availability import german_available
    from hongloumeng_spanish_availability import spanish_available
    from hongloumeng_korean_availability import korean_available
    # These routes were already linked in the published hubs by the earlier
    # first-80 rollout. Keep them when regenerating for a continuation chapter.
    extra_first80_links = [(key, label) for key, label, available in (
        ('fr', 'Français', french_available),
        ('de', 'Deutsch', translations_enabled and german_available('index.html', ROOT)),
        ('es', 'Español · 1–80', translations_enabled and spanish_available('ch080.html', ROOT)),
        ('ko', '한국어 · 1–80', translations_enabled and korean_available('ch080.html', ROOT)),
    ) if available]
    pages = {}
    for lang, (directory, code, label) in EDITIONS.items():
        en = lang == 'en'
        up = '../' if directory else ''
        base = '../../../../' if directory else '../../../'
        def text(zh, english):
            value = english if en else zh
            if lang == 'zh-hant':
                value = converter.convert(value).replace('“','「').replace('”','」')
                for a,b in {'余項':'餘項','關系':'關係','里面':'裡面'}.items(): value=value.replace(a,b)
            return value
        def t(zh, english): return html.escape(text(zh,english))
        def a(url, title, attrs=''): return f'<a href="{html.escape(url)}" {attrs}>{title}</a>'
        def legacy(url,title):
            choice = 'en' if en else 'zh'
            return a(up+url+'?lang='+choice,title,f'data-legacy-language="{choice}"')
        title = text('人是有情的——重读《红楼梦》', 'Lives Beyond Their Endings: Returning to Dream of the Red Chamber')
        desc = text('人物回顾、持续更新的散文导读、研究论文与秦汉原创后三十回。先从人物和故事进入，不必先读论文。', 'Character essays, an expanding reader-essay series, research papers and Han Qin’s original thirty-chapter continuation. Begin with people and stories; the papers are optional.')
        first80_navigation = ''
        first80_section = ''
        if include_first80:
            desc = text('《红楼梦》前八十回“大知续写庚辰版”中文正文、人物回顾、散文导读与研究论文；另列秦汉原创续写，目前可读第八十一至八十六回。', 'The first eighty chapters in the Chinese Dazhi Gengchen Continuation Edition, character essays, reader essays and research. Han Qin’s original continuation is listed separately; chapters 81–86 are available.')
            if include_ch087:
                desc = text('《红楼梦》前八十回“大知续写庚辰版”正文、人物回顾、散文导读与研究论文；秦汉原创续写单列，第八十一至八十六回有八语版，第八十七回有简繁中文。',
                            'The first eighty chapters in the Dazhi Gengchen Continuation Edition, character essays, reader essays and research. Han Qin’s separate continuation reaches chapter 87: chapters 81–86 in eight languages and chapter 87 in Chinese.')
            if has_ch087_translations:
                desc = text('《红楼梦》前八十回“大知续写庚辰版”正文、人物回顾、散文导读与研究论文；秦汉原创续写单列，第八十一至八十七回均有八语版。',
                            'The first eighty chapters in the Dazhi Gengchen Continuation Edition, character essays, reader essays and research. Chapters 81–87 of Han Qin’s separate continuation are available in eight languages.')
            if has_ch088_translations:
                desc = text('《红楼梦》前八十回“大知续写庚辰版”正文、人物回顾、散文导读与研究论文；秦汉原创续写单列，第八十一至八十八回均有八语版。',
                            'The first eighty chapters in the Dazhi Gengchen Continuation Edition, character essays, reader essays and research. Chapters 81–88 of Han Qin’s separate continuation are available in eight languages.')
            if has_ch089_translations:
                desc = desc.replace('八十一至八十八', '八十一至八十九').replace('81–88', '81–89')
            if has_ch090_translations:
                desc = desc.replace('八十一至八十九', '八十一至九十').replace('81–89', '81–90')
            elif ch090_date:
                desc = text('《红楼梦》前八十回“大知续写庚辰版”正文、人物回顾、散文导读与研究论文；秦汉原创续写单列，第八十一至八十九回有八语版，第九十回先发布简体中文。',
                            'The first eighty chapters in the Dazhi Gengchen Continuation Edition, character essays, reader essays and research. Han Qin’s separate continuation is available in eight languages through chapter 89. Chapter 90 is available in Simplified Chinese.')
            first80_navigation = a('#first80',t('前八十回正文','The first eighty chapters'))
            first80_section = f'''<section id="first80"><p class="eyebrow">{t('原著阅读 · 前八十回','THE NOVEL · CHAPTERS 1–80')}</p><h2>{t('大知续写庚辰版','Dazhi Gengchen Continuation Edition')}</h2><p>{t('这里阅读的是《红楼梦》前八十回原著正文，由秦汉校正整理；与第八十一回起的秦汉原创续写分开编排。', 'Read the first eighty chapters of Dream of the Red Chamber, edited by Han Qin. This edition of the original novel is separate from Han Qin’s new fiction beginning with chapter 81.')}</p><p class="edition-note">{t('本版目前仅提供简体中文正文；外语翻译尚未发布。繁体与英文专题入口中的下列链接均转至简体中文读页。', 'This reading edition is available in Simplified Chinese only. Translations are not yet published; the links below open the Chinese text.')}</p><div class="featured">{a(base+'classics/hongloumeng/index.html',t('前八十回 · 回目目录','Chapters 1–80 · Chinese contents'))}{a(base+'classics/hongloumeng/ch001.html',t('从第一回开始','Start chapter 1 · Chinese'))}{a(base+'classics/hongloumeng/edition.html',t('版本说明','About the edition'))}</div></section>'''
            if include_traditional:
                old_note = t('本版目前仅提供简体中文正文；外语翻译尚未发布。繁体与英文专题入口中的下列链接均转至简体中文读页。', 'This reading edition is available in Simplified Chinese only. Translations are not yet published; the links below open the Chinese text.')
                new_note = t('本版已有简体与繁体中文正文；外语翻译尚未发布。前八十回原著与第八十一回起的原创续写分别编排。', 'This reading edition is available in Simplified and Traditional Chinese. Foreign-language translations are not yet published. The original chapters 1–80 are separate from Han Qin’s continuation beginning with chapter 81.')
                first80_section = first80_section.replace(old_note, new_note)
                if lang == 'zh-hant':
                    first80_section = first80_section.replace('classics/hongloumeng/', 'classics/hongloumeng/zh-hant/')
                language_links = a(base+'classics/hongloumeng/index.html', '简体中文') + a(base+'classics/hongloumeng/zh-hant/index.html', '繁體中文')
                first80_section = first80_section.replace('</div></section>', language_links+'</div></section>')
        from hongloumeng_english_availability import english_published
        if translations_enabled and english_published(ROOT):
            # Replace only this reader section, never essays or continuation bodies.
            old = t('本版已有简体与繁体中文正文；外语翻译尚未发布。前八十回原著与第八十一回起的原创续写分别编排。', 'This reading edition is available in Simplified and Traditional Chinese. Foreign-language translations are not yet published. The original chapters 1–80 are separate from Han Qin’s continuation beginning with chapter 81.')
            new = t('本版提供简体、繁体中文及独立英文译本。前八十回原著与秦汉原创续写分别编排。', 'Read the original chapters in Simplified Chinese, Traditional Chinese or an independent English translation. Han Qin’s original continuation is presented separately.')
            first80_section = first80_section.replace(old, new)
            first80_section = first80_section.replace('</div></section>', a(base+'classics/hongloumeng/en/index.html', 'English')+'</div></section>')
            if lang == 'en':
                first80_section = first80_section.replace("classics/hongloumeng/index.html", "classics/hongloumeng/en/index.html", 1).replace("classics/hongloumeng/ch001.html", "classics/hongloumeng/en/ch001.html", 1).replace("classics/hongloumeng/edition.html", "classics/hongloumeng/en/edition.html", 1).replace('Chapters 1–80 · Chinese contents', 'Chapters 1–80 · English contents').replace('Start chapter 1 · Chinese', 'Start chapter 1 · English')
        canonical = ORIGIN+directory
        alternatives = ''.join(f'<link rel="alternate" hreflang="{c}" href="{ORIGIN+d}">' for d,c,_ in EDITIONS.values())
        alternatives += f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}">'
        language_links = ''.join(a(up+d+'index.html?lang='+key, name, f'data-edition="{key}" lang="{c}"'+(' aria-current="page"' if key==lang else '')) for key,(d,c,name) in EDITIONS.items())
        if japanese_available:
            note = t('本版提供简体、繁体中文、独立英文译本及日文译本。前八十回原著与秦汉原创续写分别编排。', 'Read in Simplified Chinese, Traditional Chinese, independent English or Japanese translation. Han Qin’s original continuation is presented separately.')
            first80_section = re.sub(r'(<p class="edition-note">).*?(</p>)', lambda m: m[1]+note+m[2], first80_section, count=1, flags=re.S)
            first80_section = first80_section.replace('</div></section>', a(base+'classics/hongloumeng/ja/index.html', '日本語')+'</div></section>')
        if extra_first80_links:
            entries = []
            markers = {'de': 'GERMAN', 'es': 'SPANISH', 'ko': 'KOREAN'}
            for key, novel_label in extra_first80_links:
                url = f'/classics/hongloumeng/{key}/index.html'
                if key in markers:
                    marker = markers[key] + '-ENTRY'
                    entries.append(f'<!-- {marker}:START --><a href="{url}" lang="{key}">{novel_label}</a><!-- {marker}:END -->')
                else:
                    entries.append(f'<a href="{url}">{novel_label}</a>')
            first80_section = first80_section.replace('</div></section>', ''.join(entries)+'</div></section>')
        featured = ''.join(legacy(url,t(zh,english)) for url,zh,english in [
            ('intro.html','从一场酒令开始','Begin with a drinking game'),
            ('z-daiyu.html','走近黛玉','Meet Daiyu'),
            ('gz-baoyu.html','走近宝玉','Meet Baoyu')])
        catalog = []
        for group in groups:
            cards = ''.join('<li>'+legacy(e['url'],('<span class="people">'+t(e['people']['zh'],e['people']['en'])+'</span>' if e['people']['en' if en else 'zh'] else '')+t(e['zh'],e['en']))+'</li>' for e in group['essays'])
            catalog.append(f'<details class="character-group" id="{group["id"]}"><summary>{t(group["zh"],group["en"])} <span>{len(group["essays"])}</span></summary><ul>{cards}</ul></details>')
        papers = []
        reading_cards = ''.join('<a class="reading-card" href="'+i['slug']+'.html"><span class="eyebrow">'+f'{i["number"]:02}'+'</span><h3>'+t(i['zh']['title'],i['en']['title'])+'</h3><p>'+t(i['zh']['deck'],i['en']['deck'])+'</p></a>' for i in readings)
        for i,(zh,english,tag,entag,summary,ensummary) in enumerate(PAPERS):
            url=f'https://self-as-an-end.net/papers/sae-hongloumeng-{i}.html'
            papers.append(f'<article class="paper"><p class="eyebrow">{i:02d} · {t(tag,entag)}</p><h3>{a(url,t(zh,english))}</h3><p>{t(summary,ensummary)}</p></article>')
        continuation_status = t('第八十一至八十六回定稿已发布 · 后续逐回开放','Chapters 81–86 published · Further chapters to follow')
        continuation_copy = t('秦汉原创的第八十一至第一百一十回，共三十回，已经完成，正在逐回打磨与发布。目前可读第八十一至八十六回定稿，提供八语阅读版；第八十七至第一百一十回尚未公开。可以直接读小说，不必先读论文。','Han Qin has completed an original continuation comprising chapters 81–110 and is refining it chapter by chapter. Chapters 81–86 are now available in eight languages, including English. Chapters 87–110 remain unpublished. You can start with the fiction; the papers are optional.')
        continuation_ch087 = ''
        if include_ch087:
            continuation_status = t('第八十一至八十七回定稿已发布 · 后续逐回开放','Chapters 81–87 published · Further chapters to follow')
            continuation_copy = t(
                '秦汉原创的第八十一至第一百一十回，共三十回，已经完成，正在逐回打磨与发布。第八十一至八十六回有八语全文；第八十七回已发布简繁中文，外语译本尚未发布。第八十八至第一百一十回尚未公开。可以直接读小说，不必先读论文。',
                'Han Qin has completed an original continuation comprising chapters 81–110 and is refining it chapter by chapter. Chapters 81–86 are available in eight languages. Chapter 87 is available in Simplified and Traditional Chinese only. Chapters 88–110 remain unpublished. You can start with the fiction; the papers are optional.')
            if has_ch087_translations:
                continuation_copy = t(
                    '秦汉原创的第八十一至第一百一十回，共三十回，已经完成，正在逐回打磨与发布。第八十一至八十七回均有八语全文，第八十八至第一百一十回尚未公开。可以直接读小说，不必先读论文。',
                    'Han Qin has completed an original continuation comprising chapters 81–110 and is refining it chapter by chapter. Chapters 81–87 are available in eight languages. Chapters 88–110 remain unpublished. You can start with the fiction; the papers are optional.')
            chapter_dir = 'zh-hant/' if lang == 'zh-hant' else ('en/' if en and has_ch087_translations else '')
            chapter_lang = 'zh-Hant' if lang == 'zh-hant' else ('en' if en and has_ch087_translations else 'zh-Hans')
            label_ch087 = t(CH087_TITLE_ZH, 'Read chapter 87 · English text' if has_ch087_translations else 'Read chapter 87 · Chinese text')
            continuation_ch087 = a(base+'originals/hongloumeng/'+chapter_dir+'ch087.html',
                                   label_ch087, f'hreflang="{chapter_lang}"')
        if has_ch088_translations:
            continuation_status = t('第八十一至八十八回定稿已发布 · 后续逐回开放', 'Chapters 81–88 published · Further chapters to follow')
            continuation_copy = continuation_copy.replace('第八十一至八十七回', '第八十一至八十八回').replace('第八十八至第一百一十回', '第八十九至第一百一十回').replace('81–87', '81–88').replace('88–110 remain unpublished', '89–110 remain unpublished')
            continuation_ch087 += a(base+'originals/hongloumeng/'+chapter_dir+'ch088.html',
                                     t('第八十八回　明翻旧案夫妻反目　暗结青丝儿女同心', 'Read chapter 88 · English text'), f'hreflang="{chapter_lang}"')
        if has_ch089_translations:
            continuation_status = t('第八十一至八十九回定稿已发布 · 后续逐回开放', 'Chapters 81–89 published · Further chapters to follow')
            continuation_copy = continuation_copy.replace('八十一至八十八', '八十一至八十九').replace('第八十九至第一百一十', '第九十至第一百一十').replace('81–88', '81–89').replace('89–110 remain', '90–110 remain')
            continuation_ch087 += a(base+'originals/hongloumeng/'+chapter_dir+'ch089.html',
                                     t('第八十九回　联新韵湘黛续寒塘　警天伦元春诉幽梦', 'Read chapter 89 · English text'), f'hreflang="{chapter_lang}"')
        if has_ch090_translations:
            continuation_status = t('第八十一至九十回定稿已发布 · 后续逐回开放', 'Chapters 81–90 published in eight languages')
            continuation_copy = continuation_copy.replace('八十一至八十九', '八十一至九十').replace('第九十至第一百一十', '第九十一至第一百一十').replace('81–89', '81–90').replace('90–110 remain', '91–110 remain')
            continuation_ch087 += a(base+'originals/hongloumeng/'+chapter_dir+'ch090.html',
                                     t('第九十回　薛宝钗借词含讽谏　王熙凤知命强英雄', 'Read chapter 90 · English text'), f'hreflang="{chapter_lang}"')
        elif ch090_date:
            continuation_status = t('第八十一至八十九回定稿已发布 · 第九十回先发布简体中文',
                                    'Chapters 81–89 published in eight languages · Chapter 90 in Simplified Chinese')
            continuation_copy = t(
                '秦汉原创的第八十一至第一百一十回，共三十回，正在逐回打磨与发布。第八十一至八十九回有八语全文，第九十回先发布简体中文定稿。第九十一至第一百一十回尚未公开。可以直接读小说，不必先读论文。',
                'Han Qin’s original continuation comprises chapters 81–110. Chapters 81–89 are available in eight languages. Chapter 90 is available in Simplified Chinese only. Chapters 91–110 remain unpublished. You can start with the fiction; the papers are optional.')
            ch090_label = t('第九十回　薛宝钗借词含讽谏　王熙凤知命强英雄', 'Read chapter 90 · Simplified Chinese')
            if lang == 'zh-hant':
                ch090_label += '（簡體中文）'
            continuation_ch087 += a(base+'originals/hongloumeng/ch090.html', ch090_label, 'hreflang="zh-Hans"')
        body = f'''<section class="hero"><p class="eyebrow">NON DUBITO · {t('红楼梦大专题','A RED CHAMBER PROJECT')}</p>
<h1>{t('人是有情的','Lives Beyond Their Endings')}<span class="subtitle">{t('重读《红楼梦》','Returning to Dream of the Red Chamber')}</span></h1><p class="deck">{t('我们记得黛玉的眼泪、宝玉的痴，也记得大观园最后散了。但一个人的遭逢，是否就能说尽这个人？从前八十回出发，重读这些人物，也尝试为他们接着写下去。','We remember Daiyu’s tears, Baoyu’s attachments, and the dispersal of a whole household. But does knowing what happens to someone tell us everything about them? This project begins with the first eighty chapters, returns to their people, and ventures to continue their stories.')}</p></section>
<nav class="jump" aria-label="{t('本页导航','On this page')}">{first80_navigation}{a('#characters',t('红楼人物','The people'))}{a('#readings',t('先读散文','Reader essays'))}{a('#research',t('研究论文 · 选读','Research · optional'))}{a('#continuation',t('八十回以后','Beyond chapter eighty'))}</nav>
<section class="project-intro"><h2>{t('先认识这些人，再接着写','First meet the people. Then continue their stories.')}</h2><p>{t('这个项目从网站上的人物解读开始：逐一回顾书中人的处境、关系和选择。后来，问题从“怎样读他们”走向了“怎样写他们的后来”。人物回顾、散文导读、研究论文与原创的后三十回小说，由这一追问连在一起。读者可以先读散文，再决定是否深入论文；不必先掌握术语，才有资格走进故事。','The character essays on this site were the project’s starting point: a sustained return to the people, relationships and choices in the novel. Reading led to another question—how might their stories continue? Character readings, the expanding reader-essay series, research and Han Qin’s original thirty-chapter continuation belong to one undertaking. Start with the essays and choose whether to follow the papers; no theoretical vocabulary is required first.')}</p></section>
{first80_section}<section id="characters"><p class="eyebrow">01 · {t('人物回顾','CHARACTER ESSAYS')}</p><h2>{t('红楼人物','The People of the Red Chamber')}</h2><p>{t(f'现有 {count} 篇解读，是整个项目最初的铺垫。可以先从一场酒令、一个人物开始，不必按次序通读。',f'These {count} essays laid the groundwork for the project. Start with one scene or one person; there is no required order.')}</p>
<div class="featured">{featured}</div>
<p class="edition-note">{t('人物文章目前提供简体中文与英文；繁体入口中的人物链接暂转简体原文。本次整理保留人物正文。','The character essays are available in Simplified Chinese and English. The Traditional Chinese hub links to the Simplified originals. This entrance update leaves the essays themselves unchanged.')}</p>
<details class="reading-note"><summary>{t('关于目录里的册次与称谓','A note on the registers and labels')}</summary><p>{t('下列分组沿用人物回顾写作时的编排，方便寻找旧文。九册、一百零八人的组合及相应关系解释，是本项目当时采用的阅读方案，不是已经考定的曹雪芹情榜全貌，也不是给人物永久定性。后续论文会说明哪些读法保留、哪些发生了变化；不能把我们的编排反过来当作原作的证据。','The groups below retain the arrangement used when these essays were written, so familiar pieces remain easy to find. The nine-register, 108-person scheme and its relational interpretations are this project’s reading framework—not an authenticated reconstruction of Cao Xueqin’s complete roster, nor permanent verdicts on the characters. Later papers explain where the reading develops or changes; our arrangement is not evidence about the original.')}</p></details>
<h3 class="catalog-title">{t('按原有分组找文章','Browse the original groups')}</h3><div class="catalog">{''.join(catalog)}</div></section>
<section id="readings"><p class="eyebrow">02 · {t('散文导读 · 持续增补','READER ESSAYS · AN EXPANDING SERIES')}</p><h2>{t('从阅读到接着写','From Reading to Continuing the Story')}</h2><p>{t(f'首组 {len(readings)} 篇：先从人物和结局进入，再看批语、成书与借鉴。可以按顺序读，也可以挑一个问题开始。',f'The first {len(readings)} essays begin with people and endings, then explore commentary, composition and borrowing. Read in order or begin with a question.')}</p><p class="edition-note">{t('导读提供简体、繁体与独立英文版，不要求先读论文。涉及前八十回及通行续书的情节；不提前揭开原创后三十回的关键转折和最终归宿。','Each essay has Simplified Chinese, Traditional Chinese and independently written English editions. No paper is required first. These essays discuss the first eighty chapters and the received continuation, but withhold the new fiction’s crucial turns and final destinations.')}</p><div class="reading-grid">{reading_cards}</div></section>
<section id="after-reading"><p class="eyebrow">02B · {t('读完小说之后','AFTER THE NOVEL')}</p><h2>{t('红楼梦研究：写到八十回以后','After Chapter Eighty')}</h2><aside class="spoiler"><strong>{t('含秦汉原创后三十回剧透','Spoilers for Han Qin’s original continuation')}</strong><p>{t('宝钗扎歪了两针。写到这里，能不能再添一句她心里想的是什么？十四篇散文，从一针一线讲到全书怎样收笔。每篇都能翻回小说，也可对读研究论文。','Baochai puts in two crooked stitches. May the narrator tell us what she’s thinking? Fourteen essays on writing the continuation, from the turn of a needle to the ending of the book. Each links to a chapter and a research paper.')}</p></aside><div class="featured">{a(base+'essays/red-chamber-studies/index.html?lang='+lang,t('读十四篇研究散文 →','Read the fourteen essays →'))}</div></section>
<section id="research"><p class="eyebrow">03 · {t('研究论文 · 选读','RESEARCH PAPERS · OPTIONAL')}</p><h2>{t('进一步看依据与取舍','A Closer Look at Evidence and Choices')}</h2><p>{t('人物的后来不只关乎情节怎样接上，也关乎每一次选择凭什么成立。论文把原文、批语、推断和创作取舍分开，让读者能追问，也能不同意。','Continuing a story is more than joining one event to the next. Each choice needs reasons. These papers distinguish the novel’s text, its commentary, interpretive inferences and creative decisions, so readers can question the work—and disagree.')}</p>
<aside class="spoiler"><strong>{t('论文含原创续写剧透','The papers contain spoilers for the new fiction')}</strong><p>{t(f'以下 {len(PAPERS)} 篇为 SAE 网站已发布的论文，含秦汉原创后三十回的重要情节与结局。若想先读小说，可以暂时跳过。上面的散文已能独立阅读，论文只供进一步追问。',f'The {len(PAPERS)} papers below discuss major events and endings in Han Qin’s original continuation. Skip them for now if you would rather encounter the fiction first. The essays above stand on their own; the papers offer an optional deeper path.')}</p></aside>
<div class="papers">{''.join(papers)}</div><p class="edition-note">{t('论文提供中英文本；材料篇目前标为预发布版，会随核查修订。以论文各自页面的版本说明为准。','The papers contain Chinese and English texts. The source studies are currently marked as pre-releases and may change with further checking; consult each paper’s version notice.')}</p></section>
<section id="continuation"><p class="eyebrow">04 · {t('原创小说 · 后三十回','ORIGINAL FICTION · THIRTY NEW CHAPTERS')}</p>
<h2>{t('八十回以后','Beyond Chapter Eighty')}</h2><p class="status">{continuation_status}</p>
<p>{continuation_copy}</p>
<div class="featured">{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch081.html',t('读第八十一回：痴公子讨情遣旧婢　花袭人含泪别芳群','Read chapter 81 · English text'))}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch082.html',t('读第八十二回：贾宝玉佯捧万章篇　林黛玉梦承椿庭笔','Read chapter 82 · English text'))}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch083.html',t('读第八十三回：史太君含笑嘱心肝　静琥珀一语传遗命','Read chapter 83 · English text'))}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch084.html',t('读第八十四回：昧心人偏办昧心事　鸳鸯女终全鸳鸯誓','Read chapter 84 · English text'))}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch085.html',t('读第八十五回：敏探春扬帆赴南溟　慧惜春剪发拒西宁','Read chapter 85 · English text'))}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'ch086.html',t('读第八十六回：懦迎春命断中山狼　执邢氏查账翻旧恶','Read chapter 86 · English text'))}{continuation_ch087}{a(base+'originals/hongloumeng/'+('zh-hant/' if lang=='zh-hant' else 'en/' if lang=='en' else '')+'index.html',t('原创后三十回 · 回目','Original continuation · Chapter list'))}</div>
<p>{t('这三十回是秦汉的原创小说，不是曹雪芹的佚稿，也不是对已有续书的整理。“诠释性复原”说的是这次创作的方法：以前八十回及相关材料为依据，把一种读法写成故事；并不声称恢复了曹雪芹原稿。','These thirty chapters are original fiction by Han Qin, not a recovered manuscript by Cao Xueqin or an edited compilation of existing continuations. “Interpretive reconstruction” describes the creative method: developing a reading of the first eighty chapters and related materials into a story. It is not a claim to have recovered the lost original.')}</p>
</section>'''
        schema={'@context':'https://schema.org','@type':'CollectionPage','name':title,'description':desc,'url':canonical,'inLanguage':code,'dateModified':max(first80_date if include_first80 else '2026-11-08', '2026-11-14', ch087_date or '', ch088_date or '', ch089_date or '', ch090_date or ''),'isPartOf':{'@type':'WebSite','name':'Non Dubito','url':'https://nondubito.net/'}}
        pages[TARGET/directory/'index.html']=f'''<!doctype html>
<html lang="{code}" data-lang="{lang}" data-editions="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — Non Dubito</title><meta name="description" content="{html.escape(desc)}"><meta name="author" content="Han Qin">
<link rel="canonical" href="{canonical}">{alternatives}<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{up}hongloumeng-hub.css?v=20261003"><script defer src="{up}hongloumeng-hub.js?v=20261003"></script>
<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><a class="skip" href="#main">{t('跳到正文','Skip to content')}</a>
<header class="site-header"><a class="brand" href="{base}index.html?lang={lang}">Non <span>Dubito</span></a><nav aria-label="{t('网站导航','Site navigation')}">{a(base+'essays/literature/index.html?lang='+lang,t('文学','Literature'))}{a(base+'library.html?lang='+lang,t('书库','Library'))}{a(base+'search.html?lang='+lang,t('搜索','Search'))}</nav><details class="language-menu"><summary>{label} <span aria-hidden="true">⌄</span></summary><nav aria-label="{t('阅读语言','Reading language')}">{language_links}</nav></details></header>
<main id="main">{body}</main><footer>{a(base+'essays/literature/index.html?lang='+lang,t('回到文学频道','Back to literature'))}<p>Non Dubito · {t('秦汉','Han Qin')}</p></footer>
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token":"1c920752456e42b5b5469641245a07c2"}}'></script></body></html>\n'''
    converter.close()
    # Only the six-reader-guide access block is localized, not this whole hub.
    from build_hongloumeng_guide_expansions import DATA, primary_hub
    if DATA.is_file():
        pages={p:primary_hub(s,p.parent.name if p.parent.name in ('en','zh-hant') else 'zh') for p,s in pages.items()}
    if pub.get('edition_revision') in ('r57','r58') and include_ch087 and include_first80_translations:
        from hongloumeng_r57_hub import hub
        modified = max(pub['edition_revision_date'], '2026-12-26')  # After Chapter Eighty
        for path, content in pages.items():
            language = path.parent.name if path.parent.name in ('en','zh-hant') else 'zh'
            content = hub(content,language,pub['edition_revision'])
            content = re.sub(r'("dateModified": )"\d{4}-\d{2}-\d{2}"',lambda m:m[1]+f'"{modified}"',content,count=1)
            pages[path] = content
    return pages


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--capture-catalog',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if args.capture_catalog:
        capture_catalog()
    stale=[]
    for path,content in render().items():
        if args.check:
            if not path.exists() or path.read_text()!=content: stale.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
    if stale: raise SystemExit('Stale: '+', '.join(stale))
    print('OK: three Red Chamber project entrances; character articles untouched.')


if __name__=='__main__': main()
