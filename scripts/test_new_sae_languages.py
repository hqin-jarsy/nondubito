#!/usr/bin/env python3
"""Targeted publication checks for the four new eight-language reader series."""
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit,unquote

import build_new_sae_languages as release
import full_series_languages as editions
import build_reader_series as primary
from test_language_writing import Tags

ROOT=editions.ROOT
codes={'en','zh-Hans','zh-Hant','ja','fr','de','es','ko'}

def check(key):
    spec=release.verify(key)
    paths=primary.render(key)
    paths.update(editions.render(key))
    slugs=spec['slugs']
    standalone=spec.get('standalone_article')
    expected=(1 if standalone else len(slugs)+1)*6
    assert len(paths)==expected
    sitemap={e.find('{http://www.sitemaps.org/schemas/sitemap/0.9}loc').text for e in ET.parse(ROOT/'sitemap.xml').getroot()}
    records={}
    for lang in ('en','zh-hans','zh-hant','ja','fr','de','es','ko'):
        p=ROOT/'data'/'search'/f'{lang}.json'
        if p.exists():
            records[lang]={r['u'] for r in json.loads(p.read_text())['records']}
    for path,t in paths.items():
        assert path.read_text()==t,path
        tags=Tags(t).items
        canonical=[a['href'] for tag,a in tags if tag=='link' and a.get('rel')=='canonical']
        rel=path.relative_to(ROOT).as_posix()
        expect='https://nondubito.net/'+rel.removesuffix('index.html')
        assert canonical==[expect],(path,canonical)
        assert expect in sitemap,(path,'sitemap')
        for lang in ([path.parent.name] if path.parent.name in spec['languages'] else ['en','zh-hans','zh-hant']):
            assert rel in records[lang],(path,lang,'search')
        alternatives=[a for tag,a in tags if tag=='link' and a.get('rel')=='alternate']
        assert {a['hreflang'] for a in alternatives}==codes|{'x-default'},(path,'hreflang')
        for tag,a in tags:
            raw=a.get('href' if tag in ('a','link') else 'src','')
            parts=urlsplit(raw)
            if not raw or parts.scheme or parts.netloc:continue
            destination=ROOT/unquote(parts.path.lstrip('/')) if parts.path.startswith('/') else path.parent/unquote(parts.path) if parts.path else path
            if parts.path:assert destination.is_file(),(path,raw)
            if parts.fragment:
                dest=destination.read_text()
                assert re.search(r'\bid=["\']'+re.escape(parts.fragment)+r'["\']',dest),(path,raw)
        assert len([a for tag,a in tags if tag=='script' and 'cloudflareinsights.com' in a.get('src','')])==1,path
        if path.name!='index.html' or standalone:
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',t,re.S)[1])
            assert schema['@type']=='Article',(path,schema)
        for a in alternatives:
            url=a['href'];parts=urlsplit(url)
            if parts.netloc=='nondubito.net':
                local=ROOT/parts.path.lstrip('/')
                if parts.path.endswith('/'):local=local/'index.html'
                assert local.is_file(),(path,url)
    for lang in spec['languages']:
        _,data=editions.load_language(key,lang)
        for a in data['articles']:
            src=editions.original_article(key,spec,a['slug'])
            assert len(src['body_zh'])==len(a['body'])
            assert a['source_sha256']==editions.source_digest(key,spec,a['slug'])
    for item in primary.load_items(next(s for s in primary.registry() if s['slug']==key)):
        for lang in ('zh','hant','en'):
            assert item['review']['edition_sha256'][lang]==hashlib.sha256(json.dumps(item['body_'+lang],ensure_ascii=False).encode()).hexdigest()
    print(key,':',len(paths),'pages, language and local routes, author text hashes and coverage verified')

if __name__=='__main__':check(sys.argv[1])
