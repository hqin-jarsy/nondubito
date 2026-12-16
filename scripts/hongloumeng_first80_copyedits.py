"""Han Qin's approved first-80 copyedits for the public reading editions.

The frozen source and its translation bindings remain unchanged. Each edit
is scoped to one reviewed passage and refuses ambiguous matches.
"""

import re

P = '</p><p class="prose">'
Q = '&quot;'
ZH_EDITS = (
    (41, '要知端的——', '要知端的——', '要知端的，且听下回分解。', '要知端的，且聽下回分解。'),
    (31, '众多鬟媳妇', '眾多鬟媳婦', '众多丫鬟媳妇', '眾多丫鬟媳婦'),
    (21, '见了风姐，正是俗语', '見了風姐，正是俗語', '见了凤姐，正是俗语', '見了鳳姐，正是俗語'),
    (23, '风姐听了，把头一梗', '風姐聽了，把頭一梗', '凤姐听了，把头一梗', '鳳姐聽了，把頭一梗'),
    (23, '风姐又作情央', '風姐又作情央', '凤姐又作情央', '鳳姐又作情央'),
    (13, '亲朋你来找去', '親朋你來找去', '亲朋你来我去', '親朋你來我去'),
    (68, '中有无数姊妯娌，况贾府世代名家，岂容我到今日', '中有無數姊妯娌，況賈府世代名家，豈容我到今日', '中有无数姊妹妯娌，况贾府世代名家，岂容我到今日', '中有無數姊妹妯娌，況賈府世代名家，豈容我到今日'),
    (63, '尤二姐便那咬牙含笑', '尤二姐便那咬牙含笑', '尤二姐便悄悄咬牙含笑', '尤二姐便悄悄咬牙含笑'),
    (63, '各色倒芍药花瓣', '各色倒芍藥花瓣', '各色玫瑰芍药花瓣', '各色玫瑰芍藥花瓣'),
    (16, '鬼鬼崇崇', '鬼鬼崇崇', '鬼鬼祟祟', '鬼鬼祟祟'),
    (62, '包了一包药花瓣枕着', '包了一包藥花瓣枕著', '包了一包芍药花瓣枕着', '包了一包芍藥花瓣枕著'),
    (5, '堪叹优伶有福', '堪嘆優伶有福', '堪羡优伶有福', '堪羨優伶有福'),
    (5, '堪叹咏絮才', '堪嘆詠絮才', '堪怜咏絮才', '堪憐詠絮才'),
    (5, '三春争及初春景', '三春爭及初春景', '三春争及初春好', '三春爭及初春好'),
    (5, '势败休云贵', '勢敗休云貴', '事败休云贵', '事敗休云貴'),
    (8, '<p class="diagram">一除邪崇</p>', '<p class="diagram">一除邪崇</p>', '<p class="diagram">一除邪祟</p>', '<p class="diagram">一除邪祟</p>'),
    (26, '姑娘醒了，进来伺侯', '姑娘醒了，進來伺侯', '姑娘醒了，进来伺候', '姑娘醒了，進來伺候'),
    (70, '娇红姑娘', '嬌紅姑娘', '嫣红姑娘', '嫣紅姑娘'),
    (73, '旁边伺侯的媳妇们', '旁邊伺侯的媳婦們', '旁边伺候的媳妇们', '旁邊伺候的媳婦們'),
    (76, '是时侯了', '是時侯了', '是时候了', '是時候了'),
    (76, '这时侯可知', '這時侯可知', '这时候可知', '這時候可知'),
    (76, '这个时侯了', '這個時侯了', '这个时候了', '這個時候了'),
    (38, '就是那残破了', '就是那殘破了', '就是那会儿残破了', '就是那會兒殘破了'),
    (41, '有木头的杯取个子来', '有木頭的杯取個子來', '有木头的杯子取个来', '有木頭的杯子取個來'),
    (49, '除李纨年纪最长，他十二个人皆不过', '除李紈年紀最長，他十二個人皆不過', '除李纨与凤姐儿年纪最长，他十一个人皆不过', '除李紈與鳳姐兒年紀最長，他十一個人皆不過'),
    (2, '不能知也。&quot;子兴', '不能知也。&quot;子興', '不能知也。”子兴', '不能知也。”子興'),
    (4, "皆亲名达部", "皆親名達部", "皆报名达部", "皆報名達部"),
    (9, "呦呦鹿呜，荷叶浮萍", "呦呦鹿嗚，荷葉浮萍", "呦呦鹿鸣，荷叶浮萍", "呦呦鹿鳴，荷葉浮萍"),
    (9, '鬼鬼崇崇', '鬼鬼崇崇', '鬼鬼祟祟', '鬼鬼祟祟'),
    (9, '乃是贾蓝贾菌', '乃是賈藍賈菌', '乃是贾兰贾菌', '乃是賈蘭賈菌'),
    (9, '贾菌与贾蓝最好', '賈菌與賈藍最好', '贾菌与贾兰最好', '賈菌與賈蘭最好'),
    (9, '贾蓝是个省事的', '賈藍是個省事的', '贾兰是个省事的', '賈蘭是個省事的'),
    (6, '作官的朋友，做官的朋友，', '作官的朋友，做官的朋友，', '作官的朋友，', '作官的朋友，'),
    (8, '狼犺蠢大之物等语之谤', '狼犺蠢大之物等語之謗', '狼犺蠢大之物”等语之谤', '狼犺蠢大之物”等語之謗'),
    (16, '贾琏点头道：”这个主意好。“凤姐', '賈璉點頭道：”這個主意好。“鳳姐',
     '贾琏点头道：“这个主意好。”凤姐', '賈璉點頭道：“這個主意好。”鳳姐'),
    (18, '“大观园”园之名“有凤来仪”', '“大觀園”園之名“有鳳來儀”',
     '“大观园”园之名。“有凤来仪”', '“大觀園”園之名。“有鳳來儀”'),
    (24, '若要转买，不但卖不出原价来', '若要轉買，不但賣不出原價來',
     '若要转卖，不但卖不出原价来', '若要轉賣，不但賣不出原價來'),
    (25, '耳根底下嘁嘁喳喳喳说了几句话', '耳根底下嘁嘁喳喳喳說了幾句話',
     '耳根底下嘁嘁喳喳的说了几句话', '耳根底下嘁嘁喳喳的說了幾句話'),
    (25, f'只怕就好了。{P}“贾政', f'只怕就好了。{P}“賈政',
     f'只怕就好了。”{P}贾政', f'只怕就好了。”{P}賈政'),
    (25, f'冤孽偿清好散场！{P}”念毕', f'冤孽償清好散場！{P}”念畢',
     f'冤孽偿清好散场！”{P}念毕', f'冤孽償清好散場！”{P}念畢'),
    (51, '快进被来来渥渥罢。', '快進被來來渥渥罷。', '快进被来，来渥渥罢。', '快進被來，來渥渥罷。'),
    (62, '一一挨着，长的房中到过', '一一挨著，長的房中到過',
     '一一挨着所长的房中到过', '一一挨著所長的房中到過'),
    (71, f'也不留你吃茶去。{Q}说毕', f'也不留你吃茶去。{Q}說畢',
     '也不留你吃茶去。”说毕', '也不留你吃茶去。”說畢'),
    (71, f'我听见可不依。{P}{Q}婆子', f'我聽見可不依。{P}{Q}婆子',
     f'我听见可不依。”{P}婆子', f'我聽見可不依。”{P}婆子'),
    (72, f'沏一碗来。{Q}说着向鸳鸯道：{Q}这两日', f'沏一碗來。{Q}說著向鴛鴦道：{Q}這兩日',
     '沏一碗来。”说着向鸳鸯道：“这两日', '沏一碗來。”說著向鴛鴦道：“這兩日'),
    (74, f'跑来作什么？{P}{Q}宝玉', f'跑來作什麼？{P}{Q}寶玉',
     f'跑来作什么？”{P}宝玉', f'跑來作什麼？”{P}寶玉'),
    (74, '我先回过老太太太太，然后', '我先回過老太太太太，然後',
     '我先回过老太太、太太，然后', '我先回過老太太、太太，然後'),
    (80, f'越发蒸臭了。{P}{Q}李贵', f'越發蒸臭了。{P}{Q}李貴',
     f'越发蒸臭了。”{P}李贵', f'越發蒸臭了。”{P}李貴'),
)

# Each bounded local span lists its start/end fragments in both scripts and
# the exact quote glyph sequence to insert, beginning at its first marker.
ZH_SPANS = (
    (22, '这便丢开手不成？', '顽话罢了。', '這便丟開手不成？', '頑話罷了。', '”' + '“”' * 4, 'reversed'),
    (25, '撞客之灾。', '遇见僧道穷苦人好舍。', '撞客之災。', '遇見僧道窮苦人好捨。',
     '”' + '“”' * 8, 'reversed'),
    (25, '不知你们的脾胃是怎样？', '怎么还不给我们家作媳妇？',
     '不知你們的脾胃是怎樣？', '怎麼還不給我們家作媳婦？', '”' + '“”' * 6, 'reversed'),
    (71, '也不过打几下子就完了。', '赵姨娘道：', '也不過打幾下子就完了。', '趙姨娘道：', '”“', 'ascii'),
    (71, '婆子应了方要走时，鸳鸯道：', '他们那里听他的话。', '婆子應了方要走時，鴛鴦道：', '他們那裡聽他的話。', '“”', 'ascii'),
    (74, '宝玉不便说出讨情一事，只说：', '来看二姐姐。', '寶玉不便說出討情一事，只說：', '來看二姐姐。', '“”', 'ascii'),
    (74, '那王住儿媳妇紧跟在后，口内百般央求，只说：', '赶晚不来，可别怨我。',
     '那王住兒媳婦緊跟在後，口內百般央求，只說：', '趕晚不來，可別怨我。', '“”' * 4, 'ascii'),
    (77, '如丧魂魄一般，因忙拦住问道：', '那里去？', '如喪魂魄一般，因忙攔住問道：', '那裡去？', '“”', 'ascii'),
    (77, '司棋见了宝玉，因拉住哭道：', '都要去了，这却怎么的好。', '司棋見了寶玉，因拉住哭道：',
     '都要去了，這卻怎麼的好。', '“”' * 2, 'ascii'),
    (80, '金桂亦颇觉察其意，想着：', '那时宝蟾原是我的人，也就好处了。',
     '金桂亦頗覺察其意，想著：', '那時寶蟾原是我的人，也就好處了。', '“”', 'ascii'),
    (80, '看人听见笑话。', '该挤发我了！', '看人聽見笑話。', '該擠發我了！', '”“”', 'ascii'),
    (80, '倒有一种病可也贴的好么？', '宝玉命李贵等：',
     '倒有一種病可也貼的好麼？', '寶玉命李貴等：', '”“' * 4, 'ascii'),
)

TRANSLATIONS = {
    'en': ('no friends in office, no friends in office.', 'no friends in office.'),
    'ja': ('お役人の友達も、お役人の友達もいない', 'お役人の友達もいない'),
    'es': ('ni amigos con cargo, ni amigos que sean funcionarios.', 'ni amigos con cargo.'),
    'ko': ('벼슬하는 친구도, 관리 친구도 없는데', '벼슬하는 친구도 없는데'),
}

TRANSLATION_EDITS = {
    'en': ((41, 'and only then did the women go back into the garden.</p>', 'and only then did the women go back into the garden. To find out what happened next, listen to the next chapter.</p>'), (63, 'petals shaken from peonies of different colours', 'rose and peony petals of different colours'), (63, 'smiled through clenched teeth and scolded him', 'smiled and scolded him softly through clenched teeth'), (70, 'Jiao-hong', 'Carmine'), (49, 'apart from Li Wan, the eldest, the other twelve', 'apart from Li Wan and Xi-feng, the eldest, the other eleven'), (5, 'Alas, an actor is the fortunate one;', 'How enviable the actor’s good fortune;'), (5, 'Alas for the wit that sang of willow fluff!', 'What a pity for the wit that sang of willow fluff!'), (5, 'How can the three springs rival the first spring’s splendour?', 'How can the three springs rival the first?'), (5, 'When power fails, speak no more of rank;', 'When the undertaking fails, speak no more of rank;')),
    'ja': ((41, 'さて、その後はいかに……', 'さて、その後はいかに。それは次回のお楽しみ。'), (63, '色とりどりの芍薬の花びら', '色とりどりの薔薇と芍薬の花びら'), (63, '笑いを含んで叱った', '笑いを含んで小声で叱った'), (70, '嬌紅', '嫣紅'), (49, '一番上の李紈を除く十二人', '年長の李紈と鳳姐を除く十一人'), (5, '嘆かわしい、役者にこそ福があろうとは、', '羨ましや、役者にこそ福があろうとは、'), (5, '三つの春も、どうして初春の景色に及ぼう、', '三つの春も、どうして初春に及ぼう、'), (5, '勢いが衰えれば、貴い身だと言うな、', '事が破れれば、貴い身だと言うな、')),
    'fr': ((41, 'Pour connaître la suite…', 'Pour connaître la suite, écoutez le prochain récit.'), (63, 'orné de pétales de pivoines inclinés, de toutes couleurs', 'garni de pétales de roses et de pivoines de toutes couleurs'), (63, 'le maudit en souriant entre ses dents', 'le gronda à mi-voix, les dents serrées dans un sourire'), (9, 'Jia Lan est écrit 贾蓝 dans le texte chinois suivi ici ; son nom français reste identique à celui employé ailleurs dans le projet.', 'Le manuscrit de base donne ici la graphie 贾蓝 ; le texte chinois de cette édition retient 贾兰 (賈蘭 en caractères traditionnels), comme dans le reste du récit.'), (70, 'Jiaohong', 'Yanhong'), (49, 'Li Wan seule était nettement l’aînée ; les douze autres', 'Li Wan et Phénix étaient les deux aînées ; les onze autres'), (49, 'Le texte donne ici aux douze plus jeunes quinze, seize ou dix-sept ans ; cette indication est conservée sans harmoniser les âges avec d’autres passages. « Fille adoptive »', '« Fille adoptive »'), (5, 'Hélas, le comédien sera l’heureux élu ;', 'Quel enviable bonheur pour le comédien ;'), (5, 'Hélas, le talent qui chante les flocons de saule !', 'Pitié pour le talent qui chante les flocons de saule !'), (5, 'Quand le pouvoir s’effondre, ne parlez plus de noblesse ;', 'Quand l’affaire échoue, ne parlez plus de noblesse ;')),
    'de': ((41, 'Wie es weitergeht …', 'Wie es weitergeht, erfährt man im nächsten Kapitel.'), (63, 'Päonienblättern verschiedener Farben', 'Rosen- und Päonienblütenblättern in verschiedenen Farben'), (63, 'schalt ihn mit zusammengebissenen Zähnen und einem Lächeln', 'schalt ihn leise, mit zusammengebissenen Zähnen und einem Lächeln'), (70, 'Jiaohong', 'Yanhong'), (49, 'war nur Li Wan älter; die übrigen zwölf', 'waren Li Wan und Phönix die Ältesten; die übrigen elf'), (5, 'Ach, dem Schauspieler fällt das Glück zu;', 'Wie beneidenswert das Glück des Schauspielers;'), (5, 'Ist die Macht zerfallen, sprich nicht mehr von hohem Stand;', 'Scheitert das Vorhaben, sprich nicht mehr von hohem Stand;')),
    'es': ((41, 'Para saber lo que sucedió después…', 'Para saber lo que sucedió después, escuchad el próximo capítulo.'), (63, 'pétalos recogidos de peonías herbáceas de todos los colores', 'pétalos de rosas y peonías herbáceas de distintos colores'), (63, 'lo insultó sin dejar de sonreír', 'lo reprendió en voz baja sin dejar de sonreír'), (70, 'Jiaohong', 'Yanhong'), (49, 'salvo Li Wan, la mayor, los otros doce', 'salvo Li Wan y Xifeng, las mayores, los otros once'), (5, '¡Quién dijera que el actor tendría esa fortuna,', '¡Quién dijera que al actor le tocaría una fortuna tan envidiable,'), (5, 'digno de pesar, el talento que canta los copos de sauce.', 'qué lástima de talento, el que canta los copos de sauce.'), (5, 'Cuando cae el poder, no habléis de nobleza;', 'Cuando fracasa el empeño, no habléis de nobleza;')),
    'ko': ((41, '그 뒤 사정이 궁금하다면—', '그 뒤 사정이 궁금하다면 다음 회를 들어 보시라.'), (63, '여러 빛깔의 작약 꽃잎을 거꾸로 포갠 듯 꾸민', '여러 빛깔의 장미와 작약 꽃잎을 채운'), (63, '이를 살짝 물고 웃으며 꾸짖었다', '이를 살짝 물고 웃으며 나직이 꾸짖었다'), (70, '교홍', '언홍'), (49, '가장 연장자인 이환을 빼고 열두 사람', '연장자인 이환과 희봉을 빼고 열한 사람'), (5, '탄식하노니 배우에게는 복이 있건만,', '부럽구나, 배우에게는 복이 있건만,'), (5, '버들솜을 읊던 재주 탄식스럽네.', '버들솜을 읊던 재주 가엾어라.'), (5, '세 봄이 어찌 첫봄 풍경에 미치랴,', '세 봄이 어찌 첫봄만 하랴,'), (5, '세력이 기울거든 귀함을 말하지 말고,', '일이 어그러지거든 귀함을 말하지 말고,')),
}

CHAPTERS = frozenset(n for n, *_ in ZH_EDITS + ZH_SPANS)


def _replace(text, old, new):
    if text.count(old) == 1:
        return text.replace(old, new, 1)
    if old not in text and text.count(new) == 1:
        return text
    raise ValueError(f'Copyedit anchor does not match uniquely: {old!r}')


def _quotes(text, start, end, expected, kind):
    if text.count(start) != 1:
        raise ValueError(f'Copyedit start does not match uniquely: {start!r}')
    left = text.index(start) + len(start)
    right = text.index(end, left) + len(end)
    # Ignore ASCII double quotes in tags. The rendered ASCII prose marks
    # are HTML entities, distinct from those in tag attribute delimiters.
    pattern = re.compile(r'&quot;|[“”]')
    match = pattern.match(text, right)
    if not match:
        raise ValueError(f'Expected a quote at the end of {end!r}')
    right = match.end()
    span = text[left:right]
    actual = ''.join(pattern.findall(span))
    if actual == expected:
        return text
    old = Q * len(expected) if kind == 'ascii' else expected.translate(str.maketrans('“”', '”“'))
    if actual != old:
        raise ValueError(f'Unexpected quote sequence at {start!r}: {actual!r}')
    replacements = iter(expected)
    return text[:left] + pattern.sub(lambda _: next(replacements), span) + text[right:]


def apply(text, chapter, language):
    if language in TRANSLATION_EDITS or language in TRANSLATIONS:
        if chapter == 6 and language in TRANSLATIONS:
            text = _replace(text, *TRANSLATIONS[language])
        for n, old, new in TRANSLATION_EDITS.get(language, ()):
            if n == chapter:
                text = _replace(text, old, new)
        return text
    index = ('zh-Hans', 'zh-Hant').index(language)
    for n, *phrases in ZH_EDITS:
        if n == chapter:
            text = _replace(text, phrases[index], phrases[index + 2])
    if chapter == 72:
        text = _replace(text, '`求人不如求己&#x27;', '‘求人不如求己’')
    for n, start_s, end_s, start_t, end_t, marks, kind in ZH_SPANS:
        if n == chapter:
            start, end = (start_s, end_s) if index == 0 else (start_t, end_t)
            text = _quotes(text, start, end, marks, kind)
    return text
