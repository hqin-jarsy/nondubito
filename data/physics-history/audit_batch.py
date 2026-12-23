from pathlib import Path
import re,json,hashlib,sys
from collections import Counter
ROOT=Path(__file__).resolve().parent
LANGS=('zh-Hans','zh-Hant','en','de','fr','es','ja','ko')
def structure(text):
    blocks=[x for x in re.split(r'\n\s*\n', text.strip()) if x.strip()]
    return {'headings':len(re.findall(r'^## ',text,re.M)),'paragraphs':sum(not x.startswith('#') for x in blocks),'blocks':len(blocks),'bold':text.count('**')//2}
def check(first,last):
    result={}
    for ep in range(first,last+1):
        name=f'ep{ep:02d}.md'
        base=(ROOT/'sources'/'zh-Hans'/name).read_text()
        basest=structure(base)
        for lang in LANGS:
            p=ROOT/'sources'/lang/name
            if not p.is_file(): 
                result[f'{lang}/{name}']={'status':'missing'}
                continue
            t=p.read_text()
            st=structure(t)
            errors=[]
            if not t.startswith('# '):errors.append('title')
            for key in ('headings','paragraphs','blocks','bold'):
                if st[key]!=basest[key]:errors.append(f'{key}: {st[key]} != {basest[key]}')
            if len(t)<len(base)*0.55:errors.append('suspiciously short')
            if 'TODO' in t or '待译' in t:errors.append('placeholder')
            if ep<40 and ep>first:
                prev=(ROOT/'sources'/lang/f'ep{ep-1:02d}.md')
                if prev.exists() and t.strip().splitlines()[-1]!=prev.read_text().strip().splitlines()[-1]:
                    errors.append('refrain mismatch')
            result[f'{lang}/{name}']={'status':'check' if errors else 'structural pass','errors':errors,'chars':len(t),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),**st}
    return result
if __name__=='__main__':
    first=int(sys.argv[1]);last=int(sys.argv[2])
    result=check(first,last)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if any(x['status']!='structural pass' for x in result.values()):sys.exit(1)
