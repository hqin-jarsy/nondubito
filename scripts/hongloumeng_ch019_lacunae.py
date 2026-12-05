"""Author-approved literary supplements to two Chapter 19 lacunae.

These are editorial choices, not a claim to recover Cao Xueqin's lost wording.
Keep the archival source and earlier translation reviews unchanged.
"""
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1] / "classics/hongloumeng"
EDITS = {
    "zh-Hans": ("", (
        ("小书房，名……，", "小书房，名檀云斋，"),
        ("想那里自然……，", "想那里自然冷清清的，"),
    )),
    "zh-Hant": ("zh-hant", (
        ("小書房，名……，", "小書房，名檀雲齋，"),
        ("想那裡自然……，", "想那裡自然冷清清的，"),
    )),
    "en": ("en", (
        ("called [text missing]", "called Sandalwood Cloud Studio"),
        ("the place must naturally [text missing]", "the place must be so quiet and deserted"),
        ("Both [text missing] markers identify lacunae in the chosen Chinese source, not pauses in Bao-yu’s thoughts. The study’s name and the words after his supposition are missing; no wording from another edition has been supplied.", "The chosen Chinese source leaves two gaps here. Han Qin’s revised edition supplies the name Sandalwood Cloud Studio (檀云斋), echoing Patterned Snow Studio in Chapter 24, and the description of the place as quiet and deserted (冷清清的), echoing Bao-yu’s own words in Chapter 43. These are editorial supplements, not recovered source text."),
    )),
    "ja": ("ja", (
        ("名は……。", "名は檀雲斎。"),
        ("あそこはきっと……。", "あそこはきっとひっそりしているだろう。"),
    )),
    "fr": ("fr", (
        ("qui s’appelle…", "qui s’appelle Tanyun."),
        ("là-bas, ce doit être…", "là-bas, ce doit être bien calme."),
        ("Au paragraphe 5, les deux suspensions après le nom du cabinet et l’évocation de son calme figurent dans le texte chinois utilisé ici.", "Au paragraphe 5, le texte chinois de base comporte deux lacunes. Dans cette édition, Han Qin les comble par le nom Tanyun (檀云斋), en écho au cabinet Qixian du chapitre 24, et par une évocation du calme (冷清清的), en écho aux paroles du frérot Jade au chapitre 43. Ce sont des compléments éditoriaux, non des mots retrouvés du manuscrit."),
    )),
    "de": ("de", (
        ("es heißt …", "es heißt Tanyunzhai."),
        ("dort gewiss …", "dort gewiss ganz still sein."),
    )),
    "es": ("es", (
        ("que se llamaba…", "que se llamaba Tanyun."),
        ("allí estará…", "allí estará todo muy tranquilo."),
    )),
    "ko": ("ko", (
        ("이름이……였지.", "이름이 단운재였지."),
        ("그곳은 틀림없이……,", "그곳은 틀림없이 쓸쓸하고 한적할 테고,"),
    )),
}


def apply(html, language):
    for old, new in EDITS[language][1]:
        if html.count(old) == 0 and html.count(new) == 1:
            continue
        if html.count(old) != 1:
            raise ValueError(f"Unexpected Chapter 19 text in {language}: {old}")
        html = html.replace(old, new, 1)
    return html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = []
    for lang, (folder, _) in EDITS.items():
        p = ROOT / folder / "ch019.html"
        old = p.read_text(encoding="utf-8")
        new = apply(old, lang)
        if new != old:
            changed.append((p, new))
    if changed and not args.write:
        raise SystemExit(f"Chapter 19 supplements missing from {len(changed)} pages")
    for p, new in changed:
        p.write_text(new, encoding="utf-8")
    print(f"Chapter 19 supplements checked in eight languages; {len(changed)} pages updated.")


if __name__ == "__main__":
    main()
