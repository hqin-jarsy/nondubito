"""Final reading links and edition copy for the Red Chamber project hub."""
from html import escape
import re
ROOT="originals/hongloumeng/"
HUB_COPY={
 'zh':('第八十一至第一百一十回 · 八语全文','秦汉原创续写后三十回八语齐备。第八十一至九十回按 r57 定稿更新，第九十一至第一百一十回首次发布。可从第八十一回读起，也可直接续读第九十一回。','从第八十一回读起','从第九十一回续读','后三十回回目'),
 'zh-hant':('第八十一至第一百一十回 · 八語全文','秦漢原創續寫後三十回八語齊備。第八十一至九十回按 r57 定稿更新，第九十一至第一百一十回首次發布。可從第八十一回讀起，也可直接續讀第九十一回。','從第八十一回讀起','從第九十一回續讀','後三十回回目'),
 'en':('Chapters 81–110 in eight languages','All thirty chapters of Han Qin’s original continuation are available in eight languages. Chapters 81–90 have been updated to the r57 text; chapters 91–110 appear here for the first time. Start at chapter 81 or pick up at chapter 91.','Start at chapter 81','Continue at chapter 91','All thirty chapters'),
}

FIRST80_R57={'zh': '<section id="first80"><p class="eyebrow">庚辰底本与补写 · 前八十回</p><h2>大知续写庚辰版</h2><p>前八十回以庚辰本为主要依据，秦汉校订并作明确标注的文学补写；第八十一至一百一十回为秦汉原创续写。</p><p class="edition-note">第一至第一百一十回均有八语正文，版本说明列明底本与主要文学创作。</p><div class="featured"><a href="../../../classics/hongloumeng/index.html" >前八十回 · 回目目录</a><a href="../../../classics/hongloumeng/ch001.html" >从第一回开始</a><a href="../../../classics/hongloumeng/edition.html" >版本说明</a><a href="../../../classics/hongloumeng/index.html" >简体中文</a><a href="../../../classics/hongloumeng/zh-hant/index.html" >繁體中文</a><a href="../../../classics/hongloumeng/en/index.html" >English</a><a href="../../../classics/hongloumeng/ja/index.html" >日本語</a><a href="/classics/hongloumeng/fr/index.html">Français</a><!-- GERMAN-ENTRY:START --><a href="/classics/hongloumeng/de/index.html" lang="de">Deutsch</a><!-- GERMAN-ENTRY:END --><!-- SPANISH-ENTRY:START --><a href="/classics/hongloumeng/es/index.html" lang="es">Español · 1–80</a><!-- SPANISH-ENTRY:END --><!-- KOREAN-ENTRY:START --><a href="/classics/hongloumeng/ko/index.html" lang="ko">한국어 · 1–80</a><!-- KOREAN-ENTRY:END --></div></section>', 'en': '<section id="first80"><p class="eyebrow">GENGCHEN TEXT AND SUPPLEMENTS · CHAPTERS 1–80</p><h2>Dazhi Gengchen Continuation Edition</h2><p>Read chapters 1–80, based primarily on Gengchen with declared adaptations by Han Qin; chapters 81–110 are his original continuation.</p><p class="edition-note">Chapters 1–110 are available in eight languages. The edition statement identifies the textual basis and major creative contributions.</p><div class="featured"><a href="../../../../classics/hongloumeng/en/index.html" >Chapters 1–80 · English contents</a><a href="../../../../classics/hongloumeng/en/ch001.html" >Start chapter 1 · English</a><a href="../../../../classics/hongloumeng/en/edition.html" >About the edition</a><a href="../../../../classics/hongloumeng/index.html" >简体中文</a><a href="../../../../classics/hongloumeng/zh-hant/index.html" >繁體中文</a><a href="../../../../classics/hongloumeng/en/index.html" >English</a><a href="../../../../classics/hongloumeng/ja/index.html" >日本語</a><a href="/classics/hongloumeng/fr/index.html">Français</a><!-- GERMAN-ENTRY:START --><a href="/classics/hongloumeng/de/index.html" lang="de">Deutsch</a><!-- GERMAN-ENTRY:END --><!-- SPANISH-ENTRY:START --><a href="/classics/hongloumeng/es/index.html" lang="es">Español · 1–80</a><!-- SPANISH-ENTRY:END --><!-- KOREAN-ENTRY:START --><a href="/classics/hongloumeng/ko/index.html" lang="ko">한국어 · 1–80</a><!-- KOREAN-ENTRY:END --></div></section>', 'zh-hant': '<section id="first80"><p class="eyebrow">庚辰底本與補寫 · 前八十回</p><h2>大知續寫庚辰版</h2><p>前八十回以庚辰本為主要依據，秦漢校訂並作明確標註的文學補寫；第八十一至一百一十回為秦漢原創續寫。</p><p class="edition-note">第一至第一百一十回均有八語正文，版本說明列明底本與主要文學創作。</p><div class="featured"><a href="../../../../classics/hongloumeng/zh-hant/index.html" >前八十回 · 回目目錄</a><a href="../../../../classics/hongloumeng/zh-hant/ch001.html" >從第一回開始</a><a href="../../../../classics/hongloumeng/zh-hant/edition.html" >版本說明</a><a href="../../../../classics/hongloumeng/index.html" >简体中文</a><a href="../../../../classics/hongloumeng/zh-hant/index.html" >繁體中文</a><a href="../../../../classics/hongloumeng/en/index.html" >English</a><a href="../../../../classics/hongloumeng/ja/index.html" >日本語</a><a href="/classics/hongloumeng/fr/index.html">Français</a><!-- GERMAN-ENTRY:START --><a href="/classics/hongloumeng/de/index.html" lang="de">Deutsch</a><!-- GERMAN-ENTRY:END --><!-- SPANISH-ENTRY:START --><a href="/classics/hongloumeng/es/index.html" lang="es">Español · 1–80</a><!-- SPANISH-ENTRY:END --><!-- KOREAN-ENTRY:START --><a href="/classics/hongloumeng/ko/index.html" lang="ko">한국어 · 1–80</a><!-- KOREAN-ENTRY:END --></div></section>'}

def sub(l): return '' if l=='zh' else l+'/'
def hub(s,l,revision='r57'):
    cap,copy,*labels=HUB_COPY[l]
    if revision == 'r58':
        copy = {'zh': '秦汉原创续写后三十回八语齐备。现行正文为 r58，原有回目和网址不变。可从第八十一回读起，也可直接续读第九十一回。', 'zh-hant': '秦漢原創續寫後三十回八語齊備。現行正文為 r58，原有回目和網址不變。可從第八十一回讀起，也可直接續讀第九十一回。', 'en': 'All thirty chapters of Han Qin’s original continuation are available in eight languages. This is the revised r58 text, with the same chapter numbers and reading links. Start at chapter 81 or pick up at chapter 91.'}[l]
    start='<section id="continuation">'
    body,rest=s.split(start,1)
    if '<section id="first80">' in body:
        body,n=re.subn(r'<section id="first80">.*?</section>',lambda _:FIRST80_R57[l],body,count=1,flags=re.S)
        assert n==1
    section,end=rest.split('</section>',1)
    section,n=re.subn(r'(<h2>.*?</h2>)<p class="status">.*?</p>\s*<p>.*?</p>',lambda m:m[1]+f'<p class="status">{escape(cap)}</p>\n<p>{escape(copy)}</p>',section,count=1,flags=re.S)
    assert n==1
    code={'zh':'zh-Hans','zh-hant':'zh-Hant','en':'en'}[l]
    prefix=('/'+ROOT+sub(l))
    html=''.join(f'<a href="{prefix+f}" hreflang="{code}">{escape(label)}</a>' for f,label in zip(('ch081.html','ch091.html','index.html'),labels))
    section,n=re.subn(r'<div class="featured">.*?</div>',f'<div class="featured">{html}</div>',section,count=1,flags=re.S)
    assert n==1
    body=(body.replace('Chapters 81–90 of Han Qin’s separate continuation','Chapters 81–110 of Han Qin’s separate continuation')
      .replace('第八十一至九十回均有八語版','第八十一至第一百一十回均有八語版')
      .replace('第八十一至九十回均有八语版','第八十一至第一百一十回均有八语版'))
    updated=body+start+section+'</section>'+end
    assert '91–110 remain unpublished' not in updated and '第一百一十回尚未公開' not in updated and '第一百一十回尚未公开' not in updated
    return updated
