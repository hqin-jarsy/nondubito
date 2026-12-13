"""Central search-engine indexing scope for nondubito.net.

Keeps core original/editorial editions (Simplified Chinese, English, Traditional
Chinese, and Japanese) indexable across global search engines, routes Korean
editions (``ko``, including the original Korean translation of Hongloumeng)
exclusively to Naver's ``Yeti`` crawler while keeping them ``noindex`` for
``googlebot`` and ``bingbot``, and marks secondary translated editions
(``fr``, ``de``, ``es``) plus public-domain Chinese/English/Japanese Hongloumeng
chapters 1-80 as universal ``noindex, follow``.
"""
from __future__ import annotations

import posixpath
import re
from functools import wraps
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE_ORIGIN = "https://nondubito.net"
INTERNAL_ROOTS = frozenset(("data", "scripts", "docs", "reports", "prototypes", "_to_delete"))
PRUNED_LANGUAGES = frozenset(("fr", "de", "es", "ko"))
NAVER_LANGUAGES = frozenset(("ko",))
ROBOTS_NOINDEX_TAG = '<meta name="robots" content="noindex, follow">'
NAVER_KO_ROBOTS_TAG = (
    '<meta name="googlebot" content="noindex, follow">'
    '<meta name="bingbot" content="noindex, follow">'
    '<meta name="Yeti" content="index, follow">'
)

_FIRST80_CHAPTER_RE = re.compile(r"^ch(?:00[1-9]|0[1-7][0-9]|080)\.html$")
_META_CHARSET_RE = re.compile(r"<meta\b[^>]*\bcharset\s*=\s*['\"]?[^'\"\s>]+['\"]?[^>]*>", re.I)
_HEAD_OPEN_RE = re.compile(r"<head(?:\s[^>]*)?>", re.I)
_MANAGED_CRAWLER_META_RE = re.compile(
    r"<meta\b(?=[^>]*\bname\s*=\s*['\"]?(?:robots|googlebot|bingbot|yeti)['\"]?\b)[^>]*>",
    re.I,
)


def _to_relative(path: Path | str, root: Path = ROOT) -> Path | None:
    candidate = Path(path)
    if candidate.is_absolute():
        try:
            return candidate.resolve().relative_to(root.resolve())
        except ValueError:
            try:
                return candidate.relative_to(root)
            except ValueError:
                return None
    return candidate


def is_naver_ko_relpath(path: Path | str, root: Path = ROOT) -> bool:
    """Return True if a repository HTML path belongs to the Naver-indexed Korean edition."""
    relative = _to_relative(path, root)
    if relative is None:
        return False
    parts = relative.parts
    if not parts or relative.suffix.lower() != ".html":
        return False
    if any(part.startswith(".") for part in parts) or parts[0] in INTERNAL_ROOTS:
        return False
    return any(part in NAVER_LANGUAGES for part in parts[:-1])


def is_naver_ko_url(url: str, root: Path = ROOT) -> bool:
    """Return True if a canonical https://nondubito.net/... URL belongs to the Korean edition."""
    parsed = urlsplit(url.strip())
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ("nondubito.net", "www.nondubito.net"):
        return False
    raw_path = unquote(parsed.path or "/")
    rel = posixpath.normpath("/" + raw_path).lstrip("/")
    if not rel or raw_path.endswith("/"):
        rel = f"{rel}/index.html" if rel else "index.html"
    return is_naver_ko_relpath(Path(rel), root=root)


def should_noindex_relpath(path: Path | str, root: Path = ROOT) -> bool:
    """Return True if a repository HTML path is excluded from the primary Google index scope."""
    relative = _to_relative(path, root)
    if relative is None:
        return False
    parts = relative.parts
    if not parts or relative.suffix.lower() != ".html":
        return False
    if any(part.startswith(".") for part in parts) or parts[0] in INTERNAL_ROOTS:
        return False
    if parts == ("search.html",):
        return True
    if parts[:2] == ("essays", "humor"):
        return True
    if parts[:3] == ("essays", "jiaoyi", "shiyan"):
        return True
    if any(part in PRUNED_LANGUAGES for part in parts[:-1]):
        return True
    if parts[:2] == ("classics", "hongloumeng") and _FIRST80_CHAPTER_RE.match(parts[-1]):
        return True
    return False


def should_noindex_url(url: str, root: Path = ROOT) -> bool:
    """Return True if a canonical https://nondubito.net/... URL is pruned from Google indexing."""
    parsed = urlsplit(url.strip())
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ("nondubito.net", "www.nondubito.net"):
        return False
    raw_path = unquote(parsed.path or "/")
    rel = posixpath.normpath("/" + raw_path).lstrip("/")
    if not rel or raw_path.endswith("/"):
        rel = f"{rel}/index.html" if rel else "index.html"
    return should_noindex_relpath(Path(rel), root=root)


def robots_tag_for_relpath(path: Path | str, root: Path = ROOT) -> str:
    """Return the managed robots/crawler meta tag block expected for ``path``."""
    if is_naver_ko_relpath(path, root=root):
        return NAVER_KO_ROBOTS_TAG
    if should_noindex_relpath(path, root=root):
        return ROBOTS_NOINDEX_TAG
    return ""


def strip_managed_robots_tags(source: str) -> str:
    """Strip one managed Naver-ko or universal noindex tag block for receipt checks."""
    if NAVER_KO_ROBOTS_TAG in source:
        return source.replace(NAVER_KO_ROBOTS_TAG, "", 1)
    if ROBOTS_NOINDEX_TAG in source:
        return source.replace(ROBOTS_NOINDEX_TAG, "", 1)
    return source


def strip_managed_robots_bytes(raw: bytes) -> bytes:
    """Byte-level equivalent of ``strip_managed_robots_tags``."""
    naver_bytes = NAVER_KO_ROBOTS_TAG.encode("utf-8")
    if naver_bytes in raw:
        return raw.replace(naver_bytes, b"", 1)
    noindex_bytes = ROBOTS_NOINDEX_TAG.encode("utf-8")
    if noindex_bytes in raw:
        return raw.replace(noindex_bytes, b"", 1)
    return raw


class _HeadInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.redirect = False
        self.has_universal_noindex = False
        self.has_private_nofollow = False
        self.has_crawler_meta = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "meta":
            return
        values = {k.lower(): (v or "") for k, v in attrs}
        if values.get("http-equiv", "").lower() == "refresh":
            self.redirect = True
        name = values.get("name", "").lower()
        content = values.get("content", "").lower()
        if name in ("robots", "googlebot", "bingbot", "yeti"):
            self.has_crawler_meta = True
            if name == "robots" and "noindex" in content:
                self.has_universal_noindex = True
            if "noindex" in content and "nofollow" in content:
                self.has_private_nofollow = True


def _insert_after_charset_or_head(source: str, tag_block: str) -> str:
    head_end = source.lower().find("</head>")
    search_limit = head_end if head_end != -1 else len(source)
    charset_match = _META_CHARSET_RE.search(source, 0, search_limit)
    if charset_match:
        pos = charset_match.end()
        return source[:pos] + tag_block + source[pos:]
    head_match = _HEAD_OPEN_RE.search(source)
    if head_match:
        pos = head_match.end()
        return source[:pos] + tag_block + source[pos:]
    raise ValueError("HTML document is missing <head>")


def ensure_noindex_meta(source: str) -> str:
    """Idempotently ensure universal ``<meta name="robots" content="noindex, follow">`` in ``<head>``."""
    inspector = _HeadInspector()
    inspector.feed(source)
    inspector.close()
    if inspector.redirect or inspector.has_private_nofollow:
        return source
    if ROBOTS_NOINDEX_TAG in source and NAVER_KO_ROBOTS_TAG not in source:
        return source
    if inspector.has_universal_noindex and NAVER_KO_ROBOTS_TAG not in source:
        return source
    head_end = source.lower().find("</head>")
    if inspector.has_crawler_meta and head_end != -1:
        cleaned_head = _MANAGED_CRAWLER_META_RE.sub("", source[:head_end])
        return _insert_after_charset_or_head(cleaned_head + source[head_end:], ROBOTS_NOINDEX_TAG)
    return _insert_after_charset_or_head(source, ROBOTS_NOINDEX_TAG)


def ensure_naver_ko_meta(source: str) -> str:
    """Idempotently ensure ``googlebot/bingbot: noindex`` + ``Yeti: index`` on Korean pages."""
    inspector = _HeadInspector()
    inspector.feed(source)
    inspector.close()
    if inspector.redirect or inspector.has_private_nofollow:
        return source
    if NAVER_KO_ROBOTS_TAG in source and ROBOTS_NOINDEX_TAG not in source:
        return source
    head_end = source.lower().find("</head>")
    if inspector.has_crawler_meta and head_end != -1:
        cleaned_head = _MANAGED_CRAWLER_META_RE.sub("", source[:head_end])
        return _insert_after_charset_or_head(cleaned_head + source[head_end:], NAVER_KO_ROBOTS_TAG)
    return _insert_after_charset_or_head(source, NAVER_KO_ROBOTS_TAG)


def apply_robots_policy(path: Path | str, source: str, root: Path = ROOT) -> str:
    """Apply crawler-scoped indexing meta tags according to ``path``."""
    if is_naver_ko_relpath(path, root=root):
        return ensure_naver_ko_meta(source)
    if should_noindex_relpath(path, root=root):
        return ensure_noindex_meta(source)
    return source


def robots_scoped_html(render):
    """Decorator for path -> HTML dict renderers; run outermost (after @tracked_html)."""
    @wraps(render)
    def wrapped(*args, **kwargs):
        result = render(*args, **kwargs)
        return {path: apply_robots_policy(path, text) for path, text in result.items()}
    return wrapped
