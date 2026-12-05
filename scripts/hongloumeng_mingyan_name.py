#!/usr/bin/env python3
"""Author's literary editorial choice: use Mingyan consistently in the public reader.

The original source and historic translation/review snapshots remain intact.
Run with --write following any reinstallation of the public reader pages.
"""
import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "classics/hongloumeng"
CHAPTERS = (24, 26, 28, 33, 34, 43)
TERMS = {
    "zh-Hans": ("", "焙茗", "茗烟", (8, 5, 7, 4, 3, 1)),
    "zh-Hant": ("zh-hant", "焙茗", "茗煙", (8, 5, 7, 4, 3, 1)),
    "ja": ("ja", "焙茗", "茗煙", (7, 5, 6, 4, 3, 1)),
    "de": ("de", "Beiming", "Mingyan", (8, 4, 5, 4, 2, 0)),
    "es": ("es", "Beiming", "Mingyan", (9, 5, 5, 4, 2, 0)),
    "ko": ("ko", "배명", "명연", (8, 5, 6, 4, 3, 1)),
}
PROSE = re.compile(r'(<p\b[^>]*\bclass="prose"[^>]*>)(.*?)(</p>)', re.S)


def apply(html, chapter, language):
    if language not in TERMS or chapter not in CHAPTERS:
        return html
    _, old, new, counts = TERMS[language]
    before = html.count(old)
    if not before:
        return html
    if before != counts[CHAPTERS.index(chapter)]:
        raise ValueError(f"Unexpected nickname count in {language} chapter {chapter}: {before}")
    def replace(m):
        body = m[2]
        if language == "de":
            body = body.replace("Beiming (Mingyan)", "Mingyan")
        return m[1] + body.replace(old, new) + m[3]
    result = PROSE.sub(replace, html)
    if old in result:
        raise ValueError(f"Nickname outside prose in {language} chapter {chapter}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = []
    for lang, (folder, old, new, _) in TERMS.items():
        for n in CHAPTERS:
            p = ROOT / folder / f"ch{n:03d}.html"
            html = p.read_text(encoding="utf-8")
            result = apply(html, n, lang)
            if result != html:
                changed.append((p, result))
    if changed and not args.write:
        raise SystemExit(f"Nickname overlay needed for {len(changed)} pages")
    for p, result in changed:
        p.write_text(result, encoding="utf-8")
    for lang, (folder, old, new, _) in TERMS.items():
        for p in (ROOT / folder).glob("ch*.html"):
            if old in p.read_text(encoding="utf-8"):
                raise ValueError(f"Superseded nickname remains: {p}")
    print(f"Mingyan overlay verified; {len(changed)} pages updated.")


if __name__ == "__main__":
    main()
