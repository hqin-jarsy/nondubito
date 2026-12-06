"""Author-approved Chapter 75 literary supplements, not recovered manuscript text."""
from pathlib import Path
import argparse
import re
import html as h

ROOT = Path(__file__).resolve().parents[1] / "classics/hongloumeng"

# (old text, introductory replacement, text after poem) for each of the three poems.
# Existing prose following the insertion is retained. English already has paragraph boundaries.
DATA = {
"zh-Hans": ("", [
("道是……贾政看了，点头不语。","道是：","贾政看了，点头不语。"),
("写道是……贾政看了喜不自胜","写道是：","贾政看了喜不自胜"),
("立挥一绝与贾政。贾政看了，亦觉罕异","立挥一绝与贾政，道是：","贾政看了，亦觉罕异")],
["半壁人声半壁秋，|花枝过手暗香留。|谁怜别院罗衣薄，|欲借清辉作锦裘。",
"桂影依依过画堂，|阶前拾得一枝香。|他年折取蟾宫桂，|先与娘亲插鬓旁。",
"人间尽羡蟾宫桂，|月里吴刚斫未休。|何必寒窗磨铁砚，|连根带月一齐收。"],
"校记：本回宝玉、贾兰二诗底本缺文，贾环诗仅述其作而未录诗句。三首均为大知据上下文拟补，非曹雪芹原文。"),
"zh-Hant": ("zh-hant", [
("道是……賈政看了，點頭不語。","道是：","賈政看了，點頭不語。"),
("寫道是……賈政看了喜不自勝","寫道是：","賈政看了喜不自勝"),
("立揮一絕與賈政。賈政看了，亦覺罕異","立揮一絕與賈政，道是：","賈政看了，亦覺罕異")],
["半壁人聲半壁秋，|花枝過手暗香留。|誰憐別院羅衣薄，|欲借清輝作錦裘。",
"桂影依依過畫堂，|階前拾得一枝香。|他年折取蟾宮桂，|先與娘親插鬢旁。",
"人間盡羨蟾宮桂，|月裡吳剛斫未休。|何必寒窗磨鐵硯，|連根帶月一齊收。"],
"校記：本回寶玉、賈蘭二詩底本缺文，賈環詩僅述其作而未錄詩句。三首均為大知據上下文擬補，非曹雪芹原文。"),
"en": ("en", [
("They ran…","They ran:",""),
("It read…","It read:",""),
("dashed off a quatrain, which he handed to Jia Zheng.","dashed off a quatrain, which he handed to Jia Zheng. It ran:","")],
["Half the hall is voices, half is autumn;|The flower passes through our hands, its fragrance stays.|Who takes pity on the thin silk sleeves in another courtyard?|If only I could borrow the cool moonlight to fashion a brocade cloak.",
"The shadows of osmanthus drift across the painted hall;|At the foot of the steps I found a fragrant sprig.|One day I’ll pluck the cassia in the Moon Palace,|And tuck it first of all into Mother’s hair.",
"Everyone on earth envies the cassia in the Moon Palace;|In the moon Wu Gang chops away and never stops.|Why grind an iron inkstone at a cold window?|I’ll take the tree, roots, moon and all, in one go."],
"The base text leaves gaps for Bao-yu’s and Jia Lan’s poems and mentions Jia Huan’s quatrain without quoting it. All three poems are literary supplements by Han Qin, not recovered words of Cao Xueqin."),
"ja": ("ja", [
("その詩は……。賈政は読んで","その詩は、","賈政は読んで"),
("書かれていたのは……。賈政は読んで","書かれていたのは、","賈政は読んで"),
("絶句を一首書き上げて賈政へ渡した。賈政も、読んで","絶句を一首書き上げて賈政へ渡した。その詩は、","賈政も、読んで")],
["半ばは人の声、半ばは秋。|花は手から手へ、ほのかな香りを残す。|別の庭の薄衣の人を、誰か憐れまん。|月の清らかな光を借りて、錦の衣を仕立ててやりたい。",
"桂の影がゆらゆらと広間をよぎり、|階の前で香る枝を一本拾った。|いつか月の宮の桂を折り取って、|まず母上の髪に挿してあげよう。",
"世の人はみな月の宮の桂を羨む。|月では呉剛が斧を振るってやまぬ。|何も寒い窓辺で鉄の硯を磨かずとも、|根こそぎ月まで、一緒に取ってしまえばよい。"],
"校訂注：底本では宝玉と賈蘭の詩が欠落し、賈環の詩も本文に掲げられていない。三首は秦漢（大知）が文脈に即して補作したものであり、曹雪芹の原文ではない。"),
"fr": ("fr", [
("Les voici… Jia le Politique les lut","Les voici :","Jia le Politique les lut"),
("Il disait… À sa lecture","Il disait :","À sa lecture"),
("traça aussitôt un quatrain, qu’il remit à Jia le Politique. Celui-ci","traça aussitôt un quatrain, qu’il remit à Jia le Politique. Il disait :","Celui-ci")],
["D’un côté les voix, de l’autre l’automne ;|La fleur passe de main en main, son parfum demeure.|Qui plaint celle, dans une autre cour, dont les manches de soie sont si fines ?|Si je pouvais emprunter la froide clarté de la lune pour en faire un manteau de brocart !",
"L’ombre des osmanthes glisse à travers la salle peinte ;|Au pied des marches, j’ai ramassé un rameau parfumé.|Un jour je cueillerai l’osmanthe au palais de la lune,|Et d’abord je le piquerai dans les cheveux de maman.",
"Sur terre, tous convoitent l’osmanthe au palais de la lune ;|Là-haut, Wu Gang donne des coups de hache sans jamais s’arrêter.|À quoi bon user une pierre à encre de fer près de la fenêtre glacée ?|Je prendrai l’arbre, les racines et la lune, tout d’un coup !"],
"Le texte de base annonce les poèmes de Jade et de Jia Lan sans les donner et mentionne celui de Jia Huan sans le citer. Les trois poèmes sont des compléments littéraires de Han Qin, non des vers retrouvés de Cao Xueqin."),
"de": ("de", [
("Sie lauteten … Herr Tschong las","Sie lauteten:","Herr Tschong las"),
("Darin stand … Herr Tschong las","Darin stand:","Herr Tschong las"),
("schrieb auf der Stelle einen Vierzeiler für den Vater. Auch Herr Tschong","schrieb auf der Stelle einen Vierzeiler für den Vater. Er lautete:","Auch Herr Tschong")],
["Halb Stimmenklang, halb Herbst erfüllt den Saal;|Die Blüte geht von Hand zu Hand, ihr Duft bleibt zurück.|Wer erbarmt sich der dünnen Seidenärmel im anderen Hof?|Könnt ich den kühlen Mondschein borgen und daraus einen Brokatmantel machen.",
"Die Schatten der Osmanthuszweige ziehen sanft durch die bemalte Halle;|Am Fuß der Stufen hob ich einen duftenden Zweig auf.|Einst werde ich einen Osmanthuszweig im Mondpalast brechen|Und ihn zuerst meiner Mutter ins Haar stecken.",
"Auf Erden begehrt jeder den Osmanthus im Mondpalast;|Oben auf dem Mond hackt Wu Gang ohne Rast.|Wozu am kalten Fenster einen eisernen Tuschstein abreiben?|Den Baum samt Wurzeln und Mond hol ich mir auf einmal!"],
"Anmerkung zur Edition: Die Vorlage lässt die Gedichte von Pao Yü und Jia Lan aus und nennt Jia Huans Vierzeiler, ohne ihn wiederzugeben. Alle drei Gedichte sind literarische Ergänzungen von Han Qin, kein wiedergefundener Originaltext Cao Xueqins."),
"es": ("es", [
("Decían así… Jia Zheng los leyó","Decían así:","Jia Zheng los leyó"),
("Había escrito… Jia Zheng lo leyó","Había escrito:","Jia Zheng lo leyó"),
("improvisó una cuarteta y se la presentó. Jia Zheng la encontró","improvisó una cuarteta y se la presentó. Decía así:","Jia Zheng la encontró")],
["Media sala de voces, media de otoño;|La flor pasa de mano en mano, queda su aroma.|¿Quién se apiada de aquella que lleva tan fina seda en otro patio?|Quisiera tomar prestada la fría claridad de la luna y hacer de ella un manto de brocado.",
"Las sombras del osmanto cruzan mansamente el salón pintado;|Al pie de los escalones recogí una rama fragante.|Algún día cortaré una rama del osmanto del palacio de la Luna|Y antes que nada se la prenderé a mi madre en el pelo.",
"En la tierra todos codician el osmanto del palacio de la Luna;|Allá arriba Wu Gang no para de darle hachazos.|¿Para qué desgastar una piedra de entintar de hierro junto a una ventana helada?|¡Me llevaré el árbol, las raíces y la luna, todo de una vez!"],
"Nota de edición: el texto de base omite los poemas de Baoyu y Jia Lan y menciona el de Jia Huan sin citarlo. Los tres son suplementos literarios de Han Qin, no versos recuperados de Cao Xueqin."),
"ko": ("ko", [
("그 시는…… 가정은 보고","그 시는 이러했다.","가정은 보고"),
("그 내용은…… 가정은 보고","그 내용은 이러했다.","가정은 보고"),
("절구 한 수를 써 가정에게 올렸다. 가정은 보고","절구 한 수를 써 가정에게 올렸다. 그 시는 이러했다.","가정은 보고")],
["반은 사람들 목소리, 반은 가을이로구나.|꽃가지는 손에서 손으로, 은은한 향기만 남았네.|다른 뜰에 비단옷 얇은 이, 누가 가엾이 여길까.|차가운 달빛이라도 빌려 비단 겉옷을 지어 주고 싶구나.",
"계수나무 그림자가 채색한 대청에 어른거리고,|섬돌 앞에서 향기로운 가지 하나 주웠네.|언젠가 달궁의 계수나무 가지를 꺾어|맨 먼저 어머니 머리에 꽂아 드리리.",
"세상 사람 모두 달궁의 계수나무를 부러워하고,|달 속의 오강은 도끼질을 멈추지 않네.|무엇 하러 찬 창가에서 쇠벼루가 닳도록 공부하랴.|뿌리째 달까지 몽땅 가져오면 될 것을!"],
"판본 주: 저본에는 보옥과 가란의 시가 빠져 있고, 가환의 시 역시 지었다는 기록만 있을 뿐 시구는 없다. 세 수는 Han Qin(大知)이 문맥에 맞추어 지어 보충한 문학적 창작이며 조설근의 원문이 아니다."),
}

def replace_once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old!r}; got {s.count(old)}")
    return s.replace(old,new,1)

def verse(lines, lang, idx):
    out=[]
    for j,line in enumerate(lines.split("|"),1):
        cls="verse"+(" layout-first" if j==1 else "")+(" layout-last" if j==4 else "")
        out.append(f'<p id="ch075-supplement-{idx}-{j}" class="{cls}">{h.escape(line)}</p>')
    return "".join(out)

def apply(s, lang):
    folder, anchors, poems, note=DATA[lang]
    if 'id="ch075-supplement-1-1"' in s:
        for i, poem in enumerate(poems,1):
            assert verse(poem,lang,i) in s
        assert note in s
        return s
    for i, ((old,intro,tail),poem) in enumerate(zip(anchors,poems),1):
        if lang=="en":
            # Preserve existing note reference & paragraph ID; append after its paragraph.
            pat=r'(<p\b[^>]*>[^<]*(?:'+re.escape(old)+r'))((?:<sup>.*?</sup>)?</p>)'
            found=list(re.finditer(pat,s,re.S))
            if len(found)!=1: raise ValueError((lang,old,len(found)))
            m=found[0]
            new=m.group(1)[:-len(old)]+intro+m.group(2)+verse(poem,lang,i)
            s=s[:m.start()]+new+s[m.end():]
        else:
            # Split the source paragraph at the supplied boundary; retain original attributes
            # on the lead-in and use a plain prose paragraph for the continuation.
            s=replace_once(s,old,intro+"</p>"+verse(poem,lang,i)+'<p class="prose">'+tail)
    if lang=="en":
        s=replace_once(s,"The source used for this edition does not give the poems composed at this feast. Its two ellipses are preserved.",note)
    elif lang=="fr":
        s=replace_once(s,"Le texte chinois édité annonce les poèmes de Jade et de Jia Lan sans les donner ; ces lacunes sont conservées, sans vers inventés.",note)
    else:
        s=replace_once(s,"</article>",'</article><aside class="notice" id="ch075-supplement-note"><p>'+h.escape(note)+'</p></aside>')
    s=replace_once(s,"</head>",'<style id="ch075-supplement-layout">article p[id^="ch075-supplement-"]{margin-top:0;margin-bottom:0;text-indent:0}article p[id^="ch075-supplement-"].layout-first{margin-top:1em}article p[id^="ch075-supplement-"].layout-last{margin-bottom:1em}</style></head>')
    if lang=="ja":
        s=replace_once(s,"いつか科挙に受かって、ようやく胸を張る","いつか月の宮の桂を折って科挙に受かり、ようやく胸を張る")
    if lang=="de":
        s=replace_once(s,"den Lorbeer im Mondpalast brechen","einen Osmanthuszweig im Mondpalast brechen")
    if lang=="es":
        s=replace_once(s,"arrancar el laurel del palacio de la Luna","cortar una rama del osmanto del palacio de la Luna")
    return s

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    changed=[]
    for lang,(folder,*_) in DATA.items():
        p=ROOT/folder/"ch075.html"
        old=p.read_text()
        new=apply(old,lang)
        assert apply(new,lang)==new
        assert len(re.findall(r'id="ch075-supplement-[123]-[1-4]"',new))==12
        if old!=new: changed.append((p,new))
    if changed and not args.write: raise SystemExit(f"Missing supplements in {len(changed)} pages")
    for p,s in changed: p.write_text(s,encoding="utf-8")
    print(f"Verified 3 poems × 4 lines × 8 languages; changed {len(changed)} pages.")
if __name__=="__main__": main()
