from pathlib import Path
from html.parser import HTMLParser
from html import unescape
import re, json, sys, unicodedata
from urllib.parse import urlsplit, unquote
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'classics/hongloumeng'
D=ROOT/'data/hongloumeng/author-adaptations'
LANGS={'zh-hans':'','zh-hant':'zh-hant','en':'en','ja':'ja','fr':'fr','de':'de','es':'es','ko':'ko'}
N=(64,67)
def tx(s):return unescape(re.sub(r'<[^>]+>','',s)).strip()
def compact(s):return ''.join(c.lower() for c in s if unicodedata.category(c)[0] not in 'PZ' and not c.isspace())
def get(pattern,s):return re.search(pattern,s,re.S).group(1)
def article(s):return get(r'(<article\b[^>]*>.*?</article>)',s)
class Links(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.ids=[];self.hrefs=[];self.alts={};self.canonical=None
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if t=='a' and a.get('href'):self.hrefs.append(a['href'])
  if t=='link' and a.get('rel')=='alternate':self.alts[a.get('hreflang')]=a.get('href')
  if t=='link' and a.get('rel')=='canonical':self.canonical=a.get('href')
expected={n:re.split(r'\n\s*\n',(D/f'ch{n:03}.md').read_text().strip())[1:] for n in N}
notes={'zh-hans':('大知','庚辰本'),'zh-hant':('大知','庚辰本'),'en':('Han Qin','Gengchen manuscript'),'ja':('秦漢','庚辰本'),'fr':('Han Qin','Gengchen'),'de':('Han Qin','Gengchen-Manuskript'),'es':('Han Qin','Gengchen'),'ko':('Han Qin','경진본')}
fail=[]
for l,folder in LANGS.items():
 index=(BASE/folder/'index.html').read_text()
 chunk=json.loads((ROOT/'data/search'/f'{l}.json').read_text())['records']
 ed=(BASE/folder/'edition.html').read_text(); assert 'ch64-ch67-adaptation-note' in ed
 for n in N:
  file=BASE/folder/f'ch{n:03}.html'; s=file.read_text(); a=article(s)
  pars=[(attrs,tx(body)) for attrs,body in re.findall(r'<p\b([^>]*?)>(.*?)</p>',a,re.S) if re.search(r'class="[^"]*(?:prose|verse|poem)',attrs)]
  assert len(pars)==len(expected[n]),(l,n,len(pars))
  assert all(t for _,t in pars)
  vc=sum(bool(re.search('verse|poem',attrs)) for attrs,_ in pars);assert vc==(15 if n==64 else 0),(l,n,vc)
  if l=='zh-hans':assert [t for _,t in pars]==expected[n]
  if l=='zh-hant':assert [len(t) for _,t in pars]==[len(t) for t in expected[n]]
  # Keep surviving published paragraph anchors when the chapter 67 garden digression is cut.
  block_ids = [i for i in range(1, 160) if not 92 <= i <= 103] if n == 67 else list(range(1, len(pars)+1))
  if l in ('fr','es','de','ko'):
   assert [int(get(r'data-source-block="(\d+)"',attrs)) for attrs,_ in pars]==block_ids
  elif l=='en':
   assert [int(get(r'id="hlm-c\d+-b(\d+)-s1"',attrs)) for attrs,_ in pars]==block_ids
  assert all(x in s for x in notes[l]),(l,n,'missing adaptation note')
  assert not re.search(r'\b(?:TODO|FIXME|PLACEHOLDER)\b|\[text missing\]',a),(l,n,'placeholder')
  links=Links();links.feed(s);assert len(links.ids)==len(set(links.ids)),(l,n,'duplicate ID')
  assert links.canonical=='https://nondubito.net/'+str(file.relative_to(ROOT)),(l,n,links.canonical)
  want=['zh-Hans','zh-Hant','en','ja','fr','de','es','ko']
  assert all(x in links.alts for x in want),(l,n,'missing alt')
  for h in links.hrefs:
   if h.startswith('#') and h[1:] and h[1:] not in links.ids:fail.append((l,n,'internal anchor',h))
   if h.startswith(('https://','http://','mailto:','#')):continue
   path=urlsplit(h).path
   if not path:continue
   dest=ROOT/path.lstrip('/') if path.startswith('/') else file.parent/path
   if not dest.exists():fail.append((l,n,'relative link',h))
  for prevnext,num in [('prev',n-1),('next',n+1)]:
   assert any(h.endswith(f'ch{num:03}.html') for h in links.hrefs),(l,n,prevnext)
  title=tx(get(r'<h1\b[^>]*>(.*?)</h1>',s))
  row=get(r'<a\b[^>]*href="[^"]*ch'+f'{n:03}'+r'\.html"[^>]*>(.*?)</a>',index)
  assert compact(title) in compact(tx(row)),(l,n,title,tx(row))
  rec=[r for r in chunk if r['u']==str(file.relative_to(ROOT))]
  assert len(rec)==1,(l,n,'search')
  # Japanese search title excludes chapter number.
  if l=='ja': assert compact(title.split('　',1)[1]) in compact(rec[0]['t']),(l,n,'search title')
  else: assert compact(title) in compact(rec[0]['t']),(l,n,'search title',title,rec[0]['t'])
  print(l,n,len(pars),vc,'OK')
print('Link findings:',fail)
assert not fail
print('All 16 reading pages validated')
