#!/usr/bin/env python3
"""Build and validate Naver-dedicated Korean sitemap-ko.xml and rss-ko.xml.

Korean pages carry ``googlebot: noindex`` + ``Yeti: index`` so they remain
excluded from Google's primary sitemap.xml while being fully discoverable by
Naver Search Advisor via sitemap-ko.xml and rss-ko.xml.
"""
from __future__ import annotations

import argparse
import email.utils
import html
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

from hongloumeng_discovery_scope import excluded_file as excluded_hongloumeng_file, excluded_url as excluded_hongloumeng_url
from normalize_canonicals import local_target, normalized_url
from seo_index_scope import INTERNAL_ROOTS, SITE_ORIGIN, is_naver_ko_relpath, is_naver_ko_url

ROOT = Path(__file__).resolve().parents[1]
SITEMAP_KO = ROOT / "sitemap-ko.xml"
RSS_KO = ROOT / "rss-ko.xml"
KST = timezone(timedelta(hours=9))
RSS_MAX_ITEMS = 50
HANGUL_RE = re.compile(r"[\uac00-\ud7a3]")

PRIORITY_URLS = (
    "https://nondubito.net/essays/ko/",
    "https://nondubito.net/originals/ko/yuxiang-xinjing.html",
    "https://nondubito.net/classics/hongloumeng/ko/",
    "https://nondubito.net/classics/hongloumeng/ko/edition.html",
    "https://nondubito.net/classics/hongloumeng/ko/ch001.html",
    "https://nondubito.net/originals/hongloumeng/ko/ch081.html",
    "https://nondubito.net/essays/analects/ko/",
    "https://nondubito.net/essays/daodejing/ko/",
    "https://nondubito.net/essays/zhuangzi/ko/",
    "https://nondubito.net/essays/sae-foundations/ko/",
    "https://nondubito.net/essays/method/ko/",
)


class KoPageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang = ""
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.redirect = False
        self.robots = ""
        self.googlebot = ""
        self.yeti = ""
        self.published_date = ""
        self.paragraphs: list[str] = []
        self._in_title = False
        self._in_article_or_main = 0
        self._in_p = False
        self._current_p: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "html":
            self.html_lang = values.get("lang", "").strip()
        elif t == "title":
            self._in_title = True
        elif t == "meta":
            if values.get("http-equiv", "").lower() == "refresh":
                self.redirect = True
            name = values.get("name", "").lower()
            content = values.get("content", "").strip()
            if name == "description" and not self.description:
                self.description = content
            elif name == "robots":
                self.robots = content.lower()
            elif name == "googlebot":
                self.googlebot = content.lower()
            elif name == "yeti":
                self.yeti = content.lower()
        elif t == "link" and values.get("rel", "").lower() == "canonical":
            self.canonical = values.get("href", "").strip()
        elif t == "time" and not self.published_date:
            dt = values.get("datetime", "").strip()
            if re.match(r"^\d{4}-\d{2}-\d{2}$", dt):
                self.published_date = dt
        elif t in ("article", "main"):
            self._in_article_or_main += 1
        elif t == "p" and self._in_article_or_main > 0 and len(self.paragraphs) < 4:
            self._in_p = True
            self._current_p = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
        elif t in ("article", "main") and self._in_article_or_main > 0:
            self._in_article_or_main -= 1
        elif t == "p" and self._in_p:
            self._in_p = False
            text = re.sub(r"\s+", " ", "".join(self._current_p)).strip()
            if len(text) >= 25 and HANGUL_RE.search(text):
                self.paragraphs.append(text)

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_p:
            self._current_p.append(data)


def parse_ko_page(page: Path) -> KoPageParser:
    raw = page.read_text(encoding="utf-8", errors="replace")
    parser = KoPageParser()
    parser.feed(raw)
    parser.title = re.sub(r"\s+", " ", parser.title).strip()
    if not parser.published_date:
        m = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"', raw)
        if m:
            parser.published_date = m.group(1)
    return parser


def parse_sitemap_dates(xml_text: str) -> dict[str, str]:
    if not xml_text:
        return {}
    try:
        doc = ET.fromstring(xml_text)
    except ET.ParseError:
        return {}
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    out: dict[str, str] = {}
    for entry in doc.findall("s:url", ns):
        loc = (entry.findtext("s:loc", "", ns) or "").strip()
        lastmod = (entry.findtext("s:lastmod", "", ns) or "").strip()
        try:
            date.fromisoformat(lastmod)
        except ValueError:
            continue
        if loc:
            out[loc] = lastmod
    return out


def load_recorded_ko_dates() -> dict[str, str]:
    dates: dict[str, str] = {}
    # Load pre-pruning historical dates if available in git history
    for rev in ("e6caf7c~1:sitemap.xml", "HEAD~1:sitemap.xml", "HEAD:sitemap-ko.xml"):
        try:
            res = subprocess.run(
                ["git", "show", rev],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
                timeout=3,
            )
        except subprocess.TimeoutExpired:
            continue
        if res.returncode == 0 and res.stdout:
            dates.update(parse_sitemap_dates(res.stdout))
    if SITEMAP_KO.is_file():
        dates.update(parse_sitemap_dates(SITEMAP_KO.read_text(encoding="utf-8", errors="replace")))
    return dates


def format_sitemap_xml(entries: list[tuple[str, str]]) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url, modified in entries:
        lines.extend(
            [
                "  <url>",
                f"    <loc>{html.escape(url)}</loc>",
                f"    <lastmod>{modified}</lastmod>",
                "  </url>",
            ]
        )
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def clean_rss_description(meta: KoPageParser, limit: int = 320) -> str:
    parts: list[str] = []
    if meta.description:
        parts.append(meta.description)
    for p in meta.paragraphs:
        if p not in parts and (not meta.description or not p.startswith(meta.description[:30])):
            parts.append(p)
        if len(" ".join(parts)) >= limit:
            break
    combined = re.sub(r"\s+", " ", " ".join(parts)).strip()
    if len(combined) <= limit:
        return combined or meta.title
    window = combined[: limit + 1]
    best = -1
    for m in re.finditer(r"[.!?](?=\s|$)|다\.(?=\s|$)|요\.(?=\s|$)", window):
        if m.end() >= 80:
            best = m.end()
    if best >= 80:
        return window[:best].strip()
    sp = window.rfind(" ")
    return (window[:sp] if sp >= 120 else window[:limit]).rstrip(" ,;·") + "…"


def rfc2822_kst(iso_date: str) -> str:
    d = date.fromisoformat(iso_date)
    dt = datetime(d.year, d.month, d.day, 9, 0, 0, tzinfo=KST)
    return email.utils.format_datetime(dt)


def format_rss_xml(items_data: list[dict[str, str]]) -> str:
    latest_date = max((item["lastmod"] for item in items_data), default="2026-12-11")
    build_dt = rfc2822_kst(latest_date)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
        "  <channel>",
        "    <title>Non Dubito — 한국어 에세이·철학·고전 번역</title>",
        f"    <link>{SITE_ORIGIN}/essays/ko/</link>",
        "    <description>한친(Han Qin, 秦汉)의 한국어 인문·철학 에세이, 창작 작품, 『홍루몽』 1–110회 한국어판 (81–110회는 한친의 창작 속편) 및 『논어』·『도덕경』·『장자』 평설 아카이브.</description>",
        "    <language>ko</language>",
        f"    <lastBuildDate>{build_dt}</lastBuildDate>",
        f'    <atom:link href="{SITE_ORIGIN}/rss-ko.xml" rel="self" type="application/rss+xml"/>',
    ]
    for item in items_data:
        url_esc = html.escape(item["url"])
        lines.extend(
            [
                "    <item>",
                f"      <title>{html.escape(item['title'])}</title>",
                f"      <link>{url_esc}</link>",
                f"      <description>{html.escape(item['description'])}</description>",
                f"      <pubDate>{rfc2822_kst(item['lastmod'])}</pubDate>",
                f'      <guid isPermaLink="true">{url_esc}</guid>',
                "    </item>",
            ]
        )
    lines.extend(["  </channel>", "</rss>"])
    return "\n".join(lines) + "\n"


def select_rss_items(
    entries: list[tuple[str, str]],
    meta_by_url: dict[str, KoPageParser],
) -> list[dict[str, str]]:
    priority_rank = {u: idx for idx, u in enumerate(PRIORITY_URLS)}

    def sort_key(pair: tuple[str, str]) -> tuple[int, str, int, str]:
        url, lastmod = pair
        in_prio = 0 if url in priority_rank else 1
        prio_idx = priority_rank.get(url, 999)
        # Prefer standalone essays/originals/hubs over mid-book chapter pages after priority picks
        is_mid_chapter = 1 if re.search(r"/ch(?:00[2-9]|0[1-7][0-9]|08[02-9]|09\d|1\d\d)\.html$", url) else 0
        # Invert date string lexicographically via ordinal negation
        inv_date = "".join(chr(ord("9") - ord(c) + ord("0")) if c.isdigit() else c for c in lastmod)
        return (in_prio, inv_date if not in_prio == 0 else f"{prio_idx:04d}", is_mid_chapter, url)

    ranked = sorted(entries, key=sort_key)
    selected: list[dict[str, str]] = []
    for url, lastmod in ranked:
        meta = meta_by_url[url]
        if not meta.title or not HANGUL_RE.search(meta.title + " " + meta.description):
            continue
        clean_title = re.sub(r"\s*[—|]\s*Non Dubito\s*$", "", meta.title).strip() or meta.title
        selected.append(
            {
                "url": url,
                "lastmod": meta.published_date or lastmod,
                "title": clean_title,
                "description": clean_rss_description(meta),
            }
        )
        if len(selected) >= RSS_MAX_ITEMS:
            break
    return selected


def build() -> tuple[str, str, list[str]]:
    recorded = load_recorded_ko_dates()
    parsed_by_path: dict[Path, KoPageParser] = {}
    candidates: set[str] = set()
    errors: list[str] = []

    for page in sorted(ROOT.rglob("*.html")):
        rel = page.relative_to(ROOT)
        if any(p.startswith(".") for p in rel.parts) or rel.parts[0] in INTERNAL_ROOTS:
            continue
        if not is_naver_ko_relpath(rel, ROOT) or excluded_hongloumeng_file(ROOT, page):
            continue
        meta = parse_ko_page(page)
        if meta.redirect:
            continue
        parsed_by_path[page.resolve()] = meta
        if "noindex" in meta.robots or "noindex" in meta.yeti:
            errors.append(f"Korean page carries universal/Yeti noindex: {rel.as_posix()}")
            continue
        if "noindex" not in meta.googlebot:
            errors.append(f"Korean page is missing googlebot noindex: {rel.as_posix()}")
        if "index" not in meta.yeti:
            errors.append(f"Korean page is missing Yeti index directive: {rel.as_posix()}")
        if not meta.canonical:
            errors.append(f"Korean page is missing canonical link: {rel.as_posix()}")
            continue
        candidates.add(meta.canonical)

    entries: list[tuple[str, str]] = []
    meta_by_url: dict[str, KoPageParser] = {}

    for url in sorted(candidates, key=lambda u: (u != f"{SITE_ORIGIN}/essays/ko/", u)):
        if excluded_hongloumeng_url(url) or not is_naver_ko_url(url, ROOT):
            errors.append(f"Korean canonical URL is outside Naver ko allowlist: {url}")
            continue
        if not url.startswith(SITE_ORIGIN + "/") or "?" in url or "#" in url:
            errors.append(f"Korean canonical URL is not a clean HTTPS site URL: {url}")
            continue
        target = local_target(url)
        if target is None or not target.is_file():
            errors.append(f"Korean canonical target does not exist: {url}")
            continue
        meta = parsed_by_path.get(target.resolve()) or parse_ko_page(target)
        if meta.canonical != url:
            errors.append(f"Korean canonical target is not self-canonical: {url} -> {meta.canonical}")
            continue
        if not meta.html_lang.lower().startswith("ko"):
            errors.append(f"Korean page has non-ko html lang={meta.html_lang!r}: {url}")
        lastmod = recorded.get(url) or meta.published_date or "2026-11-25"
        entries.append((url, lastmod))
        meta_by_url[url] = meta

    sitemap_out = format_sitemap_xml(entries)
    rss_items = select_rss_items(entries, meta_by_url)
    if not rss_items:
        errors.append("rss-ko.xml generated 0 Korean items")
    rss_out = format_rss_xml(rss_items)
    return sitemap_out, rss_out, errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify sitemap-ko.xml and rss-ko.xml are up to date")
    args = parser.parse_args()

    sitemap_out, rss_out, errors = build()
    if errors:
        for err in errors[:50]:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if args.check:
        if not SITEMAP_KO.is_file() or SITEMAP_KO.read_text(encoding="utf-8") != sitemap_out:
            print("ERROR: sitemap-ko.xml is out of date; run python3 scripts/build_naver_ko_feeds.py", file=sys.stderr)
            return 1
        if not RSS_KO.is_file() or RSS_KO.read_text(encoding="utf-8") != rss_out:
            print("ERROR: rss-ko.xml is out of date; run python3 scripts/build_naver_ko_feeds.py", file=sys.stderr)
            return 1
        print(f"OK: sitemap-ko.xml ({sitemap_out.count('<url>')} URLs) and rss-ko.xml ({rss_out.count('<item>')} items) are valid")
        return 0

    SITEMAP_KO.write_text(sitemap_out, encoding="utf-8")
    RSS_KO.write_text(rss_out, encoding="utf-8")
    print(f"WROTE sitemap-ko.xml ({sitemap_out.count('<url>')} URLs) and rss-ko.xml ({rss_out.count('<item>')} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
