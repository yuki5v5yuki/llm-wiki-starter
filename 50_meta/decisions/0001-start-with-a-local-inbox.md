---
type: decision
tags: [decision, adr]
status: accepted
deciders: [wiki-owner]
related: []
updated_by: codex
updated_at: 2026-12-14
---

# 0001. URLの受付はローカルの投函箱から始める

## 状況

架空の読書会で、読みたい記事を集めてWikiにまとめたい。運用を始める人は1人。

## 選択肢

- Wikiの `00_inbox/urls.md` にURLを足す。
- 共有フォームで受け付け、別の場所からWikiに取り込む。

## 決定

最初の1か月は `00_inbox/urls.md` を使う。

## 理由

Wikiを開いてその場で追加でき、フォームの設定やアカウント管理も省ける。

## 結果

受付から取り込みまでをローカルで試せる。Wikiを開けない参加者のURLは担当者が受け取る。

## 見直す条件

他の参加者が毎週URLを送るようになったら、共有フォームにすると手間が減るか比べる。
