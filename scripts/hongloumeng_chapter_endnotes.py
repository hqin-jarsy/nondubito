"""Apply public comparison notes without touching chapter prose."""
import json
from html import escape
from pathlib import Path
import re

DATA = Path(__file__).resolve().parents[1] / "data/hongloumeng/chapter-endnotes"
SOURCE = "https://zh.wikisource.org/wiki/Special:PermanentLink/"
EXISTING = {
    22: "ch022-supplement-note",
    64: "ch064-adaptation-note",
    67: "ch067-adaptation-note",
    75: "ch075-supplement-note",
    77: "ch077-supplement-note",
}
NOTES = json.loads((DATA / "notes.json").read_text(encoding="utf-8"))


def chapter(page, n, lang):
    entry = NOTES.get(str(n))
    if entry is None:
        return page
    note_id = EXISTING.get(n, f"ch{n:03d}-comparison-note")
    label, link = {
        "zh-Hans": ("回末注", "维基文库脂本汇校文本（固定版本）"),
        "zh-Hant": ("回末註", "維基文庫脂本匯校文本（固定版本）"),
    }[lang]
    note = (
        f'<aside class="notice" id="{note_id}" aria-label="{label}">'
        f'<p><strong>{label}：</strong>{escape(entry[lang])}</p>'
        f'<p><a href="{SOURCE}{entry["rev"]}">{link}</a></p></aside>'
    )
    pattern = rf'<aside\b[^>]*\bid="{note_id}"[^>]*>.*?</aside>'
    if re.search(pattern, page, flags=re.S):
        page, count = re.subn(pattern, "", page, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one existing note in chapter {n}, {lang}")
    marker = "</article>"
    if page.count(marker) != 1:
        raise ValueError(f"Expected one article end in chapter {n}, {lang}")
    return page.replace(marker, marker + note)


def guide(page, lang):
    content = (DATA / f"guide.{lang}.html.inc").read_text(encoding="utf-8").strip()
    updated, count = re.subn(
        r'<section class="editorial">.*?</section>', lambda _: content, page, flags=re.S
    )
    if count != 1:
        raise ValueError(f"Expected one edition section, {lang}")
    return updated


def apply_pages(pages, lang):
    for n in range(1, 81):
        key = f"ch{n:03d}.html"
        pages[key] = chapter(pages[key], n, lang)
    pages["edition.html"] = guide(pages["edition.html"], lang)
