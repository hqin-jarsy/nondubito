"""Keep the edition of One’s Own Law quoted in the Second Critique explicit."""
from html import escape

CITING = {'ep01', 'ep02', 'ep03', 'ep04', 'ep06', 'ep07', 'ep09', 'ep12'}
NOTES = {
    "zh": "这里引的是《自己的法》第一版。第二版已撤回「没有选项」等说法。保留旧文，是让读者看清当时追问的是什么。",
    "en": "The text under examination is the first edition of One’s Own Law. The second withdraws the claim that there was no alternative. The old wording stays here so the argument can be followed.",
    "ja": "ここで吟味する『自分の法』の引用は初版による。「選択肢がない」などの表現は第二版で撤回された。何を問い直したのかがわかるように旧文を残した。",
    "fr": "Les passages examinés de Sa propre loi proviennent de la première édition. La deuxième retire notamment l’affirmation qu’il n’y avait pas d’autre choix. Nous gardons ici le texte qui a suscité la critique.",
    "de": "Zitiert wird die erste Fassung von Das eigene Gesetz. Die zweite nimmt unter anderem die Behauptung zurück, es gebe keine andere Möglichkeit. Damit die Kritik nachvollziehbar bleibt, steht hier der alte Wortlaut.",
    "es": "Las citas de La ley propia proceden de la primera edición. La segunda retira, entre otras, la afirmación de que no había alternativa. Conservamos el texto que motivó la crítica.",
    "ko": "여기서 검토하는 『자신의 법』의 인용문은 초판을 따른다. 2판에서는 ‘다른 선택지가 없다’는 표현 등을 거두었다. 무엇을 왜 다시 물었는지 보이도록 옛 문장을 남겼다.",
    "zh-hant": "這裡引的是《自己的法》第一版。第二版已撤回「沒有選項」等說法。保留舊文，是讓讀者看清當時追問的是什麼。"
}


def annotate(text, slug, language=None):
    if slug not in CITING or 'class="own-law-note"' in text:
        return text
    if language:
        label = escape(NOTES[language])
    else:
        label = ('<span class="lang-zh"><span class="context-hans">' + NOTES['zh']
                 + '</span><span class="context-hant">' + NOTES['zh-hant']
                 + '</span></span><span class="lang-en">' + NOTES['en'] + '</span>')
    # Keep this editorial apparatus separate from the archived reading text.
    note = ('<aside class="own-law-note" style="max-width:42rem;margin:1rem auto 2rem;'
            'padding:1rem 1.5rem;border-top:1px solid #c5b89c;font-size:.94rem;line-height:1.75">'
            + label + ' <a href="https://doi.org/10.5281/zenodo.19037567">V1 ↗</a> · '
            '<a href="https://self-as-an-end.net/papers/sae-critique-ethics.html">V2 ↗</a></aside>')
    assert text.count('</main>') == 1
    return text.replace('</main>', '</main>' + note)
