---
name: wiki-pipeline
description: >
  wiki-ingest（投函口の未処理 URL を 10_sources/ に取り込み）と compile-wiki（10_sources/ から 20_concepts/ を更新）を
  一気通貫で実行する合体スキル。生素材の取り込みから概念ノートの編纂までを途中確認なしで走り切る。
  ユーザーが「ingest と compile を一気にやって」「Wiki 更新パイプライン」「wiki-pipeline」「Wiki 全部やって」
  「素材取り込みから編纂まで」「Wiki まるごと更新」などと言った場合に使用する。
allowed-tools: Bash(*), Read, Write, Edit, Glob, Grep, WebFetch, Agent, Skill, mcp__playwright__browser_navigate, mcp__playwright__browser_evaluate, mcp__playwright__browser_snapshot, mcp__playwright__browser_click, mcp__playwright__browser_close
---

# Wiki Pipeline スキル（wiki-ingest → compile-wiki 合体）

- **Vault**: `{{VAULT_PATH}}`

## 自走ルール（最重要）

- スキル発動後は**最初から最後まで一気に実行**する
- 作業前のステージ確認、ファイル名検査、承認済みリモートへの同期は Vault の `50_meta/wiki-rules.md` に従う
- 取り込みと編纂の両方で今回のコミットを記録する。同期停止が分かったら、タグ送信や処理済みの書き換えを先に進めずに報告する
- 個々のURLの取得失敗や取り込み0件でも、ローカル素材の編纂を続けられる。Gitの競合や既存のステージを検出した場合は変更を混ぜずに止める

## 実行フロー

### Phase A: wiki-ingest を実行

`wiki-ingest` の手順を実行する（投函口の判定 → 取得 → 保存 → 検査と同期 → 結果の報告）。

### Phase B: compile-wiki を実行

`compile-wiki` の手順を実行する（事前チェック → 素材の差分確認 → 編纂 → INDEXとchangelog → 検査と同期 → 結果の報告）。

差分が 0 件で「新しい素材はありません」となった場合も正常終了として扱う。

### Phase C: 統合レポート

```
=== Wiki Pipeline 完了 ===

[Phase A: wiki-ingest]
  処理件数: N件 / 成功: M件 / 失敗: K件
  追加リンク: 成功 A件 / 失敗 B件
  保存先: 10_sources/articles/

[Phase B: compile-wiki]
  処理した素材: N件
  Inbox: 検出 N件 / 統合 M件 / 保留 K件
  更新した概念ノート: M件 / 新規作成: K件 / 矛盾検出: L件
  コンパイルタグ: compile-YYYYMMDD-HHMMSS
```

失敗があった場合は、それぞれのフェーズで失敗したアイテムを末尾に列挙する。

## 補足

- 引数は受け取らない（`--all` `--topic` `--dry-run` を使いたい場合は `/compile-wiki` を直接呼ぶ）
- ジャーナル記録（`/wiki-journal`）は呼び出さない。必要なら本人が個別に発火させる
