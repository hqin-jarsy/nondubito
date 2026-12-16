"""Author-approved chapter headings for the Dazhi reading edition.

The manuscript and archival translation inputs remain unchanged.
"""
from html import escape
import re

# Each pair preserves the reading edition's own names and terminology.
HEADINGS_18 = {
    'zh-Hans': (
        ('皇恩重元妃省父母', '天伦乐宝玉呈才藻'),
        ('林黛玉误剪香囊袋', '贾元春强笑辞骨肉'),
    ),
    'zh-Hant': (
        ('皇恩重元妃省父母', '天倫樂寶玉呈才藻'),
        ('林黛玉誤剪香囊袋', '賈元春強笑辭骨肉'),
    ),
    'en': (
        ('Imperial grace allows Consort Yuan to visit her parents',
         'Amid the joys of family reunion, Bao-yu presents his verse'),
        ('Mistaken in her suspicions, Lin Dai-yu cuts the scent-bag',
         'Jia Yuan-chun forces a smile as she parts from her family'),
    ),
    'de': (
        ('Aus großer kaiserlicher Gnade besucht die Gemahlin Yuan ihre Eltern',
         'im Familienglück zeigt Pao Yü seine dichterische Kunst'),
        ('Lin Blaujuwel verkennt die Lage und zerschneidet den Duftbeutel',
         'Jia Yuanchun zwingt sich beim Abschied von den Ihren zu einem Lächeln'),
    ),
    'es': (
        ('Por la profunda gracia imperial, la consorte Yuan visita a sus padres',
         'en la dicha familiar, Baoyu muestra su talento literario'),
        ('Lin Daiyu corta el saquito de perfume por un malentendido',
         'Jia Yuanchun se despide de los suyos forzando una sonrisa'),
    ),
    'fr': (
        ('Par grâce impériale, Première-née rend visite à ses parents',
         'dans la joie familiale, Jade magique présente ses talents littéraires'),
        ('Lin Jade sombre se méprend et coupe le sachet de parfum',
         'Printemps Première-née se force à sourire en quittant les siens'),
    ),
    'ja': (
        ('皇恩厚く元妃は父母を訪ね', '親子の楽しみに宝玉は詩才を示す'),
        ('林黛玉、早合点して香袋に鋏を入れ', '賈元春、無理に笑みを作り身内に別れを告げる'),
    ),
    'ko': (
        ('황은이 두터워 원비가 부모를 찾아뵙고', '천륜의 즐거움 속에 보옥이 재주를 보이다'),
        ('임대옥은 오해 끝에 향낭을 잘라 버리고', '가원춘은 억지로 웃으며 가족과 작별하다'),
    ),
}


HEADINGS_64 = {
    'zh-Hans': (
        ('幽淑女悲题五美吟', '浪荡子情遗九龙珮'),
        ('潇湘女新翻五美吟', '浪荡子暗系九龙珮'),
    ),
    'zh-Hant': (
        ('幽淑女悲題五美吟', '浪蕩子情遺九龍珮'),
        ('瀟湘女新翻五美吟', '浪蕩子暗繫九龍珮'),
    ),
    'en': (
        ('A secluded maiden writes her grief in Songs of Five Beauties',
         'A libertine pledges love with a nine-dragon pendant'),
        ('The Naiad composes her new Songs of Five Beauties',
         'A libertine secretly ties a nine-dragon jade pendant to a handkerchief'),
    ),
    'de': (
        ('Die stille, edle Jungfrau dichtet traurig über fünf Schönheiten',
         'der Wüstling verschenkt aus Verlangen einen Neundrachen-Anhänger'),
        ('Die junge Frau vom Xiaoxiang-Gehöft besingt fünf Schönheiten mit neuen Versen',
         'der Wüstling bindet heimlich einen Jadeanhänger mit neun Drachen ans Tuch'),
    ),
    'es': (
        ('Una doncella recatada vierte su tristeza en los Cantos de las cinco bellezas',
         'Un libertino entrega, en prenda de amor, un colgante de nueve dragones'),
        ('La joven de Xiaoxiang compone sus nuevos Cantos de las cinco bellezas',
         'Un libertino ata a escondidas al pañuelo un colgante de jade con nueve dragones'),
    ),
    'fr': (
        ('Une jeune femme retirée chante avec tristesse les Cinq Beautés',
         'un libertin offre en gage d’amour un pendant aux Neuf Dragons'),
        ('La demoiselle de Xiaoxiang chante les Cinq Beautés d’une voix nouvelle',
         'un libertin noue en cachette au mouchoir un pendentif de jade aux neuf dragons'),
    ),
    'ja': (
        ('奥ゆかしき乙女は悲しみを五美吟に託し', '放蕩の男は九竜の佩玉に思いを贈る'),
        ('瀟湘の乙女は新たに五美吟を詠み', '放蕩者はひそかに九竜の佩玉を手巾に結ぶ'),
    ),
    'ko': (
        ('그윽한 숙녀는 슬피 오미음을 짓고', '방탕한 사내는 정을 담아 구룡패를 주다'),
        ('소상관의 처녀는 다섯 미인을 새로 읊고', '방탕한 사내는 몰래 손수건에 구룡패를 묶다'),
    ),
}

# Chapter 67 retains its first half in every edition.
HEADINGS_67 = {
    'zh-Hans': ('闻秘事凤姐讯家童', '闻秘事凤姐问新居'),
    'zh-Hant': ('聞秘事鳳姐訊家童', '聞秘事鳳姐問新居'),
    'en': (
        'On hearing a secret, Xi-feng questions a household page',
        'On hearing a secret, Xi-feng asks about the new house',
    ),
    'de': (
        'Ein Geheimnis dringt zu Phönix, und sie verhört die Dienerburschen',
        'Phönix erfährt ein Geheimnis und fragt nach der neuen Wohnung',
    ),
    'es': (
        'Al enterarse de un secreto, Xifeng interroga a un criado',
        'Al enterarse de un secreto, Xifeng pregunta dónde está la casa de los recién casados',
    ),
    'fr': (
        'informée d’un secret, Phénix interroge un domestique',
        'informée d’un secret, Phénix demande où se trouve le logis des nouveaux mariés',
    ),
    'ja': (
        '秘め事を聞いて鳳姐は家僕を問い詰める',
        '秘め事を聞いて鳳姐は新居を問う',
    ),
    'ko': (
        '비밀을 들은 희봉은 집안 종을 심문하다',
        '비밀을 들은 희봉은 신방이 어디인지 캐묻다',
    ),
}

HEADINGS_80 = {
    'zh-Hans': (
        ('美香菱屈受贪夫棒', '王道士胡诌妒妇方'),
        ('苦香菱含冤暂栖身', '孤迎春忍情别旧园'),
    ),
    'zh-Hant': (
        ('美香菱屈受貪夫棒', '王道士胡謅妒婦方'),
        ('苦香菱含冤暫棲身', '孤迎春忍情別舊園'),
    ),
    'en': (
        ('Fair Caltrop suffers unjustly under a lustful husband’s cudgel',
         'The Taoist Wang invents a cure for jealous wives'),
        ('Wronged and sorely tried, Caltrop finds shelter for a time',
         'Ying-chun, with no one to turn to, holds back her grief and bids the old garden farewell'),
    ),
    'de': (
        ('Die schöne Xiangling erleidet unschuldig die Schläge ihres lüsternen Herrn',
         'der Daoist Wang erfindet ein Mittel gegen eifersüchtige Frauen'),
        ('Die leidgeprüfte Xiangling wird zu Unrecht beschuldigt und findet vorerst Zuflucht',
         'die auf sich allein gestellte Yingchun hält ihren Schmerz zurück und nimmt Abschied vom vertrauten Garten'),
    ),
    'es': (
        ('La hermosa Xiangling sufre injustamente los golpes de un marido lascivo',
         'el taoísta Wang inventa un remedio contra los celos de las esposas'),
        ('La desdichada Xiangling, acusada en falso, halla refugio por un tiempo',
         'Yingchun, sin amparo, se despide del jardín de antaño conteniendo la pena'),
    ),
    'fr': (
        ('La belle Parfum de Corniole subit injustement le bâton d’un homme avide',
         'le taoïste Wang invente un remède aux femmes jalouses'),
        ('L’infortunée Parfum de Corniole, accusée à tort, trouve un temps refuge',
         'Deuxième-née, sans appui, retient sa peine en quittant le jardin familier'),
    ),
    'ja': (
        ('美しき香菱は理不尽に貪欲な夫の棒を受け', '王道士は嫉妬を治す処方をでっち上げる'),
        ('薄幸の香菱は濡れ衣を着せられ、しばし身を寄せ', '寄る辺なき迎春は悲しみをこらえ、住み慣れた園に別れを告げる'),
    ),
    'ko': (
        ('고운 향릉은 억울하게 탐욕스러운 사내의 매를 맞고', '왕 도사는 질투하는 아내를 고칠 처방을 꾸며 내다'),
        ('가엾은 향릉은 누명을 쓰고 잠시 몸을 의탁하고', '의지할 데 없는 영춘은 슬픔을 삼키며 옛 정원을 떠나다'),
    ),
}

HEADINGS_66 = {'zh-Hans': (('情小妹耻情归地府',), ('情小妹全情归地府',)), 'zh-Hant': (('情小妹恥情歸地府',), ('情小妹全情歸地府',)), 'en': (('A loving girl, shamed by love, returns to the underworld', 'Cold Liu the Second grows cold to the world and enters the gate of emptiness'), ('The loving younger sister, her love undiminished, returns to the underworld', 'Cold Liu the Second, suddenly cold to the world, enters the gate of emptiness')), 'ja': (('情深き妹は恋を恥じて冥府へ帰り',), ('情深き妹は情を全うして冥府へ帰り',)), 'fr': (('La jeune amoureuse, humiliée dans son amour, rejoint les enfers',), ('La jeune amoureuse rejoint les enfers avec son amour intact',)), 'de': (('Die liebende junge Schwester kehrt aus Scham über ihre Liebe ins Totenreich zurück',), ('Die liebende junge Schwester kehrt voll Liebe ins Totenreich zurück',)), 'es': (('La joven enamorada, avergonzada de su amor, vuelve al reino de los muertos',), ('La joven enamorada, fiel a su amor hasta el fin, vuelve al reino de los muertos',)), 'ko': (('정 깊은 아가씨는 정을 부끄러워하며 저승으로 돌아가고, 냉랭한 둘째 도령은 정마저 식어 출가하다',), ('정 깊은 아가씨는 온전한 정을 품고 저승으로 돌아가고, 냉랭한 둘째 도령은 단번에 냉정해져 출가하다',))}

HEADINGS_57 = {
    'zh-Hans': (('慧紫鹃情辞试莽玉',), ('慧紫鹃情辞试忙玉',)),
    'zh-Hant': (('慧紫鵑情辭試莽玉',), ('慧紫鵑情辭試忙玉',)),
    'en': (('Clever Nightingale’s words test impetuous Bao-yu’s love;',), ('With words of feeling, clever Nightingale tests the love of Bao-yu, “Busy over Nothing”;',)),
    'ja': (('向こう見ずな宝玉を試し',), ('「無事忙」の宝玉を試し',)),
    'ko': (('우직한 보옥을 시험하고',), ('‘무사망’ 보옥을 시험하고',)),
    'fr': (('le fougueux Jade ;',), ('Jade, « Affairé à rien » ;',)),
    'de': (('den ungestümen Pao Yü ·',), ('Pao Yü, genannt »Geschäftig ohne Geschäft« ·',)),
    'es': (('al imprudente Baoyu con palabras de afecto',), ('a Baoyu, «Atareado sin Nada que Hacer», con palabras de afecto',)),
}

HEADINGS_50 = {
    'zh-Hans': (('芦雪庵争联即景诗', '暖香坞雅制春灯谜'), ('芦雪广争联即景诗', '暖香坞创制春灯谜')),
    'zh-Hant': (('蘆雪庵爭聯即景詩', '暖香塢雅制春燈謎'), ('蘆雪广爭聯即景詩', '暖香塢創制春燈謎')),
    'en': (('fashion elegant lantern riddles',), ('devise spring lantern riddles',)),
    'ja': (('蘆雪庵に即景の詩を競い継ぎ', '春の灯謎を雅やかに作る'), ('蘆雪广に即景の詩を競い継ぎ', '春の灯謎を考案する')),
    'ko': (('로설암에서 눈앞', '봄 등롱 수수께끼를 우아하게 짓다'), ('로설엄(蘆雪广)에서 눈앞', '봄 등롱 수수께끼를 새로 짓다')),
    'es': (('componen elegantes adivinanzas',), ('inventan adivinanzas',)),
    'fr': (('compose avec art des énigmes de lanternes',), ('invente des énigmes pour les lanternes du printemps',)),
    'de': (('entstehen kunstvolle Laternenrätsel',), ('entstehen neue Rätsel zu den Frühlingslaternen',)),
}

HEADINGS = {18: HEADINGS_18, 50: HEADINGS_50, 57: HEADINGS_57, 64: HEADINGS_64, 66: HEADINGS_66,
            67: {lang: ((old,), (new,)) for lang, (old, new) in HEADINGS_67.items()},
            80: HEADINGS_80}


def replace_heading(text, lang, count, *, number=18, escaped=False):
    old, new = HEADINGS[number][lang]
    # The separate Spanish h1 span and search text capitalize the old second half.
    if number == 80 and lang == 'es':
        text = text.replace('El' + old[1][2:], old[1])
    if escaped:
        old, new = tuple(map(escape, old)), tuple(map(escape, new))
    counts = tuple(text.count(part) for part in (*old, *new))
    if counts == (0,) * len(old) + (count,) * len(new):
        return text
    if counts != (count,) * len(old) + (0,) * len(new):
        raise ValueError(f'Unexpected Chapter {number} heading surfaces in {lang}: {counts}')
    for before, after in zip(old, new):
        text = text.replace(before, after)
    return text


def chapter(text, lang, number=18):
    for tag in ('title', 'h1'):
        text, count = re.subn(
            rf'<{tag}\b[^>]*>.*?</{tag}>',
            lambda m: replace_heading(m[0], lang, 1, number=number, escaped=True), text, flags=re.S)
        if count != 1:
            raise ValueError(f'Unexpected Chapter {number} {tag} in {lang}: {count}')
    return text


def catalog(text, lang, number=18):
    row = re.compile(rf'<li\b[^>]*>(?:(?!</li>).)*?href="ch{number:03d}\.html"(?:(?!</li>).)*?</li>', re.S)
    updated, count = row.subn(
        lambda m: replace_heading(m[0], lang, 2 if lang in ('zh-Hans', 'zh-Hant', 'de', 'es', 'ko') else 1, number=number, escaped=True), text)
    if count != 1:
        raise ValueError(f'Unexpected Chapter {number} directory rows in {lang}: {count}')
    return updated


def apply_pages(pages, lang):
    for number in HEADINGS:
        filename = f'ch{number:03d}.html'
        pages[filename] = chapter(pages[filename], lang, number)
        pages['index.html'] = catalog(pages['index.html'], lang, number)
