#!/usr/bin/env python3
"""
wiki-search — Wiki Retrieval Lite Phase 0

LLM agent (Claude Code / Codex / Cursor) が「次に読むべきノート」を1秒以内に掴むための薄い検索層。
依存: ripgrep (rg)。PyYAML は任意。

仕様:
- 入力: 検索語（複数語は空白区切りで、全語一致の次に、1語欠けたノートを並べる）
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
import math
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


def run_ripgrep(args: list[str], paths: list[Path]) -> str:
    existing_paths = [str(path) for path in paths if path.exists()]
    if not existing_paths:
        return ""
    cmd = ["rg", "-i", *args, *existing_paths]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    except FileNotFoundError:
        print(
            "ERROR: ripgrep (rg) not found.\n"
            "  macOS (Homebrew): brew install ripgrep\n"
            "  Debian/Ubuntu: sudo apt install ripgrep\n"
            "  Fedora: sudo dnf install ripgrep\n"
            "  Windows (PowerShell): winget install BurntSushi.ripgrep.MSVC\n"
            "  https://github.com/BurntSushi/ripgrep#installation",
            file=sys.stderr,
        )
        sys.exit(1)
    except subprocess.TimeoutExpired:
        print("ERROR: ripgrep timeout (10s)", file=sys.stderr)
        sys.exit(1)
    return out.stdout


def find_hit_lines(query: str, paths: list[Path]) -> dict[Path, list[tuple[int, str]]]:
    output = run_ripgrep(["--json", "--no-heading", "--max-count", "3", "-e", query], paths)
    hits = defaultdict(list)
    for line in output.splitlines():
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


def multiword_scores(
    candidates: dict[Path, str], words: list[str], limit: int
) -> tuple[list[float], dict[Path, tuple[list[str], float]], list[str]]:
    """Compute BM25-style weights from the union of documents matching any term."""
    document_frequency = [0] * len(words)
    total_length = 0
    eligible = {}
    for path, text in candidates.items():
        lowered = text.lower()
        counts = [lowered.count(word) for word in words]
        missing = [word for word, count in zip(words, counts) if not count]
        for index, count in enumerate(counts):
            document_frequency[index] += bool(count)
        total_length += len(text)
        if len(missing) <= 1 and len(missing) < len(words):
            eligible[path] = (missing, counts)

    total = len(candidates)
    weights = [math.log1p((total - df + 0.5) / (df + 0.5)) for df in document_frequency]
    absent = [word for word, frequency in zip(words, document_frequency) if not frequency]
    if not eligible:
        return weights, {}, absent

    average_length = total_length / total
    full_count = sum(not missing for missing, _ in eligible.values())
    result = {}
    for path, (missing, counts) in eligible.items():
        # Omit work on partial matches when the requested page is already full.
        if missing and 0 <= limit <= full_count:
            continue
        # Discount repetition and boost focused short notes. Cap the length
        # adjustment so that a long reference can still rank on its evidence.
        length_ratio = min(len(candidates[path]) / average_length, 1.0)
        normalization = 1.2 * (0.25 + 0.75 * length_ratio)
        score = sum(
            weight * count * 2.2 / (count + normalization)
            for weight, count in zip(weights, counts)
        )
        result[path] = (missing, score)
    return weights, result, absent


def multiword_excerpt(text: str, words: list[str], matched_count: int) -> tuple[int, str, int]:
    hits = best_count = together = 0
    excerpt = ""
    for line in text.splitlines():
        lowered = line.lower()
        count = sum(word in lowered for word in words)
        hits += bool(count)
        together += count >= 2
        if count > best_count:
            best_count = count
            excerpt = line
        if hits >= 3 and best_count == matched_count and (together >= 3 or matched_count == 1):
            break
    return min(hits, 3), excerpt, min(together, 3)


def search(query: str, limit: int) -> list[dict]:
    terms = query.split()
    multiword = len(terms) > 1
    spelling = {}
    for term in terms:
        spelling.setdefault(term.lower(), term)
    words = list(spelling)
    paths = SCOPE_DIRS + SCOPE_FILES
    hits = {}
    if multiword:
        args = ["--files-with-matches", "--null", "--fixed-strings"]
        for word in words:
            args.extend(["-e", word])
        candidate_paths = (Path(name) for name in run_ripgrep(args, paths).split("\0") if name)
    else:
        hits = find_hit_lines(query, paths)
        candidate_paths = iter(hits)

    candidates = {}
    for path in candidate_paths:
        if EXCLUDE_DIRS.intersection(path.parts):
            continue
        try:
            candidates[path] = path.read_text()
        except (OSError, UnicodeError):
            continue

    weights, ranking, absent = multiword_scores(candidates, words, limit) if multiword else ([], {}, [])
    ranked = []
    ranked_paths = ranking if multiword else candidates
    for path in ranked_paths:
        text = candidates[path]
        fm = parse_frontmatter(text)
        title = get_title(path, text)
        missing = []
        if multiword:
            missing, relevance = ranking[path]
            metadata_title = fm.get("title", "")
            titles = [title.lower()]
            if isinstance(metadata_title, str):
                titles.append(metadata_title.lower())
            title_hits = sum(any(word in value for value in titles) for word in words)
            title_score = max(
                sum(weight for word, weight in zip(words, weights) if word in value)
                / (1 + len(value) / 60)
                for value in titles
            )
            hit_count, excerpt, together = multiword_excerpt(text, words, len(words) - len(missing))
            if not title_hits:
                # Repeated co-occurrence in the text supports a connection
                # when the main heading does not describe the query.
                relevance *= 1 + 0.1 * max(0, together - 1)
            priority = (len(missing), -title_hits, -(relevance + title_score))
            score = hit_count
        else:
            hit_count = len(hits[path])
            excerpt = hits[path][0][1]
            score = hit_count + title_match_bonus(query, title)
            priority = (-score,)
        excerpt = excerpt.strip()[:200]
        if missing:
            excerpt = f"[欠けた語: {spelling[missing[0]]}] {excerpt}"
        result = {
            "path": str(path.relative_to(ROOT)),
            "title": title,
            "type": fm.get("type", ""),
            "tags": fm.get("tags", []) if isinstance(fm.get("tags"), list) else [],
            "confidence": fm.get("confidence", ""),
            "updated_at": str(fm.get("updated_at", "")),
            "hits": hit_count,
            "score": score,
            "excerpt": excerpt,
        }
        ranked.append((priority, result))
    ranked.sort(key=lambda item: item[1]["path"])
    if multiword:
        # Stable sort: a newer updated_at breaks ties before the final path tie-break.
        ranked.sort(key=lambda item: item[1]["updated_at"], reverse=True)
    ranked.sort(key=lambda item: item[0])
    results = [result for _, result in ranked[:limit]]
    if multiword and results and all(missing for missing, _ in ranking.values()):
        message = "全部の語を含むノートはありません。以下は1語欠けた候補です"
        if absent:
            message += "（検索対象のどのノートにも無い語: " + "、".join(spelling[word] for word in absent) + "）"
        print(message, file=sys.stderr)
    return results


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
