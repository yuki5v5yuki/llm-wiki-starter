---
type: meta
tags: [wiki-rules, contributing, llm-protocol]
updated_by: human
updated_at: 2026-09-04
---

# Contributing to Wiki — 編纂者・寄稿者向けプロトコル

> この Wiki は Markdown ベースのナレッジベース。どの LLM でも読める。
> 作業中に**新しい知見・発見・修正すべき事実**を見つけたら、このプロトコルに従って Wiki にフィードバックする。

---

## 権限モデル

| ロール | エージェント | `20_concepts/` 直接編集 | 差分コンパイル |
|---|---|---|---|
| **編纂者**（Editor） | **Claude Code** / **Codex** / **Cursor Agent** | ✅ 可 | ✅ 可（Claude Code / Codex は skill、Cursor は手動フロー） |
| **寄稿者**（Contributor） | ChatGPT web / Gemini / ローカル LLM / クラウドの秘書型 / その他 | ❌ 不可（inbox 経由） | ❌ 不可 |
| **人間** | {{OWNER}} | ✅ 可 | ✅ 可 |

- **編纂者は人数にかかわらず対等**。いずれも `20_concepts/` を直接編集でき、差分コンパイルを実行できる
- **どの編纂者が更新したかは frontmatter の `updated_by:` で区別**
- 編纂者同士の変更が重なったら、先に差分を確認して両方の意図を取り込む
- 寄稿者の書き込み先は `00_inbox/` のみ。クラウドの秘書型は、アプリのコネクタに書き込み権限がある場合はここに投函できる。GitHub の写しを読む型は、投函用の文案を返す。

---

## 書き込み方法

### 寄稿者（ChatGPT web / Gemini / ローカル LLM）の場合

`00_inbox/` に Markdown ファイルを作成する（AI が直接ファイルを書けない場合は、AI に Markdown を出力させて人間が保存する）:

```
00_inbox/gemini-finding-2026-09-04.md
```

次回のコンパイル（編纂者が実行）で、適切な概念ノート（`20_concepts/`）に統合される。

### 編纂者（Claude Code / Codex / Cursor Agent）の場合

1. **小さな修正**: typo / 壊れたリンク / 明白に古い数値 → `20_concepts/` を直接編集してコミット
2. **構造的更新**: 複数ソースの統合・新規概念ノート作成 → 差分コンパイルのフローを実行
3. **大きな方針変更**: いったん `00_inbox/` に設計メモを落として、本人の合意を得てから反映

**差分コンパイルの標準フロー**（全編纂者共通）:

```
1. 前回コンパイルタグ (compile-YYYYMMDD-HHMMSS) 以降の差分を検出
2. 10_sources/ と 00_inbox/ の新規/更新ファイルを読む（制御用の `00_inbox/urls.md` は除外）
3. 関連する 20_concepts/ を特定し、「今の答え」と「経緯」を更新
4. 新規ノートを柱の目次に登録し、50_meta/changelog.md を更新（[目次の手順](50_meta/wiki-rules.md#目次を更新するとき)）
5. 既存のステージに他の作業がないことを確認し、今回のパスだけ git add して python3 scripts/wiki-paths.py check
6. git commit + 概念ノートを変更した場合は新しい compile タグ
7. 承認済みの非公開リモートへ同期する設定なら python3 scripts/wiki-paths.py check --ref HEAD を通し、対象ブランチと今回のタグだけを push
```

詳細は [[./50_meta/wiki-rules.md]] の「3. コンパイルルール」を参照。

運用を決めたら [決定記録（ADR）](./50_meta/decisions/README.md) に理由と見直す条件を残す。

### ファイルフォーマット（inbox 投函）

```markdown
---
type: source
tags: [inbox, 関連タグ]
status: inbox
updated_by: claude-code | codex | cursor | gpt | gemini | local-llm | human
updated_at: 2026-09-04
---

# 発見・知見のタイトル

ここに内容を書く。

## 出典・根拠
- 作業中に確認した事実、URL、コミットハッシュなど
```

### ファイル命名

- `{agent名}-{トピック}-{YYYY-MM-DD}.md`
- 小文字英数字 + ハイフン
- 例: `codex-react-19-breaking-changes-2026-09-04.md`

---

## 何を書くべきか

| 書くべき | 例 |
|---------|-----|
| 既存の概念ノートと矛盾する事実 | 「○○.md に書かれている X 機能は廃止されていた」 |
| 新しいツール・機能の発見 | 「○○に新しい CLI オプション --foo が追加されていた」 |
| 作業中に得た実践的知見 | 「このライブラリは Node 22 で動かない」 |
| バグや回避策 | 「○○の v2.3 で XX すると落ちる。回避策は YY」 |

| 書かなくていい | 理由 |
|--------------|------|
| コード変更の差分そのもの | git に記録されている |
| 一時的なデバッグ情報 | すぐ陳腐化する |
| 既に Wiki に書かれている内容 | 重複になる |

---

## 書き込み先の使い分け

| 場所 | 用途 | 権限 |
|------|------|------|
| `00_inbox/` | 分類前の知見ドロップ | 人間・編纂者・寄稿者 |
| `10_sources/` | 生素材の取り込み・整理 | 人間と編纂者 |
| `20_concepts/` | 概念ノート | 人間と編纂者 |

---

## アーキテクチャ

```
寄稿者: ChatGPT web / Gemini / ローカル LLM ...
    │
    │  知見を発見
    ▼
00_inbox/ に Markdown をドロップ
    │
    ├──────────────────────────┐
    │ 次回コンパイル時          │ あるいは編纂者が直接:
    ▼                          ▼
  編纂者（Claude Code / Codex / Cursor）が 20_concepts/ に統合
    │
    │  git commit で変更履歴を共有
    ▼
全 LLM（編纂者・寄稿者・ローカル bot）から最新知識を参照可能
```

---

## Wiki 構造の概要

入口は [[INDEX.md]]、長く任されたときの約束は [自走の指針](50_meta/autonomy-rules.md) を参照。

- `00_inbox/` — 未分類の待避所（ここに書く）
- `10_sources/` — 生素材
- `20_concepts/` — 編纂済み概念ノート（心臓部。寄稿者には読み取り専用）
- `30_projects/` — 進行中プロジェクト
- `50_meta/` — 運用ルール・プロファイル
