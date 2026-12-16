#!/usr/bin/env bash
# check-clean.sh — このテンプレートに個人情報・秘密・ローカルパスが混ざっていないか機械検査する
#
#   bash _starter/bin/check-clean.sh [--words FILE]
#
#   --words FILE : 追加で検査する語のリスト（1行1語、大文字小文字無視）。
#                 自分の名前・bot の愛称・自宅のホスト名など、公開したくない語を
#                 リポジトリの外（例: ~/.config/llm-wiki-starter/personal-words.txt）に置いて渡す。
#                 引数省略時はそのパスに存在すれば自動で読む。
#   終了コード: 0 = クリーン、1 = 検出あり
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORDS="${HOME:-}/.config/llm-wiki-starter/personal-words.txt"

case "${1:-}" in
  "") ;;
  --words)
    [ "$#" -eq 2 ] || { echo "使い方: $0 [--words FILE]" >&2; exit 2; }
    WORDS="$2"
    ;;
  -h|--help)
    echo "使い方: $0 [--words FILE]"
    exit 0
    ;;
  *)
    echo "未知の引数です: $1" >&2
    exit 2
    ;;
esac

cd "$REPO"

# NUL区切りにして、空白・タブ・改行を含むファイル名でも崩れないようにする。
list_files() {
  if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    git ls-files --cached --others --exclude-standard -z
  else
    find . -type f -not -path './.git/*' -print0
  fi
}

should_scan() {
  case "$1" in
    LICENSE|_starter/bin/check-clean.sh|*/__pycache__/*) return 1 ;;
    *) return 0 ;;
  esac
}

TOTAL=0

report_line() {
  local file="$1" match="$2" line_no
  line_no="${match%%:*}"
  printf '  %s:%s（内容は非表示）\n' "$file" "$line_no"
  TOTAL=$((TOTAL + 1))
}

scan_regex() {
  local pattern="$1" mode="${2:-normal}" raw file match content scrubbed
  while IFS= read -r -d '' raw; do
    file="${raw#./}"
    should_scan "$file" || continue
    while IFS= read -r match; do
      [ -n "$match" ] || continue
      if [ "$mode" = "email" ]; then
        content="${match#*:}"
        scrubbed="$(printf '%s\n' "$content" | sed -E 's/[A-Za-z0-9._%+-]+@((anthropic|openai|cursor)\.)?noreply\.[A-Za-z]{2,}//g; s/noreply@(anthropic|openai|cursor)\.com//g')"
        printf '%s\n' "$scrubbed" | grep -Eq '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' || continue
      fi
      report_line "$file" "$match"
    done < <(grep -I -nE -- "$pattern" "$file" 2>/dev/null || true)
  done < <(list_files)
}

scan_fixed_word() {
  local word="$1" raw file match
  while IFS= read -r -d '' raw; do
    file="${raw#./}"
    should_scan "$file" || continue
    while IFS= read -r match; do
      [ -n "$match" ] || continue
      report_line "$file" "$match"
    done < <(grep -I -niF -- "$word" "$file" 2>/dev/null || true)
  done < <(list_files)
}

echo "== 1. ローカルパス =="
scan_regex '(/Users/[A-Za-z0-9_.-]+/|/home/[A-Za-z0-9_.-]+/|[A-Z]:\\\\Users\\\\)'

echo "== 2. 秘密らしき文字列 =="
scan_regex 'ntn_[A-Za-z0-9]{20,}|secret_[A-Za-z0-9]{40,}|sk-(ant|proj)-[A-Za-z0-9_-]{20,}|sk-[A-Za-z0-9]{32,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,}|xox[baprs]-[A-Za-z0-9-]{15,}|AIza[0-9A-Za-z_-]{30,}|BEGIN [A-Z ]*PRIVATE KEY|"access_token"|Bearer [A-Za-z0-9._-]{20,}'

echo "== 3. メールアドレス（noreply の署名用は除外） =="
scan_regex '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' email

echo "== 4. 32桁 hex（Notion の DB / page ID らしきもの） =="
scan_regex '(^|[^0-9a-f])[0-9a-f]{32}([^0-9a-f]|$)'

echo "== 5. 個人語リスト =="
if [ -n "$WORDS" ] && [ -f "$WORDS" ]; then
  while IFS= read -r word || [ -n "$word" ]; do
    [ -n "$word" ] || continue
    case "$word" in \#*) continue ;; esac
    scan_fixed_word "$word"
  done < "$WORDS"
else
  echo "  （語リスト無し: $WORDS を作ると自分の名前や bot 名も検査できます）"
fi

echo
if [ "$TOTAL" -gt 0 ]; then
  echo "⚠️  検出 $TOTAL 件。内容を公開せず、該当ファイルを手元で確認してください。"
  exit 1
fi

echo "✅ 既知の個人情報・秘密・ローカルパスのパターンは未検出（完全な保証ではありません）"
