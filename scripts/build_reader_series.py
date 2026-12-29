#!/usr/bin/env python3
"""Render reviewed reader essays, with three complete reading modes.

Only series listed in data/reader-series.json are published. Manuscript drafts
and proposed future series do not enter the public navigation automatically.
"""
from __future__ import annotations
import argparse
import html
import json
import re
from urllib.parse import urlsplit

from build_language_writing import ROOT, loc, page, prose
from build_long_consensus import ConsensusTraditionalConverter
from reader_supplements import parent_backlink, render_parent_extensions


class ReaderTraditionalConverter(ConsensusTraditionalConverter):
    def convert(self,text):
        result = super().convert(text)
        for old,new in (('啓','啟'),('面館','麵館'),('一碗面','一碗麵'),('下遊人','下游人'),
                        ('上遊資源','上游資源'),('下周','下週'),('上周','上週'),('松一點','鬆一點'),
                        ('幹脆','乾脆'),('咸麵包','鹹麵包'),('看得准','看得準'),('看准','看準'),
                        ('說不准','說不準'),('划了一句','劃了一句'),('燒制','燒製'),('界面','介面'),
                        ('面怎麼醒','麵怎麼醒'),('系好','繫好'),('划線','劃線'),('拿不准','拿不準'),
                        ('瞄准','瞄準'),('判准','判準'),('幾周','幾週'),('會系的鞋','會繫的鞋'),
                        ('土太松','土太鬆'),('樁腳松','樁腳鬆'),('松土','鬆土'),('這周','這週'),
                        ('余下','餘下'),('輓救','挽救'),('准入','準入'),
                        ('四周無薪','四週無薪'),('共識會松','共識會鬆'),('松懈','鬆懈'),
                        ('划完','劃完'),('划範圍','劃範圍'),('被系住','被繫住'),
                        ('弗裡德曼','弗里德曼'),('塔拉裡塔','塔拉里塔'),
                        ('划定','劃定'),('覈算','核算'),('控製','控制'),('系住','繫住'),
                        ('准不准','準不準'),('量得准','量得準'),('量得很准','量得很準'),
                        ('校准','校準'),('鋼制','鋼製'),('划明','劃明'),('划窄','劃窄'),
                        ('划在','劃在'),('答復','答覆'),('咨詢','諮詢'),
                        ('不願意乾，','不願意幹，'),('雇人辦事','僱人辦事'),('雇人的帳','僱人的帳'),
                        ('發明瞭','發明了'),('髮布者','發佈者'),('划出','劃出'),
                        ('注明','註明'),('標注','標註'),('心智慧力','心智能力')):
            result = result.replace(old,new)
        return result


def multilingual(slug):
    return (ROOT/f"data/{slug}/multilingual/profile.json").is_file()


def connect_languages(text,slug,page_slug):
    if multilingual(slug):
        from full_series_languages import upgrade_primary
        return upgrade_primary(text,slug,page_slug)
    return text


def registry():
    path = ROOT/'data/reader-series.json'
    return json.loads(path.read_text())['series'] if path.exists() else []


def load_items(series):
    items = []
    for n in range(1, series['count']+1):
        item = json.loads((ROOT/f'data/{series["slug"]}/ep{n:02d}.json').read_text())
        assert item['id'] == n and item['slug'] == f'ep{n:02d}'
        if series.get('source_kind') == 'case-records':
            validate_case_records(series, item)
        else:
            assert item['source_url'].startswith('https://self-as-an-end.net/papers/')
            assert item['source_url'].endswith('.html')
        for lang in ('en','zh'):
            assert item[f'title_{lang}'].strip() and item[f'deck_{lang}'].strip()
            body = item[f'body_{lang}']
            assert len(body) >= 18
            assert all(isinstance(p,str) and p.strip() and '<' not in p for p in body)
            assert sum(p.startswith('## ') for p in body) <= 3
            text = '\n'.join(body)
            count = len(re.findall(r'[\u3400-\u9fff]',text)) if lang == 'zh' else len(text.split())
            assert count >= (1800 if lang == 'zh' else 1000), (series['slug'],n,lang,count)
            assert not re.search(r'\b\d{2}DD\b|\b[FTVH]\d+\b|ψ|ρ',text)
            if lang == 'en':
                assert not re.search(r'[\u3400-\u9fff]',text)
        review = item['review']
        assert review['status'] == 'approved'
        assert review['source_read_complete'] and review['zh_en_read_complete']
        assert review['traditional_review_complete']
        assert re.fullmatch(r'[a-f0-9]{64}',item['editorial']['source_sha256'])
        items.append(item)
    return items


def validate_case_records(series, item):
    """Historical essays cite their actual records, never a proxy SAE paper."""
    refs = item['references']
    assert [r['id'] for r in refs] == list(range(1, len(refs) + 1))
    assert item['source_url'] == refs[0]['url']
    for ref in refs:
        parts = urlsplit(ref['url'])
        assert parts.scheme == 'https' and parts.hostname in series['record_hosts']
        assert all(ref[k].strip() for k in ('zh', 'en', 'scope_zh', 'scope_en'))
        assert re.fullmatch(r'[a-f0-9]{64}', ref['sha256'])
    for lang in ('zh', 'hant', 'en'):
        used = {int(n) for n in re.findall(r'\[(\d+)\]', '\n'.join(item['body_' + lang]))}
        assert used == {r['id'] for r in refs}, (item['slug'], lang, used)
    assert item['review']['primary_records_reviewed']
    assert item['guides'], 'A historical reading must connect to a readable theory essay'


def case_prose(body, refs):
    text = prose(body)
    urls = {r['id']: r['url'] for r in refs}
    return re.sub(r'\[(\d+)\]', lambda m:
        '<sup class="case-cite"><a href="' + html.escape(urls[int(m[1])], quote=True) +
        '" aria-label="Source ' + m[1] + '">[' + m[1] + ']</a></sup>', text)


def case_guide(item, conv):
    out = loc('A distinction to follow further', '把这个区别再看清楚', conv, 'h2')
    for path, zh, en, note_zh, note_en in item['guides']:
        assert (ROOT/path).is_file()
        out += '<p><a href="../../' + html.escape(path, quote=True) + '">' + loc(en, zh, conv) + '</a></p>'
        out += loc(note_en, note_zh, conv, 'p')
    return '<aside class="lw-related case-theory-guide">' + out + '</aside>'


def breadcrumb(s,conv,article=False):
    out = f'<nav class="lw-crumb" aria-label="Breadcrumb"><a href="../sae/index.html#{s["shelf"]}">{loc("SAE & Philosophy","SAE 与哲学",conv)}</a>'
    if s.get('parent'):
        out += '<span aria-hidden="true">/</span>'+parent_backlink(s,conv)
    if article:
        out += '<span aria-hidden="true">/</span><a href="index.html">'+loc(s['en'],s['zh'],conv)+'</a>'
    return out+'</nav>'


def red_chamber_link(chapter=None):
    base = 'essays/literature/hlm'
    filename = 'index.html'
    labels = ('Dream of the Red Chamber', '红楼梦专题', '紅樓夢專題')
    if chapter is not None:
        assert isinstance(chapter,int) and 1 <= chapter <= 110
        base = ('classics' if chapter <= 80 else 'originals') + '/hongloumeng'
        filename = f'ch{chapter:03}.html'
        labels = (f'Read Chapter {chapter} →', f'回看小说第 {chapter} 回 →', f'回看小說第 {chapter} 回 →')
    links = []
    for mode,directory,label in zip(('en','zh','hant'),('en/','','zh-hant/'),labels):
        path = f'{base}/{directory}{filename}'
        assert (ROOT/path).is_file(), path
        query = '?lang=zh' if mode == 'zh' and chapter is None else ''
        links.append(f'<a class="lang-{mode}" href="../../{path}{query}">{label}</a>')
    return ''.join(links)


def related(s,conv):
    links = []
    for target in s.get('related',[]):
        path,zh,en = target
        assert (ROOT/path).is_file() or any(
            path == f'essays/{other["slug"]}/index.html' for other in registry()
        ), f'Unpublished related target: {path}'
        if path == 'essays/literature/hlm/index.html':
            links.append(red_chamber_link())
        else:
            links.append(f'<a href="../../{path}">{loc(en,zh,conv)}</a>')
    links.append('<a href="../sae/index.html">'+loc('SAE reading map','SAE 阅读地图',conv)+'</a>')
    return '<aside class="lw-related">'+loc('Keep exploring','继续读',conv,'h2')+''.join(links)+'</aside>'


def reading_note(s,conv,item=None):
    # An ongoing case collection has different records and time cutoffs for
    # each group. Preserve the earlier articles' notes when the landing grows.
    note_source = item or {}
    note = loc(note_source.get('note_en',s['note_en']),note_source.get('note_zh',s['note_zh']),conv,'p')
    if s.get('source_kind') == 'case-records':
        if item:
            note += '<ol class="case-records">' + ''.join(
                '<li id="record-' + str(r['id']) + '"><a href="' +
                html.escape(r['url'], quote=True) + '">' + loc(r['en'], r['zh'], conv) +
                '</a>' + loc(r['scope_en'], r['scope_zh'], conv, 'p') + '</li>'
                for r in item['references']) + '</ol>'
        return '<details class="lw-sources"><summary>' + loc(
            'Records & reading note', '史料与阅读说明', conv) + '</summary>' + note + '</details>'
    if item:
        note += f'<p><a href="{html.escape(item["source_url"],quote=True)}">'+loc('Read the source paper ↗','阅读原论文 ↗',conv)+'</a></p>'
        if 'red_chamber_chapter' in item:
            note += '<p>'+red_chamber_link(item['red_chamber_chapter'])+'</p>'
        for ref in item.get('references',[]):
            assert ref['url'].startswith('https://')
            note += f'<p><a href="{html.escape(ref["url"],quote=True)}">'+loc(ref['en'],ref['zh'],conv)+' ↗</a></p>'
    return '<details class="lw-sources"><summary>'+loc('Source & reading note','原论文与阅读说明',conv)+'</summary>'+note+'</details>'


def landing(s,items,conv):
    editions_en = 'eight languages' if multilingual(s['slug']) else 'English, Simplified & Traditional Chinese'
    editions_zh = '八种语言' if multilingual(s['slug']) else '英文、简体中文与繁体中文'
    cards = ''.join(f'<a class="lw-card" href="{i["slug"]}.html"><p class="lw-kicker">{i["id"]:02d}</p>{loc(i["title_en"],i["title_zh"],conv,"h2")}{loc(i["deck_en"],i["deck_zh"],conv,"p")}{loc("Read essay →","阅读全文 →",conv,"span","lw-read")}</a>' for i in items)
    shelves = '<section class="lw-grid">'+cards+'</section>'
    if s.get('reading_groups'):
        groups = s['reading_groups']
        assert [n for group in groups for n in group['episodes']] == list(range(1,len(items)+1)), 'Reading groups must cover every essay once, in order'
        assert len({g['id'] for g in groups}) == len(groups)
        shelves = '<nav class="sae-jump" aria-label="Reading sections">'+''.join('<a href="#'+html.escape(g['id'],quote=True)+'">'+loc(g['en'],g['zh'],conv)+'</a>' for g in groups)+'</nav>'
        for g in groups:
            local = ''.join(f'<a class="lw-card" href="{i["slug"]}.html"><p class="lw-kicker">{i["id"]:02d}</p>{loc(i["title_en"],i["title_zh"],conv,"h3")}{loc(i["deck_en"],i["deck_zh"],conv,"p")}{loc("Read essay","阅读全文",conv,"span","lw-read")}</a>' for i in items if i['id'] in g['episodes'])
            shelves += '<section class="sae-group" id="'+html.escape(g['id'],quote=True)+'"><div class="sae-group-head">'+loc(g['en'],g['zh'],conv,'h2')+loc(g['deck_en'],g['deck_zh'],conv,'p')+'</div><div class="lw-grid">'+local+'</div></section>'
        # Reuse the established card typography without changing other series.
        shelves = '<style>.sae-group .lw-card h3{font-size:1.4rem;font-weight:400;line-height:1.6;margin-bottom:.9rem}.sae-group .lw-card:hover h3{color:var(--green)}</style>'+shelves
    content = '<main class="lw-wrap">'+breadcrumb(s,conv)+'<section class="lw-hero"><p class="lw-kicker">Non Dubito · SAE</p>'+loc(s['en'],s['zh'],conv,'h1')+loc(s['deck_en'],s['deck_zh'],conv,'p','lw-deck lw-search-deck')+loc(f'{s["count"]} complete {"essay" if s["count"] == 1 else "essays"} · {editions_en}',f'{s["count"]} 篇完整散文 · {editions_zh}',conv,'p','lw-meta')+'</section><aside class="lw-opening">'+loc(s['opening_en'],s['opening_zh'],conv,'p')+'<a href="ep01.html">'+loc('Begin here →','从第一篇开始 →',conv)+'</a></aside>'+shelves+reading_note(s,conv)+related(s,conv)+'</main>'
    path = f'essays/{s["slug"]}/index.html'
    result = connect_languages(page(content,s['en'],s['deck_en'],path,conv,publication_date=s['date']),s['slug'],'index')
    # Rebuild registered extensions after the primary language switcher.
    return render_parent_extensions(result,path,series=registry(),item_loader=load_items,converter=conv)


def article(s,item,items,conv):
    is_case = s.get('source_kind') == 'case-records'
    if is_case and 'published' in item:
        s = dict(s, date=item['published'])
    render_prose = (lambda body: case_prose(body, item['references'])) if is_case else prose
    bodies = ''.join(f'<div class="essay-body lw-prose lang-{lang}" lang="{native}">{render_prose(item["body_hant"] if lang=="hant" else item["body_"+lang])}</div>' for lang,native in (('en','en'),('zh','zh-Hans'),('hant','zh-Hant')))
    if is_case:
        bodies += case_guide(item, conv)
    neighbors = []
    for offset,en,zh in ((-1,'Previous essay','上一篇'),(1,'Next essay','下一篇')):
        n = item['id']-1+offset
        if 0 <= n < len(items):
            other = items[n]
            neighbors.append(f'<a href="{other["slug"]}.html">'+loc(en,zh,conv,'small')+loc(other['title_en'],other['title_zh'],conv)+'</a>')
        else:
            neighbors.append('<a href="index.html">'+loc('All essays','全部篇目',conv,'small')+loc(s['en'],s['zh'],conv)+'</a>')
    content = '<main class="lw-wrap">'+breadcrumb(s,conv,True)+'<article class="lw-article"><div class="lw-head"><p class="lw-kicker">'+loc(s['en'],s['zh'],conv)+f' · {item["id"]:02d}</p>'+loc(item['title_en'],item['title_zh'],conv,'h1')+loc(item['deck_en'],item['deck_zh'],conv,'p','lw-deck lw-search-deck')+f'<p class="lw-meta">Han Qin · <time datetime="{s["date"]}">{s["date"]}</time></p></div>'+bodies+reading_note(s,conv,item)+'<nav class="lw-series-nav" aria-label="Series navigation">'+''.join(neighbors)+'</nav>'+related(s,conv)+'</article></main>'
    result = page(content,item['title_en'],item['deck_en'],f'essays/{s["slug"]}/{item["slug"]}.html',conv,item['source_url'],(f'https://nondubito.net/essays/{s["slug"]}/',s['en']),publication_date=s['date'])
    if is_case:
        schema_match = re.search(r'<script type="application/ld\+json">(.*?)</script>', result, re.S)
        schema = json.loads(schema_match[1])
        schema['citation'] = [r['url'] for r in item['references']]
        result = result[:schema_match.start(1)] + json.dumps(schema, ensure_ascii=False).replace('</', '<\\/') + result[schema_match.end(1):]
    return connect_languages(result,s['slug'],item['slug'])


def standalone_article(s,item,conv):
    bodies = ''.join(
        f'<div class="essay-body lw-prose lang-{lang}" lang="{native}">{prose(item["body_"+lang])}</div>'
        for lang,native in (('en','en'),('zh','zh-Hans'),('hant','zh-Hant'))
    )
    content = (
        '<main class="lw-wrap">'+breadcrumb(s,conv)+'<article class="lw-article"><div class="lw-head">'
        +loc('Non Dubito · Standalone essay','Non Dubito · 独立专论',conv,'p','lw-kicker')
        +loc(item['title_en'],item['title_zh'],conv,'h1')+loc(item['deck_en'],item['deck_zh'],conv,'p','lw-deck lw-search-deck')
        +f'<p class="lw-meta">Han Qin · <time datetime="{s["date"]}">{s["date"]}</time></p></div>'
        +bodies+reading_note(s,conv,item)+related(s,conv)+'</article></main>'
    )
    return connect_languages(page(content,item['title_en'],item['deck_en'],f'essays/{s["slug"]}/index.html',conv,
                item['source_url'],('https://nondubito.net/essays/sae/','SAE Reader Essays'),
                publication_date=s['date']),s['slug'],'index')


def library_card(s,conv):
    # Match the series' reviewed Traditional typography even when the older
    # navigation builder supplies its own converter. Other cards stay untouched.
    own = ReaderTraditionalConverter()
    try:return _library_card(s,own)
    finally:own.close()


def _library_card(s,conv):
    def t(en,zh,tag='span',css=''):
        return loc(en,zh,conv,tag,css).replace('lang-zh','lang-zh cl-zh').replace('lang-hant','lang-zh cl-hant')
    label_en = '8 languages' if multilingual(s['slug']) else 'EN / 简 / 繁'
    label_zh = '八语' if multilingual(s['slug']) else '英 / 简 / 繁'
    standalone = s.get('standalone_article',False)
    count_en = 'Standalone essay' if standalone else f'{s["count"]} {"essay" if s["count"] == 1 else "essays"}'
    count_zh = '独立专论' if standalone else f'{s["count"]} 篇'
    action = ('Read essay →','阅读专论 →') if standalone else ('Read series →','阅读系列 →')
    return f'<a href="essays/{s["slug"]}/index.html" class="series-card"><span class="series-card-count">'+t(f'{count_en} · {label_en}',f'{count_zh} · {label_zh}')+'</span><div class="series-card-title-zh cl-zh">'+html.escape(s['zh'])+'</div><div class="series-card-title-zh cl-hant">'+html.escape(conv.convert(s['zh']))+'</div><div class="series-card-title-en">'+html.escape(s['en'])+'</div>'+t(s['deck_en'],s['deck_zh'],'p','series-card-desc')+t(*action,'span','series-card-arrow')+'</a>'


def render(slug=None):
    conv = ReaderTraditionalConverter()
    try:
        pages = {}
        for s in registry():
            if slug and s['slug'] != slug:
                continue
            items = load_items(s)
            target = ROOT/f'essays/{s["slug"]}/index.html'
            if s.get('standalone_article'):
                assert len(items) == 1 and not s.get('parent')
                pages[target] = standalone_article(s,items[0],conv)
            else:
                pages[target] = landing(s,items,conv)
                pages.update({ROOT/f'essays/{s["slug"]}/{i["slug"]}.html':article(s,i,items,conv) for i in items})
        if slug:
            assert pages,f'Unregistered series: {slug}'
        return pages
    finally:
        conv.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series',nargs='?')
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    pages = render(args.series)
    for path,text in pages.items():
        if args.check:
            assert path.read_text() == text,f'Stale page: {path}'
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(text)
    print(('Checked' if args.check else 'Wrote')+f' {len(pages)} reviewed reader pages · three complete editions')


if __name__ == '__main__':
    main()
