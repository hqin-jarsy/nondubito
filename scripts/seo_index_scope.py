"""Central search-engine indexing scope for nondubito.net.

Keeps core original/editorial editions (Simplified Chinese, English, Traditional
Chinese, and Japanese) indexable while marking secondary translated editions
(fr, de, es, ko) and public-domain Hongloumeng chapters 1-80 as
``noindex, follow`` so readers retain full navigation without diluting
site-wide search indexing signals.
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
ROBOTS_NOINDEX_TAG = '<meta name="robots" content="noindex, follow">'

_FIRST80_CHAPTER_RE = re.compile(r"^ch(?:00[1-9]|0[1-7][0-9]|080)\.html$")
_META_CHARSET_RE = re.compile(r"<meta\b[^>]*\bcharset\s*=\s*['\"]?[^'\"\s>]+['\"]?[^>]*>", re.I)
_HEAD_OPEN_RE = re.compile(r"<head(?:\s[^>]*)?>", re.I)
_ROBOTS_META_RE = re.compile(
    r"<meta\b(?=[^>]*\bname\s*=\s*['\"]?robots['\"]?\b)[^>]*>",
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


def should_noindex_relpath(path: Path | str, root: Path = ROOT) -> bool:
    """Return True if a repository HTML path should carry ``noindex, follow``."""
    relative = _to_relative(path, root)
    if relative is None:
        return False
    parts = relative.parts
    if not parts or relative.suffix.lower() != ".html":
        return False
    if any(part.startswith(".") for part in parts) or parts[0] in INTERNAL_ROOTS:
        return False
    if any(part in PRUNED_LANGUAGES for part in parts[:-1]):
        return True
    if parts[:2] == ("classics", "hongloumeng") and _FIRST80_CHAPTER_RE.match(parts[-1]):
        return True
    return False


def should_noindex_url(url: str, root: Path = ROOT) -> bool:
    """Return True if a canonical https://nondubito.net/... URL is pruned from indexing."""
    parsed = urlsplit(url.strip())
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ("nondubito.net", "www.nondubito.net"):
        return False
    raw_path = unquote(parsed.path or "/")
    rel = posixpath.normpath("/" + raw_path).lstrip("/")
    if not rel or raw_path.endswith("/"):
        rel = f"{rel}/index.html" if rel else "index.html"
    return should_noindex_relpath(Path(rel), root=root)


class _HeadInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.redirect = False
        self.has_noindex = False
        self.has_robots_meta = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "meta":
            return
        values = {k.lower(): (v or "") for k, v in attrs}
        if values.get("http-equiv", "").lower() == "refresh":
            self.redirect = True
        if values.get("name", "").lower() in ("robots", "googlebot"):
            self.has_robots_meta = True
            if "noindex" in values.get("content", "").lower():
                self.has_noindex = True


def ensure_noindex_meta(source: str) -> str:
    """Idempotently ensure ``<meta name="robots" content="noindex, follow">`` in ``<head>``."""
    inspector = _HeadInspector()
    inspector.feed(source)
    inspector.close()
    if inspector.redirect or inspector.has_noindex:
        return source
    if inspector.has_robots_meta:
        return _ROBOTS_META_RE.sub(ROBOTS_NOINDEX_TAG, source, count=1)
    head_end = source.lower().find("</head>")
    search_limit = head_end if head_end != -1 else len(source)
    charset_match = _META_CHARSET_RE.search(source, 0, search_limit)
    if charset_match:
        pos = charset_match.end()
        return source[:pos] + ROBOTS_NOINDEX_TAG + source[pos:]
    head_match = _HEAD_OPEN_RE.search(source)
    if head_match:
        pos = head_match.end()
        return source[:pos] + ROBOTS_NOINDEX_TAG + source[pos:]
    raise ValueError("HTML document is missing <head>")


def apply_robots_policy(path: Path | str, source: str, root: Path = ROOT) -> str:
    """Apply ``noindex, follow`` if ``path`` is outside the active SEO index scope."""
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
