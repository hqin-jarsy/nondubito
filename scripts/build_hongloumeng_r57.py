"""Render the r57 continuation from the exact edition payload and preserved site chrome."""
import html
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT_DIR=Path(__file__).resolve().parents[1]
DATA=ROOT_DIR/'data/originals/hongloumeng/r57'
ORIGIN='https://nondubito.net'
ROOT='/originals/hongloumeng/'
LANG={
 'zh':('zh-Hans','简体中文','红楼梦·后三十回','回目目录','秦汉原创续写','本篇是秦汉的原创续写，不是曹雪芹佚稿。'),
 'zh-hant':('zh-Hant','繁體中文','紅樓夢·後三十回','回目目錄','秦漢原創續寫','本篇是秦漢的原創續寫，不是曹雪芹佚稿。'),
 'en':('en','English','Dream of the Red Chamber: Thirty New Chapters','Chapters','Original fiction','Original continuation by Han Qin, not a recovered manuscript by Cao Xueqin.'),
 'de':('de','Deutsch','Der Traum der Roten Kammer: Dreißig neue Kapitel','Kapitelübersicht','Originalerzählung','Eine eigenständige Fortsetzung von Han Qin, kein wiederentdecktes Manuskript von Cao Xueqin.'),
 'fr':('fr','Français','Le Rêve dans le pavillon rouge : trente nouveaux récits','Table des récits','Fiction originale','Une suite originale de Han Qin, et non un manuscrit retrouvé de Cao Xueqin.'),
 'es':('es','Español','Sueño en el pabellón rojo: treinta nuevos capítulos','Índice de capítulos','Ficción original','Continuación original de Han Qin, no un manuscrito recuperado de Cao Xueqin.'),
 'ja':('ja','日本語','紅楼夢・新たな三十回','回目一覧','創作作品','秦漢による創作続篇です。曹雪芹の佚稿ではありません。'),
 'ko':('ko','한국어','홍루몽: 새로 쓴 서른 회','회차 목록','창작 소설','진한(秦漢)이 창작한 속편이며, 조설근의 잃어버린 원고가 아닙니다.'),
}
H=html.escape
def subdir(l):return '' if l=='zh' else l+'/'
def path(l,c=None):return ROOT+subdir(l)+(f'ch{c:03}.html' if c else '')
def href(l,d,c=None):
 base='../' if l!='zh' else ''
 return base+subdir(d)+(f'ch{c:03}.html' if c else 'index.html')
def split_title(record,l):
 if l=='zh': return record['raw_author_heading'].removeprefix('# ').split('　')
 return record['locale_proofs'][l]['heading_parts']
def heading(parts):
 return ''.join(f'<span class="{("chapter-number" if i==0 else "chapter-couplet")}">{H(t)}</span>' for i,t in enumerate(parts))
def nav(l,c,last):
 cap=LANG[l][3]
 left= f'<a rel="prev" href="ch{c-1:03}.html">← {c-1}</a>' if c>81 else f'<a rel="prev" href="{ORIGIN}/classics/hongloumeng/{subdir(l)}ch080.html">← 80</a>'
 right=f'<a rel="next" href="ch{c+1:03}.html">{c+1} →</a>' if c<last else ''
 return f'<nav class="chapter-nav" aria-label="{H(cap)}">{left}<a href="index.html">{H(cap)}</a>{right}</nav>'
def frame(l,c,title,body,description,schema):
 code,label,collection,cap,tag,notice=LANG[l]
 canonical=ORIGIN+path(l,c)
 alt=''.join(f'<link rel="alternate" hreflang="{key[0]}" href="{ORIGIN+path(k,c)}">' for k,key in LANG.items())
 alt+=f'<link rel="alternate" hreflang="x-default" href="{ORIGIN+path("zh",c)}">'
 langs=''.join(f'<a href="{href(l,k,c)}" lang="{v[0]}"'+(' aria-current="page"' if k==l else '')+f'>{H(v[1])}</a>' for k,v in LANG.items())
 schema.update({'@context':'https://schema.org','@type':'Chapter' if c else 'CollectionPage','name':title,'author':{'@type':'Person','name':'Han Qin (秦汉)'},'inLanguage':code,'url':canonical})
 parsed=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')
 prefix='../' if l!='zh' else ''
 return f'<!doctype html><html lang="{code}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="description" content="{H(description)}"><title>{H(title)} — Non Dubito</title><link rel="canonical" href="{canonical}">{alt}<script type="application/ld+json">{parsed}</script><link rel="stylesheet" href="{prefix}novel.css"></head><body><header class="site-header"><a class="brand" href="index.html">Non <span>Dubito</span></a><span>r57 · Editorial proof</span><details class="language-menu"><summary>{H(label)} ⌄</summary><nav class="languages">{langs}</nav></details></header><main id="main">{body}</main><footer>© Han Qin (秦汉)</footer></body></html>'
def render_proof(l,c,recs,last):
 code,label,collection,cap,tag,notice=LANG[l]
 if c is None:
  cards=''.join(f'<a class="chapter-card" href="ch{n:03}.html"><span>{H(" · ".join(split_title(recs[f"ch{n:03}"],l)))}</span></a>' for n in range(81,last+1))
  body=f'<header class="collection-head"><p class="eyebrow">{H(tag)} · 81–{last}</p><h1>{H(collection)}</h1><p class="authorship">{H(notice)}</p></header><section class="contents"><h2>{H(cap)}</h2>{cards}</section>'
  return frame(l,None,collection,body,notice,{'hasPart':[{'@type':'Chapter','name':' · '.join(split_title(recs[f'ch{n:03}'],l)),'url':ORIGIN+path(l,n)} for n in range(81,last+1)]})
 r=recs[f'ch{c:03}'];parts=split_title(r,l);title=' · '.join(parts)
 layout=r['layout']
 verses={n for a,b in layout.get('verse',[]) for n in range(a,b+1)}
 heads=set(layout.get('headings',[]))
 note=layout.get('authorNote')
 fragments=[]
 author=[]
 units=r['numbered_source'] if l=='zh' else r['locale_proofs'][l]['numbered_html']
 for n,s in units.items():
  i=int(n)
  if l=='zh':
   opts=r.get('approved_display_spelling_overrides',{})
   for a,b in opts.items():s=s.replace(a,b)
   s='<p>'+H(s)+'</p>'
  if i in heads and re.fullmatch(r'<p>[^<>]*</p>',s):s='<h3>'+s[3:-4]+'</h3>'
  if i in verses: style=' class="verse"'
  elif i in heads:style=' class="piece-title"'
  else:style=''
  x=f'<div data-source-unit="{i}"{style}>{s}</div>'
  if note and note[0]<=i<=note[1]:author.append(x)
  else:fragments.append(x)
 extra='<aside class="novel-text author-colophon">'+''.join(author)+'</aside>' if author else ''
 if c==81 and l=='es':
  extra+='<aside class="translation-notes" aria-label="Nota de traducción"><p>Nota 1. La frase china, <em>Hua qi xi ren</em>, contiene el apellido Hua («flor») y el nombre Xiren.</p></aside>'
 body=f'<article><header class="chapter-head"><p class="eyebrow">Han Qin · {H(collection)}</p><h1>{heading(parts)}</h1><p class="authorship">{H(notice)}</p></header><div class="novel-text">{"".join(fragments)}</div>{extra}</article>'+nav(l,c,last)
 schema={'position':c,'isPartOf':{'@type':'CreativeWork','name':collection,'url':ORIGIN+path(l)}}
 public=r.get('original_site_metadata_by_locale',{}).get(l)
 if public:
  assert public['url']==ORIGIN+path(l,c),(l,c)
  schema['datePublished']=public['datePublished']
  schema['dateModified']=public['dateModified']
 if l not in ('zh','zh-hant'):
  schema['translationOfWork']={'@type':'Chapter','url':ORIGIN+path('zh',c),'inLanguage':'zh-Hans'}
 return frame(l,c,title,body,notice,schema)

from html import escape

def replace_one(src,pattern,replacement,flags=re.S):
    new,n=re.subn(pattern,lambda m:replacement,src,count=1,flags=flags)
    if n!=1: raise ValueError(f'Expected a baseline component for {pattern}')
    return new

def render_page(l,c,records,last,release_date,shells,preview):
    base_name='index.html' if c is None else 'ch090.html'
    new_name='index.html' if c is None else f'ch{c:03d}.html'
    base=shells[l][base_name]
    proof=render_proof(l,c,records,last)
    if new_name!=base_name:
        base=base.replace(base_name,new_name)
    main=re.search(r'<main id="main">(.*?)</main>',proof,re.S)[1]
    schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',proof,re.S)[1])
    legacy=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',base,re.S)[1])
    schema.setdefault('datePublished',legacy.get('datePublished',release_date) if c is None else release_date)
    schema['dateModified']=max(schema.get('dateModified',release_date),release_date)
    headline=escape(schema['name'],quote=True)
    body_desc=escape(LANG[l][5],quote=True)
    base=replace_one(base,r'<main id="main">.*?</main>',f'<main id="main">{main}</main>')
    base=replace_one(base,r'<title>.*?</title>',f'<title>{headline} — Non Dubito</title>')
    base=replace_one(base,r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{body_desc}">')
    base=replace_one(base,r'<meta property="og:title" content="[^"]*">',f'<meta property="og:title" content="{headline}">')
    base=replace_one(base,r'<meta property="og:description" content="[^"]*">',f'<meta property="og:description" content="{body_desc}">')
    payload=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')
    base=replace_one(base,r'<script type="application/ld\+json">.*?</script>',f'<script type="application/ld+json">{payload}</script>')
    if preview: base=re.sub(r'<!-- Cloudflare Web Analytics -->.*?<!-- End Cloudflare Web Analytics -->','',base,flags=re.S)
    if preview: base=replace_one(base,r'<head>', '<head><meta name="robots" content="noindex,nofollow">')
    canonical=re.search(r'<link rel="canonical" href="([^"]+)"',base)[1]
    assert canonical==schema['url'],(l,c,canonical,schema['url'])
    assert base.count('rel="alternate"')==9
    assert base.count('class="chapter-couplet"')==(2 if c else 0)
    assert not re.search(r'rel="next"[^>]*ch111',base)
    assert ('noindex,nofollow' in base)==preview
    return base


def render_release(preview=True):
    manifest=json.loads((DATA/'manifest.json').read_text())
    payload=(DATA/'chapters.json').read_bytes()
    template=(DATA/'templates.json').read_bytes()
    source=(DATA/'r57-author-master.md').read_bytes()
    assert manifest['revision']=='r57' and manifest['range']==[81,110]
    assert manifest['author_sha256']==sha256(source).hexdigest()
    assert manifest['chapters_sha256']==sha256(payload).hexdigest()
    assert manifest['templates_sha256']==sha256(template).hexdigest()
    if not preview and manifest['publication_state']!='ready':
        raise ValueError('Editorial signoff is required; r57 is preview-only.')
    records=json.loads(payload);shells=json.loads(template)
    assert list(records)==[f'ch{c:03}' for c in range(81,111)]
    assert all(set(d['locale_proofs'])==set(LANG)-{'zh'} for d in records.values())
    result={}
    for l in LANG:
        for c in (None,*range(81,111)):
            filename=f'ch{c:03}.html' if c else 'index.html'
            result[ROOT_DIR/'originals'/'hongloumeng'/subdir(l)/filename]=render_page(
             l,c,records,110,manifest['planned_release_date'],shells,preview)
    return result

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True,help='Private output root outside the checkout')
    a=p.parse_args(); out=a.out.resolve()
    assert ROOT_DIR not in out.parents and out!=ROOT_DIR
    rendered=render_release(preview=True)
    for path,content in rendered.items():
        p=out/path.relative_to(ROOT_DIR)
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(content)
    print(f'{len(rendered)} noindex pages built from isolated checkout')
