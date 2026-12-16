---
type: meta
tags: [index, inbox]
updated_by: human
updated_at: 2026-09-04
---

# 00_inbox — 分類前の待避所

ここに入ったものは、次のコンパイルで `20_concepts/` に統合されるか、`99_archive/` に送られる。**溜めない**のがルール。

例外として、`urls.md` はURLを受け取るための運用台帳であり、コンパイルや「未処理ノート数」の対象にしない。取り込みが成功した行だけチェック済みにする。

## 誰が置くか

- 人間: 思いつき・設計メモ・「あとで考える」もの
- 寄稿者 AI（ChatGPT / Gemini / ローカル LLM 等）: 編纂権限がないので、知見はここに Markdown で投函する（書式は `CONTRIBUTING.md`）
- 常駐 bot があるなら: サブフォルダを切って投函させる（例: `00_inbox/<bot名>/`）

## ファイルの書式

```markdown
---
type: source
tags: [inbox, 関連タグ]
status: inbox
updated_by: <誰が書いたか>
updated_at: YYYY-MM-DD
---

# タイトル

本文
```

コンパイル済みになったら `status: compiled` と `compiled_to:`（統合先）を付け、`99_archive/inbox-compiled/` へ移す。
