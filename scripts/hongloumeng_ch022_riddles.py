"""Author-approved Chapter 22 literary supplements, not recovered manuscript text."""
from pathlib import Path
import argparse
import re
import html

ROOT = Path(__file__).resolve().parents[1] / "classics/hongloumeng"
DATA = {
  "zh-Hans": [
    "风雨阴晴任变迁。",
    "贾政念完沉吟片刻，因道：“这是更香。”宝钗笑道：“是更香。”贾政拈髯点头不语。再往下看，却是湘云所作，亦是七言，贾政又念道：",
    "双瓶一线两相亲，|细粟纷纷自报辰。|窄路争先呼后伴，|空房聚首作芳邻。|灯前未许欢娱歇，|掌上能教旧局新。|不信光阴留不住，|翻身又是一番春。",
    "贾政念至末句，不觉笑道：“这是玻璃漏了。”湘云笑道：“正是那西洋玩意儿。”贾政心下方略略好些，因又往下看去，是黛玉所作，只见写道：",
    "无端秋水上双眸，|欲向人前强自留。|颗颗似珠穿不得，|行行如雨拭还流。|春来有意斑湘竹，|夜半无声湿锦裯。|壶漏涸来犹可注，|此泉倾尽不能收。",
    "校记：庚辰本本回末正文残缺。湘云、黛玉二首灯谜及相应叙事为大知据上下文拟补，非曹雪芹原文。"
  ],
  "zh-hant": [
    "風雨陰晴任變遷。",
    "賈政念完沉吟片刻，因道：“這是更香。”寶釵笑道：“是更香。”賈政拈髯點頭不語。再往下看，卻是湘雲所作，亦是七言，賈政又念道：",
    "雙瓶一線兩相親，|細粟紛紛自報辰。|窄路爭先呼後伴，|空房聚首作芳鄰。|燈前未許歡娛歇，|掌上能教舊局新。|不信光陰留不住，|翻身又是一番春。",
    "賈政念至末句，不覺笑道：“這是玻璃漏了。”湘雲笑道：“正是那西洋玩意兒。”賈政心下方略略好些，因又往下看去，是黛玉所作，只見寫道：",
    "無端秋水上雙眸，|欲向人前強自留。|顆顆似珠穿不得，|行行如雨拭還流。|春來有意斑湘竹，|夜半無聲濕錦裯。|壺漏涸來猶可注，|此泉傾盡不能收。",
    "校記：庚辰本本回末正文殘缺。湘雲、黛玉二首燈謎及相應敘事為大知據上下文擬補，非曹雪芹原文。"
  ],
  "en": [
    "And let wind and rain, shade and sunshine change as they will.",
    "Jia Zheng paused in thought when he had finished. ‘A timekeeping incense stick,’ he said. ‘Yes, a timekeeping incense stick,’ said Bao-chai with a smile. He stroked his beard and nodded without another word. Further down was Xiang-yun’s poem, also in seven-character lines. He read aloud:",
    "Two flasks, close companions joined at a single slender neck;|Grains like millet stream down and tell the hour.|They race through the narrow passage, calling to those behind;|In the empty chamber they meet and become good neighbours.|By lantern-light I won’t have the merriment end;|Here in my hand an old game can begin anew.|I won’t believe that time cannot be made to stay:|Turn it over, and there’s another spring!",
    "At the last line Jia Zheng could not help smiling. ‘That’s a sand-glass.’ ‘Yes, that little Western contrivance!’ Xiang-yun replied, smiling. His heart felt a little lighter. He looked further down, where Dai-yu had written:",
    "For no reason autumn waters rise to both my eyes;|Before others I strive to hold them back.|Pearl upon pearl, yet none can be strung;|Line upon line like rain: I wipe them away, and still they flow.|In spring they would stain the bamboo of the Xiang;|At midnight, soundless, they wet the brocade quilt.|When the water-clock runs dry it can still be filled;|Once this spring has poured itself out, it can never be gathered back.",
    "Editorial note: The end of this chapter is incomplete in the Gengchen manuscript. Xiang-yun’s and Dai-yu’s riddle poems and the accompanying narrative are literary supplements by Han Qin, not recovered text by Cao Xueqin."
  ],
  "de": [
    "ob Wind, ob Regen, klarer Himmel oder Wolken wechseln.",
    "Herr Tschong sann nach dem letzten Vers einen Augenblick nach. »Das ist ein Räucherstäbchen, das die Stunden misst.« Pao Tschai lächelte. »Ja, ein Stundenräucherstäbchen.« Er strich sich über den Bart und nickte schweigend. Weiter unten folgte Xiangyuns Gedicht, ebenfalls in Versen zu sieben Schriftzeichen. Herr Tschong las:",
    "Zwei Fläschchen, an einem engen Hals vereint;|wie Hirsekörnchen rieselt es und gibt die Stunde an.|Durchs enge Gässchen eilen sie und rufen den Gefährten nach;|im leeren Zimmer finden sie sich als gute Nachbarn wieder.|Beim Schein der Lampen soll das frohe Treiben nicht vergehen;|in meiner Hand beginnt das alte Spiel von neuem.|Ich glaube nicht, dass man die Zeit nicht halten kann:|Einmal umgedreht, und wieder ist es Frühling!",
    "Beim letzten Vers musste Herr Tschong lächeln. »Das ist eine gläserne Sanduhr.« Xiangyun lächelte. »Ja, eben jenes Spielzeug aus dem Westen!« Ihm wurde ein wenig leichter ums Herz. Er las weiter; nun kam Blaujuwels Gedicht:",
    "Grundlos steigt mir Herbstwasser in beide Augen;|vor andern suche ich es mühsam zurückzuhalten.|Perle um Perle, doch auf keine Schnur zu reihen;|Bahn um Bahn wie Regen: Ich wische sie fort, sie fließen weiter.|Im Frühling will es den Bambus am Xiang mit Flecken zeichnen;|um Mitternacht benetzt es lautlos die Brokatdecke.|Ist die Wasseruhr versiegt, kann man sie wieder füllen;|doch ist diese Quelle erst leer, lässt sich nichts zurückholen.",
    "Anmerkung zur Edition: Der Schluss des Kapitels ist in der Gengchen-Handschrift unvollständig. Die beiden Rätselgedichte von Xiangyun und Blaujuwel samt der verbindenden Erzählung sind literarische Ergänzungen von Han Qin, kein wiedergefundener Originaltext Cao Xueqins."
  ],
  "fr": [
    "Que changent à leur gré vent et pluie, ciel couvert ou ciel clair.",
    "Jia le Politique acheva sa récitation, songea un instant et dit : « C’est un bâton d’encens qui marque les heures. » Grande Sœur Joyau sourit : « Oui, de l’encens horaire. » Il se caressa la barbe et hocha la tête en silence. Plus bas, Brume de Rivière avait elle aussi composé un poème en vers de sept caractères. Il reprit :",
    "Deux fioles qu’un passage étroit unit tendrement ;|De menus grains de millet s’écoulent et disent l’heure.|Dans l’étroit passage, ils se pressent, appellent ceux qui suivent ;|Dans la chambre vide, les voilà réunis, heureux voisins.|Devant les lanternes, que nos joies ne prennent point fin ;|Dans ma main, le vieux jeu recommence.|Je ne crois pas que le temps ne puisse être retenu :|Il suffit de retourner le tout, et voilà un autre printemps !",
    "Au dernier vers, Jia le Politique ne put retenir un sourire. « C’est un sablier de verre. » Brume de Rivière sourit : « Justement, ce petit jouet venu d’Occident ! » Il se sentit un peu mieux et poursuivit sa lecture. La sœurette Lin avait écrit :",
    "Sans raison monte à mes yeux une eau d’automne ;|Devant les autres, je m’efforce de la retenir.|Perle après perle, impossible de les enfiler ;|Sillons de pluie : je les essuie, ils coulent encore.|Au printemps, elle voudrait tacheter les bambous du Xiang ;|À minuit, elle mouille en silence la couverture de brocart.|La clepsydre tarie peut encore être emplie ;|Mais quand cette source a tout donné, nul n’en ramène les eaux.",
    "Note d’édition : la fin de ce récit est lacunaire dans le manuscrit Gengchen. Les deux énigmes en vers de Brume de Rivière et de la sœurette Lin, ainsi que les passages narratifs qui les relient, sont des compléments littéraires de Han Qin, non des textes retrouvés de Cao Xueqin."
  ],
  "es": [
    "y dejar que cambien el viento y la lluvia, el cielo oscuro y el despejado.",
    "Jia Zheng acabó de recitar, meditó un instante y dijo: «Es una varilla de incienso para medir las horas». Baochai respondió sonriendo: «Sí, incienso de las vigilias». Jia Zheng se acarició la barba y asintió sin decir más. A continuación venían unos versos de siete caracteres, compuestos por Xiangyun. Jia Zheng volvió a recitar:",
    "Dos frascos, unidos por un paso estrecho, viven en buena compañía;|granos menudos, como mijo, caen y anuncian las horas.|Por la senda angosta se adelantan, llaman a los que vienen detrás;|en la estancia vacía se reúnen y se hacen buenos vecinos.|A la luz de los faroles no dejaré que acabe la alegría;|en la palma de mi mano el viejo juego empieza de nuevo.|¡No creo que el tiempo se nos tenga que escapar!|Le doy la vuelta y ya tenemos otra primavera.",
    "Al llegar al último verso, Jia Zheng no pudo menos que sonreír. «Es un reloj de arena de vidrio». Xiangyun se rio: «¡Ese mismo juguetito de Occidente!». Jia Zheng sintió algún alivio y siguió leyendo. Venía ahora un poema de Daiyu:",
    "Sin motivo, aguas de otoño me suben a los ojos;|delante de otros me empeño en contenerlas.|Perla tras perla, pero no hay hilo que pueda ensartarlas;|surco tras surco, como lluvia: las enjugo y siguen corriendo.|En primavera quieren manchar los bambúes del Xiang;|a medianoche mojan en silencio la colcha de brocado.|Si la clepsidra se seca, aún se la puede llenar;|cuando este manantial se agota, ya no hay modo de recobrar sus aguas.",
    "Nota de edición: el final de este capítulo está incompleto en el manuscrito Gengchen. Los dos acertijos en verso de Xiangyun y Daiyu y la narración que los enlaza son suplementos literarios de Han Qin, no texto recuperado de Cao Xueqin."
  ],
  "ja": [
    "風雨も晴曇も、変わるにまかせよう。",
    "賈政は読み終えるとしばし考え、「これは時を計る更香だな」と言った。宝釵は笑って答えた。「はい、更香です」。賈政は髭をなで、うなずいたきり何も言わなかった。さらに先を見ると湘雲の作で、これも七言の詩だった。賈政はまた読み上げた。",
    "二つの瓶は細い一すじで結ばれ、仲むつまじく、|粟のような細粒がさらさら落ちて、時を告げる。|狭い道では先を争い、あとから来る仲間を呼び、|空っぽの部屋では寄り集まって、よい隣人となる。|灯の前の楽しみを、まだ終わらせはしない。|手のひらで、もとの遊びを新しく始められる。|過ぎる時を引き留められぬものか。|ひっくり返せば、またひと春！",
    "末の句まで読むと、賈政は思わず笑った。「これはガラスの砂時計だな」。湘雲は笑って、「ええ、あの西洋のおもちゃです」と答えた。賈政は少し気が晴れ、また先に目を移した。黛玉の作にはこうあった。",
    "わけもなく秋の水が両の瞳に満ち、|人前では懸命にこらえようとする。|一粒一粒、珠に似ていながら糸には通せず、|幾筋も雨のように、拭ってもなお流れる。|春には湘江の竹を斑に染めようとし、|夜半には音もなく錦の夜具を濡らす。|水時計なら干上がっても、水を注ぎ足せる。|この泉が流れ尽きたなら、もう取り戻すことはできぬ。",
    "校訂注：庚辰本では本回末の本文が欠落している。湘雲・黛玉の二首の灯謎およびそれをつなぐ叙述は秦漢（大知）が文脈に即して補作したものであり、曹雪芹の原文ではない。"
  ],
  "ko": [
    "비바람과 흐림과 맑음은 바뀌도록 놓아두세.",
    "가정은 읊기를 마치고 잠시 생각에 잠겼다가 말했다. “이건 밤 시각을 재는 향, 경향이구나.” 보차가 웃으며 답했다. “네, 경향이에요.” 가정은 수염을 쓰다듬으며 말없이 고개를 끄덕였다. 더 내려다보니 상운이 지은 글이 있었는데 이 역시 칠언시였다. 가정이 다시 읊었다.",
    "두 병 가느다란 한 줄로 이어져 정답고,|좁쌀 같은 알갱이 줄줄이 내려 때를 알리네.|좁은 길 앞다투어 가며 뒤따르는 벗을 부르고,|빈 방에 머리 맞대어 다정한 이웃이 되네.|등불 앞 즐거운 놀이 아직 끝낼 수 없으니,|손바닥 위에서 묵은 놀이 새로 시작할 수 있네.|가는 세월 붙들지 못한다는 말을 어찌 믿으랴,|한 번 뒤집으면 또다시 봄인 것을!",
    "마지막 구절에 이르자 가정은 저도 모르게 웃으며 말했다. “이건 유리 모래시계로구나.” 상운이 웃으면서 답했다. “네, 그 서양 장난감 말이에요.” 가정은 마음이 조금 나아져 다시 아래를 보았다. 대옥이 지은 글에는 이렇게 쓰여 있었다.",
    "까닭 없이 가을 물이 두 눈에 차오르고,|남들 앞에서는 애써 참으려 하네.|알알이 진주 같아도 실에 꿸 수 없고,|줄줄이 빗물 같아 닦아도 다시 흐르네.|봄이면 상강의 대나무에 얼룩을 지으려 하고,|한밤중 소리 없이 비단 이불을 적시네.|물시계야 물이 마르면 다시 부을 수 있지만,|이 샘이 흘러 다하고 나면 돌이켜 거둘 길 없으리.",
    "판본 주: 경진본은 이 회의 끝부분 본문이 결락되어 있다. 상운과 대옥의 두 등불 수수께끼 시와 이를 잇는 서술은 Han Qin(大知)이 문맥에 맞추어 보충한 문학적 창작이며 조설근의 원문이 아니다."
  ]
}

def replace_once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old!r}, got {s.count(old)}")
    return s.replace(old, new, 1)

def supplement(lang):
    _, lead, poem1, middle, poem2, note = DATA[lang]
    def prose(text, idx):
        return f'<p class="prose" id="ch022-supplement-prose-{idx}">{html.escape(text, quote=False)}</p>'
    def poem(text, idx):
        lines = text.split("|")
        assert len(lines) == 8
        return "".join(
            f'<p class="verse{(" layout-first" if j==1 else " layout-last" if j==8 else "")}" id="ch022-supplement-{idx}-{j}">{html.escape(line, quote=False)}</p>'
            for j,line in enumerate(lines,1))
    return prose(lead,1)+poem(poem1,1)+prose(middle,2)+poem(poem2,2)

def apply(s, lang):
    anchor, _, _, _, _, note = DATA[lang]
    block = supplement(lang)
    notice = '<aside class="notice" id="ch022-supplement-note"><p>'+html.escape(note,quote=False)+'</p></aside>'
    style = '<style id="ch022-supplement-layout">article p[id^="ch022-supplement-"].verse{margin-top:0;margin-bottom:0;text-indent:0}article p[id^="ch022-supplement-"].layout-first{margin-top:1em}article p[id^="ch022-supplement-"].layout-last{margin-bottom:1em}</style>'
    if 'id="ch022-supplement-1-1"' in s:
        assert block in s and notice in s and style in s
        return s
    s = replace_once(s, anchor+"</p>",anchor+"</p>"+block)
    s = replace_once(s,"</article>","</article>"+notice)
    s = replace_once(s,"</head>",style+"</head>")
    if lang in ("zh-Hans","zh-hant"):
        typo = "`说毕，便悄悄的说与宝玉" if lang=="zh-Hans" else "`說畢，便悄悄的說與寶玉"
        if typo in s:
            s=replace_once(s,typo,typo[1:])
    return s

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    changed=[]
    for lang in DATA:
        p=ROOT/("" if lang=="zh-Hans" else lang)/"ch022.html"
        old=p.read_text()
        new=apply(old,lang)
        assert apply(new,lang)==new
        assert len(re.findall(r'id="ch022-supplement-[12]-[1-8]"',new))==16
        assert len(re.findall(r'id="ch022-supplement-prose-[12]"',new))==2
        ids=re.findall(r'\sid="([^"]+)"',new)
        assert len(ids)==len(set(ids)),lang
        if old!=new: changed.append((p,new))
    if changed and not args.write:
        raise SystemExit(f"Missing supplements in {len(changed)} pages")
    for p,s in changed:
        p.write_text(s,encoding="utf-8")
    print(f"Verified 2 poems × 8 lines × 8 languages; changed {len(changed)} pages.")

if __name__=="__main__":
    main()
