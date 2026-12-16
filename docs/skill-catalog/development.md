# 開発、AI の使い分け、動作確認のスキル

[一覧の読み方と自作スキル](../skills.md)

同じ名前は一行にまとめ、確認された読み込み先を見出しに記載しています。

## 製品付属・外部配布

### Claude Code（CLI 内蔵）

| 名前 | できること |
| --- | --- |
| `batch` | 大きい変更を独立した作業に分けてClaude Codeで進める |
| `claude-api` | Claude APIの資料と作業手順を言語に合わせて参照する |
| `code-review` | Claude Codeでコード差分の問題を確認する |
| `debug` | Claude Codeセッションの診断情報から問題を調べる |
| `doctor` | Claude Codeの導入、設定、拡張を診断する |
| `loop` | 開いているClaude Codeセッションで確認を繰り返す |
| `run` | Claude Codeで開発中のアプリを起動して使う |
| `run-skill-generator` | アプリの起動と確認の手順をプロジェクト用に記録する |
| `verify` | アプリを起動して変更が使えるか確かめる |

### Claude Code（プラグイン）

| 名前 | できること |
| --- | --- |
| `qodo-codebase-wisdom` | コードベースで共有する規則や知識を整理する |
| `qodo-review` | Qodoでコード変更のレビューを行う |
| `qodo-review-notes` | Qodoのレビュー所見をまとめる |
| `qodo-review-resolver` | Qodoのレビュー指摘と対応を照合する |
| `qodo-setup` | Qodoの初期設定を確認する |

### Codex

| 名前 | できること |
| --- | --- |
| `create-statusline` | 作業画面のステータス表示を作る |
| `match-settings-to-the-task` | 作業に合うAIの設定を確認する |
| `openai-docs` | OpenAIの公式資料を調べる |
| `review-agent` | コードの変更をレビュー役に確認させる |
| `skill-installer` | Codexにスキルを追加する |

### Codex・常駐 AI・常駐 AI 構成 1（プラグイン）

| 名前 | できること |
| --- | --- |
| `github` | GitHubのリポジトリや変更提案を取り扱う |

### Codex（プラグイン）

| 名前 | できること |
| --- | --- |
| `codex-security-cloud` | 自分のコードのセキュリティ点検を依頼する |
| `gh-address-comments` | GitHubのレビューコメントを読み、対応を整理する |
| `gh-fix-ci` | GitHubの自動テストの失敗を調べる |
| `orca-chat-visuals` | チャットで表や図などを表示する |
| `plugin-management` | アプリの接続状態やプラグイン設定を確認する |
| `yeet` | GitHubへの変更提案の準備を進める |

### 常駐 AI

| 名前 | できること |
| --- | --- |
| `github-auth` | GitHubへの接続と認可を確認する |
| `github-code-review` | GitHubの変更提案をレビューする |
| `github-issue-to-pr` | GitHubの課題を変更提案につなげる |
| `github-issues` | GitHubで課題を検索、整理する |
| `github-pr-workflow` | GitHubで変更提案を作成または確認する |
| `github-repo-management` | GitHubリポジトリの管理作業を整理する |
| `merge-reconciler` | 複数の変更の重なりを確認しまとめる |
| `plan` | 進め方と検証条件を書き出す |

### 常駐 AI・常駐 AI 構成 1

| 名前 | できること |
| --- | --- |
| `architecture-diagram` | システムの構成を図にする |
| `blocked-page-recovery` | 開けないページを別の許可された経路で確認する |
| `claude-code` | Claude Codeに開発作業を依頼する |
| `codebase-inspection` | コードの入口、構成、関連ファイルを調べる |
| `codex` | Codexに開発作業を依頼する |
| `dogfood` | 利用者と同じ手順で自分たちのアプリを試す |
| `node-inspect-debugger` | Node.jsの実行を途中で止めて状態を確認する |
| `opencode` | OpenCodeに開発作業を依頼する |
| `python-debugpy` | Python の実行を止めて変数や呼び出しを確認する |
| `requesting-code-review` | 変更点と確認事項をまとめてレビューを頼む |
| `sdlc-review` | 開発の要件、変更、検証を一通り見直す |
| `simplify-code` | 変更後のコードを読みやすく整理する |
| `spike` | 実装前に、小さい試作で不確かな点を確かめる |
| `systematic-debugging` | 再現条件と仮説を分けて不具合を絞る |
| `test-driven-development` | 失敗するテストを作ってから動作を直す |

## 配布元が分かる写しと由来未確認の写し

### Claude Code・Codex（プラグイン）

| 名前 | できること |
| --- | --- |
| `skill-creator` | 繰り返す作業のスキルを書く |

### Claude Code・常駐 AI・常駐 AI 構成 1

| 名前 | できること |
| --- | --- |
| `computer-use` | アプリの画面を確認して操作する |

## 由来を確認できていない手順

### Claude Code

| 名前 | できること |
| --- | --- |
| `mcp-builder` | 外部アプリと接続するMCPサーバーを作る |
| `multi-ai-query` | 複数のAIに同じ質問を順に依頼する |

### Claude Code・Codex

| 名前 | できること |
| --- | --- |
| `orca-computer-use` | Orcaからブラウザやアプリ画面を確認する |

### Claude Code と Codex（複数の読み込み口）

| 名前 | できること |
| --- | --- |
| `browser-use` | ブラウザのページを読み、操作する |

### Claude Code・Codex・常駐 AI

| 名前 | できること |
| --- | --- |
| `orca-cli` | Orcaの端末や作業場所を操作する |
| `orchestration` | Orcaの担当AIに仕事を渡し、結果を受け取る |

### Codex

| 名前 | できること |
| --- | --- |
| `ms-store-release` | Microsoft Store向けの提出工程を確認する |

### 常駐 AI

| 名前 | できること |
| --- | --- |
| `kanban-codex-lane` | 作業ボード上でCodexが担当する作業を進める |
| `kanban-orchestrator` | 作業ボードの依存と担当を整理する |
| `kanban-worker` | 作業ボードから割り振られた仕事を進める |
| `macos-computer-use` | Mac上のアプリを画面から操作する |

### 常駐 AI 構成 2

| 名前 | できること |
| --- | --- |
| `coding-agents` | 開発用のAIを使い分ける |

### 常駐 AI・常駐 AI 構成 2

| 名前 | できること |
| --- | --- |
| `native-mcp` | アプリとの接続先や利用可能な機能を確認する |
| `subagent-driven-development` | 開発工程を担当AIと確認役に分けて進める |
| `webhook-subscriptions` | サービスの通知を受け取る仕組みを設定する |
| `writing-plans` | 作業を確認可能な手順に分けて計画を書く |
