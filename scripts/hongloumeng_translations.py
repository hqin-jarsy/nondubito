"""Full-length foreign reading editions; received manuscripts remain immutable.

Only the explicit, auditable substitutions in corrections.json are applied.
Chinese author manuscripts are frozen separately, never derived from a foreign
translation; chapter 84 uses the author's approved package Chinese.
"""
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/originals/hongloumeng/translations'
DATE = '2026-10-20'
FOREIGN = {
    'en': ('English', 'Dream of the Red Chamber: Thirty New Chapters',
           'Original continuation by Han Qin, not a recovered manuscript by Cao Xueqin.',
           'Chapters 81–86 are available in eight languages. Chapter 87 is available in Chinese; chapters 88–110 remain unpublished. The Chinese original is by Han Qin; these are independent translations, not passages reproduced from existing translations of the novel.',
           'Original fiction', 'Red Chamber project · English', 'Library', 'Skip to content', 'Chapters', 'Read chapter', 'Chapter 87 · Chinese only', 'A note on this edition',
           'Names follow the reader tradition established by David Hawkes where supported by the project’s references. This new continuation is translated independently from Han Qin’s Chinese, preserving dialogue, poems and narrative uncertainties.'),
    'de': ('Deutsch', 'Der Traum der Roten Kammer: Dreißig neue Kapitel',
           'Eine eigenständige Fortsetzung von Han Qin, kein wiederentdecktes Manuskript von Cao Xueqin.',
           'Die Kapitel 81–86 sind in acht Sprachen lesbar. Kapitel 87 ist auf Chinesisch verfügbar; die Kapitel 88–110 sind noch nicht veröffentlicht. Das chinesische Original stammt von Han Qin; die Übersetzungen sind eigenständig und übernehmen keine Passagen aus vorhandenen Romanübersetzungen.',
           'Originalerzählungen', 'Projekt zur Roten Kammer · Englisch', 'Bibliothek', 'Zum Text', 'Kapitelübersicht', 'Kapitel lesen', 'Kapitel 87 · Nur auf Chinesisch', 'Zu dieser Ausgabe',
           'Die Namen knüpfen, soweit durch die Projektbelege gestützt, an die deutsche Lesertradition um Franz Kuhn an. Die Fortsetzung selbst wird ungekürzt aus Han Qins chinesischem Text übersetzt; Dialoge, Verse und Ungewissheiten bleiben erhalten.'),
    'fr': ('Français', 'Le Rêve dans le pavillon rouge : trente nouveaux récits',
           'Une suite originale de Han Qin, et non un manuscrit retrouvé de Cao Xueqin.',
           'Les récits 81–86 sont disponibles en huit langues. Le récit 87 est disponible en chinois ; les récits 88–110 ne sont pas encore publiés. Le texte chinois est de Han Qin ; les traductions sont indépendantes et ne reproduisent aucun passage des traductions existantes du roman.',
           'Fictions originales', 'Projet du Pavillon rouge · anglais', 'Bibliothèque', 'Aller au texte', 'Table des récits', 'Lire le récit', 'Récit 87 · En chinois uniquement', 'À propos de cette version',
           'Les noms suivent, selon les références réunies pour le projet, la tradition de Li Tche-houa et Jacqueline Alézaïs. Cette suite est traduite indépendamment du chinois de Han Qin, sans supprimer les dialogues, les poèmes ni les incertitudes du récit.'),
    'es': ('Español', 'Sueño en el pabellón rojo: treinta nuevos capítulos',
           'Continuación original de Han Qin, no un manuscrito recuperado de Cao Xueqin.',
           'Los capítulos 81–86 están disponibles en ocho lenguas. El capítulo 87 está disponible en chino; los capítulos 88–110 aún no se han publicado. El original chino es de Han Qin; las traducciones son independientes y no reproducen pasajes de traducciones anteriores de la novela.',
           'Ficción original', 'Proyecto del Pabellón Rojo · inglés', 'Biblioteca', 'Ir al texto', 'Índice de capítulos', 'Leer capítulo', 'Capítulo 87 · Solo en chino', 'Sobre esta versión',
           'Los nombres siguen la tradición de lectura de Zhao Zhenjiang, José Antonio García Sánchez y Alicia Relinque, según las referencias del proyecto. La continuación se traduce de forma independiente del chino de Han Qin, con sus diálogos, poemas y asuntos sin resolver.'),
    'ja': ('日本語', '紅楼夢・新たな三十回',
           '秦漢による創作続篇です。曹雪芹の佚稿や、その発見・復元を主張するものではありません。',
           '第八十一〜八十六回を八言語で公開しています。第八十七回は中国語版を公開しています。第八十八〜百十回は未公開です。中国語原作は秦漢によるものです。各言語版は独立した翻訳であり、既刊の『紅楼夢』訳文の転載ではありません。',
           '創作作品', '紅楼夢プロジェクト・英語', '書庫', '本文へ', '回目一覧', '本文を読む', '第八十七回・中国語版のみ', 'この翻訳について',
           '人名は日本語で読める漢字表記を基本とし、松枝茂夫訳を参照する際も、未確認の読みを断定しません。秦漢の中国語原作から独立して訳し、会話や詩詞、語られていないことを残しています。'),
    'ko': ('한국어', '홍루몽: 새로 쓴 서른 회',
           '진한(秦漢)이 창작한 속편이며, 조설근의 잃어버린 원고가 아닙니다.',
           '제81~86회를 여덟 언어로 읽을 수 있습니다. 제87회는 중국어판으로 공개했으며 제88~110회는 아직 공개하지 않았습니다. 중국어 원작은 진한이 썼으며, 각 언어판은 기존 『홍루몽』 번역의 문장을 옮긴 것이 아닌 독립 번역입니다.',
           '창작 소설', '홍루몽 프로젝트 · 영어', '서가', '본문으로', '회차 목록', '본문 읽기', '제87회 · 중국어판만 공개', '이 번역에 관하여',
           '인명은 최용철·고민희 번역을 참조한 한국어 독서 전통과 프로젝트의 표기 원칙을 따릅니다. 진한의 중국어 원작에서 독립적으로 번역하여 대화와 시가, 서술의 여백을 남겼습니다.'),
}


CH087_LANGS = {'zh-Hans', 'zh-Hant', *FOREIGN}
CH087_COMPLETED = {
    'en': ('Chapters 81–87 are available in eight languages. Chapters 88–110 remain unpublished.', 'Chapter 88 · Not yet published'),
    'de': ('Die Kapitel 81–87 sind in acht Sprachen lesbar. Die Kapitel 88–110 sind noch nicht veröffentlicht.', 'Kapitel 88 · Noch nicht veröffentlicht'),
    'fr': ('Les récits 81–87 sont disponibles en huit langues. Les récits 88–110 ne sont pas encore publiés.', 'Récit 88 · Non encore publié'),
    'es': ('Los capítulos 81–87 están disponibles en ocho lenguas. Los capítulos 88–110 aún no se han publicado.', 'Capítulo 88 · Aún no publicado'),
    'ja': ('第八十一〜八十七回を八言語で公開しています。第八十八〜百十回は未公開です。', '第八十八回・未公開'),
    'ko': ('제81~87회를 여덟 언어로 읽을 수 있습니다. 제88~110회는 아직 공개하지 않았습니다.', '제88회 · 미공개'),
}
CH087_OLD_INTRO_END = {
    'en': 'unpublished. ',
    'de': 'veröffentlicht. ',
    'fr': 'publiés. ',
    'es': 'publicado. ',
    'ja': '未公開です。',
    'ko': '공개하지 않았습니다. ',
}


def ch087_multilingual(publication):
    """Only the Chinese release or all six reviewed translations may be live."""
    ready = set(publication.get('chapter_publications', {}).get('ch087', {}).get('languages', []))
    if not ready or ready == {'zh-Hans', 'zh-Hant'}:
        return False
    if ready != CH087_LANGS:
        raise ValueError('Chapter 87 must publish all six foreign editions together')
    return True


CH088_COMPLETED = {
    'en': ('Chapters 81–88 are available in eight languages. Chapters 89–110 remain unpublished.', 'Chapter 89 · Not yet published', 'Chapter 88'),
    'de': ('Die Kapitel 81–88 sind in acht Sprachen lesbar. Die Kapitel 89–110 sind noch nicht veröffentlicht.', 'Kapitel 89 · Noch nicht veröffentlicht', 'Achtundachtzigstes Kapitel'),
    'fr': ('Les récits 81–88 sont disponibles en huit langues. Les récits 89–110 ne sont pas encore publiés.', 'Récit 89 · Non encore publié', 'Quatre-vingt-huitième récit'),
    'es': ('Los capítulos 81–88 están disponibles en ocho lenguas. Los capítulos 89–110 aún no se han publicado.', 'Capítulo 89 · Aún no publicado', 'Capítulo LXXXVIII'),
    'ja': ('第八十一〜八十八回を八言語で公開しています。第八十九〜百十回は未公開です。', '第八十九回・未公開', '第八十八回'),
    'ko': ('제81~88회를 여덟 언어로 읽을 수 있습니다. 제89~110회는 아직 공개하지 않았습니다.', '제89회 · 미공개', '제88회'),
}


def ch088_multilingual(publication):
    ready = set(publication.get("chapter_publications", {}).get("ch088", {}).get("languages", []))
    published = 88 in publication.get("published_chapters", [])
    if not published and not ready:
        return False
    if not published or ready != CH087_LANGS:
        raise ValueError("Chapter 88 must publish all eight editions together")
    return True


CH089_COMPLETED = {
    'en': ('Chapters 81–89 are available in eight languages. Chapters 90–110 remain unpublished.', 'Chapter 90 · Not yet published', 'Chapter 89'),
    'de': ('Die Kapitel 81–89 sind in acht Sprachen lesbar. Die Kapitel 90–110 sind noch nicht veröffentlicht.', 'Kapitel 90 · Noch nicht veröffentlicht', 'Neunundachtzigstes Kapitel'),
    'fr': ('Les récits 81–89 sont disponibles en huit langues. Les récits 90–110 ne sont pas encore publiés.', 'Récit 90 · Non encore publié', 'Quatre-vingt-neuvième récit'),
    'es': ('Los capítulos 81–89 están disponibles en ocho lenguas. Los capítulos 90–110 aún no se han publicado.', 'Capítulo 90 · Aún no publicado', 'Capítulo LXXXIX'),
    'ja': ('第八十一〜八十九回を八言語で公開しています。第九十〜百十回は未公開です。', '第九十回・未公開', '第八十九回'),
    'ko': ('제81~89회를 여덟 언어로 읽을 수 있습니다. 제90~110회는 아직 공개하지 않았습니다.', '제90회 · 미공개', '제89회'),
}


def ch089_multilingual(publication):
    ready = set(publication.get('chapter_publications', {}).get('ch089', {}).get('languages', []))
    published = 89 in publication.get('published_chapters', [])
    if not published and not ready:
        return False
    if not published or ready != CH087_LANGS or not ch088_multilingual(publication):
        raise ValueError('Chapter 89 must follow chapter 88 and publish all eight editions together')
    return True


CH090_COMPLETED = {
    'en': ('Chapters 81–90 are available in eight languages. Chapters 91–110 remain unpublished.', 'Chapter 91 · Not yet published'),
    'de': ('Die Kapitel 81–90 sind in acht Sprachen lesbar. Die Kapitel 91–110 sind noch nicht veröffentlicht.', 'Kapitel 91 · Noch nicht veröffentlicht'),
    'fr': ('Les récits 81–90 sont disponibles en huit langues. Les récits 91–110 ne sont pas encore publiés.', 'Récit 91 · Non encore publié'),
    'es': ('Los capítulos 81–90 están disponibles en ocho lenguas. Los capítulos 91–110 aún no se han publicado.', 'Capítulo 91 · Aún no publicado'),
    'ja': ('第八十一〜九十回を八言語で公開しています。第九十一〜百十回は未公開です。', '第九十一回・未公開'),
    'ko': ('제81~90회를 여덟 언어로 읽을 수 있습니다. 제91~110회는 아직 공개하지 않았습니다.', '제91회 · 미공개'),
}


def ch090_multilingual(publication):
    ready = set(publication.get('chapter_publications', {}).get('ch090', {}).get('languages', []))
    published = 90 in publication.get('published_chapters', [])
    if not published and not ready:
        return False
    if published and ready == {'zh-Hans'} and ch089_multilingual(publication):
        return False
    if not published or ready != CH087_LANGS or not ch089_multilingual(publication):
        raise ValueError('Chapter 90 translations must follow chapter 89 and publish together')
    return True


def received_path(stem, lang):
    record = json.loads((DATA.parent / 'publication.json').read_text())
    layout = record.get('chapter_publications', {}).get(stem, {}).get('text_layout', f'{stem}_{{language}}.md')
    return DATA / 'received' / stem / layout.format(language=lang)


def edition(stem, lang):
    """Return title, mapped body units and separate reader notes."""
    path = received_path(stem, lang)
    raw = path.read_bytes()
    publication = json.loads((DATA.parent/'publication.json').read_text())
    receipt = publication['multilingual_publication']
    assert hashlib.sha256(raw).hexdigest() == receipt['received_files'][str(path.relative_to(DATA.parent))], path
    revision = publication.get('continuation_revision_20261124', {}).get('translations', {}).get(f'{stem}/{lang}')
    if revision:
        revised_path = DATA.parent / revision['path']
        raw = revised_path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == revision['sha256'], revised_path
    text = raw.decode()
    for fix in json.loads((DATA / 'corrections.json').read_text()):
        if fix['chapter'] == stem and fix['language'] == lang:
            assert text.count(fix['before']) == fix['count'], fix
            text = text.replace(fix['before'], fix['after'])
    blocks = re.split(r'\n\s*\n', text.strip())
    title = []
    while blocks and (blocks[0].startswith('#') or (lang == 'en' and blocks[0].startswith('*'))):
        title.append(re.sub(r'^#+\s*', '', blocks.pop(0), flags=re.M).replace('*', '').replace('  \n', '\n'))
    notes = []
    if blocks[-1].startswith('Nota 1.'):
        notes.append(blocks.pop())
    body = '\n\n'.join(blocks)
    units = []
    if '<!-- P' in body:
        pieces = re.split(r'<!-- P(\d+)(?:[–-](?:P)?(\d+))? -->\s*', body)
        assert not pieces[0].strip()
        for i in range(1, len(pieces), 3):
            start, end, value = pieces[i:i+3]
            start = int(start)
            if end:
                lines = value.strip().splitlines()
                assert len(lines) == int(end)-start+1
                units.extend((start+j, v.strip()) for j, v in enumerate(lines))
            else:
                units.append((start, value.strip()))
    else:
        for value in blocks:
            if len(units) == 90:  # Chapter 81's eight-line spontaneous song.
                lines = value.splitlines()
                assert len(lines) == 8
                units.extend((len(units)+1, v.strip()) for v in lines)
            else:
                units.append((len(units)+1, value.strip()))
    # The approved chapter 83 sets the closing lead-in on its own line.
    # Some revised manuscripts preserve it in the verse Markdown block.
    if stem == 'ch083' and revision and len(units) == 32:
        _, close = units.pop()
        if lang == 'ko':
            intro, verse = close.split('. ', 1)
            intro += '.'
        else:
            intro, verse = close.split('\n', 1)
        units.extend(((32, intro.rstrip()), (33, verse)))
    expected = publication['chapter_sources'][stem]['paragraphs']
    assert [n for n, _ in units] == list(range(1, expected+1)), (stem, lang)
    heading = '\n'.join(title)
    if lang == 'en':
        heading = re.sub(r'^Chapter (?:Eighty-(?:one|two|three|four|five|six|seven)|8[1-7])', 'Chapter '+str(int(stem[2:])), heading)
    # A colon joins the number and couplet in some received headings.
    heading = re.sub(r'^(Chapter \d+|Sechsundachtzigstes Kapitel|Siebenundachtzigstes Kapitel|Capítulo 8[17]):\s*', r'\1\n', heading)
    heading = re.sub(r'^(Capítulo LXXXI) · ', r'\1\n', heading)
    if stem == 'ch088':
        prefix = CH088_COMPLETED[lang][2]
        heading = re.sub(r'^'+re.escape(prefix)+r'(?: · |:\s*)', prefix+'\n', heading)
    return heading, units, notes


def directory_title(stem, lang):
    return edition(stem, lang)[0]


def inline(text):
    # Received body text contains only emphasis, not arbitrary HTML or links.
    return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', html.escape(text))


def render_foreign(editions, language_menu, origin, target):
    pages = {}
    publication = json.loads((DATA.parent/'publication.json').read_text())
    publications = publication.get('chapter_publications', {})
    has_ch087 = ch087_multilingual(publication)
    has_ch088 = ch088_multilingual(publication)
    has_ch089 = ch089_multilingual(publication)
    has_ch090 = ch090_multilingual(publication)
    # The archived translation pipeline is intentionally bounded by the last pre-r57 chapter.
    all_chapters = tuple(f'ch{n:03}' for n in publication['published_chapters'] if n <= 90)
    for lang, ui in FOREIGN.items():
        chapters = tuple(ch for ch in all_chapters
                         if lang in publications.get(ch, {}).get('languages', FOREIGN))
        dates = {ch: publications.get(ch, {}).get('foreign_published',
                                               publications.get(ch, {}).get('published', DATE))
                 for ch in chapters}
        revisions = publication.get('continuation_revision_20261124', {}).get('translations', {})
        modified = {ch: publication['chapter_sources'][ch]['modified'] if f'{ch}/{lang}' in revisions else dates[ch]
                    for ch in chapters}
        label, collection, notice, intro, shelf, project, library, skip, contents, read, pending, note_title, note = ui
        if has_ch087:
            old_end = CH087_OLD_INTRO_END[lang]
            assert old_end in intro
            completed = CH090_COMPLETED if has_ch090 else CH089_COMPLETED if has_ch089 else CH088_COMPLETED if has_ch088 else CH087_COMPLETED
            intro = completed[lang][0] + (' ' if lang != 'ja' else '') + intro.split(old_end, 1)[1]
            pending = completed[lang][1]
        for stem in ('index', *chapters):
            story = stem != 'index'
            title, units, notes = edition(stem, lang) if story else (collection, [], [])
            e = html.escape
            url = origin+lang+'/'+(stem+'.html' if story else '')
            alternatives = ''.join(f'<link rel="alternate" hreflang="{code}" href="{origin+d+(stem+".html" if story else "")}">' for d, code, _ in editions.values())
            alternatives += f'<link rel="alternate" hreflang="x-default" href="{origin+(stem+".html" if story else "")}">'
            schema = {'@context':'https://schema.org', '@type':'Chapter' if story else 'CollectionPage', 'name':title.replace('\n',' · '), 'url':url, 'inLanguage':lang, 'author':{'@type':'Person','name':'Han Qin (秦汉)'}, 'datePublished':dates[stem] if story else DATE, 'dateModified':modified[stem] if story else max(modified.values())}
            if story:
                schema.update(position=int(stem[2:]), isPartOf={'@type':'CreativeWork','name':collection,'url':origin+lang+'/'}, translationOfWork={'@type':'Chapter','url':origin+stem+'.html','inLanguage':'zh-Hans'})
                body = []
                for number, value in units:
                    verse = (stem == 'ch081' and 91 <= number <= 98) or (stem == 'ch082' and number in (38,39)) or (stem == 'ch083' and number == 33) or (stem in ('ch085', 'ch086', 'ch088', 'ch090') and any(a <= number <= b for a,b in publication['chapter_sources'][stem]['verse_units']))
                    if stem == 'ch083' and number == 33:
                        if lang == 'ja': value=value.replace('　','　\n',1)
                        elif lang == 'ko': value=value.replace('뭇 꽃이 싸늘하고, ','뭇 꽃이 싸늘하고,\n',1)
                    paragraphs = re.split(r'\n\s*\n',value)
                    rendered = ''.join('<p>'+inline(p).replace('\n','<br>')+'</p>' for p in paragraphs)
                    body.append(f'<div data-source-unit="{number}"'+(' class="verse"' if verse else '')+'>'+rendered+'</div>')
                h1 = ''.join(f'<span class="{"chapter-number" if i==0 else "chapter-couplet"}">{e(line)}</span>' for i,line in enumerate(title.replace(' — ','\n',1).replace('　','\n').splitlines()))
                position = chapters.index(stem)
                navigation = ''
                for step in (-1,1):
                    neighbor=position+step
                    if 0 <= neighbor < len(chapters):
                        other=chapters[neighbor]
                        other_title=edition(other,lang)[0].splitlines()[0].split('　')[0].split(' — ')[0]
                        navigation += f'<a href="{other}.html">{e("← " if step<0 else "")}{e(other_title)}{e(" →" if step>0 else "")}</a>'
                    elif step < 0:
                        previous_label = {'en':'Original novel · Chapter 80','ja':'原著・第80回','fr':'Texte original · Récit 80','de':'Originalroman · Kapitel 80','es':'Novela original · Capítulo 80','ko':'원작 제80회'}[lang]
                        navigation += f'<a rel="prev" href="/classics/hongloumeng/{lang}/ch080.html">← {e(previous_label)}</a>'
                    elif step>0: navigation += f'<span>{e(pending)}</span>'
                content = f'<article><header class="chapter-head"><p class="eyebrow">Han Qin · {e(collection)}</p><h1>{h1}</h1><p class="authorship">{e(notice)}</p></header><div class="novel-text">'+ '\n'.join(body) + '</div></article>'
                content += f'<details class="reading-note"><summary>{e(note_title)}</summary><p>{e(note)}</p>'+''.join(f'<p>{inline(n)}</p>' for n in notes)+'</details>'
                content += f'<nav class="chapter-nav" aria-label="{e(contents)}"><a href="index.html">{e(contents)}</a>{navigation}</nav>'
            else:
                schema['hasPart'] = [{'@type':'Chapter','name':directory_title(ch,lang).replace('\n',' · '),'url':origin+lang+'/'+ch+'.html'} for ch in chapters]
                cards = ''.join(f'<a class="chapter-card" href="{ch}.html">{e(directory_title(ch,lang)).replace(chr(10),"<br>")}<small>{e(read)} →</small></a>' for ch in chapters)
                if 'ch087' in all_chapters and 'ch087' not in chapters:
                    cards += f'<a class="chapter-card" href="../ch087.html" hreflang="zh-Hans"><span>{e(pending)}</span><small lang="zh-Hans">简体中文 →</small></a>'
                content = f'<header class="collection-head"><p class="eyebrow">Han Qin · 81–110</p><h1>{e(collection)}</h1><p class="authorship">{e(notice)}</p></header><section class="introduction"><p>{e(intro)}</p></section><section class="contents"><h2>{e(contents)}</h2>{cards}</section>'
            pages[target/lang/(stem+'.html')] = f'''<!DOCTYPE html>
<html lang="{lang}" data-lang="{lang}" data-editions="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title.replace(chr(10),' · '))} — Non Dubito</title><meta name="description" content="{e(notice+' '+collection+' · '+(('81–90' if has_ch090 else '81–89' if has_ch089 else '81–88' if has_ch088 else '81–87' if has_ch087 else '81–86') if not story else str(int(stem[2:]))))}"><meta name="author" content="Han Qin (秦汉)"><link rel="canonical" href="{url}">{alternatives}<meta property="og:type" content="{'article' if story else 'website'}"><meta property="og:title" content="{e(title.replace(chr(10),' · '))}"><meta property="og:description" content="{e(notice)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Non Dubito"><meta name="twitter:card" content="summary"><link rel="icon" href="../../../favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="../novel.css?v=20261020"><script type="application/ld+json">{json.dumps(schema,ensure_ascii=False)}</script></head><body><a class="skip" href="#main">{e(skip)}</a><header class="site-header"><a class="brand" href="../../../index.html?lang=en">Non <span>Dubito</span></a><nav><a href="../../../originals/index.html?lang=en">{e(shelf)}</a><a href="../../../essays/literature/hlm/en/index.html">{e(project)}</a><a href="../../../library.html?lang=en">{e(library)}</a></nav>{language_menu(lang,stem+'.html')}</header><main id="main">{content}</main><footer><a href="../../../essays/literature/hlm/en/index.html">{e(project)}</a><p>© 2026 Han Qin (秦汉) · Non Dubito</p></footer></body></html>
'''
    return pages
