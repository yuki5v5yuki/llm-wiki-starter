# 確認が必要な操作（必ず本人に聞くこと）

- 本人の作業ファイルやディレクトリの再帰削除
- git force-push（通常の push は Wiki の承認済み同期先と運用設定に従う）
- git reset --hard / git clean -f
- npm publish / cargo publish 等パッケージの公開
- 管理者権限（sudo）を使うコマンド
- データベースの DROP / DELETE / TRUNCATE 操作
- 本番環境への操作
- .env や秘密鍵など機密ファイルの変更
- Git リモート（GitHub リポジトリ等）の新規作成・公開設定の変更
