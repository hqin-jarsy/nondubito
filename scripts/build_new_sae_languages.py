#!/usr/bin/env python3
"""Import reviewed, independent editions for the four new SAE reader collections.

A manuscript is a title followed by one block per Chinese master block.
Only finalized language folders and explicit editorial receipts may be imported.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import re

import build_reader_series as primary
import full_series_languages as editions
import connect_full_series_languages as connection
import refresh_reader_discovery as discovery
from build_death_counterbalance_languages import UI
from build_fairness_languages import LOCALES, PRIMARY_CODES, UI_KEYS, dump, read, valid, manuscript, output, protected

ROOT = editions.ROOT
SERIES = ('relations-turn-toxic','self-undermining','despotism','national-leaders')
SHORT = {
    'relations-turn-toxic': ('Why Relationships Turn Toxic','关系为什么有毒','關係為什麼有毒'),
    'self-undermining': ('Why We Undermine Ourselves','人为什么自毁','人為什麼自毀'),
    'despotism': ('Despotism','专制论','專制論'),
    'national-leaders': ('National Leaders','领袖论','領袖論'),
}
FALLBACK = {
    'self-undermining': dict(zip(LOCALES, ('人はなぜ自分の道を狭めるのか','Pourquoi nous nous sapons nous-mêmes','Warum wir uns selbst untergraben','Por qué nos socavamos a nosotros mismos','사람은 왜 스스로 길을 좁히는가'))),
    'sae-value': dict(zip(LOCALES, ('価値論','Théorie de la valeur','Werttheorie','Teoría del valor','가치론'))),
}
OPTIONAL = dict(zip(LOCALES, ('読解ガイド・任意','Guide facultatif','Leseleitfaden (optional)','Guía opcional','선택 안내 글')))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def checked(x):
    assert valid(x),x
    return x

def prepare(key, folder, date, review):
    base=ROOT/'data'/key/'multilingual'
    row, = (r for r in primary.registry() if r['slug']==key)
    assert datetime.date.fromisoformat(date).isoformat()==date and date>=row['date']
    original={a['slug']:a for a in primary.load_items(row)}
    slugs=list(original)
    groups=[dict(id=g['id'],slugs=[f'ep{i:02d}' for i in g['episodes']]) for g in row.get('reading_groups',[])]
    related=[Path(path).parent.name for path,_,_ in row['related']]
    native=[x for x in related if (ROOT/'data'/x/'multilingual/profile.json').is_file()]
    legacy=[x for x in related if x not in native]
    spec=dict(id=key,directory='essays/'+key,date=date,source=original['ep01']['source_url'],
              source_format='modern-html',slugs=slugs,languages=LOCALES,reading_css_version='20261103',
              primary_editions=dict.fromkeys(PRIMARY_CODES,''),preserve_reader_references=True,
              preserve_block_types=True,balanced_headings=True,related_series=native)
    if row.get('standalone_article'):spec['standalone_article']=True
    if groups:spec.update(index_groups=groups,index_group_decks=True)
    routes=[]
    for x in legacy:
        assert x in FALLBACK,(key,x)
        has_native=all((ROOT/'essays'/x/lang/'index.html').exists() for lang in LOCALES)
        routes.append(dict(path='essays/'+x+'/'+('{language}/' if has_native else '')+'index.html',label_key=x))
    spec['reader_routes']=routes
    pending={base/'profile.json':dump(spec)}
    source_hashes={slug:sha(base.parent/(slug+'.json')) for slug in slugs}
    manifests={}
    for lang in LOCALES:
        m=read(folder/lang/'meta.json')
        assert set(m['decks'])==set(slugs),(key,lang,'deck coverage')
        assert set(m.get('groups',{}))=={g['id'] for g in groups},(key,lang,'group coverage')
        assert set(m.get('references',{}))<=set(slugs),(key,lang,'references')
        front=dict(title=checked(m['title']),deck=checked(m['summary']),intro=checked(m.get('opening',m['summary'])),
                   source_note=checked(m['note']),scope=checked(m.get('scope',m['note'])))
        if groups:front['index_groups']=[dict(id=g['id'],title=checked(m['groups'][g['id']]['title']),deck=checked(m['groups'][g['id']]['summary'])) for g in groups]
        articles=[]
        manifests[lang]={'meta.json':sha(folder/lang/'meta.json')}
        for slug,item in original.items():
            p=folder/lang/(slug+'.md');manifests[lang][p.name]=sha(p)
            title,body=manuscript(p)
            src=item['body_zh']
            assert len(src)==len(body)==len(set(body)),(key,lang,slug,len(src),len(body))
            assert all(valid(q) and editions.block_kind(q)==editions.block_kind(r) for q,r in zip(body,src)),(key,lang,slug,'block type')
            refs=item.get('references',[]); labels=m.get('references',{}).get(slug,[])
            assert len(refs)==len(labels) and all(valid(x) for x in labels),(key,lang,slug,'refs',len(refs),len(labels))
            a=dict(slug=slug,title=title,deck=checked(m['decks'][slug]),body=body,references=[dict(url=r['url'],title=t) for r,t in zip(refs,labels)],
                   coverage=[f'{slug} · {n:02}' for n in range(1,len(src)+1)],source_sha256=source_hashes[slug])
            if key=='relations-turn-toxic' and slug=='ep08':a['kicker']='08 · '+OPTIONAL[lang]
            articles.append(a)
        assert len({a['title'] for a in articles})==len(slugs)
        ui=dict(zip(UI_KEYS,UI[lang]),series=front['title'])
        for route in routes:
            k=route['label_key']; ui[k]=FALLBACK[k][lang]+(' · EN / 中文' if '{language}' not in route['path'] else '')
        packed=dict(language=lang,ui=ui,series=front,articles=articles,review={'unresolved':[]})
        pending[base/(lang+'.json')]=dump(packed)
    if review is not None:
        evidence=read(review)
        assert evidence['series']==key and evidence['unresolved']==[]
        assert evidence['source_sha256']==source_hashes,(key,'source changed after review')
        assert evidence['manuscript_sha256']==manifests,(key,'manuscripts changed after review')
        assert set(evidence['editorial_review'])==set(LOCALES)
        assert all(valid(x) for x in evidence['editorial_review'].values())
        evidence['language_data_sha256']={lang:hashlib.sha256(pending[base/(lang+'.json')].encode()).hexdigest() for lang in LOCALES}
        pending[base/'publication.json']=dump(evidence)
    return pending

def verify(key):
    spec=editions.profile(key);base=ROOT/'data'/key/'multilingual';receipt=read(base/'publication.json')
    assert receipt['series']==key and receipt['unresolved']==[]
    assert set(receipt['source_sha256'])==set(spec['slugs'])
    assert set(receipt['language_data_sha256'])==set(LOCALES)
    for slug,digest in receipt['source_sha256'].items():assert sha(base.parent/(slug+'.json'))==digest
    for lang,digest in receipt['language_data_sha256'].items():assert sha(base/(lang+'.json'))==digest
    return spec

def discovery_entry(key,spec):
    en,zh,hant=SHORT[key];n=len(spec['slugs']);standalone=spec.get('standalone_article')
    return dict(id=f'{spec["date"]}-{key}-eight-languages',date=spec['date'],kind='expanded',domain='sae',
                series_key=spec['directory'],url=spec['directory']+'/index.html',languages=PRIMARY_CODES+LOCALES,
                title={'en':f'{en} · {n} '+('Essay' if n==1 else 'Essays')+' in Eight Languages','zh':f'{zh}：{n}篇八语全文','zh-hant':f'{hant}：{n}篇八語全文'},
                summary={'en':'Japanese, French, German, Spanish and Korean editions join the original English and Chinese editions.',
                         'zh':'新增日语、法语、德语、西班牙语和韩语全文。','zh-hant':'新增日語、法語、德語、西班牙語和韓語全文。'},
                library_count={'en':('Standalone essay' if standalone else f'{n} essays')+' · 8 languages',
                               'zh':('独立专论' if standalone else f'{n} 篇')+' · 八语',
                               'zh-hant':('獨立專論' if standalone else f'{n} 篇')+' · 八語'})

def render_all(key,check=False):
    spec=verify(key)
    original=primary.render(key)
    with patch.object(primary,'multilingual',return_value=False):baseline=primary.render(key)
    foreign=editions.render(key)
    expected=5*(1 if spec.get('standalone_article') else 1+len(spec['slugs']))
    assert len(foreign)==expected
    for path,t in original.items():
        for part in ('essay-body','lw-sources','lw-series-nav','lw-head','lw-grid','lw-opening','lw-related'):
            assert protected(t,part)==protected(baseline[path],part),(key,path,part)
        output(path,t,check)
    for path,t in foreign.items():output(path,t,check)
    output(ROOT/'data'/key/'multilingual'/'discovery.json',dump(discovery_entry(key,spec)),check)
    for path,t in connection.render(key).items():output(path,t,check)
    for path,t in discovery.render(key).items():output(path,t,check)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('series',choices=SERIES)
    p.add_argument('--input',type=Path);p.add_argument('--date',default='2026-12-05');p.add_argument('--review',type=Path)
    p.add_argument('--check-inputs',action='store_true');p.add_argument('--check',action='store_true')
    a=p.parse_args()
    if a.input:
        if not a.check_inputs and not a.review:p.error('An explicit editorial review is required.')
        files=prepare(a.series,a.input,a.date,a.review)
        if a.check_inputs:
            print(a.series+': all aligned inputs verified');return
        for path,t in files.items():output(path,t,False)
    render_all(a.series,a.check)
    print(a.series+': rendered and connected full editions')
if __name__=='__main__':main()
