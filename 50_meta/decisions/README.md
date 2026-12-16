---
type: meta
tags: [decision, adr]
updated_by: codex
updated_at: 2026-12-14
---

# 決定記録（ADR）

案を比べて何かを選んだときや、今のやり方をやめたときに、決定と理由を1件1ファイルで残す。後から来た人やAIが、同じ議論をやり直す前に当時の事情を確認できる。

1. [ひな形](../../40_templates/decision-template.md)をコピーして `NNNN-short-title.md` と名付ける。4桁の番号は再利用しない。
2. 状況、選択肢、決定、理由、結果、見直す条件を書く。AIが下書きし、`deciders` には決めた人を書く。詳しい経緯はジャーナルへリンクする。
3. 決まったら `accepted` とし、下の表に加える。決定を変更したら、元の記録を `superseded` にして新旧を相互にリンクする。検討中なら `proposed` とする。

| 番号 | 決定 | 状態 |
| --- | --- | --- |
| [0001](0001-start-with-a-local-inbox.md) | URLの受付はローカルの投函箱から始める | accepted（サンプル） |
