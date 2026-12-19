# ChatGPT web / Gemini / ローカル LLM 用（寄稿者）

ChatGPT web、Gemini、ローカル LLM などは寄稿者として参加する。書き込み先は `00_inbox/` のみ。

## 読ませる

会話の最初に、Vault の `INDEX.md`、関係する柱の目次、`50_meta/profile.md` から、依頼に必要で共有できる範囲を渡す。長く任せるときは `50_meta/autonomy-rules.md` の共有できる指針も伝える。

## 書かせる

知見・発見・修正すべき事実が出たら、`CONTRIBUTING.md` の「ファイルフォーマット（inbox 投函）」の書式で Markdown を出力させ、人間が `00_inbox/` に保存する。次のコンパイルで編纂者 AI が `20_concepts/` に統合する。

```markdown
---
type: source
tags: [inbox, 関連タグ]
status: inbox
updated_by: gpt | gemini | local-llm
updated_at: YYYY-MM-DD
---

# タイトル

本文

## 出典・根拠
- URL など
```

## やらせないこと

- `10_sources/`、`20_concepts/`、`50_meta/` を含む `00_inbox/` 以外の書き換えや Git の同期
- 概念ノートの内容を「正しい」前提で扱うこと（`confidence` を見る）

## ローカル LLM を常駐 bot にする場合

`00_inbox/<bot名>/` にサブフォルダを切って投函させる。上の frontmatter（冒頭の管理欄）を含むひな形を使う。新規の名前は拡張子込み UTF-8 で180バイト以内。
