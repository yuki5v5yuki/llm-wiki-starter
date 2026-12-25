# Hello Wiki — ネットなしの初回テスト

架空の素材2件を使い、このVaultの中心となる「複数素材 → 1概念ノート」を確認する。外部サイト、ログイン、Gitのpushは使わない。

## AIが行うこと

1. Git で管理している場合は、Vault ルートを確認し、`git --no-optional-locks status --short --untracked-files=all` で既存の変更を確認する。Git を作っていない ZIP の Vault では Git コマンドを省き、対象ファイルの有無と内容を確認する。素材、概念ノート、柱の目次、初回の日誌が既存の未コミット変更と重なる場合は止める
2. `sources/`の2ファイルを`10_sources/articles/`へコピーする。既に同名ファイルがあれば上書きせず止める
3. `20_concepts/INDEX.md`で初期化時に選んだ最初の柱を確認する。初期状態では`getting-started`を使う
4. **このREADMEの合格条件だけを読み、`expected/`はまだ読まずに**、2素材を統合した概念ノートを`20_concepts/<最初の柱>/state-change-notifications.md`へ作る。同名ファイルがあれば上書きせず止める
5. `python3 scripts/wiki-index.py 20_concepts/<最初の柱>/state-change-notifications.md` を実行し、ルートの目次から柱の目次、作ったノートへたどる。この練習では changelog、commit、tag は省く
6. `python3 scripts/wiki-lint.py --quiet`を実行し、`errors=0`を確認する
7. `python3 scripts/wiki-search.py "状態変化"`を実行し、作成した概念ノートが見つかることを確認する
8. 最後に`expected/state-change-notifications.md`と見比べ、足りない観点だけ補う。文面を一致させる必要はない
9. 変更したパスと検証結果を報告する。練習だけを頼まれた場合はここで終える。初期化中なら、下の案内から日誌と記録の手順に戻る

## 合格条件

- 2素材の両方がfrontmatterの`sources:`に入っている
- 「一定間隔ではなく状態変化で通知する」という共通点が説明されている
- 完了、失敗・停止、人の判断が必要な場合を通知対象として区別している
- 架空の素材だけなので、`confidence`は`0.6`以下になっている
- lintが`errors=0`、検索で概念ノートが1件以上見つかる
- 既存のユーザーノート、Gitリモート、エージェントのグローバル設定を変更していない
- 柱の目次に1件だけ追加され、ルートの目次とchangelogは元のまま

## 試した後

初期化中なら、[Step 7](../../SETUP-AGENT.md#step-7-動作確認) に戻って初回の日誌を書く。持ち主が自動コミットを選び、練習の点検を通過した場合だけ、次の5ファイルを個別に指定してローカルに記録する。

- `10_sources/articles/hello-wiki-periodic-notifications.md`
- `10_sources/articles/hello-wiki-state-changes.md`
- `20_concepts/<最初の柱>/state-change-notifications.md`
- `20_concepts/<最初の柱>/INDEX.md`
- `10_sources/journal/YYYY-MM-DD_vault-init.md`

自動コミットを選んでいなければ、練習と日誌は未ステージ・未コミットのまま残す。


概念ノートを最初の見本として残してよい。不要なら、ユーザーが明示した場合だけ次の3ファイルを削除し、柱の目次から該当リンクを取り除く。

- `10_sources/articles/hello-wiki-periodic-notifications.md`
- `10_sources/articles/hello-wiki-state-changes.md`
- `20_concepts/<最初の柱>/state-change-notifications.md`
