#!/usr/bin/env bash
# setup.sh の破壊防止・再実行性を、隔離した一時 HOME と Vault で確認する。
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TEST_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/llm-wiki-starter-setup-test.XXXXXX")"
TEST_ROOT="$(cd "$TEST_ROOT" && pwd -P)"
trap 'rm -rf -- "$TEST_ROOT"' EXIT

fail() { printf 'FAIL: %s\n' "$*" >&2; exit 1; }
assert_file() { [ -f "$1" ] || fail "ファイルがありません: $1"; }
assert_not_path() { [ ! -e "$1" ] || fail "作られないはずのパスがあります: $1"; }
assert_contains() { grep -Fq -- "$2" "$1" || fail "$1 に次の文字列がありません: $2"; }
assert_not_contains() { ! grep -Fq -- "$2" "$1" || fail "$1 に次の文字列が残っています: $2"; }

make_fixture() (
  local name="$1" entry
  mkdir -p "$TEST_ROOT/$name/vault" "$TEST_ROOT/$name/user-home"
  shopt -s dotglob
  for entry in "$REPO/"*; do
    [ "${entry##*/}" = .git ] && continue
    cp -R "$entry" "$TEST_ROOT/$name/vault/"
  done
)

run_setup() {
  local name="$1"
  shift
  env \
    HOME="$TEST_ROOT/$name/user-home" \
    USER=tester \
    CODEX_HOME="$TEST_ROOT/$name/user-home/.codex" \
    CLAUDE_CONFIG_DIR="$TEST_ROOT/$name/user-home/.claude" \
    bash "$TEST_ROOT/$name/vault/_starter/bin/setup.sh" \
      --vault "$TEST_ROOT/$name/vault" "$@"
}

make_fixture normal

# dry-run は Vault にも HOME にも書かない。
run_setup normal --owner "Test Owner" --agents codex --dry-run >/dev/null
assert_not_path "$TEST_ROOT/normal/user-home/.codex"
assert_contains "$TEST_ROOT/normal/vault/AGENTS.md" '{{OWNER}}'

# Codex の既定配置は repo-local。グローバル設定は触らない。
run_setup normal --owner "Test Owner" --agents codex >/dev/null
assert_file "$TEST_ROOT/normal/vault/.agents/skills/wiki-ingest/SKILL.md"
assert_file "$TEST_ROOT/normal/vault/.agents/skills/compile-wiki/SKILL.md"
assert_file "$TEST_ROOT/normal/vault/.agents/skills/wiki-pipeline/SKILL.md"
assert_file "$TEST_ROOT/normal/vault/.agents/skills/wiki-journal/SKILL.md"
for skill_name in wiki-ingest compile-wiki wiki-pipeline wiki-journal; do
  assert_file "$TEST_ROOT/normal/vault/.agents/skills/$skill_name/agents/openai.yaml"
  assert_contains "$TEST_ROOT/normal/vault/.agents/skills/$skill_name/agents/openai.yaml" 'allow_implicit_invocation: false'
done
assert_not_path "$TEST_ROOT/normal/user-home/.codex"
assert_not_path "$TEST_ROOT/normal/user-home/.agents"
assert_not_contains "$TEST_ROOT/normal/vault/AGENTS.md" '{{OWNER}}'

# 再実行しても複製しない。
run_setup normal --owner "Test Owner" --agents codex >/dev/null
pipeline_count="$(find "$TEST_ROOT/normal/vault/.agents/skills" -type d -name wiki-pipeline | wc -l | tr -d ' ')"
[ "$pipeline_count" = 1 ] || fail "再実行で wiki-pipeline が複製されました"

# 初期化した Vault で既存の柱に練習ノートを登録し、入口をたどる。
(
  cd "$TEST_ROOT/normal/vault"
  cp INDEX.md "$TEST_ROOT/top-index.before"
  cp 20_concepts/INDEX.md "$TEST_ROOT/concept-index.before"
  note=20_concepts/getting-started/state-change-notifications.md
  cp _starter/examples/hello-wiki/sources/*.md 10_sources/articles/
  cp _starter/examples/hello-wiki/expected/state-change-notifications.md "$note"
  python3 scripts/wiki-index.py "$note" >/dev/null
  cp 20_concepts/getting-started/INDEX.md "$TEST_ROOT/topic-index.before"
  python3 scripts/wiki-index.py "$note" >/dev/null
  cmp 20_concepts/getting-started/INDEX.md "$TEST_ROOT/topic-index.before"
  assert_contains INDEX.md '(20_concepts/getting-started/INDEX.md)'
  assert_contains 20_concepts/getting-started/INDEX.md '(state-change-notifications.md)'
  mkdir -p 30_projects/sample
  printf '# Sample\n' > 30_projects/sample/README.md
  python3 scripts/wiki-index.py 30_projects/sample/README.md >/dev/null
  assert_contains INDEX.md '30_projects/INDEX.md'
  assert_contains 30_projects/INDEX.md '(sample/README.md)'
  cmp INDEX.md "$TEST_ROOT/top-index.before"
  cmp 20_concepts/INDEX.md "$TEST_ROOT/concept-index.before"
)
assert_not_path "$TEST_ROOT/normal/user-home/.wiki-autonomy-guard"
assert_not_path "$TEST_ROOT/normal/user-home/.claude/settings.json"

# 既存のグローバルAGENTSが無い初回でも、警告なしで作成できる。
make_fixture fresh-global
if ! fresh_output="$(run_setup fresh-global --owner Tester --agents codex --codex-global 2>&1)"; then
  fail "初回のCodexグローバル連携に失敗しました: $fresh_output"
fi
case "$fresh_output" in
  *"integer expression expected"*) fail "初回グローバル連携で整数比較エラーが出ました" ;;
esac
assert_file "$TEST_ROOT/fresh-global/user-home/.codex/AGENTS.md"
run_setup fresh-global --uninstall-codex-global >/dev/null
assert_not_path "$TEST_ROOT/fresh-global/user-home/.codex/AGENTS.md"

# グローバル連携は明示 opt-in。既存ファイル中の同名プレースホルダは変えない。
mkdir -p "$TEST_ROOT/normal/user-home/.codex"
printf '%s\n' '# Existing' 'Keep literal: {{VAULT_PATH}} and {{OWNER}}.' > "$TEST_ROOT/normal/user-home/.codex/AGENTS.md"
run_setup normal --owner "Test Owner" --agents codex --codex-global >/dev/null
assert_contains "$TEST_ROOT/normal/user-home/.codex/AGENTS.md" 'Keep literal: {{VAULT_PATH}} and {{OWNER}}.'
assert_contains "$TEST_ROOT/normal/user-home/.codex/AGENTS.md" "<!-- llm-wiki-starter:vault=$TEST_ROOT/normal/vault -->"
assert_not_path "$TEST_ROOT/normal/user-home/.agents"
find "$TEST_ROOT/normal/user-home/.codex/.llm-wiki-starter-backups" -type f -name '*-AGENTS.md' | grep -q . \
  || fail "既存 AGENTS.md のバックアップがありません"

# グローバル連携も再実行可能。
run_setup normal --owner "Test Owner" --agents codex --codex-global >/dev/null
begin_count="$(grep -cF '<!-- llm-wiki-starter:begin -->' "$TEST_ROOT/normal/user-home/.codex/AGENTS.md")"
[ "$begin_count" = 1 ] || fail "グローバルブロックが複製されました"

# uninstall は既存本文とローカルスキルを残し、入口ブロックだけを外す。
run_setup normal --uninstall-codex-global >/dev/null
assert_contains "$TEST_ROOT/normal/user-home/.codex/AGENTS.md" 'Keep literal: {{VAULT_PATH}} and {{OWNER}}.'
assert_not_contains "$TEST_ROOT/normal/user-home/.codex/AGENTS.md" '<!-- llm-wiki-starter:begin -->'
assert_file "$TEST_ROOT/normal/vault/.agents/skills/wiki-pipeline/SKILL.md"

# AGENTS.override.md が有効なら、何も変更する前に止まる。
make_fixture override
mkdir -p "$TEST_ROOT/override/user-home/.codex"
printf '%s\n' '# Existing override' > "$TEST_ROOT/override/user-home/.codex/AGENTS.override.md"
if run_setup override --owner Tester --agents codex --codex-global >/dev/null 2>&1; then
  fail "AGENTS.override.md があるのにグローバル連携が成功しました"
fi
assert_not_path "$TEST_ROOT/override/user-home/.agents"
assert_contains "$TEST_ROOT/override/vault/AGENTS.md" '{{OWNER}}'

# 別 Vault のグローバルブロックがある場合も、Vault を変更する前に止まる。
make_fixture conflict
mkdir -p "$TEST_ROOT/conflict/user-home/.codex"
printf '%s\n' '<!-- llm-wiki-starter:begin -->' \
  '<!-- llm-wiki-starter:vault=/other/vault -->' \
  '<!-- llm-wiki-starter:end -->' > "$TEST_ROOT/conflict/user-home/.codex/AGENTS.md"
if run_setup conflict --owner Tester --agents codex --codex-global >/dev/null 2>&1; then
  fail "別 Vault のブロックがあるのにグローバル連携が成功しました"
fi
assert_contains "$TEST_ROOT/conflict/vault/AGENTS.md" '{{OWNER}}'

# symlink管理のdotfileは置換せず、Vaultを書き換える前に止まる。
make_fixture symlink
mkdir -p "$TEST_ROOT/symlink/user-home/.codex" "$TEST_ROOT/symlink/user-home/dotfiles"
printf '%s\n' '# Managed elsewhere' > "$TEST_ROOT/symlink/user-home/dotfiles/AGENTS.md"
ln -s ../dotfiles/AGENTS.md "$TEST_ROOT/symlink/user-home/.codex/AGENTS.md"
if run_setup symlink --owner Tester --agents codex --codex-global >/dev/null 2>&1; then
  fail "symlinkのグローバルAGENTSを自動変更しました"
fi
[ -L "$TEST_ROOT/symlink/user-home/.codex/AGENTS.md" ] || fail "グローバルAGENTSのsymlinkが壊れました"
assert_contains "$TEST_ROOT/symlink/user-home/dotfiles/AGENTS.md" '# Managed elsewhere'
assert_contains "$TEST_ROOT/symlink/vault/AGENTS.md" '{{OWNER}}'

# グローバル入口スニペットが壊れていれば、Vaultを書き換える前に止まる。
make_fixture missing-snippet
mv "$TEST_ROOT/missing-snippet/vault/_starter/harness/codex/AGENTS.md.snippet" \
  "$TEST_ROOT/missing-snippet/vault/_starter/harness/codex/AGENTS.md.snippet.missing"
if run_setup missing-snippet --owner Tester --agents codex --codex-global >/dev/null 2>&1; then
  fail "入口スニペットが無いのにグローバル連携が成功しました"
fi
assert_contains "$TEST_ROOT/missing-snippet/vault/AGENTS.md" '{{OWNER}}'

# 必須のrepo-localスキルが欠けていれば、プレースホルダを置換する前に止まる。
make_fixture missing-skill
mv "$TEST_ROOT/missing-skill/vault/.agents/skills/wiki-ingest/SKILL.md" \
  "$TEST_ROOT/missing-skill/vault/.agents/skills/wiki-ingest/SKILL.md.missing"
if run_setup missing-skill --owner Tester --agents codex >/dev/null 2>&1; then
  fail "必須スキルが欠けているのにセットアップが成功しました"
fi
assert_contains "$TEST_ROOT/missing-skill/vault/AGENTS.md" '{{OWNER}}'

# openai.yamlが欠けたCodexスキルも、何も変更する前に検出する。
make_fixture missing-openai-yaml
mv "$TEST_ROOT/missing-openai-yaml/vault/.agents/skills/wiki-ingest/agents/openai.yaml" \
  "$TEST_ROOT/missing-openai-yaml/vault/.agents/skills/wiki-ingest/agents/openai.yaml.missing"
if run_setup missing-openai-yaml --owner Tester --agents codex >/dev/null 2>&1; then
  fail "openai.yamlが無いのにセットアップが成功しました"
fi
assert_contains "$TEST_ROOT/missing-openai-yaml/vault/AGENTS.md" '{{OWNER}}'

# 3編纂者に対して初期化した Vault と生成済み Claude Code の入口を確認する。
make_fixture editors
run_setup editors --owner "Test Owner" --agents codex,claude-code,cursor >/dev/null
editor_vault="$TEST_ROOT/editors/vault"
claude="$TEST_ROOT/editors/user-home/.claude"
assert_contains "$editor_vault/AGENTS.md" 'Test Owner'
assert_contains "$editor_vault/50_meta/profile.md" '同期先'
assert_file "$editor_vault/50_meta/decisions/0001-start-with-a-local-inbox.md"
assert_file "$editor_vault/40_templates/decision-template.md"
assert_contains "$editor_vault/README.md" './docs/nine-months.md'
assert_file "$editor_vault/docs/nine-months.md"
assert_contains "$claude/CLAUDE.md" "$editor_vault"
assert_contains "$claude/CLAUDE.md" 'scripts/wiki-push.py'
assert_contains "$claude/skills/compile-wiki/SKILL.md" 'scripts/wiki-push.py'
assert_contains "$editor_vault/.agents/skills/compile-wiki/SKILL.md" 'scripts/wiki-push.py'
assert_contains "$editor_vault/AGENTS.md" 'Wiki-Sync: hold'
assert_not_contains "$claude/CLAUDE.md" '{{VAULT_PATH}}'
assert_contains "$claude/skills/wiki-ingest/SKILL.md" 'scripts/wiki-paths.py article-name'
assert_contains "$claude/skills/wiki-journal/SKILL.md" '50_meta/decisions/README.md'
assert_contains "$editor_vault/.agents/skills/compile-wiki/SKILL.md" 'scripts/wiki-paths.py check'
assert_not_path "$editor_vault/.cursor"
(
  cd "$editor_vault"
  # ZIP と clone のどちらを元にしても、この一時 Vault だけでパス検査を行う。
  unset $(git rev-parse --local-env-vars)
  export HOME="$TEST_ROOT/editors/user-home"
  export XDG_CONFIG_HOME="$HOME/.config"
  git init --quiet --template=
  git add -- AGENTS.md CONTRIBUTING.md 50_meta/profile.md
  python3 scripts/wiki-paths.py check
  python3 scripts/wiki-push.py --help >/dev/null
  python3 scripts/wiki-bench.py _starter/examples/wiki-bench/trials.tsv >/dev/null
)

# 寄稿者だけで使う場合はAIのホーム設定を作らない。
make_fixture contributor
run_setup contributor --owner Tester --agents none >/dev/null
assert_not_path "$TEST_ROOT/contributor/user-home/.claude"
assert_not_path "$TEST_ROOT/contributor/user-home/.codex"
assert_contains "$TEST_ROOT/contributor/vault/_starter/harness/other-llm/README.md" '書き込み先は `00_inbox/` のみ'

# Step 6 の案内は持ち主の選択と言語に従い、Git は変更しない。
make_fixture guidance
for lang in ja en; do
  for choice in on off; do
    output="$TEST_ROOT/guidance/$lang-$choice"
    run_setup guidance --owner Tester --agents none --dry-run --lang "$lang" --auto-commit "$choice" >"$output"
    case "$lang" in
      ja) assert_contains "$output" '== 3. 次にやること ==';;
      en) assert_contains "$output" '== 3. Next steps ==';;
    esac
    case "$choice" in
      on) assert_contains "$output" 'git commit -m';;
      off)
        assert_not_contains "$output" 'git commit -m'
        assert_not_contains "$output" 'git add'
        assert_not_contains "$output" 'push'
        ;;
    esac
  done
done
run_setup guidance --owner Tester --agents none --dry-run >"$TEST_ROOT/guidance/unset"
assert_not_contains "$TEST_ROOT/guidance/unset" 'git commit -m'
assert_contains "$TEST_ROOT/guidance/vault/AGENTS.md" '{{OWNER}}'

printf 'PASS: setup.sh installer tests\n'
