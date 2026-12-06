"""Author-approved chapter 77 transition, continuing Xiangyun's words in chapter 76."""
from pathlib import Path
import argparse
import re
import html

ROOT=Path(__file__).resolve().parents[1]/"classics/hongloumeng"
DATA={
  "zh-Hans": [
    "话说王夫人见中秋已过",
    "原来王夫人见中秋已过",
    "话说湘云因道：“都是你病的原故，所以睡不安稳。你看凤姐姐如今虽好了些，还每日请大夫来瞧呢。”",
    "校记：本回开头湘云接话为大知据第76回回末拟补，非曹雪芹原文。"
  ],
  "zh-hant": [
    "話說王夫人見中秋已過",
    "原來王夫人見中秋已過",
    "話說湘雲因道：“都是你病的原故，所以睡不安穩。你看鳳姐姐如今雖好了些，還每日請大夫來瞧呢。”",
    "校記：本回開頭湘雲接話為大知據第76回回末擬補，非曹雪芹原文。"
  ],
  "en": [
    "After the Mid-Autumn Festival, Lady Wang found",
    "As it happened, after the Mid-Autumn Festival Lady Wang found",
    "‘It’s all because of your illness,’ Xiang-yun said. ‘That’s why you can’t sleep soundly. Look at Xi-feng: though she’s a little better now, she still has the doctor in every day.’",
    "Editorial note: Xiang-yun’s opening words are a literary supplement by Han Qin, continuing the end of Chapter 76, not recovered text by Cao Xueqin."
  ],
  "ja": [
    "さて、中秋も過ぎ",
    "というのも、中秋も過ぎ",
    "湘雲は言った。「みんなあなたの病気のせいよ。だからぐっすり眠れないの。鳳姐さんだって、このごろ少しよくなったけれど、まだ毎日お医者に来てもらっているわ」。",
    "校訂注：冒頭の湘雲の言葉は第76回末を受けて秦漢（大知）が補作したものであり、曹雪芹の原文ではない。"
  ],
  "de": [
    "Nach dem Mittherbstfest ging es Phönix besser.",
    "Nach dem Mittherbstfest ging es Phönix nämlich besser.",
    "»Das kommt alles von deiner Krankheit«, sagte Xiangyun. »Darum schläfst du auch so schlecht. Sieh doch Phönix an: Es geht ihr jetzt schon etwas besser, und trotzdem lässt sie jeden Tag noch den Arzt kommen.«",
    "Anmerkung zur Edition: Xiangyuns Worte am Anfang sind eine literarische Ergänzung von Han Qin, die den Schluss von Kapitel 76 aufgreift, kein wiedergefundener Originaltext Cao Xueqins."
  ],
  "fr": [
    "La mi-automne passée, la Seconde Dame Wang vit",
    "Or, la mi-automne passée, la Seconde Dame Wang vit",
    "« C’est toujours ta maladie, dit Brume de Rivière. Voilà pourquoi tu dors si mal. Regarde Grande Sœur Phénix : elle va déjà un peu mieux, et pourtant on fait encore venir le médecin chaque jour. »",
    "Note d’édition : les paroles de Brume de Rivière à l’ouverture de ce récit, qui reprennent la fin du récit 76, sont un complément littéraire de Han Qin, non un texte retrouvé de Cao Xueqin."
  ],
  "es": [
    "Pasada ya la fiesta del Medio Otoño, la dama Wang vio",
    "En efecto, pasada ya la fiesta del Medio Otoño, la dama Wang vio",
    "«Todo es por tu enfermedad», dijo Xiangyun. «Por eso no duermes bien. Mira a Xifeng: aunque ya está algo mejor, todavía viene el médico a verla todos los días».",
    "Nota de edición: las palabras iniciales de Xiangyun son un suplemento literario de Han Qin que enlaza con el final del capítulo 76, no texto recuperado de Cao Xueqin."
  ],
  "ko": [
    "중추절이 지나자 희봉의 병이",
    "실은 중추절이 지나자 희봉의 병이",
    "상운이 말했다. “모두 병 때문이지요. 그러니 잠을 편히 못 주무시지요. 희봉 언니도 이제 좀 나아졌지만 아직도 날마다 의원을 불러 진찰을 받잖아요.”",
    "판본 주: 이 회 첫머리 상운의 말은 제76회 끝부분에 이어 Han Qin(大知)이 문맥에 맞추어 보충한 문학적 창작이며 조설근의 원문이 아니다."
  ]
}

def apply(s,lang):
    old,new,lead,note=DATA[lang]
    paragraph='<p class="prose" id="ch077-supplement">'+html.escape(lead,quote=False)+'</p>'
    notice='<aside class="notice" id="ch077-supplement-note"><p>'+html.escape(note,quote=False)+'</p></aside>'
    if paragraph in s:
        assert notice in s and new in s
        return s
    pattern=r'(<p\b[^>]*>)'+re.escape(old)
    matches=list(re.finditer(pattern,s))
    assert len(matches)==1,(lang,len(matches))
    m=matches[0]
    s=s[:m.start()]+paragraph+m.group(1)+new+s[m.end():]
    assert s.count("</article>")==1
    return s.replace("</article>","</article>"+notice,1)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    changed=[]
    for lang in DATA:
        f=ROOT/("" if lang=="zh-Hans" else lang)/"ch077.html"
        old=f.read_text()
        new=apply(old,lang)
        assert apply(new,lang)==new
        if old!=new: changed.append((f,new))
    if changed and not args.write: raise SystemExit("Missing supplements")
    for f,s in changed: f.write_text(s)
    print(f"Verified chapter 77 transition in eight languages; changed {len(changed)} pages.")
if __name__=="__main__": main()
