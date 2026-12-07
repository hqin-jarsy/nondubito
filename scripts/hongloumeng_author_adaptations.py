"""Preserve the author-approved literary adaptations of chapters 64 and 67.

The Gengchen witness omits chapters 64 and 67; chapters 65, 66 and 69 contain author-approved minimal literary revisions. The archived first-80 inputs are
unchanged; the published reading edition uses the December 2026 author
adaptations. Read only the frozen HTML articles, preserving the page shell.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/hongloumeng/author-adaptations'
CHAPTERS = (64, 65, 66, 67, 69)

def apply_pages(pages, lang):
    for n in CHAPTERS:
        name = f'ch{n:03}.html'
        article = (DATA / lang / (name + ".inc")).read_text()
        assert article.startswith('<article') and article.endswith('</article>')
        result, count = re.subn(r'<article\b[^>]*>.*?</article>', lambda _: article, pages[name], flags=re.S)
        if count != 1: raise ValueError(f'Expected one article in {lang} {name}')
        pages[name] = result
    note = (DATA / lang / 'edition-note.html.inc').read_text()
    edition = pages['edition.html']
    if note not in edition:
        marker = '</section></main>' if '</section></main>' in edition else '</main>'
        if edition.count(marker) != 1: raise ValueError('Ambiguous edition note anchor')
        edition = edition.replace(marker, note + marker, 1)
    if lang == 'en':
        edition = edition.replace('Chapters 81–89 are available in eight languages; chapters 90–110 remain unpublished.', 'Chapters 81–90 are available in eight languages; chapters 91–110 remain unpublished.')
    pages['edition.html'] = edition
    return pages
