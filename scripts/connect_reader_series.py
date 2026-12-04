#!/usr/bin/env python3
"""Connect one reviewed series without rewriting preceding update cards."""
import argparse
import json
import re
from build_reader_series import ROOT, registry, loc, ReaderTraditionalConverter
from build_language_writing import reading_map, WritingTraditionalConverter
from build_home_updates import render_home
from update_sae_navigation import render_library
from reader_supplements import parent_spec, render_parent_extensions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series')
    args = parser.parse_args()
    s = next(s for s in registry() if s['slug'] == args.series)
    conv = ReaderTraditionalConverter()
    try:
        target = f'essays/{s["slug"]}/index.html'
        parent = parent_spec(s)
        if parent:
            path = ROOT/parent[0]
            before = path.read_text()
            after = render_parent_extensions(before,parent[0],converter=conv)
            if after != before:
                path.write_text(after)
        else:
            path = ROOT/'data/sae-reading-map.json'
            map_text = path.read_text()
            data = json.loads(map_text)
            group = next(g for g in data['groups'] if g['id']==s['shelf'])
            if not any(i[0]==target for g in data['groups'] for i in g['items']):
                item = [target,s['zh'],s['en']]
                previous = json.dumps(group['items'][-1],ensure_ascii=False,separators=(',',':'))
                assert map_text.count(previous)==1,'Preserve the existing compact reading-map format'
                map_text = map_text.replace(previous,previous+',\n      '+json.dumps(item,ensure_ascii=False,separators=(',',':')),1)
                group['items'].append(item)
                path.write_text(map_text)
            lib = ROOT/'library.html'
            lib.write_text(render_library(lib.read_text(),data['groups'],conv))
            map_conv = WritingTraditionalConverter()
            try:(ROOT/'essays/sae/index.html').write_text(reading_map(map_conv))
            finally:map_conv.close()
        ledger = ROOT/'data/site-updates.json'
        updates = json.loads(ledger.read_text())
        update_id = f'{s["date"]}-{s["slug"]}-reader-series'
        entry = dict(id=update_id,date=s['date'],kind='new',domain='sae',series_key=f'essays/{s["slug"]}',url=target,languages=['en','zh','zh-hant'],title={'en':s['en'],'zh':s['zh'],'zh-hant':conv.convert(s['zh'])},summary={'en':s['deck_en'],'zh':s['deck_zh'],'zh-hant':conv.convert(s['deck_zh'])})
        # Editorial dates can precede already-published entries. Keep older
        # cards and their relative order, rather than changing their dates.
        updates['updates'] = sorted([entry]+[u for u in updates['updates'] if u['id']!=update_id],key=lambda u:u['date'],reverse=True)
        ledger.write_text(json.dumps(updates,ensure_ascii=False,indent=2)+'\n')
        marker = f'READER SERIES {s["slug"].upper()} LATEST'
        kind, action = (('New essay','新增专论'),('Read the essay →','阅读全文 →')) if s.get('standalone_article') else (('New reader series','新增散文系列'),('Read the series →','进入系列 →'))
        section = f'<section class="updates-section"><div class="latest-inner"><section class="updates-day" aria-labelledby="date-reader-{s["slug"]}"><header class="updates-date"><h2 id="date-reader-{s["slug"]}"><time datetime="{s["date"]}">{s["date"]}</time></h2></header><div class="updates-grid"><article class="update-card" data-update-id="{update_id}"><div class="update-meta"><span class="update-kind">'+loc(*kind,conv)+'</span><span>EN / 简 / 繁</span></div>'+loc(s['en'],s['zh'],conv,'h3')+loc(s['deck_en'],s['deck_zh'],conv,'p')+f'<a href="{target}">'+loc(*action,conv)+'</a></article></div></section></div></section>'
        wrapped = f'<!-- {marker} START -->'+section+f'<!-- {marker} END -->'
        latest_path = ROOT/'latest.html'
        latest = latest_path.read_text()
        pattern = re.compile(r'<!-- '+re.escape(marker)+r' START -->.*?<!-- '+re.escape(marker)+r' END -->\n?',re.S)
        latest = pattern.sub('',latest,count=1)
        position = next(i for i,u in enumerate(updates['updates']) if u['id']==update_id)
        following = next((u for u in updates['updates'][position+1:] if f'data-update-id="{u["id"]}"' in latest),None)
        if following:
            card = latest.index(f'data-update-id="{following["id"]}"')
            first = latest.rfind('<!--',latest.index('<main class="site-shell-main">'),card)
            assert first >= 0,'The following update must retain its archive marker'
        else:
            first = latest.index('</main>',latest.index('<main class="site-shell-main">'))
        latest = latest[:first]+wrapped+'\n'+latest[first:]
        latest_path.write_text(latest)
        (ROOT/'index.html').write_text(render_home())
    finally:
        conv.close()
    print(f'Connected {s["slug"]}: six shelves preserved; bounded home updates')


if __name__ == '__main__':
    main()
