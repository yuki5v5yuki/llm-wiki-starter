#!/usr/bin/env python3
"""Select likely primary-source links from an article's main HTML content."""

from __future__ import annotations

import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit, urlunsplit


PRIMARY_DOMAINS = {
    "arxiv.org": 8,
    "doi.org": 8,
    "github.com": 7,
    "gitlab.com": 6,
    "zenodo.org": 7,
    "huggingface.co": 6,
}
PRIMARY_WORDS = re.compile(
    r"公式|一次資料|原文|原論文|論文|研究|発表|仕様|ドキュメント|ソース|"
    r"official|announcement|press release|paper|research|study|specification|"
    r"documentation|docs|source|repository|dataset|whitepaper",
    re.I,
)
JUNK_WORDS = re.compile(
    r"share|シェア|広告|関連記事|おすすめ|カテゴリ|タグ|著者|ログイン|購入|"
    r"問い合わせ|プライバシー|利用規約|cookie|subscribe|newsletter|sign in|"
    r"sign up|contact|privacy|terms|author|category|affiliate",
    re.I,
)
JUNK_PATH = re.compile(
    r"/(share|intent|login|signin|signup|account|cart|checkout|contact|privacy|"
    r"terms|tag|tags|category|categories|author|search)(/|$)",
    re.I,
)
BINARY_EXTENSIONS = {
    ".7z", ".avi", ".bin", ".dmg", ".exe", ".gif", ".gz", ".jpeg", ".jpg",
    ".mov", ".mp3", ".mp4", ".pdf", ".png", ".rar", ".tar", ".webm", ".webp", ".zip",
}
TRACKING_PARAMS = {
    "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "source", "utm_campaign",
    "utm_content", "utm_medium", "utm_source", "utm_term",
}


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.main_depth = 0
        self.in_anchor = False
        self.anchor_href = ""
        self.anchor_text: list[str] = []
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag in {"article", "main"} or attrs_dict.get("role") == "main":
            self.main_depth += 1
        if tag == "a" and self.main_depth > 0:
            self.in_anchor = True
            self.anchor_href = attrs_dict.get("href") or ""
            self.anchor_text = []

    def handle_data(self, data: str) -> None:
        if self.in_anchor:
            self.anchor_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.in_anchor:
            text = " ".join("".join(self.anchor_text).split())
            self.links.append((self.anchor_href, text))
            self.in_anchor = False
        if tag in {"article", "main"} and self.main_depth > 0:
            self.main_depth -= 1


def canonicalize(raw_url: str, base_url: str) -> str | None:
    absolute = urljoin(base_url, raw_url)
    parts = urlsplit(absolute)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        return None
    if Path(parts.path.lower()).suffix in BINARY_EXTENSIONS:
        return None
    query = urlencode(
        [
            (key, value)
            for key, value in parse_qsl(parts.query, keep_blank_values=True)
            if key.lower() not in TRACKING_PARAMS
        ]
    )
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path, query, ""))


def score_link(url: str, text: str, base_url: str) -> int:
    parts = urlsplit(url)
    base = urlsplit(base_url)
    haystack = f"{text} {parts.path}"
    if JUNK_WORDS.search(haystack) or JUNK_PATH.search(parts.path):
        return -100
    score = 0
    if PRIMARY_WORDS.search(haystack):
        score += 7
    for domain, weight in PRIMARY_DOMAINS.items():
        if parts.netloc == domain or parts.netloc.endswith(f".{domain}"):
            score += weight
            break
    if parts.netloc.endswith((".go.jp", ".gov", ".gov.uk", ".ac.jp", ".edu")):
        score += 6
    if parts.netloc != base.netloc:
        score += 1
    if not text.strip():
        score -= 2
    return score


def select_links(html: str, base_url: str, limit: int) -> list[dict[str, object]]:
    parser = LinkParser()
    parser.feed(html)
    base_canonical = canonicalize(base_url, base_url)
    best: dict[str, dict[str, object]] = {}
    for raw_url, text in parser.links:
        url = canonicalize(raw_url, base_url)
        if not url or url == base_canonical:
            continue
        score = score_link(url, text, base_url)
        if score < 6:
            continue
        candidate: dict[str, object] = {"url": url, "text": text, "score": score}
        if url not in best or score > int(best[url]["score"]):
            best[url] = candidate
    return sorted(
        best.values(), key=lambda item: (-int(item["score"]), str(item["url"]))
    )[:limit]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("html_file", type=Path)
    parser.add_argument("base_url")
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args()
    html = args.html_file.read_text(encoding="utf-8", errors="replace")
    print(
        json.dumps(
            select_links(html, args.base_url, max(0, args.limit)),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
