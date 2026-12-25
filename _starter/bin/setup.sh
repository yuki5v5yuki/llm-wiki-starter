#!/usr/bin/env bash
# setup.sh — この Vault を相手の環境に合わせて初期化する（SETUP-AGENT.md Step 2 の実体）
#
# Codex のスキルは Vault 内の .agents/skills/ に同梱済み。
# ~/.codex/AGENTS.md への案内追加は --codex-global を明示した時だけ行う。
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STARTER="$REPO/_starter"
VAULT="$REPO"
OWNER="${USER:-owner}"
AGENTS=""
DRY=0
SKIP_HARNESS=0
CODEX_GLOBAL=0
UNINSTALL_CODEX_GLOBAL=0
OUTPUT_LANG=ja
AUTO_COMMIT=unset
NORMALIZED_AGENTS=()
CODEX_SKILL_NAMES=(wiki-ingest compile-wiki wiki-pipeline wiki-journal)

usage() {
  cat <<'EOF'
使い方:
  bash _starter/bin/setup.sh --vault /abs/path --owner NAME --agents codex,claude-code [options]

options:
  --dry-run                    変更内容だけを表示する
  --skip-harness               エージェント用ファイルを配置しない
  --lang ja|en                 次の手順を表示する言語（既定: ja）
  --auto-commit on|off         初回コミットの案内のみ変更する。Git は操作しない
  --codex-global               この Vault への案内を Codex の全プロジェクトへ追加する（明示 opt-in）
  --uninstall-codex-global     この Vault が追加した Codex のグローバル設定を安全に外す
  -h, --help                   このヘルプを表示する

Codex は既定で <VAULT>/.agents/skills/ を使う。通常は --codex-global 不要。
EOF
}

say() { printf '%s\n' "$*"; }
die() { say "エラー: $*" >&2; exit 2; }
need_value() { [ "$#" -ge 2 ] || die "$1 には値が必要です"; }
run() { if [ "$DRY" = 1 ]; then say "  [dry-run] $*"; else "$@"; fi; }

while [ "$#" -gt 0 ]; do
  case "$1" in
    --vault) need_value "$@"; VAULT="$2"; shift 2;;
    --owner) need_value "$@"; OWNER="$2"; shift 2;;
    --agents) need_value "$@"; AGENTS="$2"; shift 2;;
    --lang) need_value "$@"; OUTPUT_LANG="$2"; shift 2;;
    --auto-commit) need_value "$@"; AUTO_COMMIT="$2"; shift 2;;
    --dry-run) DRY=1; shift;;
    --skip-harness) SKIP_HARNESS=1; shift;;
    --codex-global) CODEX_GLOBAL=1; shift;;
    --uninstall-codex-global) UNINSTALL_CODEX_GLOBAL=1; shift;;
    -h|--help) usage; exit 0;;
    *) die "未知の引数です: $1";;
  esac
done

# --- 入力を検証してから、初めて書き込みを行う ---
case "$OUTPUT_LANG" in ja|en) ;; *) die "--lang: expected ja or en";; esac
case "$AUTO_COMMIT" in on|off|unset) ;; *) die "--auto-commit: expected on or off";; esac
[ -d "$VAULT" ] || die "Vault が見つかりません: $VAULT"
VAULT="$(cd "$VAULT" && pwd -P)"
[ -f "$VAULT/AGENTS.md" ] || die "Vault 直下に AGENTS.md がありません: $VAULT"
[ -n "$OWNER" ] || die "--owner は空にできません"
case "$VAULT$OWNER" in
  *$'\n'*|*$'\r'*) die "Vault パスと owner に改行は使えません";;
esac
command -v perl >/dev/null 2>&1 || die "perl が必要です"

HAS_CODEX=0
HAS_CLAUDE=0
if [ -n "$AGENTS" ]; then
  IFS=',' read -r -a RAW_AGENTS <<< "$AGENTS"
  for agent in "${RAW_AGENTS[@]}"; do
    agent="$(printf '%s' "$agent" | tr -d '[:space:]')"
    case "$agent" in
      claude-code|claude) NORMALIZED_AGENTS+=("claude-code"); HAS_CLAUDE=1;;
      codex) NORMALIZED_AGENTS+=("codex"); HAS_CODEX=1;;
      cursor) NORMALIZED_AGENTS+=("cursor");;
      none|"") ;;
      *) die "未知のエージェントです: $agent（claude-code / codex / cursor）";;
    esac
  done
fi

[ "$CODEX_GLOBAL" = 0 ] || [ "$SKIP_HARNESS" = 0 ] || die "--codex-global と --skip-harness は同時に使えません"
[ "$CODEX_GLOBAL" = 0 ] || [ "$HAS_CODEX" = 1 ] || die "--codex-global には --agents codex が必要です"
[ "$UNINSTALL_CODEX_GLOBAL" = 0 ] || [ "$CODEX_GLOBAL" = 0 ] || die "--codex-global と --uninstall-codex-global は同時に使えません"
if [ "$HAS_CODEX" = 1 ] && [ "$SKIP_HARNESS" = 0 ]; then
  for skill_name in "${CODEX_SKILL_NAMES[@]}"; do
    skill_dir="$VAULT/.agents/skills/$skill_name"
    [ -f "$skill_dir/SKILL.md" ] \
      || die "Codex スキルが不足しています。何も変更せず確認してください: $skill_dir/SKILL.md"
    [ -f "$skill_dir/agents/openai.yaml" ] \
      || die "Codex スキルの表示設定が不足しています。何も変更せず確認してください: $skill_dir/agents/openai.yaml"
    grep -Eq '^[[:space:]]*allow_implicit_invocation:[[:space:]]*false[[:space:]]*$' "$skill_dir/agents/openai.yaml" \
      || die "Codex スキルが明示起動に固定されていません。何も変更せず確認してください: $skill_dir/agents/openai.yaml"
  done
fi

# --- プレースホルダを出力時に置換する ---
render() {  # render <file>
  VAULT_PATH_V="$VAULT" OWNER_V="$OWNER" perl -pe \
    's/\{\{VAULT_PATH\}\}/$ENV{VAULT_PATH_V}/g; s/\{\{OWNER\}\}/$ENV{OWNER_V}/g' "$1"
}

subst() {  # subst <file>
  local file="$1"
  if grep -q '{{VAULT_PATH}}\|{{OWNER}}' "$file" 2>/dev/null; then
    if [ "$DRY" = 1 ]; then
      say "  [dry-run] 置換: $file"
    else
      VAULT_PATH_V="$VAULT" OWNER_V="$OWNER" perl -pi -e \
        's/\{\{VAULT_PATH\}\}/$ENV{VAULT_PATH_V}/g; s/\{\{OWNER\}\}/$ENV{OWNER_V}/g' "$file"
      say "  置換: $file"
    fi
  fi
}

# --- ディレクトリを「既存はスキップ」でコピー＋置換 ---
copy_tree() {  # copy_tree <src_dir> <dst_dir>
  local src="$1" dst="$2" file
  if [ -e "$dst" ]; then say "  スキップ（既存）: $dst"; return; fi
  if [ "$DRY" = 1 ]; then say "  [dry-run] コピー: $src → $dst"; return; fi
  mkdir -p "$(dirname "$dst")"
  cp -R "$src" "$dst"
  while IFS= read -r -d '' file; do subst "$file"; done \
    < <(find "$dst" -type f \( -name '*.md' -o -name '*.toml' -o -name '*.yaml' -o -name '*.sh' \) -print0)
  say "  コピー: $dst"
}

backup_file() {  # backup_file <file> <backup_root>
  local file="$1" backup_root="$2" stamp backup
  [ ! -L "$file" ] || die "シンボリックリンクは自動変更しません。リンク先へ手で統合してください: $file"
  [ -f "$file" ] || return 0
  stamp="$(date '+%Y%m%d-%H%M%S')-$$"
  backup="$backup_root/$stamp-$(basename "$file")"
  mkdir -p "$backup_root"
  cp -p "$file" "$backup"
  say "  バックアップ: $backup"
}

refuse_symlink() {  # refuse_symlink <target_file>
  [ ! -L "$1" ] || die "シンボリックリンクは自動変更しません。リンク先へ手で統合してください: $1"
}

validate_snippet() {  # validate_snippet <snippet_file>
  local snippet="$1" begin_count end_count
  [ -f "$snippet" ] && [ ! -L "$snippet" ] \
    || die "入口スニペットが通常ファイルではありません。何も変更せず確認してください: $snippet"
  begin_count="$(grep -cF '<!-- llm-wiki-starter:begin -->' "$snippet" || true)"
  end_count="$(grep -cF '<!-- llm-wiki-starter:end -->' "$snippet" || true)"
  [ "$begin_count" = 1 ] && [ "$end_count" = 1 ] \
    || die "入口スニペットのマーカーが壊れています。何も変更せず確認してください: $snippet"
  grep -Fq '{{VAULT_PATH}}' "$snippet" \
    || die "入口スニペットにVaultパスの置換位置がありません。何も変更せず確認してください: $snippet"
}

# 断片だけを置換してから、原子的に入口ファイルへ追加する。
# 既存ファイル全体には subst をかけない。
append_snippet() {  # append_snippet <snippet_file> <target_file> <backup_root> [owner_marker]
  local snippet="$1" target="$2" backup_root="$3" owner_marker="${4:-}" begin_count end_count tmp target_existed created_marker
  refuse_symlink "$target"
  target_existed=0
  [ -e "$target" ] && target_existed=1
  created_marker="$backup_root/.created-$(basename "$target")"
  begin_count=0
  end_count=0
  if [ -f "$target" ]; then
    begin_count="$(grep -cF '<!-- llm-wiki-starter:begin -->' "$target" || true)"
    end_count="$(grep -cF '<!-- llm-wiki-starter:end -->' "$target" || true)"
  fi
  if [ "$begin_count" -gt 0 ] || [ "$end_count" -gt 0 ]; then
    [ "$begin_count" = 1 ] && [ "$end_count" = 1 ] \
      || die "マーカーが壊れています。手で確認してください: $target"
    if [ -n "$owner_marker" ] && ! grep -Fq -- "$owner_marker" "$target"; then
      die "別の Vault または旧版のブロックがあります。上書きせず手で確認してください: $target"
    fi
    say "  スキップ（マーカーあり）: $target"
    return
  fi
  if [ "$DRY" = 1 ]; then say "  [dry-run] 追記: $snippet → $target"; return; fi
  mkdir -p "$(dirname "$target")"
  backup_file "$target" "$backup_root"
  tmp="$(mktemp "$target.tmp.XXXXXX")"
  if [ -f "$target" ]; then cp -p "$target" "$tmp"; else : > "$tmp"; fi
  if [ -s "$tmp" ]; then printf '\n' >> "$tmp"; fi
  render "$snippet" >> "$tmp"
  printf '\n' >> "$tmp"
  mv "$tmp" "$target"
  if [ "$target_existed" = 0 ]; then
    mkdir -p "$backup_root"
    : > "$created_marker"
  fi
  say "  追記: $target"
}

remove_managed_block() {  # remove_managed_block <target_file> <backup_root> <owner_marker>
  local target="$1" backup_root="$2" owner_marker="$3" begin_count end_count tmp created_marker
  refuse_symlink "$target"
  created_marker="$backup_root/.created-$(basename "$target")"
  if [ ! -f "$target" ]; then say "  対象なし: $target"; return; fi
  begin_count="$(grep -cF '<!-- llm-wiki-starter:begin -->' "$target" || true)"
  end_count="$(grep -cF '<!-- llm-wiki-starter:end -->' "$target" || true)"
  if [ "$begin_count" = 0 ] && [ "$end_count" = 0 ]; then say "  マーカーなし（変更しません）: $target"; return; fi
  [ "$begin_count" = 1 ] && [ "$end_count" = 1 ] \
    || die "マーカーが壊れています。自動削除しません: $target"
  if ! grep -Fq -- "$owner_marker" "$target"; then
    say "  別 Vault または旧版のブロック（安全のため変更しません）: $target"
    return
  fi
  if [ "$DRY" = 1 ]; then say "  [dry-run] マーカー区間を削除: $target"; return; fi
  backup_file "$target" "$backup_root"
  tmp="$(mktemp "$target.tmp.XXXXXX")"
  cp -p "$target" "$tmp"
  awk '
    /^<!-- llm-wiki-starter:begin -->$/ { inside=1; next }
    /^<!-- llm-wiki-starter:end -->$/ && inside { inside=0; next }
    !inside { print }
    END { if (inside) exit 42 }
  ' "$target" > "$tmp" || { rm -f "$tmp"; die "マーカー区間を削除できませんでした: $target"; }
  mv "$tmp" "$target"
  if [ -f "$created_marker" ] && ! grep -q '[^[:space:]]' "$target"; then
    rm -f "$target" "$created_marker"
    say "  削除: この連携で作成した空の $target"
  else
    say "  削除: $target の llm-wiki-starter 区間"
  fi
}

codex_paths() {
  : "${HOME:?HOME が設定されていません}"
  CODEX_CONFIG_HOME="${CODEX_HOME:-$HOME/.codex}"
  CODEX_BACKUPS="$CODEX_CONFIG_HOME/.llm-wiki-starter-backups"
}

validate_codex_global_state() {
  local target="$CODEX_CONFIG_HOME/AGENTS.md" owner_marker begin_count end_count
  owner_marker="<!-- llm-wiki-starter:vault=$VAULT -->"
  refuse_symlink "$target"
  if [ -f "$target" ]; then
    begin_count="$(grep -cF '<!-- llm-wiki-starter:begin -->' "$target" || true)"
    end_count="$(grep -cF '<!-- llm-wiki-starter:end -->' "$target" || true)"
    if [ "$begin_count" -gt 0 ] || [ "$end_count" -gt 0 ]; then
      [ "$begin_count" = 1 ] && [ "$end_count" = 1 ] \
        || die "マーカーが壊れています。何も変更せず手で確認してください: $target"
      grep -Fq -- "$owner_marker" "$target" \
        || die "別の Vault または旧版のブロックがあります。何も変更せず手で確認してください: $target"
    fi
  fi
}

uninstall_codex_global() {
  codex_paths
  say "== Codex グローバル連携を安全に外します =="
  remove_managed_block "$CODEX_CONFIG_HOME/AGENTS.md" "$CODEX_BACKUPS" "<!-- llm-wiki-starter:vault=$VAULT -->"
  for legacy in "$HOME/.agents/skills/wiki-ingest" "$HOME/.agents/skills/compile-wiki" \
    "$HOME/.agents/skills/wiki-pipeline" "$HOME/.agents/skills/wiki-journal" \
    "$CODEX_CONFIG_HOME/skills/wiki-pipeline" "$CODEX_CONFIG_HOME/skills/wiki-journal"; do
    if [ -e "$legacy" ]; then
      say "  同名のユーザースキルを検出（この版の管理対象外なので変更しません）: $legacy"
    fi
  done
  say "Vault 内の .agents/skills/ はローカル設定なので残しました。"
}

if [ "$UNINSTALL_CODEX_GLOBAL" = 1 ]; then
  uninstall_codex_global
  exit 0
fi

if [ "$CODEX_GLOBAL" = 1 ]; then
  codex_paths
  validate_snippet "$STARTER/harness/codex/AGENTS.md.snippet"
  if [ -s "$CODEX_CONFIG_HOME/AGENTS.override.md" ]; then
    die "$CODEX_CONFIG_HOME/AGENTS.override.md があるため、グローバル AGENTS.md は読み込まれません。override へ手で統合するか --codex-global を外してください"
  fi
  validate_codex_global_state
fi

if [ "$HAS_CLAUDE" = 1 ] && [ "$SKIP_HARNESS" = 0 ]; then
  : "${HOME:?HOME が設定されていません}"
  CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
  validate_snippet "$STARTER/harness/claude-code/CLAUDE.md.snippet"
  refuse_symlink "$CLAUDE_HOME/CLAUDE.md"
fi

say "== llm-wiki-starter setup =="
say "  VAULT  = $VAULT"
say "  OWNER  = $OWNER"
say "  AGENTS = ${AGENTS:-(なし)}"
if [ "$CODEX_GLOBAL" = 1 ]; then say "  Codex global = opt-in 有効"; fi
if [ "$DRY" = 1 ]; then say "  (dry-run: 何も書き換えません)"; fi
say

say "== 1. Vault 内のプレースホルダ置換 =="
for file in "$VAULT/AGENTS.md" "$VAULT/CONTRIBUTING.md" "$VAULT/50_meta/profile.md"; do
  if [ -f "$file" ]; then subst "$file"; fi
done
say

if [ "$SKIP_HARNESS" = 1 ] || [ "${#NORMALIZED_AGENTS[@]}" = 0 ]; then
  say "== 2. ハーネス配置: スキップ =="
else
  say "== 2. ハーネス配置 =="
  for agent in "${NORMALIZED_AGENTS[@]}"; do
    case "$agent" in
      claude-code)
        : "${HOME:?HOME が設定されていません}"
        CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
        say "-- Claude Code → $CLAUDE_HOME"
        for skill in "$STARTER"/harness/claude-code/skills/*/; do
          copy_tree "${skill%/}" "$CLAUDE_HOME/skills/$(basename "$skill")"
        done
        for rule in "$STARTER"/harness/claude-code/rules/*.md; do
          destination="$CLAUDE_HOME/rules/$(basename "$rule")"
          if [ -e "$destination" ]; then
            say "  スキップ（既存）: $destination  ← 手で統合してください"
          else
            run mkdir -p "$CLAUDE_HOME/rules"
            run cp "$rule" "$destination"
            [ "$DRY" = 1 ] || say "  コピー: $destination"
          fi
        done
        append_snippet "$STARTER/harness/claude-code/CLAUDE.md.snippet" "$CLAUDE_HOME/CLAUDE.md" "$CLAUDE_HOME/.llm-wiki-starter-backups"
        ;;
      codex)
        say "-- Codex（Vault ローカル）→ $VAULT/.agents/skills（同梱済み）"
        for skill_name in "${CODEX_SKILL_NAMES[@]}"; do
          say "  確認: $skill_name"
        done
        if [ "$CODEX_GLOBAL" = 1 ]; then
          say "-- Codex（ユーザー全体・opt-in）"
          append_snippet "$STARTER/harness/codex/AGENTS.md.snippet" "$CODEX_CONFIG_HOME/AGENTS.md" "$CODEX_BACKUPS" "<!-- llm-wiki-starter:vault=$VAULT -->"
        else
          say "  グローバル設定は変更しません（必要な場合だけ --codex-global）"
        fi
        say "  automation は手で登録: $STARTER/harness/codex/automations/wiki-health-check.toml の prompt を Codex の Automations 画面へ"
        ;;
      cursor)
        say "-- Cursor: 追加なし（Vault の AGENTS.md を自動読込）"
        ;;
    esac
  done
fi
say
if [ "$OUTPUT_LANG" = en ]; then
  say "== 3. Next steps =="
  say "  - Fill in 50_meta/profile.md, including coding experience."
  say "  - Keep getting-started or rename the topic folder and update both index links."
  say "  - Check the inbox for links (default: 00_inbox/urls.md)."
  say "  - Review changes with git status --short for a Git copy, or compare with the original ZIP."
  case "$AUTO_COMMIT" in
    on)
      say "  - Per Step 6, verify the Git root and identity, then stage the setup files (including the original files for ZIP) and check their paths."
      say "  - git commit -m 'init: set up personal wiki'"
      say "  - Push only if the owner enabled it for an approved private remote, after checking HEAD."
      ;;
    off) say "  - Leave changes unstaged and uncommitted.";;
    unset) say "  - Confirm the owner's Git preference before staging or saving a commit.";;
  esac
  say "  - Run python3 scripts/wiki-lint.py --quiet and check for errors=0."
  say "  Details: _starter/SETUP-AGENT.md"
else
  say "== 3. 次にやること =="
  say "  - 50_meta/profile.md を埋める（技術レベルは必ず）"
  say "  - 最初の柱は getting-started。名前を変える場合は柱のフォルダと両方の目次の入口をそろえる"
  say "  - 同梱済みの投函口を確認する（既定: 00_inbox/urls.md）"
  say "  - Git でコピーした場合は git status --short、ZIP の場合は元の ZIP との比較で変更を確認する"
  case "$AUTO_COMMIT" in
    on)
      say "  - Step 6 に沿って Git のルートと名前・メールを確かめ、今回のファイル（ZIP なら元の配布ファイルも）を個別に指定して検査する"
      say "  - git commit -m 'init: llm-wiki-starter から Vault を初期化'"
      say "  - 持ち主が承認済みの非公開同期先への push を有効にした場合だけ、scripts/wiki-push.py と Wiki Rules の手順で全履歴を確認してから同期する"
      ;;
    off) say "  - 変更を未ステージ・未コミットで残す";;
    unset) say "  - ステージやコミットの前に、持ち主の Git の希望を確認する";;
  esac
  say "  - python3 scripts/wiki-lint.py --quiet  → errors=0 を確認"
  say "  詳細: _starter/SETUP-AGENT.md"
fi
