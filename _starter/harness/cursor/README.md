# Cursor Agent 用

追加で入れるものは無い。

- Cursor Agent は Claude Code、Codex と対等な編纂者。リポジトリ直下の `AGENTS.md` を読み、Vault 共通の作法で作業する
- 差分コンパイルは `50_meta/wiki-rules.md` §3 の手動フローをそのまま Agent に指示する:
  「`50_meta/wiki-rules.md` に沿って前回の編纂以降の素材を読み、概念ノートの今の答えと経緯を更新してください。今回のパスを検査してコミットし、運用設定に従って同期してください」
- frontmatter の `updated_by:` は `cursor`、コミットの `Co-Authored-By:` は `Cursor Agent <noreply@cursor.com>`
- Cursor 側の Project Rules を使いたい場合は、`AGENTS.md` の「参照順序」と「何をするにも先にやること」の節をそのまま Rules に貼ればよい。二重管理になるので、貼るなら `AGENTS.md` を正本と決めておく
