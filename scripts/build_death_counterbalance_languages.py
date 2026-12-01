#!/usr/bin/env python3
"""Import and render the reviewed Death and Counterbalance reader editions."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import re
from pathlib import Path
from unittest.mock import patch

import build_reader_series as primary
import connect_full_series_languages as connection
import full_series_languages as editions
import refresh_reader_discovery as discovery
from build_fairness_languages import (
    LOCALES, PRIMARY_CODES, UI_KEYS, dump, manuscript, output, protected, read, valid,
)

ROOT = editions.ROOT
SERIES = ('death-treatise', 'counterbalance')
OPTIONAL = dict(zip(LOCALES, ('読解ガイド・任意', 'Guide facultatif', 'Leseleitfaden (optional)',
                              'Guía opcional', '선택 안내 글')))
SCOPES = {
    'death-treatise': dict(zip(LOCALES, (
        '自分がいつか死ぬということを考える三篇。医療や人生の最終段階についての判断を示すものではありません。',
        'Ces trois essais portent sur notre propre mortalité. Ils ne guident ni les décisions médicales ni les choix de fin de vie.',
        'Diese drei Essays handeln von der eigenen Sterblichkeit. Sie geben keine Anleitung für medizinische Entscheidungen oder Fragen am Lebensende.',
        'Los tres ensayos tratan de la propia mortalidad. No orientan decisiones médicas ni de final de vida.',
        '세 글은 자신의 죽음을 마주하는 일을 다룹니다. 치료나 생의 마지막에 관한 결정을 안내하지 않습니다.',
    ))),
    'counterbalance': dict(zip(LOCALES, (
        '物語は第七篇でひと区切り。第八篇は、理論とのつながりを知りたい方のためのガイドです。',
        'Le récit s’achève au septième essai. Le dernier texte propose un guide facultatif vers la théorie.',
        'Die Geschichte schließt mit dem siebten Essay. Der letzte Text führt bei Interesse zur Theorie.',
        'El relato concluye con el séptimo ensayo. El último texto ofrece una guía opcional para acercarse a la teoría.',
        '이야기는 일곱 번째 글에서 끝납니다. 마지막 글은 이론과의 연결이 궁금한 독자를 위한 안내입니다.',
    ))),
}
# These two older localized collections do not use the shared profile renderer.
LEGACY_RELATED = {
    'meaning': dict(zip(LOCALES, ('意味論', 'Le sens de la vie', 'Der Sinn des Lebens',
                                  'El sentido de la vida', '의미론'))),
    'conflict': dict(zip(LOCALES, ('衝突論', 'Le conflit', 'Der Konflikt', 'El conflicto', '갈등론'))),
}
UI = {
    'ja': ('ホーム', '全篇目次', '書架', 'メニュー', '検索', '全文を読む', '前の篇', '次の篇',
           '原論文と読解の手引き', 'SAE 理論', 'さらに読む', 'SAE 読書マップ', '原論文'),
    'fr': ('Accueil', 'Tous les essais', 'Bibliothèque', 'Menu', 'Rechercher', 'Lire l’essai',
           'Essai précédent', 'Essai suivant', 'Sources et note de lecture', 'Théorie SAE',
           'À lire aussi', 'Parcours de lecture SAE', 'Article d’origine'),
    'de': ('Startseite', 'Alle Essays', 'Bibliothek', 'Menü', 'Suche', 'Essay lesen',
           'Vorheriger Essay', 'Nächster Essay', 'Quellen und Lesehinweis', 'SAE-Theorie',
           'Weiterlesen', 'SAE-Lesekarte', 'Zugehörige wissenschaftliche Arbeit'),
    'es': ('Inicio', 'Todos los ensayos', 'Biblioteca', 'Menú', 'Buscar', 'Leer el ensayo',
           'Ensayo anterior', 'Ensayo siguiente', 'Fuentes y nota de lectura', 'Teoría SAE',
           'Seguir leyendo', 'Mapa de lectura SAE', 'Artículo original'),
    'ko': ('홈', '전체 글', '서가', '메뉴', '검색', '본문 읽기', '이전 글', '다음 글',
           '원논문과 읽기 안내', 'SAE 이론', '함께 읽기', 'SAE 읽기 지도', '원논문'),
}


def validated(value):
    assert valid(value), value
    return value


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(key, folder, date, review_path=None):
    base = ROOT/'data'/key/'multilingual'
    row, = (r for r in primary.registry() if r['slug'] == key)
    assert str(datetime.date.fromisoformat(date)) == date and date >= row['date']
    original = {a['slug']:a for a in primary.load_items(row)}
    slugs = list(original)
    groups = [{'id': g['id'], 'slugs': [f'ep{i:02d}' for i in g['episodes']]}
              for g in row.get('reading_groups', [])]
    related = [Path(path).parent.name for path, _, _ in row['related']]
    ordinary_related = [k for k in related if k not in LEGACY_RELATED]
    legacy_related = [k for k in related if k in LEGACY_RELATED]
    profile = {
        'id':key, 'directory':'essays/'+key, 'date':date, 'source':original['ep01']['source_url'],
        'source_format':'modern-html', 'slugs':slugs, 'languages':LOCALES, 'reading_css_version':'20261103',
        'primary_editions':dict.fromkeys(PRIMARY_CODES,''), 'preserve_reader_references':True,
        'preserve_block_types':True, 'balanced_headings':True, 'related_series':ordinary_related,
        'reader_routes':[{'path':f'essays/{k}/{{language}}/index.html','label_key':k} for k in legacy_related],
    }
    if groups:
        profile.update(index_groups=groups, index_group_decks=True)
    source_hashes = {slug: sha(base.parent/(slug+'.json')) for slug in slugs}
    pending = {base/'profile.json':dump(profile)}
    checked = {}
    for lang in LOCALES:
        m = read(folder/lang/'meta.json')
        assert set(m['decks']) == set(slugs), (key,lang,'deck coverage')
        assert set(m['groups']) == {g['id'] for g in groups}, (key,lang,'group coverage')
        assert set(m['references']) <= set(slugs), (key,lang,'reference slug typo')
        front = {
            'title':validated(m['title']), 'deck':validated(m['summary']), 'intro':validated(m['opening']),
            'source_note':validated(m['note']), 'scope':validated(m.get('scope', SCOPES[key][lang])),
        }
        if groups:
            front['index_groups'] = [
                {'id':g['id'], 'title':validated(m['groups'][g['id']]['title']),
                 'deck':validated(m['groups'][g['id']]['summary'])} for g in groups
            ]
        articles = []
        checked[lang] = {'meta.json':sha(folder/lang/'meta.json')}
        for slug, item in original.items():
            path = folder/lang/(slug+'.md')
            checked[lang][path.name] = sha(path)
            title, body = manuscript(path)
            source = item['body_zh']
            assert len(source)==len(body)==len(set(body)), (key,lang,slug,len(source),len(body),'missing or duplicate blocks')
            assert all(valid(p) and editions.block_kind(p)==editions.block_kind(q)
                       for p,q in zip(body,source)), (key,lang,slug,'block kind or invalid text')
            urls = lambda s: re.findall(r'\]\((https://[^\s)]+)\)', s)
            assert all(urls(p)==urls(q) for p,q in zip(body,source)), (key,lang,slug,'inline links changed')
            refs = item.get('references', [])
            labels = m['references'].get(slug,[])
            assert isinstance(labels,list) and len(refs)==len(labels) and all(map(valid,labels)), (key,lang,slug,'references')
            a = dict(slug=slug,title=title,deck=validated(m['decks'][slug]),body=body,
                     references=[{'url':r['url'],'title':name} for r,name in zip(refs,labels)],
                     coverage=[f'{slug} · {n:02d}' for n in range(1,len(body)+1)],
                     source_sha256=source_hashes[slug])
            if key=='counterbalance' and slug=='ep08':
                a['kicker']='08 · '+OPTIONAL[lang]
            articles.append(a)
        assert len({a['title'] for a in articles})==len(slugs), (key,lang,'duplicate titles')
        ui = dict(zip(UI_KEYS, UI[lang]), series=front['title'])
        ui.update({k:LEGACY_RELATED[k][lang] for k in legacy_related})
        packed = dict(language=lang,ui=ui,series=front,articles=articles,review={'unresolved':[]})
        pending[base/(lang+'.json')] = dump(packed)
    if review_path:
        review = read(review_path)
        assert review['series']==key and review['unresolved']==[]
        assert review['source_sha256']==source_hashes, (key,'source changed since review')
        assert review['manuscript_sha256']==checked, (key,'manuscripts changed since review')
        assert set(review['editorial_review'])==set(LOCALES), (key,'not all languages reviewed')
        assert all(valid(x) for x in review['editorial_review'].values())
        review['language_data_sha256'] = {code: hashlib.sha256(pending[base/(code+'.json')].encode()).hexdigest()
                                          for code in LOCALES}
        pending[base/'publication.json'] = dump(review)
    return pending


def discovery_entry(key, spec):
    short = {'death-treatise': ('Facing Death','死亡论','死亡論', 'Three', '三'),
             'counterbalance': ('Counterbalance','相衡论','相衡論', 'Eight', '八')}[key]
    en, zh, hant, num_en, num_zh = short
    n = len(spec['slugs'])
    return dict(id=f'{spec["date"]}-{key}-eight-languages',date=spec['date'],kind='expanded',
                domain='sae',series_key=spec['directory'],url=spec['directory']+'/index.html',
                languages=PRIMARY_CODES+LOCALES,
                title={'en':f'{en} · {num_en} Essays in Eight Languages',
                       'zh':f'{zh}：{num_zh}篇八语全文','zh-hant':f'{hant}：{num_zh}篇八語全文'},
                summary={'en':'Full texts are now available in Japanese, French, German, Spanish and Korean, alongside the original English and Chinese editions.',
                         'zh':f'{num_zh}篇新增日语、法语、德语、西班牙语和韩语全文。'
                              +('末篇仍为可选导读。' if key=='counterbalance' else ''),
                         'zh-hant':f'{num_zh}篇新增日語、法語、德語、西班牙語和韓語全文。'
                                   +('末篇仍為可選導讀。' if key=='counterbalance' else '')},
                library_count={'en':f'{n} essays · 8 languages','zh':f'{n} 篇 · 八语','zh-hant':f'{n} 篇 · 八語'})


def verify_bundle(key):
    spec = editions.profile(key)
    base = ROOT/'data'/key/'multilingual'
    review = read(base/'publication.json')
    assert review['series']==key and review['unresolved']==[]
    assert set(review['language_data_sha256'])==set(LOCALES)
    assert set(review['source_sha256'])==set(spec['slugs'])
    for code, digest in review['language_data_sha256'].items():
        assert sha(base/(code+'.json')) == digest, (key,code,'translation changed after review')
    for slug, digest in review['source_sha256'].items():
        assert sha(base.parent/(slug+'.json')) == digest, (key,slug,'source changed after review')
    return spec


def render_all(key, check=False):
    spec = verify_bundle(key)
    original = primary.render(key)
    with patch.object(primary, 'multilingual', return_value=False):
        without_language_chrome = primary.render(key)
    new = editions.render(key)
    assert len(new)==len(LOCALES)*(1+len(spec['slugs']))
    for path, text in original.items():
        # Language controls must not modify the reviewed three primary bodies.
        for part in ('essay-body','lw-sources','lw-series-nav','lw-head','lw-grid','lw-opening','lw-related'):
            assert protected(text,part)==protected(without_language_chrome[path],part), (key,path,part)
        output(path,text,check)
    for path,text in new.items():
        output(path,text,check)
    output(ROOT/'data'/key/'multilingual'/'discovery.json',dump(discovery_entry(key,spec)),check)
    for path,text in connection.render(key).items():
        output(path,text,check)
    for path,text in discovery.render(key).items():
        output(path,text,check)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('series',choices=SERIES)
    p.add_argument('--input',type=Path,help='folder with one manuscript directory per language')
    p.add_argument('--date')
    p.add_argument('--review',type=Path,help='editorial review identifying exact source and manuscript bytes')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--check-inputs',action='store_true')
    a = p.parse_args()
    if bool(a.input)!=bool(a.date) or (a.input and a.check) or (a.check_inputs and not a.input):
        p.error('use --input with --date; add --check-inputs to validate drafts without publishing files')
    if a.input:
        if not a.check_inputs and not a.review:
            p.error('refusing to import without an explicitly reviewed snapshot')
        files = prepare(a.series,a.input,a.date,a.review)
        if a.check_inputs:
            print(a.series+': complete aligned manuscript inputs')
            return
        for path,value in files.items():
            output(path,value,False)
    render_all(a.series,a.check)
    print(a.series+': complete rendered editions and scoped discovery '+('checked' if a.check else 'built'))


if __name__=='__main__':
    main()
