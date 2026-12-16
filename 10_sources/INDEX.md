---
type: meta
tags: [index, sources]
updated_by: human
updated_at: 2026-09-04
---

# 10_sources — RAW LAYER（生素材）

原文をできるだけそのまま保存する層。**ここでは要約・編集をしない**。編集は `20_concepts/` の仕事。

| フォルダ | 内容 | 主な書き手 |
|---|---|---|
| `articles/` | Web 記事・SNS 投稿・YouTube 文字起こしのスクラップ | wiki-ingest スキル / Obsidian Web Clipper |
| `videos/` | 動画の文字起こし（articles と分けたい場合） | 同上 |
| `news/` | ニュース原文 | 同上 |
| `chats/` | AI との会話ログ | 人間 |
| `journal/` | 作業日誌。`YYYY-MM-DD_<slug>.md` のフラット配置 | 編纂者 AI（作業の区切りごと） |

> [!tip] 実運用ではほぼ全部が `articles/` に集まる
> 参考にした Vault では5か月で1万件の素材のうち9割以上が `articles/` に入り、`videos/` `news/` `chats/` はほとんど使われなかった。分類に悩むなら `articles/` に入れて frontmatter の `tags` で区別すればよい。
