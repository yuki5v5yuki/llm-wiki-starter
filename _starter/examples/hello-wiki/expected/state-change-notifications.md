---
type: concept
tags: [hello-wiki, notifications, workflow]
sources:
  - "[[10_sources/articles/hello-wiki-periodic-notifications]]"
  - "[[10_sources/articles/hello-wiki-state-changes]]"
confidence: 0.6
updated_by: codex
updated_at: 2026-09-04
---

# 通知は時間ではなく状態変化で送る

## 今の答え

作業の通知は一定間隔で繰り返すより、受け手が判断や行動を必要とする状態変化に合わせると重要度を見分けやすい。

通知する基本条件は、完了、失敗・停止、人の入力や判断が必要になった時。前回と同じ状態なら通常は通知しない。ただし、長時間変化がないこと自体が異常になる作業では、状態変化とは別に期限超過の条件を置く。

> [!warning]
> 参照元は動作確認用の架空データであり、実運用での効果は未検証。自分の通知履歴で確かめる必要がある。

## 経緯

- 定期通知の素材では、同じ状態の通知を繰り返すと重要な変化を見落とす例があった。状態変化の素材と照らし合わせ、通知条件を整理した。
