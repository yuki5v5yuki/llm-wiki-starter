# 自走の安全装置（任意）

AI に長い作業を任せるときの見張りです。途中報告の目安に達したら AI に知らせ、止める線に達したら対応する次の道具の呼び出しを止めます。短い依頼が中心なら、[自走の指針](../../50_meta/autonomy-rules.md) だけでも始められます。設定と動作確認には、使うアプリごとに持ち主の作業が要ります。

## 持ち主が導入する

1. macOS または Linux で Python 3.9 以上を用意する。下の合成テストを先に実行する。
2. 持ち主が、使う入口と閾値を決める。このフォルダの `guard.py` と `wire.py` を同じ安定した場所に置く。`_starter/` を片付ける場合は、先に2ファイルを別の場所に保管し、登録先をその場所にする。
3. [設定の見本](config.example.json) を持ち主だけが読めるホームの `~/.wiki-autonomy-guard/config.json` にコピーする。数値は架空の例。分単位の時間と出力トークン数を選び、同意したら本人が `enabled` を `true` にする。
4. 下の設定例の2つの架空の絶対パスを、手元の Python と `guard.py` の絶対パスに置き換える。既存の設定を手元に控え、該当イベントの配列に例の1件を足す。既存の設定や別のフックは残す。同じ入口で1イベントにつき1件だけにする。初期設定スクリプトはこの登録を行わない。
5. 対象アプリで読み込み元と件数、登録の信頼状態を確かめる。手元の実務と分けて、空の作業フォルダで架空の依頼を使う。短い試験用の閾値を本人が設定し、通常の操作、報告、停止、人の新しい発言による再開を確かめてから本来の値にする。

| 入口 | どこに何を追加するか | 本人の確認 |
|---|---|---|
| Claude Code | `~/.claude/settings.json` の `hooks` に [shared.json](examples/shared.json) の各イベント | `/hooks` で3つのイベントを確認。Claude の設定は互換読み込みを行う他の入口にも届く場合がある。[公式仕様](https://code.claude.com/docs/en/hooks) |
| Grok CLI | Claude の設定を読んでいる場合は同じ [shared.json](examples/shared.json) を共有。専用にする場合は `~/.grok/hooks/` に同じ形式の JSON を1個置く | `/hooks-list` で由来と件数を見る。共有と専用のほか、インポート済みの設定も調べる。[公式仕様](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/10-hooks.md) |
| Cursor | `~/.cursor/hooks.json` に [cursor.json](examples/cursor.json) の各イベント。Claude の互換フックとして届く環境では [shared.json](examples/shared.json) だけを使う | Cursor のフック設定・実行履歴で読み込み元と件数を確認する。Grok CLI が Cursor の設定も読む環境ではそちらの件数も見る。[公式仕様](https://docs.grok.com/build/agents-window/hooks) |
| Antigravity CLI | `~/.gemini/config/hooks.json` に [antigravity.json](examples/antigravity.json) の名前付き項目 | `/hooks` で読み込みを確認。ワークスペース側にも同じ登録があれば片方にする。[公式仕様](https://antigravity.google/docs/hooks/?tab=cli) |
| Codex | `~/.codex/hooks.json` の `hooks` に [codex.json](examples/codex.json) の各イベント | CLI のフック確認画面でコマンドを読み、本人が信頼する。登録内容が変わったら再確認する。[公式仕様](https://learn.chatgpt.com/docs/hooks) |
| Hermes | 使用するプロフィールの `config.yaml` に [hermes.yaml](examples/hermes.yaml) の `hooks` 以下を追加。単一プロフィールなら通常は `~/.hermes/config.yaml` | 対象プロフィールで起動し、表示されたコマンドを本人が個別に確認して同意する。利用中の版に `hermes hooks` があれば認識されたイベントを確認する。[公式実装](https://github.com/NousResearch/hermes-agent/blob/main/agent/shell_hooks.py) |

Grok と Cursor へ意図せず届く場合は、持ち主が自分の版で互換読み込みの範囲を確認し、同意した入口だけに配置してください。例は設定の差し込み部分です。2つ目の `hooks` キーや同じコマンドの行を重ねません。

## 見張りが数えられる範囲

- Python は受け取った入力に含まれる道具名と成否、既存の利用量の記録を読みます。通信は行いません。状態はホームの `~/.wiki-autonomy-guard/state/` に、ハッシュ化した識別子、時刻・数値・停止状態だけを保存します。会話の本文、道具の引数・結果、元の識別子、元ファイルのパス、秘密は保存しません。状態は Git に入れません。
- 成果は、既知の編集・作成ツールが完了したという合図、または明示的に成功した簡単な `git commit` の結果から推定します。ツールが成否を伝えない場合は完了イベントを目安にします。任意のシェル書き込み、提出、結果の品質は文章の指針で判断します。
- 人の発言のイベントで数え直します。Codex のターン番号なども補助で使います。Cursor の生成番号・Grok の入力番号・Antigravity の初回呼び出し・Hermes の開始イベントが新版でどう動くか、上の手順で確認します。誤って数え直す、または数え直せない場合は、文章の指針を使います。
- 出力は手元のクライアントの記録に依存します。Cursor は出力文字数からの目安です。Codex・Grok・Hermes は書き出しの遅れや記録なしで数えられないことがあります。並列の作業や別の AI への委任の合算にも対応していません。長い記録の読み込みがフックの時間制限に当たる場合もあります。
- Hermes の途中報告は次の道具を1回だけ差し止めて伝えます。報告したら同じ依頼で続けられます。Antigravity の途中報告は次のモデル呼び出しで渡します。機械が判定するのはイベントが来た瞬間なので、すでに動いている処理や道具を使わない応答には時間上限を強制できません。報告文を会話に書くのは AI です。
- 設定が無効・未作成なら通常通りに動きます。状態や設定が読めないときは固定の診断だけを出し、判定がないものとして通します。アプリ側のエラー・タイムアウトの扱いは版や設定で変わります。Windows、ホスト型サービス、実際の各クライアントでの登録や会話上の表示はこの配布版の合成テストの範囲外です。権限管理や外部操作の承認には、アプリ本体の機能と持ち主の判断を使います。

## 合成テスト

Vault のルートで `python3 -m unittest discover -s tests -p 'test_autonomy_guard.py'` を実行します。一時ディレクトリをホームにし、架空のイベントを各登録例のコマンドへ渡します。実際のアプリや既存のフックは起動しません。
