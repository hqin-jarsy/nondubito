#!/usr/bin/env python3
"""Publish the author's immutable final manuscript, with a separate script edition."""
import argparse
import hashlib
import html
import json
from pathlib import Path
from import_fairy_tales import TraditionalConverter
from web_analytics import tracked_html
from hongloumeng_translations import FOREIGN, ch087_multilingual, ch088_multilingual, ch089_multilingual, ch090_multilingual, render_foreign

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'originals/hongloumeng'
DATE = '2026-10-07'
CHAPTERS = {
    'ch081': {'sha256': '98d3f261938ccd922d081d6770f7f7422ee22d5ca396ac902e54d82f25da6ac6',
              'published': '2026-10-05', 'modified': '2026-11-24', 'number': '第八十一回',
              'verse': ('忘不了灯前替我缝衣袖，', '才叫声好姐姐，忽又住了口。')},
    'ch082': {'sha256': 'd866a270ecc72c4e592077b94ebc8bb2b585885a94c946e0bfada44bc2c696f1',
              'published': DATE, 'modified': '2026-11-24', 'number': '第八十二回',
              'verse': ('淡粉新妆，藕丝衫子迎风软。晚凉初转，相约莲塘玩。',
                        '一棹轻舟，影共莲花乱。回头晚，藕花深浅，只载闲愁返。')},
    'ch083': {'sha256': '9dc8ccfa7635836253bdc9a4f48ed2c8394187253e3aee58c7432cb682f042d7',
              'published': '2026-10-24', 'modified': '2026-11-24', 'number': '第八十三回',
              'verse': ('慈云一去群芳冷　寿烛才残满院昏',
                        '慈云一去群芳冷　寿烛才残满院昏')},
    'ch084': {'sha256': '85315f8f780a03508bb3cb713e9493e3b0367658b6f4787e9cbfcde99ad8743f',
              'published': '2026-11-03', 'modified': '2026-11-24', 'number': '第八十四回'},
    'ch085': {'sha256': 'fc5d39f5a61090558b191142cbaf8324f73e8c6cfc41dd56c2e070103ebdd251',
              'published': '2026-11-08', 'modified': '2026-11-24', 'number': '第八十五回',
              'verse_units': [[21, 24], [26, 29], [43, 44], [51, 52], [56, 57], [61, 62], [65, 66], [103, 120]]},
    'ch086': {'sha256': '1b492c1eeda3f84f00bd7e33c1a5f4a41761c8f238bd02d50c1fe3c74c201feb',
              'published': '2026-11-14', 'modified': '2026-11-24', 'number': '第八十六回',
              'verse_units': [[87, 88]]},
    'ch087': {'sha256': '00da7a7593b913a5c02f578967e1dac05bd36dab771f33c2706498a2d2b33b6e',
              'published': '2026-11-22', 'modified': '2026-11-22', 'number': '第八十七回'},
    'ch088': {'sha256': '4b00f0ddf514fdb93afc14a94987375882db5e50cc81cbc0ecc8c0fe243021ff',
              'published': '2026-11-24', 'modified': '2026-11-24', 'number': '第八十八回',
              'verse_units': [[65, 68]]},
    'ch089': {'sha256': 'ebcaccef6ae35840135e716ba65f7aa0114354bac48f66b29a21f78cf1283021',
              'published': '2026-11-27', 'modified': '2026-11-27', 'number': '第八十九回'},
    'ch090': {'sha256': '56b7aa662cb50b368804054d7afe93b021deb6a27282c6f4c2524d5395b9c67a',
              'published': '2026-12-03', 'modified': '2026-12-03', 'number': '第九十回',
              'verse_units': [[54, 55]]},
}


def manuscript(stem):
    raw = (ROOT / f'data/originals/hongloumeng/{stem}.zh.txt').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CHAPTERS[stem]['sha256'], 'Final manuscript changed: obtain author approval first.'
    lines = raw.decode().splitlines()
    # Suppress Markdown-only markers, but preserve all approved prose and spacing.
    if lines[0].startswith('# '):
        lines[0] = lines[0][2:]
    if lines[-1] == '---':
        lines.pop()
        if lines[-1] == '':
            lines.pop()
    # Approved small orthographic correction; keep received manuscript bytes intact.
    if stem == 'ch085':
        lines = [line.replace('爪洼', '爪哇') for line in lines]
    return lines
ORIGIN = 'https://nondubito.net/originals/hongloumeng/'
EDITIONS = {'zh': ('', 'zh-Hans', '简体中文'), 'zh-hant': ('zh-hant/', 'zh-Hant', '繁體中文'),
            **{lang:(lang+'/',lang,ui[0]) for lang,ui in FOREIGN.items()}}


def page_editions(filename):
    if filename == 'index.html':
        return EDITIONS
    info = PUBLICATION['chapter_publications'].get(Path(filename).stem, {})
    available = info.get('languages', [code for _, code, _ in EDITIONS.values()])
    return {key: value for key, value in EDITIONS.items() if value[1] in available}


PUBLICATION = json.loads((ROOT / 'data/originals/hongloumeng/publication.json').read_text())


def language_menu(lang, filename):
    up = '' if lang == 'zh' else '../'
    links = ''.join(f'<a href="{up+d+filename}" lang="{code}"'+(' aria-current="page"' if key==lang else '')+f'>{label}</a>' for key,(d,code,label) in page_editions(filename).items())
    return f'<details class="language-menu"><summary>{EDITIONS[lang][2]} <span aria-hidden="true">⌄</span></summary><nav class="languages" aria-label="Languages">{links}</nav></details>'


@tracked_html
def render():
    if PUBLICATION.get('edition_revision') == 'r58':
        from build_hongloumeng_r58 import render_release
        return render_release()
    if PUBLICATION.get('edition_revision') == 'r57':
        from build_hongloumeng_r57 import render_release
        return render_release(preview=False)
    return render_legacy()


def render_legacy():
    """Render archived pre-r57 editions for reproducibility checks."""
    manuscripts = {stem: manuscript(stem) for stem in CHAPTERS}
    released_088 = ch088_multilingual(PUBLICATION)
    released_089 = ch089_multilingual(PUBLICATION)
    released_090 = ch090_multilingual(PUBLICATION)
    fixed_traditional = {}
    for key, ready in (('ch088', released_088), ('ch089', released_089), ('ch090', released_090)):
        if not ready:
            continue
        r = PUBLICATION["chapter_sources"][key]
        raw_hant = (ROOT / "data/originals/hongloumeng" / r["traditional_source"]).read_bytes()
        assert hashlib.sha256(raw_hant).hexdigest() == r["traditional_sha256"]
        hant = raw_hant.decode().splitlines()
        hant[0] = hant[0].removeprefix("# ")
        assert [bool(x) for x in hant] == [bool(x) for x in manuscripts[key]]
        fixed_traditional[key] = hant
    converter = TraditionalConverter()
    pages = {}
    has_ch087_translations = ch087_multilingual(PUBLICATION)
    summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至八十六回有八语阅读版，第八十七回先发布简繁中文定稿。第八十八至第一百一十回尚未公开。'
    if has_ch087_translations:
        summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至八十七回有八语阅读版。第八十八至第一百一十回尚未公开。'
    if released_088:
        summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至八十八回有八语阅读版。第八十九至第一百一十回尚未公开。'
    if released_089:
        summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至八十九回有八语阅读版。第九十至第一百一十回尚未公开。'
    try:
        for lang, (directory, code, label) in EDITIONS.items():
            if lang in FOREIGN:
                continue
            def t(value):
                if not directory:
                    return value
                value = converter.convert(value)
                # Context-sensitive script choices, never changes to the author's wording.
                choices = {'幾上':'几上', '束發':'束髮', '鉸發':'鉸髮', '口佔':'口占', '米面':'米麵', '那只':'那隻', '兩只':'兩隻', '只字':'隻字', '剪發':'剪髮', '城東二十裡':'城東二十里', '一乾人':'一干人', '對不准針眼':'對不準針眼', '我系了送給':'我繫了送給'}
                if stem == 'ch081':
                    choices.update({'我系了這幾年了':'我繫了這幾年了', '鄰捨':'鄰舍'})
                if stem == 'ch082':
                    choices.update({'腰系青絲':'腰繫青絲', '系一條淡':'繫一條淡', '帕子松了':'帕子鬆了', '拿不准':'拿不準', '作得准':'作得準', '參須':'參鬚'})
                if stem == 'ch083':
                    choices.update({'閤眼':'合眼', '閤家':'合家', '閤府':'合府', '那捲書':'那卷書',
                                    '茶飯一髮':'茶飯一發', '只托你傳':'只託你傳', '方松開':'方鬆開',
                                    '紙扎':'紙紮', '能省的划去':'能省的劃去', '兩只手':'兩隻手',
                                    '人數估准':'人數估準', '托了熟人':'託了熟人', '桌幾裡頭':'桌几裡頭',
                                    '余下的銀封':'餘下的銀封', '准信':'準信'})
                if stem == 'ch084':
                    choices.update({'准信':'準信', '准話':'準話', '系了一條暗':'繫了一條暗',
                                    '沒精打採':'沒精打采', '卷了包':'捲了包', '一乾婆子':'一干婆子',
                                    '沈了':'沉了', '只余幾件':'只餘幾件', '混唚':'混吣',
                                    '輓著個纂兒':'挽著個纂兒', '經折裡':'經摺裡'})
                if stem == 'ch085':
                    choices.update({'剪發':'剪髮', '帶發修行':'帶髮修行', '鬥篷':'斗篷',
                                    '三千裡':'三千里', '萬裡':'萬里', '輓天河':'挽天河',
                                    '系上':'繫上', '又松了':'又鬆了', '又松開':'又鬆開',
                                    '靠窗幾上':'靠窗几上', '小幾上':'小几上', '是只小船':'是隻小船',
                                    '那只舊花匣':'那隻舊花匣', '兩只竹篩':'兩隻竹篩',
                                    '說明瞭':'說明了', '新制的糕':'新製的糕', '卷著一半':'捲著一半',
                                    '風卷著':'風捲著', '我托了':'我託了', '沈':'沉'})
                if stem == 'ch086':
                    choices.update({'插進發內':'插進髮內', '那只':'那隻', '兩只鞋':'兩隻鞋',
                                    '托人':'託人', '紙扎':'紙紮', '沈在':'沉在',
                                    '余下':'餘下', '查明瞭':'查明了', '綠玉鬥':'綠玉斗',
                                    '准折':'準折'})
                if stem == 'ch087':
                    choices.update({'沈在外頭':'沉在外頭', '沈甸甸':'沉甸甸', '查明瞭':'查明了',
                                    '不乾奴才':'不干奴才', '鞓帶上系':'鞓帶上繫', '帶上系著':'帶上繫著',
                                    '枯菱葉卷到':'枯菱葉捲到', '只余一點':'只餘一點',
                                    '幾只封了口':'幾隻封了口', '艷服':'豔服'})
                for before, after in choices.items():
                    value = value.replace(before, after)
                return value
            def e(value):
                return html.escape(t(value))
            base = '../../../' if directory else '../../'
            up = '../' if directory else ''
            hub = base + 'essays/literature/hlm/' + directory + 'index.html'
            keys = [key for key in CHAPTERS if lang in page_editions(key + '.html')]
            has_ch090 = 'ch090' in keys
            collection_summary = summary
            if released_090:
                collection_summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至九十回有八语阅读版。第九十一至第一百一十回尚未公开。'
            elif has_ch090:
                collection_summary = '后三十回已完成，正在逐回打磨与发布。目前第八十一至八十九回有八语阅读版，第九十回先发布简体中文定稿。第九十一至第一百一十回尚未公开。'
            elif released_089 and 'ch090' in CHAPTERS:
                collection_summary = summary.replace('第九十至第一百一十回尚未公开。', '第九十回已发布简体中文，繁体版尚未发布。第九十一至第一百一十回尚未公开。')
            for filename in ('index.html', *(key+'.html' for key in keys)):
                story = filename != 'index.html'
                stem = Path(filename).stem
                lines = manuscripts[stem] if story else []
                published = CHAPTERS[stem]['published'] if story else '2026-10-05'
                title = lines[0] if story else '红楼梦·后三十回'
                canonical = ORIGIN + directory + (filename if story else '')
                if stem in fixed_traditional and lang == 'zh-hant':
                    lines = fixed_traditional[stem]
                    title = lines[0]
                title_markup = html.escape(title) if stem in fixed_traditional and lang == "zh-hant" else e(title)
                description = '秦汉原创《红楼梦》续写，第八十一至第一百一十回。第八十一至八十六回有八语阅读版，第八十七回有简繁中文定稿；不是曹雪芹佚稿。'
                if has_ch087_translations and (not story or stem == 'ch087'):
                    description = '秦汉原创《红楼梦》续写，第八十一至第一百一十回。第八十一至八十七回有八语阅读版；不是曹雪芹佚稿。'
                if released_088 and (not story or stem == 'ch088'):
                    description = '秦汉原创《红楼梦》续写，第八十一至第一百一十回。第八十一至八十八回有八语阅读版；不是曹雪芹佚稿。'
                if released_089 and (not story or stem == 'ch089'):
                    description = '秦汉原创《红楼梦》续写，第八十一至第一百一十回。第八十一至八十九回有八语阅读版；不是曹雪芹佚稿。'
                if released_090 and not story:
                    description = description.replace('八十一至八十九', '八十一至九十')
                if stem == 'ch090':
                    description = '秦汉原创《红楼梦》续写第九十回：薛宝钗借词含讽谏，王熙凤知命强英雄。简体中文定稿。'
                    if released_090 and lang == 'zh-hant':
                        description = description.replace('简体中文定稿', '繁体中文阅读版')
                elif not story and has_ch090 and not released_090:
                    description = description.replace('；不是曹雪芹佚稿。', '，第九十回有简体中文定稿；不是曹雪芹佚稿。')
                alternatives = ''.join(f'<link rel="alternate" hreflang="{c}" href="{ORIGIN+d+(filename if story else "")}">' for d,c,_ in page_editions(filename).values())
                alternatives += f'<link rel="alternate" hreflang="x-default" href="{ORIGIN+(filename if story else "")}">'
                languages = language_menu(lang, filename)
                schema = {'@context':'https://schema.org','@type':'Chapter' if story else 'CollectionPage','name':title if stem in fixed_traditional and lang == 'zh-hant' else t(title),'url':canonical,'inLanguage':code,'author':{'@type':'Person','name':'Han Qin (秦汉)'},'datePublished':published,'dateModified':CHAPTERS[stem].get('modified', CHAPTERS[stem]['published']) if story else max(CHAPTERS[k].get('modified', CHAPTERS[k]['published']) for k in keys)}
                if story:
                    schema['isPartOf'] = {'@type':'CreativeWork','name':t('红楼梦·后三十回'),'url':ORIGIN+directory}
                    schema['position'] = int(stem[2:])
                    paragraphs = []
                    verse = CHAPTERS[stem].get('verse')
                    verse_start, verse_end = verse if verse else (None, None)
                    if verse:
                        assert lines.count(verse_start) == lines.count(verse_end) == 1
                    unit = 0
                    ranges = CHAPTERS[stem].get('verse_units', [])
                    for number, line in enumerate(lines[1:], 2):
                        if not line: continue
                        unit += 1
                        if line == verse_start or any(unit == start for start, _ in ranges): paragraphs.append('<div class="verse">')
                        text = html.escape(line) if stem in fixed_traditional and lang == "zh-hant" else e(line)
                        if stem == 'ch083' and line == verse_end:
                            text = text.replace('　', '　<br>', 1)
                        paragraphs.append(f'<p data-source-line="{number}">{text}</p>')
                        if line == verse_end or any(unit == end for _, end in ranges): paragraphs.append('</div>')
                    position = keys.index(stem)
                    previous = (f'<a href="{keys[position-1]}.html">{e("← " + CHAPTERS[keys[position-1]]["number"])}</a>' if position else f'<a rel="prev" href="/classics/hongloumeng/{directory}ch080.html">{e("← 前八十回 · 第80回")}</a>')
                    following = (f'<a href="{keys[position+1]}.html">{e(CHAPTERS[keys[position+1]]["number"] + " →")}</a>' if position+1 < len(keys) else f'<span>{e("第九十一回 · 待发布" if has_ch090 else "第九十回 · 待发布" if released_089 else "第八十九回 · 待发布" if released_088 else "第八十八回 · 待发布")}</span>')
                    if stem == 'ch089' and lang == 'zh-hant' and 'ch090' in CHAPTERS and not released_090:
                        following = '<a href="../ch090.html" hreflang="zh-Hans">第九十回 · 簡體中文 →</a>'
                    title_parts = title.split('　')
                    chapter_escape = html.escape if stem in fixed_traditional and lang == "zh-hant" else e
                    heading = ''.join(f'<span class="{"chapter-number" if i==0 else "chapter-couplet"}">{chapter_escape(part)}'+('　' if i<len(title_parts)-1 else '')+'</span>' for i,part in enumerate(title_parts))
                    content = f'<article><header class="chapter-head"><p class="eyebrow">{e("秦汉原创 · 红楼梦后三十回")}</p><h1>{heading}</h1><p class="edition-note">{e("定稿原文" if not directory else "定稿繁体阅读版")} · <time datetime="{published}">{published}</time></p><p class="authorship">{e("本篇是秦汉的原创续写，不是曹雪芹佚稿。")}</p></header><div class="novel-text">'+ '\n'.join(paragraphs) +f'</div></article><nav class="chapter-nav" aria-label="{e("章节导航")}">{previous}<a href="index.html">{e("返回回目")}</a>{following}</nav>'
                else:
                    schema['hasPart'] = [{'@type': 'Chapter', 'name': fixed_traditional[key][0] if lang == 'zh-hant' and key in fixed_traditional else t(manuscripts[key][0]),
                                          'url': ORIGIN+directory+key+'.html'} for key in keys]
                    cards = ''.join(f'<a class="chapter-card" href="{key}.html"><span>{html.escape(fixed_traditional[key][0]) if lang == "zh-hant" and key in fixed_traditional else e(manuscripts[key][0])}</span><small>{e("定稿 · 阅读正文 →")}</small></a>' for key in keys)
                    content = f'''<header class="collection-head"><p class="eyebrow">{e('秦汉原创 · 第八十一至第一百一十回')}</p><h1>{e(title)}</h1><p class="deck">{e('从八十回以后，接着写这些人的故事。')}</p></header>
<section class="introduction"><h2>{e('关于这部续写')}</h2><p>{e(collection_summary)}</p><p>{e('这三十回是秦汉的原创小说，不是曹雪芹的佚稿，也不是对已有续书的整理；不声称恢复了曹雪芹原稿。')}</p><p>{e('可以直接开始读小说。若想了解写作背后的阅读与研究，可另访红楼梦专题；其中的论文含后续情节与结局，请按自己的阅读顺序选择。')}</p></section>
<section class="contents"><h2>{e('已发布回目')}</h2>{cards}<p class="edition-note">{e('后续回目将在定稿发布后加入。')}</p></section>'''
                pages[TARGET/directory/filename] = f'''<!DOCTYPE html>
<html lang="{code}" data-lang="{lang}" data-editions="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title_markup} — Non Dubito</title><meta name="description" content="{e(description)}"><meta name="author" content="Han Qin (秦汉)"><link rel="canonical" href="{canonical}">{alternatives}<meta property="og:type" content="{'article' if story else 'website'}"><meta property="og:title" content="{title_markup}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="Non Dubito"><meta name="twitter:card" content="summary"><link rel="icon" href="{base}favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{up}novel.css?v=20261020"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><a class="skip" href="#main">{e('跳到正文')}</a><header class="site-header"><a class="brand" href="{base}index.html">Non <span>Dubito</span></a><nav aria-label="{e('网站导航')}"><a href="{base}originals/index.html">{e('原创作品')}</a><a href="{hub}">{e('红楼梦专题')}</a><a href="{base}library.html">{e('书库')}</a></nav>{languages}</header><main id="main">{content}</main><footer><a href="{hub}">{e('返回红楼梦专题')}</a><p>© 2026 {e('秦汉')} · Non Dubito</p></footer></body></html>
'''
    finally:
        converter.close()
    pages.update(render_foreign(EDITIONS, language_menu, ORIGIN, TARGET))
    return pages


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    pages = render()
    for path, content in pages.items():
        if args.check:
            assert path.exists() and path.read_text() == content, str(path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
    print(f'{len(pages)} original-fiction pages verified' if args.check else f'Built {len(pages)} original-fiction pages')
