---
type: meta
tags: [index, navigation]
updated_by: human
updated_at: 2026-09-04
---

# LLM Wiki — INDEX

> **AI エージェントへ**: このファイルが Wiki 全体の入口。まずこれを読み、次に [[50_meta/profile.md]] を読むこと。
> **このファイルは軽く保つ**。更新履歴は [[50_meta/changelog.md]] に書く（ここには書かない）。

---

## まず読むべきファイル

1. **このファイル** (INDEX.md) — Wiki 全体の地図
2. [[50_meta/profile.md]] — 本人の環境・好み・現在の関心事（文脈エンジンのコア）
3. [[50_meta/glossary.md]] — 本人の独自用語の辞書
4. [[50_meta/wiki-rules.md]] — ノートの書き方・更新ルール
5. [[50_meta/project-handoff.md]] — プロジェクト引き継ぎプロトコル
6. [[CONTRIBUTING.md]] — 知見のフィードバック方法
7. [[AGENTS.md]] — 編纂者 / 寄稿者の権限モデル（Codex / Cursor / その他 LLM 向け入口）

---

## カテゴリ別ナビゲーション

### 📥 00_inbox/
分類前の待避所。ここに入ったものは分類するか、アーカイブする。→ [[00_inbox/INDEX.md]]

### 📦 10_sources/ (RAW LAYER)
生素材の保管庫。原文のまま保存。→ [[10_sources/INDEX.md]]

| フォルダ | 内容 |
|---------|------|
| `articles/` | 記事・SNS 投稿・動画文字起こしのスクラップ |
| `videos/` | 動画（articles と分けたい場合） |
| `news/` | ニュース原文 |
| `chats/` | AI との会話ログ |
| `journal/` | 作業日誌 `YYYY-MM-DD_<slug>.md` |

### 🧠 20_concepts/ (COMPILED LAYER) ★心臓★
LLM が編む概念ノート。複数ソースを統合した知識。→ [[20_concepts/INDEX.md]]

| 柱 | 状態 | 内容 |
|----|------|------|
| `<最初の柱>/` | アクティブ | （柱を1つ決めて書く。例: `ai/` — tools / models / techniques / workflows / news） |

### 🔧 30_projects/
進行中のプロジェクト。→ [[30_projects/INDEX.md]]

| プロジェクト | 状態 | 内容 |
|-------------|------|------|
| （まだ無い） | | |

### ⚙️ 50_meta/
Wiki 運用のメタ情報。

| ファイル | 内容 |
|---------|------|
| `profile.md` | 本人のプロファイル（文脈エンジンのコア） |
| `glossary.md` | 独自用語辞書（外部 LLM 必読） |
| `wiki-rules.md` | LLM の編み方ルール |
| [[50_meta/decisions/README\|決定記録（ADR）]] | 運用を決めた理由と見直す条件 |
| `project-handoff.md` | プロジェクト引き継ぎプロトコル |
| `deliverable-style.md` | 成果物（README / UI / ヘルプ）の書き方ルール |
| `changelog.md` | 更新履歴（INDEX から分離） |
| `retrieval-failures.md` | 検索で取り切れなかったケースのログ（RAG 導入判断の材料） |

### 📁 99_archive/
終了したプロジェクト・不要になったノートの保管先。→ [[99_archive/INDEX.md]]

---

## 最近の更新

更新ログは [[50_meta/changelog.md]] を見る。ここには書かない。
