"""Build the r58 continuation as a reviewed textual delta against r57."""
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256
import json
import re

import build_hongloumeng_r57 as r57

DATA = r57.DATA.with_name("r58")
CHAPTER_HEADING = re.compile(r"^(# 第[一二三四五六七八九十百]+回[^\n]+)\n", re.M)
LANGS = tuple(lang for lang in r57.LANG if lang != "zh")
RANGES = ("verse", "formalProse", "rollEntries", "authorNote")
POINTS = ("headings", "prosePrefaces", "endingMarker")


def digest(data):
    return sha256(data).hexdigest()


def author_chapters(source):
    parts = CHAPTER_HEADING.split(source)
    assert len(parts) == 61 and parts[0].startswith("# 红楼梦后三十回")
    for n, (heading, body) in enumerate(zip(parts[1::2], parts[2::2]), 81):
        yield f"ch{n:03}", heading, [
            line for line in body.splitlines() if line.strip() and line.strip() != "---"
        ]


def chapter_delta(before, after, key):
    """Map exact old units to their new positions; preserve unique moved units."""
    reuse, same_slots = {}, {}
    old_counts, new_counts = Counter(before), Counter(after)
    old_positions = {text:i for i, text in enumerate(before, 1)}
    for tag, a, b, c, d in SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
        if b-a == d-c:
            same_slots.update(zip(range(a+1, b+1), range(c+1, d+1)))
        if tag == "equal":
            reuse.update(zip(range(c+1, d+1), range(a+1, b+1)))
    for i, text in enumerate(after, 1):
        if i not in reuse and old_counts[text] == new_counts[text] == 1 and text:
            reuse[i] = old_positions[text]
    if key == "ch095":
        # The author reordered the poems but retained the same layout slots.
        same_slots = {i:i for i in range(1,len(before)+1)}
    return reuse, same_slots


def reindex(layout, same_slots, after):
    def move(i):
        return same_slots[i]
    for typ in POINTS:
        if typ in layout:
            x = layout[typ]
            layout[typ] = [move(i) for i in x] if isinstance(x,list) else move(x)
    for typ in RANGES:
        if typ not in layout:
            continue
        x = layout[typ]
        if typ == "authorNote":
            assert move(x[1]) - move(x[0]) == x[1] - x[0]
            layout[typ] = [move(x[0]),move(x[1])]
        else:
            ranges = []
            for a,b in x:
                target = [move(i) for i in range(a,b+1)]
                assert target == list(range(target[0],target[-1]+1))
                ranges.append([target[0],target[-1]])
            layout[typ] = ranges
    layout["body_units"] = len(after)
    layout.pop("sha256",None)


def load_payload():
    manifest = json.loads((DATA/"manifest.json").read_text())
    assert manifest["revision"] == "r58" and manifest["baseline"] == "r57"
    assert manifest["range"] == [81, 110]
    raw = (DATA/"r58-author-master.md").read_bytes()
    payload = (DATA/"translations.json").read_bytes()
    assert digest(raw) == manifest["author_sha256"]
    assert digest(payload) == manifest["translations_sha256"]
    assert digest((r57.DATA/"manifest.json").read_bytes()) == manifest["baseline_sha256"]
    return manifest, raw.decode(), json.loads(payload)


def render_release():
    """Keep unchanged reader pages byte-identical to the r57 build."""
    manifest, source, patches = load_payload()
    assert manifest["publication_state"] == "ready"
    pages = r57.render_release(preview=False)
    records = json.loads((r57.DATA/"chapters.json").read_text())
    shells = json.loads((r57.DATA/"templates.json").read_text())
    assert set(patches) == set(LANGS)
    updated = []
    for key, heading, after in author_chapters(source):
        r = records[key]
        before = list(r["numbered_source"].values())
        overrides = manifest.get("heading_overrides", {}).get(key)
        if overrides:
            assert set(overrides) == set(LANGS)
            r["raw_author_heading"] = heading
            for lang, parts in overrides.items():
                assert len(parts) == 3
                r["locale_proofs"][lang]["heading_parts"] = parts
        else:
            assert heading == r["raw_author_heading"], (key,heading)
        if before == after:
            assert not any(key in p for p in patches.values())
            continue
        updated.append(key)
        reuse, slots = chapter_delta(before, after, key)
        required = {str(i) for i in range(1,len(after)+1) if i not in reuse}
        for lang, updates in patches.items():
            translated = r["locale_proofs"][lang]["numbered_html"]
            locale_patch = updates[key]
            assert set(locale_patch) == required, (key,lang,sorted(required-set(locale_patch)))
            r["locale_proofs"][lang]["numbered_html"] = {
                str(i):(translated[str(reuse[i])] if i in reuse else locale_patch[str(i)])
                for i in range(1,len(after)+1)
            }
        r["numbered_source"] = {str(i):x for i,x in enumerate(after,1)}
        reindex(r["layout"], slots, after)
        chapter = int(key[2:])
        for lang in r57.LANG:
            path = r57.ROOT_DIR/"originals"/"hongloumeng"/r57.subdir(lang)/(key+".html")
            base = pages[path]
            before_schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',base,re.S)[1])
            r["original_site_metadata_by_locale"].setdefault(lang,{
                k:before_schema[k] for k in ("url","datePublished","dateModified")
            })
            pages[path] = r57.render_page(lang, chapter, records, 110,
                                          manifest.get("chapter_revision_dates", {}).get(key, manifest["planned_release_date"]), shells, False)
    if manifest.get("heading_overrides"):
        date = max(manifest.get("chapter_revision_dates", {}).values())
        for lang in r57.LANG:
            path = r57.ROOT_DIR/"originals"/"hongloumeng"/r57.subdir(lang)/"index.html"
            pages[path] = r57.render_page(lang, None, records, 110, date, shells, False)
    assert updated == manifest["changed_chapters"]
    assert all(set(x)==set(updated) for x in patches.values())
    return pages
