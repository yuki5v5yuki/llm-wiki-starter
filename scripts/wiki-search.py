#!/usr/bin/env python3
"""
wiki-search — Wiki Retrieval Lite Phase 0

LLM agent (Claude Code / Codex / Cursor) が「次に読むべきノート」を1秒以内に掴むための薄い検索層。
依存: ripgrep (rg)。PyYAML は任意。

仕様:
- 入力: 検索語（複数語は空白区切りで、すべて含むノートを探す）
- 出力: ファイルパス + タイトル + type + tags + confidence + updated_at + ヒット抜粋
- スコープ: 20_concepts/ + 30_projects/ + INDEX.md + 50_meta/glossary.md + 50_meta/decisions/
- 索引なし、キャッシュなし、常駐プロセスなし、LLM 内蔵なし
- 毎回 `rg`（ripgrep）で現在の Markdown を直接検索
- 出力形式: pretty (人間向け) / tsv (AI 向け) / json

使い方:
    python3 scripts/wiki-search.py "agentic search"
    python3 scripts/wiki-search.py "rag" --format tsv
    python3 scripts/wiki-search.py "claude" --limit 5
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None


# WIKI_ROOT がなければ scripts/ の親を Wiki として使う。
ROOT = Path(os.environ.get("WIKI_ROOT") or Path(__file__).resolve().parent.parent)
SCOPE_DIRS = [
    ROOT / "20_concepts",
    ROOT / "30_projects",
    ROOT / "50_meta" / "decisions",
]
SCOPE_FILES = [
    ROOT / "INDEX.md",
    ROOT / "50_meta" / "glossary.md",
]
EXCLUDE_DIRS = {".git", ".obsidian", ".agents", ".claude", ".codex", ".cursor", "_starter", "docs", "node_modules", ".venv", "__pycache__"}
FRONTMATTER_END = re.compile(r"^---[ \t]*$", re.MULTILINE)
TITLE_HEADING = re.compile(r"^# (.*)$", re.MULTILINE)
METADATA_FIELD = re.compile(r"^([a-z_][a-z0-9_-]*):(?:[ \t]+|$)(.*)$")
SEARCH_FIELDS = {"title", "type", "tags", "confidence", "updated_at"}
QUOTED_VALUE = r"""(?:"(?:\\.|[^"\\])*"|'(?:''|[^'])*')"""
FLOW_TAG = re.compile(rf"""\s*({QUOTED_VALUE}|[^"',\[\]{{}}\s][^,\[\]{{}}]*?)\s*(,|\])""")


def read_scalar(value: str) -> str:
    value = value.strip()
    if value.startswith(("'", '"')):
        match = re.fullmatch(rf"({QUOTED_VALUE})(?:[ \t]+#.*)?", value)
        if match is None:
            raise ValueError("invalid quoted value")
        quoted = match[1]
        if quoted.startswith("'"):
            return quoted[1:-1].replace("''", "'")
        return json.loads(quoted)
    if value.startswith("#"):
        return ""
    return re.split(r"[ \t]+#", value, maxsplit=1)[0].rstrip()


def read_flow_tags(value: str) -> list[str]:
    tags = []
    remaining = value[1:]
    while not re.fullmatch(r"\s*\](?:[ \t]+#.*)?", remaining):
        match = FLOW_TAG.match(remaining)
        if match is None:
            return []
        tags.append(read_scalar(match[1]))
        remaining = remaining[match.end():]
        if match[2] == "]":
            return tags if re.fullmatch(r"[ \t]*(?:[ \t]#.*)?", remaining) else []
    return tags


def parse_wiki_metadata(block: str) -> dict:
    """Read the search fields from flat Wiki frontmatter with string tag lists."""
    data = {}
    block_tags = None
    for line in block.splitlines():
        field = METADATA_FIELD.fullmatch(line)
        if field:
            block_tags = None
            key, raw = field.groups()
            if key not in SEARCH_FIELDS:
                continue
            raw = raw.strip()
            try:
                if key == "tags" and raw.startswith("["):
                    data[key] = read_flow_tags(raw)
                    continue
                value = read_scalar(raw)
                if key == "tags" and not value:
                    block_tags = data[key] = []
                elif key == "confidence" and re.fullmatch(r"[+-]?(?:\d+|\d+\.\d*|\.\d+)", value) and raw[0] not in "'\"":
                    data[key] = float(value) if "." in value else int(value)
                elif value and raw[0] not in "|>&*!{[":
                    data[key] = value
            except ValueError:
                continue
        elif block_tags is not None:
            item = re.fullmatch(r"[ \t]*-[ \t]+(.+)", line)
            if item:
                try:
                    value = read_scalar(item[1])
                    if value:
                        block_tags.append(value)
                except ValueError:
                    continue
            elif line.strip() and not line.lstrip().startswith("#"):
                block_tags = None
    return data


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = FRONTMATTER_END.search(text, 4)
    if end is None:
        return {}
    block = text[4:end.start()]
    if yaml is None:
        return parse_wiki_metadata(block)
    try:
        data = yaml.safe_load(block)
        return data if isinstance(data, dict) else {}
    except yaml.YAMLError:
        return {}


def get_title(path: Path, text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def run_ripgrep(query: str, paths: list[Path], *, literal: bool = False) -> dict[Path, list[tuple[int, str]]]:
    existing_paths = [str(path) for path in paths if path.exists()]
    if not existing_paths:
        return {}
    cmd = [
        "rg",
        "--json",
        "--no-heading",
        "-i",
        "--max-count", "3",
        "-e", query,
    ]
    if literal:
        cmd.append("--fixed-strings")
    cmd.extend(existing_paths)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except FileNotFoundError:
        print("ERROR: ripgrep (rg) not found. Install with: brew install ripgrep", file=sys.stderr)
        sys.exit(1)
    except subprocess.TimeoutExpired:
        print("ERROR: ripgrep timeout (10s)", file=sys.stderr)
        sys.exit(1)

    hits = defaultdict(list)
    for line in out.stdout.splitlines():
        try:
            evt = json.loads(line)
        except json.JSONDecodeError:
            continue
        if evt.get("type") != "match":
            continue
        data = evt["data"]
        path = Path(data["path"]["text"])
        lineno = data["line_number"]
        text = data["lines"]["text"].rstrip("\n")
        if any(part in EXCLUDE_DIRS for part in path.parts):
            continue
        hits[path].append((lineno, text))
    return hits


def title_match_bonus(query: str, title: str) -> int:
    q = query.lower()
    t = title.lower()
    if q == t:
        return 100
    if q in t:
        return 50
    return 0


def multiword_match(
    text: str, metadata_title: str, patterns: list[re.Pattern[str]]
) -> tuple[int, int, list[str]]:
    """Rank by distinct words in the title and body, keeping up to three hit lines."""
    end = FRONTMATTER_END.search(text, 4) if text.startswith("---\n") else None
    body = text[end.end():] if end else text
    heading = TITLE_HEADING.search(body)
    heading_title = heading[1] if heading else ""
    if heading:
        body = body[:heading.start()] + body[heading.end():]
    title_hits = sum(
        bool(pattern.search(heading_title) or pattern.search(metadata_title))
        for pattern in patterns
    )
    body_hits = sum(bool(pattern.search(body)) for pattern in patterns)
    hit_lines = []
    for line in text.splitlines():
        if any(pattern.search(line) for pattern in patterns):
            hit_lines.append(line)
            if len(hit_lines) == 3:
                break
    return title_hits, body_hits, hit_lines


def search(query: str, limit: int) -> list[dict]:
    words = query.split()
    patterns = (
        [re.compile(re.escape(word), re.IGNORECASE) for word in dict.fromkeys(word.lower() for word in words)]
        if len(words) > 1 else []
    )
    # One required word narrows the candidates. The whole file determines the
    # other matches, so ripgrep's three-line excerpt cap cannot hide later words.
    anchor = max(words, key=len) if patterns else query
    hits = run_ripgrep(anchor, SCOPE_DIRS + SCOPE_FILES, literal=bool(patterns))
    ranked = []
    for path, matches in hits.items():
        try:
            text = path.read_text()
        except Exception:
            continue
        if patterns and not all(pattern.search(text) for pattern in patterns):
            continue
        fm = parse_frontmatter(text)
        title = get_title(path, text)
        if patterns:
            metadata_title = fm.get("title")
            if not isinstance(metadata_title, str):
                metadata_title = ""
            title_hits, body_hits, hit_lines = multiword_match(text, metadata_title, patterns)
            priority = (-title_hits, -body_hits, -len(hit_lines))
            score = len(hit_lines)
        else:
            hit_lines = [line for _, line in matches]
            score = len(hit_lines) + title_match_bonus(query, title)
            priority = (-score,)
        result = {
            "path": str(path.relative_to(ROOT)),
            "title": title,
            "type": fm.get("type", ""),
            "tags": fm.get("tags", []) if isinstance(fm.get("tags"), list) else [],
            "confidence": fm.get("confidence", ""),
            "updated_at": str(fm.get("updated_at", "")),
            "hits": len(hit_lines),
            "score": score,
            "excerpt": hit_lines[0].strip()[:200] if hit_lines else "",
        }
        ranked.append((priority, result))
    ranked.sort(key=lambda item: item[1]["path"])
    if patterns:
        # Stable sort: a newer updated_at breaks ties before the final path tie-break.
        ranked.sort(key=lambda item: item[1]["updated_at"], reverse=True)
    ranked.sort(key=lambda item: item[0])
    return [result for _, result in ranked[:limit]]


def render_pretty(results: list[dict]) -> str:
    if not results:
        return "(no matches)"
    lines = []
    for i, r in enumerate(results, 1):
        tags = ", ".join(r["tags"]) if r["tags"] else "-"
        conf = f"conf={r['confidence']}" if r["confidence"] != "" else ""
        meta = " ".join(filter(None, [f"[{r['type']}]" if r["type"] else "", conf, f"updated={r['updated_at']}" if r["updated_at"] else ""]))
        lines.append(f"{i}. {r['title']}")
        lines.append(f"   {r['path']}")
        lines.append(f"   {meta}  tags: {tags}")
        if r["excerpt"]:
            lines.append(f"   → {r['excerpt']}")
        lines.append("")
    return "\n".join(lines)


def render_tsv(results: list[dict]) -> str:
    out = ["path\ttitle\ttype\tconfidence\tupdated_at\thits\texcerpt"]
    for r in results:
        excerpt = r["excerpt"].replace("\t", " ").replace("\n", " ")
        out.append(f"{r['path']}\t{r['title']}\t{r['type']}\t{r['confidence']}\t{r['updated_at']}\t{r['hits']}\t{excerpt}")
    return "\n".join(out)


def render_json(results: list[dict]) -> str:
    return json.dumps(results, ensure_ascii=False, indent=2)


def main() -> int:
    ap = argparse.ArgumentParser(description="Wiki Retrieval Lite Phase 0 — rg + frontmatter search")
    ap.add_argument("query", help="検索語")
    ap.add_argument("--format", choices=["pretty", "tsv", "json"], default="pretty")
    ap.add_argument("--limit", type=int, default=10)
    args = ap.parse_args()

    results = search(args.query, args.limit)
    if args.format == "tsv":
        print(render_tsv(results))
    elif args.format == "json":
        print(render_json(results))
    else:
        print(render_pretty(results))
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
