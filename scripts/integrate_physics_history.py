#!/usr/bin/env python3
"""Publish navigation and discovery entries for the reviewed physics-history series."""
from pathlib import Path
from html import escape
import json,re,time
import build_physics_history as p
import build_search_index as search
import build_home_updates as home
import build_sitemap as sitemap
import build_naver_ko_feeds as naver
from seo_index_scope import should_noindex_relpath, is_naver_ko_relpath
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as xml_escape

ROOT=p.ROOT
UI=p.UI
def e(t): return escape(t,quote=True)

def insert_once(path, marker, addition):
    text=path.read_text()
    if addition in text:return
    assert text.count(marker)==1,(path,marker)
    path.write_text(text.replace(marker,addition+marker,1))

def add_nav():
    zh=UI['zh-Hans']; zh_h=UI['zh-Hant']; en=UI['en']
    path=ROOT/'library.html'
    text=path.read_text()
    if 'essays/physics-history/' not in text:
        text=text.replace('十一个不同的场域','十二个不同的场域',1).replace('人工智能史与古人类史','人工智能史、古人类史与物理史',1)
        text=text.replace('across eleven fields','across twelve fields',1).replace('artificial intelligence, and human evolution.','artificial intelligence, human evolution, and the history of physics.',1)
        marker='    <a href="essays/hominins/index.html"'
        assert text.count(marker)==1
        card=f'''    <a href="essays/physics-history/index.html" data-edition-zh="essays/physics-history/index.html" data-edition-en="essays/physics-history/en/index.html" data-edition-zh-hant="essays/physics-history/zh-hant/index.html" class="series-card">
      <span class="series-card-count"><span class="lang-en">40 essays · Eight languages</span><span class="lang-zh cl-zh">40篇 · 八语全文</span><span class="lang-zh cl-hant">40篇 · 八語全文</span></span>
      <div class="series-card-title-zh cl-zh">凿构周期律 · 物理系列</div><div class="series-card-title-zh cl-hant">鑿構週期律 · 物理系列</div>
      <div class="series-card-title-en">{e(en['title'])}</div>
      <p class="series-card-desc-zh lang-zh cl-zh">{e(zh['intro'])}</p>
      <p class="series-card-desc-zh lang-zh cl-hant">{e(zh_h['intro'])}</p>
      <p class="series-card-desc-en lang-en">{e(en['intro'])}</p>
      <span class="series-card-arrow lang-en">Read series</span><span class="series-card-arrow lang-zh cl-zh">阅读系列</span><span class="series-card-arrow lang-zh cl-hant">閱讀系列</span>
    </a>
'''
        path.write_text(text.replace(marker,card+marker,1))
    shelf='<a class="shelf-link" href="essays/physics-history/en/index.html" data-edition-zh="essays/physics-history/index.html" data-edition-en="essays/physics-history/en/index.html" data-edition-zh-hant="essays/physics-history/zh-hant/index.html">'
    for lang,suffix in [('en','en'),('zh-Hans','zh'),('zh-Hant','hant')]:
        u=UI[lang]
        shelf+=f'<span class="shelf-label lang-{suffix}">{e(u["series"])}</span><h3 class="lang-{suffix}">{e(u["title"])}</h3><p class="lang-{suffix}">{e(u["status"])}</p>'
    shelf+='<span class="shelf-arrow">→</span></a>\n'
    insert_once(ROOT/'explore.html','<a class="shelf-link" href="essays/hominins/en/index.html"',shelf)
    for lang in ('ja','ko','de','fr','es'):
        u=UI[lang]
        card=f'<section class="essays-section" style="padding:2rem 0"><a href="../physics-history/{lang}/index.html" class="essay-card" style="display:block;text-decoration:none;border-left:3px solid var(--gold);padding:2rem"><div style="font-size:.8rem;color:var(--green-light)">{e(u["series"])}</div><h3>{e(u["title"])}</h3><p>{e(u["intro"])}</p><p>{e(u["status"])}</p></a></section>\n'
        insert_once(ROOT/f'essays/{lang}/index.html',f'<section class="essays-section" style="padding:2rem 0"><a href="../hominins/{lang}/index.html"',card)
def add_ledger():
    path=ROOT/'data/site-updates.json'; d=json.loads(path.read_text())
    uid=f'{p.DATE}-physics-history-eight-languages'
    title={'en':'A History of Physics: 40 essays in eight languages','zh':'凿构周期律 · 物理系列：40篇八语全文','zh-hant':'鑿構週期律 · 物理系列：40篇八語全文'}
    summary={lang:UI[l]['intro'] for lang,l in [('en','en'),('zh','zh-Hans'),('zh-hant','zh-Hant')]}
    if not any(u['id']==uid for u in d['updates']):
        d['updates'].insert(0,{'id':uid,'date':p.DATE,'kind':'new','domain':'history','series_key':'essays/physics-history','url':'essays/physics-history/index.html','languages':['zh','zh-hant','en','de','fr','es','ja','ko'],'title':title,'summary':summary})
        assert all(a['date']>=b['date'] for a,b in zip(d['updates'],d['updates'][1:]))
        path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    card=f'<section class="updates-section"><div class="latest-inner"><section class="updates-day" aria-labelledby="date-physics-history"><header class="updates-date"><h2 id="date-physics-history"><time datetime="{p.DATE}">{p.DATE}</time></h2></header><div class="updates-grid"><article class="update-card" data-update-id="{uid}"><div class="update-meta"><span class="update-kind"><span class="lang-en">New series</span><span class="lang-zh">新系列</span><span class="lang-hant">新系列</span></span><span>简 · 繁 · EN · DE · FR · ES · 日本語 · 한국어</span></div>'
    for l,s,folder,label in [('en','en','en/','Read series'),('zh','zh','','阅读系列'),('zh-hant','hant','zh-hant/','閱讀系列')]:
        card+=f'<h3 class="lang-{s}">{e(title[l])}</h3><p class="lang-{s}">{e(summary[l])}</p><a class="update-link lang-{s}" href="essays/physics-history/{folder}index.html">{label} →</a>'
    card+='</article></div></section></div></section>'
    path=ROOT/'latest.html'; text=path.read_text()
    if uid not in text:
        marker=re.search(r'<!-- CASE EXTENSION BECOMING ONESELF LATEST START -->',text)
        assert marker and text.count(marker[0])==1
        path.write_text(text.replace(marker[0],f'<!-- PHYSICS HISTORY LATEST START -->{card}<!-- PHYSICS HISTORY LATEST END -->\n'+marker[0],1))
    path=ROOT/'index.html'; path.write_text(home.render_home(path.read_text()))
def read_json_retry(path):
    for attempt in range(4):
        try:
            return json.loads(path.read_text())
        except TimeoutError:
            if attempt==3: raise
            time.sleep(1+attempt)

def refresh_search():
    paths=[p.destination(l,n) for l in p.LANGS for n in (None,*p.ARTICLES)]
    paths+= [ROOT/'library.html']+[ROOT/f'essays/{l}/index.html' for l in ('de','fr','es','ja','ko')]
    scope={str(q.relative_to(ROOT)) for q in paths}
    prev=search.collect_pages
    try:
        search.collect_pages=lambda:sorted(paths)
        _,fresh=search.build()
    finally:
        search.collect_pages=prev
    manifest=read_json_retry(search.OUTPUT); added=set(); outputs={}; delta=0
    for lang,replacements in fresh.items():
        path=search.CHUNKS_DIR/f'{lang.lower()}.json'; chunk=read_json_retry(path)
        existing={r['u'] for r in chunk['records']}
        added.update(r['u'] for r in replacements if r['u'] not in existing and r['u'].startswith('essays/physics-history/'))
        by_url={r['u']:r for r in replacements}
        chunk['records']=[by_url.pop(r['u'],r) if r['u'] in scope else r for r in chunk['records']]
        chunk['records'].extend(by_url.values())
        if replacements:outputs[path]=search.serialized(chunk)
        delta+=len(chunk['records'])-manifest['languages'][lang]['count']
        manifest['languages'][lang]['count']=len(chunk['records'])
    assert delta in (0,328),delta
    manifest['record_count']+=delta
    for path,content in outputs.items():path.write_text(content)
    search.OUTPUT.write_text(search.serialized(manifest))
    print(f"Scoped search added {delta} new page records.",flush=True)
def refresh_sitemaps():
    # The existing global sitemap is incrementally curated. Keep its order and
    # recorded dates for other publications; append only this release.
    path=ROOT/'sitemap.xml'
    source=path.read_text(); recorded=sitemap.parse_recorded_dates(source)
    add=[]
    for lang in p.LANGS:
        for ep in (None,*p.ARTICLES):
            q=p.destination(lang,ep)
            if should_noindex_relpath(q,ROOT): continue
            url=sitemap.parse_page(q).canonical
            assert url==p.canonical_url(q)
            if url not in recorded: add.append((url,p.DATE))
    for name in ('index.html','library.html','explore.html','latest.html','essays/ja/index.html'):
        u=sitemap.parse_page(ROOT/name).canonical
        if u in recorded:
            pattern=rf'(<loc>{re.escape(xml_escape(u))}</loc>\s*<lastmod>)[^<]+(</lastmod>)'
            source,count=re.subn(pattern,lambda m:m[1]+p.DATE+m[2],source);assert count==1
    assert len(add) in (0,164),len(add)
    snippet=''.join(f'  <url>\n    <loc>{xml_escape(u)}</loc>\n    <lastmod>{d}</lastmod>\n  </url>\n' for u,d in sorted(add))
    assert source.count('</urlset>')==1
    path.write_text(source.replace('</urlset>',snippet+'</urlset>'))
    # Existing Korean feed is kept as a separate, bot-scoped discovery surface.
    ko=ROOT/'sitemap-ko.xml'; prev=naver.parse_sitemap_dates(ko.read_text())
    for ep in (None,*p.ARTICLES):
        q=p.destination('ko',ep); assert is_naver_ko_relpath(q,ROOT)
        meta=naver.parse_ko_page(q); assert meta.canonical==p.canonical_url(q)
        assert 'noindex' in meta.googlebot and 'index' in meta.yeti and 'noindex' not in meta.robots
        prev[meta.canonical]=p.DATE
    if 'https://nondubito.net/essays/ko/' in prev:prev['https://nondubito.net/essays/ko/']=p.DATE
    entries=sorted(prev.items(),key=lambda item:(item[0]!='https://nondubito.net/essays/ko/',item[0]))
    ko.write_text(naver.format_sitemap_xml(entries))
    # Only parse the URLs the RSS ranking can select; avoid materializing
    # thousands of unrelated Korean pages just to create a 50-item feed.
    priority={u:i for i,u in enumerate(naver.PRIORITY_URLS)}
    def rank(item):
        u,d=item
        inv=''.join(str(9-int(c)) if c.isdigit() else c for c in d)
        mid=int(bool(re.search(r'/ch(?:00[2-9]|0[1-7][0-9]|08[02-9]|09\d|1\d\d)\.html$',u)))
        return (0 if u in priority else 1,f'{priority[u]:04d}' if u in priority else inv,mid,u)
    metas={};candidates=[];valid_count=0
    for u,d in sorted(entries,key=rank):
        q=naver.local_target(u)
        assert q and q.is_file(),u
        meta=naver.parse_ko_page(q);metas[u]=meta;candidates.append((u,d))
        if meta.title and naver.HANGUL_RE.search(meta.title+' '+meta.description):valid_count+=1
        if valid_count>=naver.RSS_MAX_ITEMS:break
    (ROOT/'rss-ko.xml').write_text(naver.format_rss_xml(naver.select_rss_items(candidates,metas)))
    print(f'Global sitemap added {len(add)} records; Korean sitemap has {len(entries)} URLs.')
if __name__=='__main__':
    add_nav();add_ledger();refresh_search();refresh_sitemaps()
