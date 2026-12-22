---
name: compile-wiki
description: "LLM Wiki のコンパイルジョブ。00_inbox/ と 10_sources/（生素材）を分析して 20_concepts/（概念ノート）を更新・新規作成する。ユーザーが「Wiki コンパイル」「ソースを編纂して」「概念ノートを更新して」「Wiki を育てて」「compile wiki」「ナレッジ更新」「知識を整理して」「素材をまとめて」などと言った場合に使用する。"
allowed-tools: Bash(*), Read, Write, Edit, Glob, Grep, Agent
---

# Wiki Compile スキル

書き始める前に Vault の `50_meta/wiki-rules.md` の「Git での保存と同期」を読む。ローカル限定は同期対象外のブランチに分け、未確認の履歴を次の同期や編纂に混ぜない。

LLM Wiki の心臓部。`00_inbox/` と `10_sources/`（RAW LAYER）の素材を分析し、`20_concepts/`（COMPILED LAYER）の概念ノートを更新・新規作成するコンパイルジョブ。

> 「Obsidian は IDE、Markdown ファイルはソースコード、LLM がコンパイラ」— Karpathy

## 基本情報

- **Vault**: `{{VAULT_PATH}}`
- **ルールファイル**: `{{VAULT_PATH}}/50_meta/wiki-rules.md`
- **プロファイル**: `{{VAULT_PATH}}/50_meta/profile.md`
- **雛形**: `{{VAULT_PATH}}/40_templates/concept-template.md`

## 実行フロー

### Phase 0: 事前チェック

```bash
cd "{{VAULT_PATH}}"
git status --short
git diff --cached --name-only     # 他の作業のやりかけを確認（自分が触るパスと重なるなら停止して報告）
```

**除外ルール**: パスに `private/` を含むファイルは、検出・読み込み・ステージ・統合のすべてから常に除外する（クラウド AI に見せない領域を Vault 内に置いた場合の保険。基本は別 Vault に物理分離する）。

**`00_inbox/` サブフォルダの扱い**:

| パス | 性質 | 取扱い |
|---|---|---|
| `00_inbox/` 直下 | 本人のメモ・寄稿者 AI の投函 | **統合対象**。本人が意図的に置いたものなので、「日記の勝手な昇格禁止」ルールの例外として主観・所感も統合してよい |
| `00_inbox/<bot名>/` | 常駐 bot の投函 | **統合対象**。ただし `README.md` / `INDEX.md` は除外 |
| `00_inbox/**/logs/` や `*.log.md` | エージェントの実行ログ | **対象外**。読まない、ステージしない |

### Phase 0.5: 取り残し素材の自動回収

Web Clipper などから届いた未追跡の素材も、編纂前の候補に含める。`git ls-files --others --exclude-standard -z -- 10_sources/ 00_inbox/` で候補を固定し、`00_inbox/urls.md`、`private/`、実行ログ、`README.md`、`INDEX.md` を除く。

Vault の `50_meta/wiki-rules.md` と `50_meta/profile.md` を読み、先にステージ済みの変更があれば停止する。自動コミットが有効なら、対象の素材だけをパス指定でステージし、`python3 scripts/wiki-paths.py check` を通して素材コミットにする。このコミットにはタグを打たない。自動コミットが無効なら素材をステージせず、後続の候補に含める。

### Phase 1: 変更検知

```bash
cd "{{VAULT_PATH}}"
# ★ --sort=-creatordate でタグ作成日時順にする（名前順だと compile-full-* と混在した時に誤る）
LAST_TAG=$(git tag -l 'compile-*' --sort=-creatordate | head -1)
echo "Last compile tag: $LAST_TAG ($(git log -1 --format=%ci "$LAST_TAG" 2>/dev/null))"

if [ -n "$LAST_TAG" ]; then
  git diff --name-only "$LAST_TAG"..HEAD -- 00_inbox/ 10_sources/ | grep -v '/private/'
else
  git log --since="30 days ago" --name-only --pretty=format: -- 00_inbox/ 10_sources/ | sort -u | grep -v '^$' | grep -v '/private/'
fi
```

件数とカテゴリ別内訳を表示する。変更がなければ「新しい素材はありません」と報告して終了。

### Phase 2: 素材の分析・グルーピング

#### Step 2a: `00_inbox/` を最優先で処理する

`00_inbox/` のファイルは**本人が意図的に置いた素材**であり、articles の自動取り込みより優先度が高い。
- 各ファイルの内容を把握し、概念ノートへの統合先を判断する
- 検出した inbox はすべて **統合する／保留する（理由を記録）／対象外（理由を記録）** のどれかに分類する。黙って落とさない
- 統合したら frontmatter の `status: inbox` → `status: compiled` に書き換え、`compiled_to:` で統合先ノートのパスを記録し、`99_archive/inbox-compiled/` へ移動する（inbox は未処理のみを保つ）

#### Step 2b: 大量ファイル時の戦略（100件超の場合）

1. **タイトルベースの分類**: ファイル名からキーワードを抽出し、既存の概念ノートカテゴリにマッピング
2. **クラスタごとのサンプリング**: 各クラスタから 3〜5 件の代表を読む
3. **既存ノートとの差分に集中**: 「既に書かれていること」と「新しいこと」の差分だけを抽出
4. **並列 Agent 活用**: 3〜4 カテゴリを並列 Agent に分担させる

**分類の優先度**:
- ★★★ 既存の概念ノートに直接対応する素材（更新のトリガー）
- ★★ 5件以上のクラスタがあるが概念ノートがない（新規作成候補）
- ★ 散発的な素材（今回はスキップ、次回以降に蓄積を待つ）

#### Step 2c: 通常フロー（100件以下の場合）

1. 変更されたファイルの内容を読む
2. 各ファイルのテーマ・トピックを判定する
3. 関連する素材をグループにまとめる
4. 各グループについて、既存の `20_concepts/` ノートに統合すべきか、新規ノートを作るべきか判断する

### Phase 3: 概念ノートの更新・作成

#### 既存ノートへの統合:
1. 対象の `20_concepts/` ノートを**読んでから**マージする
2. `sources:` に新しい参照元を追加する
3. `confidence` を再計算する（素材が増えたら上がる）
4. `updated_by: claude-code` と `updated_at:` を更新する
5. 冒頭の「今の答え」を更新し、古い結論は日付と出典とともに「経緯」へ移す
6. 既存の内容と矛盾する情報があれば `> [!warning]` で両論併記する

#### 新規ノート作成:
1. 適切な柱・サブフォルダに新規ファイルを作成する（小文字英数字とハイフン）
2. `wiki-rules.md` に従った YAML frontmatter を付ける
3. 複数ソースがある場合は統合した概念ノートとして書く
4. 単一ソースしかない場合は `confidence: 0.5` にして、追加検証が必要なことを明記する

### Phase 4: INDEX と changelog

1. 新規ノートを `python3 scripts/wiki-index.py <ノートのパス>` で柱の目次に登録する。柱の増減時だけルートと概念全体の目次の入口を更新する
2. `50_meta/changelog.md` の表の先頭に更新記録を1行追記する（ルートの目次は柱の入口に使う）

### Phase 5: コンパイル記録

`python3 scripts/wiki-lint.py --quiet` と `git diff --check` で今回の変更を検証する。前からあるステージ済みの変更があれば混ぜずに止める。

自動コミットが有効なら今回の概念ノート、INDEX、changelog、inbox の移動だけをパス指定でステージする。`python3 scripts/wiki-paths.py check` を通し、コミットに自分の `Co-Authored-By: Claude Code <noreply@anthropic.com>` を付ける。概念ノートを変更した場合だけ、そのコミットに `compile-YYYYMMDD-HHMMSS` のタグを1件作成する。

同期には Vault の `50_meta/wiki-rules.md` の「Git での保存と同期」 の `scripts/wiki-push.py` を使う。作業開始時にローカル限定かを確認し、未確認や送信禁止の履歴があればブランチもタグも送らず報告する。再試行は同じコミットIDで送信先の確認から行う。

## 概念ノートの書き方ルール

### やるべきこと
- 複数ソースを統合して、テーマごとに整理された概念ノートを書く
- 必ず `sources:` で参照元（`10_sources/` のパス）を明示する
- 新しい情報で既存ノートの内容が古くなった場合は更新する
- 矛盾する情報は `> [!warning]` で両方の立場を併記する
- confidence: 0.9-1.0 公式裏付け済 / 0.7-0.8 複数ソース / 0.5-0.6 単一ソース・速報 / 0.3-0.4 推測含む

### やってはいけないこと
- 単一ソースのコピペで概念ノートを作る
- 参照元なしで知識を書く（LLM の事前知識だけで書かない）
- `10_sources/journal/` の日誌を勝手に独立した概念ノートに昇格させる（`00_inbox/` の意図投函は例外）
- 既存ノートの内容を確認せずに上書きする
- `git add -A` を使う

## 新しい柱の提案

`10_sources/` に同じテーマの素材が5件以上溜まったら、`20_concepts/` に新しい柱を提案してよい。提案時は `00_inbox/` に提案ノートを置いて本人に確認する。

## 引数

- 引数なし: 前回コンパイル以降の差分を処理
- `--all`: 全素材を対象にフルコンパイル（初回や再構築時）
- `--topic <テーマ>`: 指定テーマに関連する素材だけを処理
- `--dry-run`: 実際の書き込みはせず、何をするかだけ報告

## 出力

```
=== Wiki Compile 完了 ===
処理した素材: N件
Inbox: 検出 N件 / 統合 M件 / 保留 K件
更新した概念ノート: M件
新規作成した概念ノート: K件
矛盾検出: L件
コンパイルタグ: <tag または未作成>
```
