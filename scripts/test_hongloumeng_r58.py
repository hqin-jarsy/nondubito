"""Verify the r58 release and the unchanged r57 paragraphs and pages."""
import html
import json
import re
import unittest
from urllib.parse import unquote, urlsplit

import build_hongloumeng_original as original
import build_hongloumeng_r57 as r57
import build_hongloumeng_r58 as r58


@unittest.skipUnless(original.PUBLICATION.get("edition_revision") == "r58", "r58 is not the active release")
class R58Continuation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest, source, cls.patches = r58.load_payload()
        cls.author = dict((k,units) for k,_,units in r58.author_chapters(source))
        cls.after = original.render()
        cls.before = r57.render_release(preview=False)

    def test_reproducibility_and_scope(self):
        self.assertEqual(len(self.after),248)
        differences = {p for p,s in self.after.items() if s != self.before[p]}
        self.assertEqual(len(differences),152 + (8 if self.manifest.get("heading_overrides") else 0))
        self.assertEqual({p.stem for p in differences if p.stem != "index"},set(self.manifest["changed_chapters"]))
        for path, content in self.after.items():
            self.assertEqual(path.read_text(),content,str(path))
            self.assertNotIn("noindex,nofollow",content,str(path))
            for link in re.findall(r'href="([^"]+)"',content):
                u=urlsplit(html.unescape(link))
                if u.scheme or not u.path:
                    continue
                dest=(original.ROOT / unquote(u.path).lstrip("/")) if u.path.startswith("/") else (path.parent / unquote(u.path))
                self.assertTrue(dest.resolve().exists(),(path,link))

    def test_source_continuity_and_rendered_metadata(self):
        baseline = json.loads((r57.DATA/"chapters.json").read_text())
        for p,s in self.after.items():
            if p.stem not in self.manifest["changed_chapters"]:
                continue
            key = p.stem
            lang = "zh" if p.parent.name=="hongloumeng" else p.parent.name
            fragments = lambda x: dict((int(n),v) for n,v in re.findall(
                r'<div data-source-unit="(\d+)"(?: class="[^"]*")?>(.*?)</div>',x,re.S))
            current = fragments(s)
            old = fragments(self.before[p])
            self.assertEqual(list(current),list(range(1,len(self.author[key])+1)),p)
            record = baseline[key]
            reuse,_ = r58.chapter_delta(list(record["numbered_source"].values()),self.author[key],key)
            for new,prev in reuse.items():
                self.assertEqual(current[new],old[prev],(p,new,prev))
            if lang=="zh":
                for i,line in enumerate(self.author[key],1):
                    for a,b in record.get("approved_display_spelling_overrides",{}).items():
                        line=line.replace(a,b)
                    self.assertEqual(html.unescape(re.sub(r"<[^>]+>","",current[i])),line,(p,i))
            old_schema, new_schema = (json.loads(re.search(
                r'<script type="application/ld\+json">(.*?)</script>',x,re.S)[1])
                for x in (self.before[p],s))
            for k in ("url","datePublished","inLanguage","position"):
                self.assertEqual(old_schema[k],new_schema[k],(p,k))
            if key not in self.manifest.get("heading_overrides", {}):
                self.assertEqual(old_schema["name"],new_schema["name"])
            else:
                idx = self.after[p.with_name("index.html")]
                idx_schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',idx,re.S)[1])
                self.assertEqual(next(x["name"] for x in idx_schema["hasPart"] if x["url"]==new_schema["url"]),new_schema["name"])
            self.assertEqual(new_schema["dateModified"],self.manifest.get("chapter_revision_dates",{}).get(key,self.manifest["planned_release_date"]))
            self.assertEqual(re.findall(r'<link rel="alternate"[^>]*>',s),
                             re.findall(r'<link rel="alternate"[^>]*>',self.before[p]))

    def test_key_decisions(self):
        path = lambda n: original.TARGET / f"ch{n:03}.html"
        ch95 = self.after[path(95)]
        self.assertIn("拚却二年缧绁苦，公堂掷状绝尘埃！",ch95)
        pieces=re.findall(r'data-source-unit="\d+" class="piece-title"><h3>(.*?)</h3>',ch95)
        self.assertEqual(pieces[1:11],["女娲","精卫","许穆夫人","巴清","蔡文姬","谢道韫","冼夫人","薛涛","李清照","秦良玉"])
        self.assertIn("赴",self.after[path(85)])
        self.assertIn("拣完了，你吃什么？",self.after[path(97)])
        self.assertIn("我薛氏亦情愿离异",self.after[path(107)])
        self.assertIn("口供一纸",self.after[path(107)])
        ch110 = self.after[path(110)]
        self.assertIn("此赋有尽，卿岂尽于此赋！",ch110)
        self.assertLess(ch110.index("【全书终】"),ch110.index('<aside class="novel-text author-colophon">'))
        self.assertIn("梅溪话宝鉴，西堂录天香。",ch110)
