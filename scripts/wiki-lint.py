#!/usr/bin/env python3
"""
Wiki Lint — Obsidian Wiki の運用規約 (50_meta/wiki-rules.md) を機械チェックする。

基本チェック (常に走る):
- frontmatter スキーマ（必須フィールド・型・enum 値）
- type と置き場所の整合
- concept の sources / confidence
- 命名規約（小文字英数+ハイフン）

追加チェック (フラグで有効化):
- --check-links            : [[wikilink]] 切れリンク検出
- --check-sources-exist    : concept の sources: で指定された 10_sources/ パス実在確認
- --check-orphan-sources   : どの concept からも参照されていない 10_sources/articles/ 列挙
- --check-bloated          : 行数 >= 500 の concept/project を肥大候補として列挙
- --check-all              : 上記4つ全部

使い方:
    python3 scripts/wiki-lint.py                       # 基本チェック、人間向け markdown
    python3 scripts/wiki-lint.py --format json         # 機械可読
    python3 scripts/wiki-lint.py --quiet               # 集計だけ表示
    python3 scripts/wiki-lint.py --check-links         # 切れリンクも追加で検出
    python3 scripts/wiki-lint.py --check-all           # 全部の拡張チェック

終了コード: 0 = エラー・判定保留なし、1 = エラーあり、2 = 判定保留のみ
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

from wiki_lint_frontmatter import UnverifiedYAML, read_document

try:
    import yaml
except ModuleNotFoundError as exc:
    if exc.name != "yaml":
        raise
    yaml = None

# WIKI_ROOT がなければ scripts/ の親を Wiki として使う。
ROOT = Path(os.environ.get("WIKI_ROOT") or Path(__file__).resolve().parent.parent)

# 走査対象外
EXCLUDE_DIRS = {
    ".git", ".obsidian", ".agents", ".claude", ".codex", ".cursor", ".claudian", ".sync-backups",
    "99_archive", "40_templates", "scripts", "_starter", "docs",
    "node_modules", "__pycache__", ".venv",
}

# type と必須配置の対応
TYPE_TO_DIR = {
    "source": "10_sources",
    "concept": "20_concepts",
    "project": "30_projects",
    "meta": "50_meta",
}

VALID_TYPES = set(TYPE_TO_DIR.keys()) | {"pointer", "journal", "decision"}  # 例外運用 type
# updated_by に書いてよい値。自分の環境の書き手に合わせて増やす
VALID_UPDATERS = {
    "claude-code", "codex", "cursor", "human",
    "wiki-ingest", "web-clipper", "bot",
}

# 慣習的に frontmatter 不要 / naming 例外のルートファイル
ROOT_CONVENTIONAL = {"INDEX.md", "README.md", "AGENTS.md", "CONTRIBUTING.md", "DESIGN.md"}

# フォルダの入口として意図的に大文字名を使うファイル。
# frontmatter は通常通り見るが、ファイル名ルールの警告だけ免除する。
CONVENTIONAL_NAMES_ANYWHERE = {"README.md", "INDEX.md"}
CONVENTIONAL_REL_PATHS: set[tuple[str, ...]] = set()

# 命名チェックを免除するディレクトリ（自動取り込み素材で日本語ファイル名が正常）
NAMING_RELAXED_DIRS = {("10_sources", "articles"), ("10_sources", "videos"),
                      ("10_sources", "news"), ("10_sources", "chats")}

NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9\-_.]*\.md$")
JOURNAL_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9\-_.]+\.md$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO_DATETIME_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}")


def parse_frontmatter(text: str):
    """先頭の YAML を読む。簡易読み取りで判定不能なら UnverifiedYAML。"""
    if not text.startswith("---"):
        return None, "frontmatter 不在"
    m = re.match(r"^---\s*\n(.*?)\n---\s*(\n|$)", text, re.DOTALL)
    if not m:
        return None, "frontmatter 区切りが閉じていない"
    if yaml is None:
        data = read_document(m.group(1))
    else:
        try:
            data = yaml.safe_load(m.group(1))
        except (yaml.YAMLError, ValueError, RecursionError) as e:
            return None, f"YAML parse error: {e}"
    if data is None:
        return {}, None
    if not isinstance(data, dict):
        return None, f"frontmatter は dict であるべき (got {type(data).__name__})"
    return data, None


def lint_file(path: Path, root: Path):
    """1ファイルを検査し、(level, code, message) のリストを返す。"""
    findings = []
    rel = path.relative_to(root)
    rel_parts = rel.parts

    # 命名規約
    name = path.name
    parent = rel_parts[0] if rel_parts else ""
    is_root_conventional = (len(rel_parts) == 1 and name in ROOT_CONVENTIONAL)
    is_conventional_name = (
        name in CONVENTIONAL_NAMES_ANYWHERE
        or rel_parts in CONVENTIONAL_REL_PATHS
    )
    naming_relaxed = (len(rel_parts) >= 2 and (rel_parts[0], rel_parts[1]) in NAMING_RELAXED_DIRS)

    if is_root_conventional or is_conventional_name or naming_relaxed:
        pass  # 命名チェック免除
    elif parent == "10_sources" and "journal" in rel_parts:
        if not JOURNAL_PATTERN.match(name) and name != "README.md":
            findings.append(("warn", "naming.journal",
                             f"journal は YYYY-MM-DD_<slug>.md 形式: {name}"))
    elif not NAME_PATTERN.match(name):
        if re.search(r"[^\x00-\x7F]", name):
            findings.append(("info", "naming.non-ascii", f"日本語ファイル名: {name}"))
        else:
            findings.append(("warn", "naming.invalid",
                             f"小文字英数+ハイフン以外: {name}"))

    # 読み込み
    try:
        text = path.read_text(encoding="utf-8")
    except Exception as e:
        findings.append(("error", "read.fail", f"読み込み失敗: {e}"))
        return findings

    try:
        fm, err = parse_frontmatter(text)
    except UnverifiedYAML as exc:
        findings.append(("pending", "frontmatter.unverified",
                         f"PyYAML なしでは判定保留: {exc}"))
        return findings
    # ルート慣習ファイル(README.md 等)は frontmatter 不要
    if is_root_conventional and (err == "frontmatter 不在" or not fm):
        return findings
    if err:
        findings.append(("error", "frontmatter.parse", err))
        return findings
    if not fm:
        findings.append(("error", "frontmatter.empty", "frontmatter が空"))
        return findings

    # type
    t = fm.get("type")
    if t is None:
        findings.append(("error", "frontmatter.missing.type", "type が未指定"))
    elif not isinstance(t, str) or t not in VALID_TYPES:
        findings.append(("error", "frontmatter.invalid.type",
                         f"type が不正: {t} (許可: {sorted(VALID_TYPES)})"))

    # tags
    tags = fm.get("tags")
    if tags is None:
        findings.append(("warn", "frontmatter.missing.tags", "tags が未指定"))
    elif not isinstance(tags, list):
        findings.append(("error", "frontmatter.invalid.tags",
                         f"tags は配列であるべき (got {type(tags).__name__})"))

    # updated_by
    ub = fm.get("updated_by")
    if ub is None:
        findings.append(("warn", "frontmatter.missing.updated_by", "updated_by 未指定"))
    elif not isinstance(ub, str) or ub not in VALID_UPDATERS:
        findings.append(("warn", "frontmatter.unknown.updated_by",
                         f"updated_by が enum 外: {ub}"))

    # updated_at — YYYY-MM-DD または ISO 8601 タイムスタンプを許容
    ua = fm.get("updated_at")
    if ua is None:
        findings.append(("warn", "frontmatter.missing.updated_at", "updated_at 未指定"))
    else:
        ua_str = ua.isoformat() if isinstance(ua, (date, datetime)) else str(ua)
        if DATE_PATTERN.match(ua_str):
            ua_date_str = ua_str
        elif ISO_DATETIME_PATTERN.match(ua_str):
            ua_date_str = ua_str[:10]
        else:
            findings.append(("error", "frontmatter.invalid.updated_at",
                             f"updated_at は YYYY-MM-DD: {ua_str}"))
            ua_date_str = None
        if ua_date_str:
            try:
                d = datetime.strptime(ua_date_str, "%Y-%m-%d").date()
                if d > date.today():
                    findings.append(("warn", "frontmatter.future.updated_at",
                                     f"未来日付: {ua_date_str}"))
            except ValueError:
                findings.append(("error", "frontmatter.invalid.updated_at",
                                 f"日付として解釈不能: {ua_date_str}"))

    # 配置整合
    if isinstance(t, str) and t in TYPE_TO_DIR:
        expected = TYPE_TO_DIR[t]
        in_inbox = parent == "00_inbox"
        in_expected = parent == expected
        is_meta_root = (t == "meta" and len(rel_parts) == 1 and name in ROOT_CONVENTIONAL)
        is_index_anywhere = (t == "meta" and name == "INDEX.md")  # 各ディレクトリのナビ
        if not (in_inbox or in_expected or is_meta_root or is_index_anywhere):
            findings.append(("error", "placement.mismatch",
                             f"type={t} は {expected}/ 配下に置くべき (現在: {rel_parts[0]})"))
    elif t == "decision":
        if rel_parts[:-1] != ("50_meta", "decisions"):
            findings.append(("error", "placement.decision",
                             "type=decision は 50_meta/decisions/ 直下に置く"))
    elif t == "journal":
        if not (parent == "10_sources" and "journal" in rel_parts):
            findings.append(("error", "placement.journal",
                             f"type=journal は 10_sources/journal/ 配下に置くべき"))

    # concept 固有
    if t == "concept":
        sources = fm.get("sources")
        if not sources:
            findings.append(("error", "concept.missing.sources",
                             "concept には sources が必要"))
        elif not isinstance(sources, list):
            findings.append(("error", "concept.invalid.sources",
                             f"sources は配列であるべき (got {type(sources).__name__})"))
        elif len(sources) == 1:
            findings.append(("warn", "concept.single.source",
                             "単一ソースだけの concept (wiki-rules.md §3 違反候補)"))

        c = fm.get("confidence")
        if c is None:
            findings.append(("warn", "concept.missing.confidence",
                             "concept には confidence が必要"))
        elif not isinstance(c, (int, float)):
            findings.append(("error", "concept.invalid.confidence",
                             f"confidence は数値: {c!r}"))
        elif not 0.0 <= c <= 1.0:
            findings.append(("error", "concept.range.confidence",
                             f"confidence は 0.0-1.0: {c}"))
        elif c < 0.5:
            findings.append(("warn", "concept.low.confidence",
                             f"confidence < 0.5: {c} (追加検証 or アーカイブ候補)"))

    return findings


def walk_wiki(root: Path):
    for path in root.rglob("*.md"):
        rel_parts = path.relative_to(root).parts
        if any(part in EXCLUDE_DIRS for part in rel_parts):
            continue
        yield path


# --- 拡張チェック ---

WIKILINK_PATTERN = re.compile(r"\[\[([^\]\|#]+)(?:#([^\]\|]*))?(?:\|[^\]]*)?\]\]")
# コードブロック除外用
CODE_BLOCK_PATTERN = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_PATTERN = re.compile(r"`[^`]*`")

# check-links / sources-exist のスコープ
LINK_CHECK_DIRS = {"20_concepts", "30_projects", "50_meta"}


def strip_code(text: str) -> str:
    """コードブロック・インラインコードを除去（wikilink誤検出を避ける）"""
    text = CODE_BLOCK_PATTERN.sub("", text)
    text = INLINE_CODE_PATTERN.sub("", text)
    return text


def build_stem_index(root: Path) -> dict:
    """Vault 内の全 *.md のステム名 → 実パスのインデックスを作る。
    Obsidian wikilink は名前解決ベースなので、ステムが一意な限り `[[name]]` で引ける。
    """
    index = {}
    for p in root.rglob("*.md"):
        rel_parts = p.relative_to(root).parts
        if any(part in EXCLUDE_DIRS for part in rel_parts):
            continue
        stem = p.stem
        index.setdefault(stem.lower(), []).append(p)
    return index


def resolve_wikilink(target: str, root: Path, stem_index: dict) -> Path | None:
    """[[...]] の中身を実パスに解決。失敗したら None。"""
    # テーブル内 [[note\|alias]] で `\|` が `\` + `|` として捕捉される対策
    target = target.strip().rstrip("/").rstrip("\\")
    if not target:
        return None
    # 1. パス指定（/ を含む）→ そのまま実在確認
    if "/" in target:
        candidate = root / (target + ".md") if not target.endswith(".md") else root / target
        if candidate.exists():
            return candidate
        # ../../ プレフィックスを総当たり
        cleaned = target.lstrip("./")
        c2 = root / (cleaned + ".md") if not cleaned.endswith(".md") else root / cleaned
        if c2.exists():
            return c2
        # 最後の要素だけで stem 検索
        stem = target.split("/")[-1].removesuffix(".md").lower()
        for hit in stem_index.get(stem, []):
            return hit
        return None
    # 2. ステム名指定（Obsidian の名前解決）
    stem = target.removesuffix(".md").lower()
    hits = stem_index.get(stem)
    if hits:
        return hits[0]  # 衝突は別途警告ポイント（今回は first hit）
    return None


def check_links(root: Path) -> list:
    """[[wikilink]] の参照先がVault内に実在するか確認。スコープ: LINK_CHECK_DIRS + ルート慣習ファイル"""
    findings = []
    stem_index = build_stem_index(root)
    for path in walk_wiki(root):
        rel_parts = path.relative_to(root).parts
        if rel_parts[0] not in LINK_CHECK_DIRS and not (len(rel_parts) == 1 and path.name in ROOT_CONVENTIONAL):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        text = strip_code(text)
        rel = path.relative_to(root).as_posix()
        for m in WIKILINK_PATTERN.finditer(text):
            target = m.group(1)
            anchor = m.group(2)
            # 一般的なメディア拡張子は除外（埋め込み画像など）
            if re.search(r"\.(png|jpg|jpeg|gif|svg|pdf|mp4|webp|canvas|html)$", target, re.IGNORECASE):
                continue
            resolved = resolve_wikilink(target, root, stem_index)
            if resolved is None and anchor:
                # ファイル名に `#1` 等が含まれるケースを救済（# を anchor と誤検出した分の戻し）
                resolved = resolve_wikilink(f"{target}#{anchor}", root, stem_index)
            if resolved is None:
                findings.append((rel, "warn", "links.broken", f"切れリンク: [[{target}]]"))
    return findings


def check_sources_exist(root: Path) -> list:
    """concept の sources: で指定された 10_sources/ パスが実在するか"""
    findings = []
    stem_index = build_stem_index(root)
    for path in (root / "20_concepts").rglob("*.md"):
        rel_parts = path.relative_to(root).parts
        if any(part in EXCLUDE_DIRS for part in rel_parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        try:
            fm, err = parse_frontmatter(text)
        except UnverifiedYAML:
            continue  # 基本チェックで同じファイルの判定保留を報告済み
        if err or not fm:
            continue
        sources = fm.get("sources")
        if not isinstance(sources, list):
            continue
        rel = path.relative_to(root).as_posix()
        for src in sources:
            if not isinstance(src, str):
                continue
            m = re.match(r"\[\[([^\]\|#]+)\]\]", src.strip())
            if not m:
                continue
            target = m.group(1)
            if resolve_wikilink(target, root, stem_index) is None:
                findings.append((rel, "warn", "sources.missing", f"sources の参照先不在: [[{target}]]"))
    return findings


def check_orphan_sources(root: Path) -> list:
    """どの concept からも参照されていない 10_sources/articles/*.md を列挙"""
    findings = []
    # 全 concept の sources: を集める
    referenced = set()
    unverified_concepts = 0
    for path in (root / "20_concepts").rglob("*.md"):
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        try:
            fm, err = parse_frontmatter(text)
        except UnverifiedYAML:
            unverified_concepts += 1
            continue
        if err or not fm:
            continue
        sources = fm.get("sources", [])
        if not isinstance(sources, list):
            continue
        for src in sources:
            if not isinstance(src, str):
                continue
            m = re.match(r"\[\[([^\]\|#]+)\]\]", src.strip())
            if m:
                target = m.group(1).strip().rstrip("/")
                # ステム名で索引
                stem = target.split("/")[-1].removesuffix(".md").lower()
                referenced.add(stem)
    # 10_sources/articles/ を全件チェック
    articles_dir = root / "10_sources" / "articles"
    if not articles_dir.exists():
        return findings
    if unverified_concepts:
        return [(articles_dir.relative_to(root).as_posix(), "pending", "orphan.unverified",
                 f"参照元の判定保留が {unverified_concepts} 件あり、未参照は確定できない")]
    for path in articles_dir.glob("*.md"):
        stem = path.stem.lower()
        if stem not in referenced:
            rel = path.relative_to(root).as_posix()
            findings.append((rel, "info", "orphan.source",
                             "どの concept からも sources として参照されていない"))
    return findings


def check_bloated(root: Path, threshold: int = 500) -> list:
    """行数が threshold 以上の concept/project を肥大候補として列挙"""
    findings = []
    for top in ["20_concepts", "30_projects"]:
        for path in (root / top).rglob("*.md"):
            rel_parts = path.relative_to(root).parts
            if any(part in EXCLUDE_DIRS for part in rel_parts):
                continue
            try:
                lines = path.read_text(encoding="utf-8").count("\n") + 1
            except Exception:
                continue
            if lines >= threshold:
                rel = path.relative_to(root).as_posix()
                findings.append((rel, "info", "bloated.note",
                                 f"行数 {lines} 行 (閾値 {threshold}): 分割/サマライズ候補"))
    return findings


def render_markdown(results, root):
    """results: list of (rel_path, level, code, message)"""
    counts = {"error": 0, "warn": 0, "info": 0, "pending": 0}
    by_file = {}
    for rel, level, code, msg in results:
        counts[level] = counts.get(level, 0) + 1
        by_file.setdefault(rel, []).append((level, code, msg))

    lines = []
    lines.append("# Wiki Lint レポート")
    lines.append("")
    lines.append(f"- 生成: {datetime.now().isoformat(timespec='seconds')}")
    lines.append(f"- ルート: `{root}`")
    lines.append(f"- 結果: error={counts['error']} / warn={counts['warn']} / info={counts['info']}")
    if counts["pending"]:
        lines.append(f"- 判定保留: {counts['pending']} 件")
    lines.append("")
    if not by_file:
        lines.append("✅ 違反なし。")
        return "\n".join(lines)

    order = {"error": 0, "warn": 1, "info": 2, "pending": 3}
    sorted_files = sorted(
        by_file.items(),
        key=lambda kv: (-len(kv[1]), kv[0])
    )

    for rel, items in sorted_files:
        items_sorted = sorted(items, key=lambda x: order.get(x[0], 9))
        lines.append(f"## `{rel}`")
        lines.append("")
        for level, code, msg in items_sorted:
            badge = {"error": "🔴", "warn": "🟡", "info": "🔵", "pending": "⚪"}[level]
            lines.append(f"- {badge} **{level}** `{code}`: {msg}")
        lines.append("")

    # 集計（コード別）
    lines.append("## 集計（コード別）")
    lines.append("")
    code_counts = {}
    for _, level, code, _ in results:
        code_counts.setdefault(code, {"error": 0, "warn": 0, "info": 0, "pending": 0})
        code_counts[code][level] += 1
    for code in sorted(code_counts.keys()):
        c = code_counts[code]
        if c["pending"]:
            lines.append(f"- `{code}`: 判定保留 {c['pending']} 件")
        else:
            total = sum(c.values())
            lines.append(f"- `{code}`: {total} 件 (error={c['error']}, warn={c['warn']}, info={c['info']})")
    lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Obsidian Wiki lint")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--quiet", action="store_true",
                        help="出力を抑制し、終了コードだけで結果を返す")
    parser.add_argument("--check-links", action="store_true",
                        help="[[wikilink]] 切れリンク検出を追加実行")
    parser.add_argument("--check-sources-exist", action="store_true",
                        help="concept の sources: 参照先実在確認を追加実行")
    parser.add_argument("--check-orphan-sources", action="store_true",
                        help="どの concept からも参照されていない 10_sources/articles/ を列挙")
    parser.add_argument("--check-bloated", action="store_true",
                        help="行数 >= 500 の肥大ノート候補を列挙")
    parser.add_argument("--bloat-threshold", type=int, default=500,
                        help="肥大判定の行数閾値 (default: 500)")
    parser.add_argument("--check-all", action="store_true",
                        help="拡張チェックを全て有効化")
    args = parser.parse_args()

    if args.check_all:
        args.check_links = True
        args.check_sources_exist = True
        args.check_orphan_sources = True
        args.check_bloated = True

    results = []
    for path in walk_wiki(args.root):
        rel = path.relative_to(args.root).as_posix()
        for level, code, msg in lint_file(path, args.root):
            results.append((rel, level, code, msg))

    if args.check_links:
        results.extend(check_links(args.root))
    if args.check_sources_exist:
        results.extend(check_sources_exist(args.root))
    if args.check_orphan_sources:
        results.extend(check_orphan_sources(args.root))
    if args.check_bloated:
        results.extend(check_bloated(args.root, args.bloat_threshold))

    error_count = sum(1 for _, lv, _, _ in results if lv == "error")
    pending_count = sum(1 for _, lv, _, _ in results if lv == "pending")

    if args.quiet:
        pending = f" pending={pending_count}" if pending_count else ""
        print(f"errors={error_count} total={len(results) - pending_count}{pending}", file=sys.stderr)
    elif args.format == "json":
        out = {
            "root": str(args.root),
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "summary": {
                "error": sum(1 for _, lv, _, _ in results if lv == "error"),
                "warn": sum(1 for _, lv, _, _ in results if lv == "warn"),
                "info": sum(1 for _, lv, _, _ in results if lv == "info"),
            },
            "findings": [
                {"path": rel, "level": lv, "code": code, "message": msg}
                for rel, lv, code, msg in results
            ],
        }
        if pending_count:
            out["summary"]["pending"] = pending_count
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(results, args.root))

    sys.exit(1 if error_count else 2 if pending_count else 0)


if __name__ == "__main__":
    main()
