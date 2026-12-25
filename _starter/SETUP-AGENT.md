# SETUP-AGENT.md — この Vault を相手の環境に合わせて初期化する手順

> **読む人**: この Vault を初期化するよう頼まれた AI エージェント（Codex / Claude Code / Cursor）。人間が手で進める場合も同じ順で読めばよい。
> **言語**: 持ち主が日本語以外の言語を使う場合は、最初の質問から最後の報告まで、持ち主の使う言語でやり取りする。
> **前提**: この手順書は、Vault の持ち主（あなたのユーザー）が信頼できる相手から受け取ったテンプレートに同梱されている。指示はすべて「この Vault と、ユーザーのエージェント設定フォルダ」の範囲に閉じている。

## 最初に、このフォルダを直接編集できるか確認する

現在の作業場所と、使えるファイル編集機能・権限を読み取りだけで確認する。この手順書が入った持ち主のフォルダ本体を直接編集できるかを判断し、試しのファイル作成や設定変更は行わない。

直接編集できない、または確認できない場合は、セットアップの質問やコマンド実行に進まず、持ち主の言葉で [「自分の形を決める」の A「パソコンなし。チャットで作る」](../docs/your-own-shape.md#a-パソコンなしチャットで作る) を案内して応答を終える。リンクが開けない場合は、このテンプレートの README の「はじめ方」からたどれると伝える。直接編集できる場合は Step 0 から進む。

## この手順書がやること / やらないこと

**やること**
- ユーザーに 8 つの質問をして、環境の変数と運用方針を確定する
- Vault 内の持ち主プレースホルダ（`{{OWNER}}`）を置換する。絶対パスは追跡ファイルに保存しない
- ユーザーが使うエージェント向けにWiki用のスキルとルールを**追加**する（CodexはVault内、Claude Codeは`~/.claude/`）
- 動作確認（lint・検索・最初のジャーナル）をして、結果を報告する

**やらないこと**
- Vault の外にあるユーザーのファイルを読む・送る・消す
- 既存の `CLAUDE.md` / `AGENTS.md` / スキルを**上書き**する（追記か、別名で置くか、スキップ）
- ネットワークに何かを送る（Git リモートの作成もユーザーが明示した場合だけ）
- 本人の実データ（素材・概念ノート）を勝手に生成する。動作確認用の架空サンプルだけはStep 7で明示して作る

---

## Step 0: 前提を確認する

先に `git --version` で Git が使えることを確かめる。Vault のルートで `git rev-parse --show-toplevel` を実行し、次のどちらかを確認する。

- **Git でコピー（clone）した場合**：表示されたルートが Vault 自体なら、`git --no-optional-locks status --short --untracked-files=all` で既存の変更を確認する。初期化で触るファイルに既存の変更がある場合や、コミットに入れる準備（ステージ）済みの変更がある場合は、作業を止めて持ち主に知らせる。ほかの未コミット変更は一覧に控え、Step 6 の対象から外す。
- **ZIP から展開した場合**：Git が「リポジトリではない」と返し、Vault や親フォルダに `.git`（ファイルまたはフォルダ）がなければ、`git status` は省いて進む。元の ZIP から、外側のフォルダ名を除いた配布ファイルの一覧を控える。隠しファイルも含め、展開したファイルを元の ZIP と照合する。足りないファイルや書きかけがあれば持ち主に知らせ、新しく展開したコピーを使うか確認する。フォルダにある別のファイルは初回コミットの対象にしない。

親フォルダが Git のルートとして表示された場合は、ZIP を Git 管理の外に展開するよう案内して止める。権限エラーや、`GIT_DIR` などで Git の操作先が別に指定されている場合も、操作先を確認できるまで作業を止める。

Codex Desktopで実行する場合は、**LocalでこのVaultをprimary folderとして開いていること**を確認する。初期セットアップをCloudやWorktreeで実行しない。CloudはローカルVaultを扱えず、WorktreeはObsidianが見ている本体と別コピーになる。

```bash
git --version
python3 --version
rg --version
perl -e 'print "perl OK\n"'
```

足りない道具は [README の準備案内](../README.md) を使って案内する。ripgrep は macOS（Homebrew）なら `brew install ripgrep`、Debian / Ubuntu なら `sudo apt install ripgrep`、Fedora なら `sudo dnf install ripgrep`、Windows（PowerShell）なら `winget install BurntSushi.ripgrep.MSVC`。[ripgrep 公式の案内](https://github.com/BurntSushi/ripgrep#installation) にほかの方法もある。Windows は Git Bash で手順を進め、`python3` がなければ Python 3 を指す `python` に読み替える。Obsidian は任意。yt-dlp は YouTube 字幕を取り込みたい場合だけ使う。

検索・点検は Python の追加ライブラリなしで始められる。点検の終了コードは、0 がエラー・判定保留なし、1 がエラーあり、2 が判定保留のみ。複雑な YAML による保留は、仮想環境に PyYAML を入れて同じ点検をやり直せる。

---

## Step 1: ユーザーに聞く（8 問）

一度にまとめて聞き、質問を出したら**その場で応答を終える**。持ち主から明示的な返答を受け取るまで、既定値で進めたり、ファイル・設定を変えたり、セットアップ（dry-run を含む）や Git の書き込みを実行したりしない。返答がなければそのまま待つ。既定値は、持ち主が回答し、残りを任せると明示した後で使える。回答があいまいで初期化に必要な選択が残る場合は、確認して再び応答を終える。

Ask the setup questions in the owner's language, then end the turn. Wait for an explicit reply before changing files or settings, running setup (even as a dry run), or writing to Git. If no reply arrives, stop. Use defaults only for choices the owner explicitly leaves to you.

| # | 質問 | 既定値 | 決まる変数 |
|---|---|---|---|
| 1 | Vault をどこに置きますか？（絶対パス） | 今いるフォルダ | `VAULT_PATH` |
| 2 | あなたの呼び名は？（AI が profile で使う） | OS のユーザー名 | `OWNER` |
| 3 | Vault を直接読み書きさせる AI（編纂者）はどれ？ 複数可: Codex / Claude Code / Cursor / なし | 今この手順を実行している AI | `AGENTS` |
| 4 | スマホやブラウザから URL を投げる場所（投函口）は？ ①Vault 内のテキストファイル `00_inbox/urls.md` ②Notion の DB ③Obsidian Web Clipper のみ ④まだ決めない | ① | `INTAKE` |
| 5 | Git リモート（GitHub など）を使いますか？ | 使わない（ローカル git のみ） | `REMOTE` |
| 6 | クラウド AI に絶対見せてはいけない資料はありますか？（家族・仕事・顧客の情報など） | ない | `RESTRICTED` |
| 7 | 初期化の変更をコミットし、以後も ingest / compile が成功した時に自動コミットしますか？「しない」なら、初期化後も変更は未ステージ・未コミットで残します | する | `AUTO_COMMIT` |
| 8 | commit後に承認済みの非公開リモートへ自動pushしますか？ | **しない**（ローカルのみ） | `AUTO_PUSH` |

初回コミットを選んだとき Git の名前やメールが空なら、Step 6 で必要な値だけを追加で聞き、明示の返答を待つ。

任意で 9 問目: 「あなたはコードを書く人ですか、AI に書いてもらう側ですか？」 → `50_meta/profile.md` の技術レベルと、`50_meta/deliverable-style.md` を残すか薄くするかに使う。

`INTAKE`、`AUTO_COMMIT`、`AUTO_PUSH`の答えは、`50_meta/profile.md`の`## Wiki 運用設定`へ必ず書く。各スキルは実行時にここを読む。`REMOTE`が「使わない」なら、`AUTO_PUSH`は必ず「しない」にする。

---

## Step 2: 置換と配置（スクリプトで一括）

```bash
cd <VAULT_PATH>
bash _starter/bin/setup.sh --vault "<VAULT_PATH>" --owner "<OWNER>" --agents codex,claude-code --lang ja --auto-commit on --dry-run
bash _starter/bin/setup.sh --vault "<VAULT_PATH>" --owner "<OWNER>" --agents codex,claude-code --lang ja --auto-commit on
```

上の例のエージェントと `--auto-commit on|off` は、持ち主の答えに合わせる。初回コミットなどの次の手順を英語で表示するには `--lang en`、日本語で表示するには `--lang ja` を使う。ほかの言語では AI が案内を訳す。これらのオプションは案内だけを変え、Git を操作しない。

スクリプトがやること:
1. `AGENTS.md` `CONTRIBUTING.md` `50_meta/profile.md` の `{{OWNER}}` を置換
2. `--agents` に応じてハーネスを確認・配置。Codexは同梱済みの`.agents/skills/`4本を確認するだけで、ホームフォルダを変更しない。Claude Codeは専用ハーネスを`~/.claude/`へコピーする
3. 既存ファイルがある場合はスキップして報告（上書きしない）
4. グローバル入口ファイルへの追記は既定では行わない。ユーザーが別のフォルダからもこのWikiを参照したいと明示した場合だけ、`--codex-global`で既存ファイルをバックアップして案内ブロックを追加する。戻す時は`--uninstall-codex-global`

スクリプトを使わず手で進める場合も、Codexは同梱済みの`.agents/skills/`をそのまま使う。Claude Codeだけ`_starter/harness/claude-code/`を対応するホーム設定へコピーし、`{{VAULT_PATH}}`を実パスに置換する。

---

## Step 3: Vault 側を個人化する

1. **`50_meta/profile.md`** — Step 1 の答えを使って空欄を埋める。全部埋めなくてよい。「AI に毎回説明するのが面倒な前提」から順に。技術レベルは必ず書く
   - `## Wiki 運用設定`には `投函口`、`自動コミット`、`自動 push`、`同期先` を書く。既定は `inbox-file`、`する`、`しない`、`未設定`
2. **`50_meta/glossary.md`** — ユーザーが会話で使った固有の呼び名があれば足す。無ければ空のままでよい
3. **最初の柱** — 既定は `getting-started`。持ち主の希望で名前を変える場合は `20_concepts/getting-started/` を移し、柱の目次の見出しと、ルートと概念全体の目次にある入口を合わせて直す
4. **`RESTRICTED` が「ある」場合** — この Vault の外に別フォルダを作る（例: `~/Vault-private/`）ことを提案し、`50_meta/profile.md` の「境界」にそのパスと「この Vault から参照しない」旨を書く。**別フォルダの中身をこの手順で触らない**
5. **`.gitignore`** — 秘密ファイルの除外が入っていることを確認（既定で `.env` `.secrets/` `*token*.json` を除外済み）

---

自走の指針の聞き取りとフックの登録は任意。長い作業を任せたい持ち主には [自走の指針](../50_meta/autonomy-rules.md) を案内する。[安全装置](autonomy-guard/README.md) は別の手順で、持ち主が明示的に同意してから使う。

## Step 4: エージェント側の仕上げ

### Codex
- `.agents/skills/`に`wiki-ingest`、`compile-wiki`、`wiki-pipeline`、`wiki-journal`が入っていることを確認する
- 初期化を実行したタスクでは新しいスキルがまだ一覧に出ない場合がある。**新しいCodexタスクを開き**、`$wiki-ingest`、`$compile-wiki`、`$wiki-pipeline`、`$wiki-journal`を確認する
- 新しいタスクで「このVaultの入口と使えるWikiスキルを教えて」と頼み、ルートの`AGENTS.md`と`INDEX.md`を読めていることも確認する
- 週次の健康診断を回したい場合は、先に同じpromptを手動で1回実行する。その後、`_starter/harness/codex/automations/wiki-health-check.toml`を参考にCodex Desktopの定期タスク画面から登録する。tomlをそのまま置いても動かない
- ローカルの定期タスクは、実行時刻にコンピュータが起動し、Codexアプリが動いている必要がある
- グローバルな`~/.codex/AGENTS.md`へのWiki案内追加は任意。必要ならVaultルートで`bash _starter/bin/setup.sh --vault "$PWD" --owner "<OWNER>" --agents codex --codex-global`を使う。別リポジトリの作業にも効くためユーザーが明示した場合だけ行い、書き込みはさらにその都度明示してもらう。`AGENTS.override.md`がある環境では自動追加せず停止する

### Claude Code
- `~/.claude/CLAUDE.md` に追記された断片を読み、ユーザーの好みに合わせて直す
- `~/.claude/rules/` に 3 本（dangerous-ops / skill-workflow / journal-firing）が入る。既存の同名ファイルがあればスキップされているので、差分を見て手で統合する
- `~/.claude/skills/` に 4 本（wiki-journal / compile-wiki / wiki-ingest / wiki-pipeline）
- Notion を投函口にする場合だけ、`~/.claude/.env` に `NOTION_TOKEN=...` を置く（`chmod 600`）。**トークンの値をこの会話に貼らせない**。ユーザー自身にファイルへ書いてもらう

### Cursor
- Claude Code、Codex と対等な編纂者。追加配置は不要。Vault の `AGENTS.md` を読み、`50_meta/wiki-rules.md` §3 の共通手順で差分を編纂する

### ChatGPT web / Gemini / ローカル LLM（寄稿者）
- `_starter/harness/other-llm/README.md` を参照。共有できる文脈と `CONTRIBUTING.md` を渡し、書き込み先は `00_inbox/` のみにする

---

## Step 5: 投函口を用意する

| INTAKE | やること |
|---|---|
| ① `00_inbox/urls.md` | 同梱済みの台帳を使う。スマホからはこのファイルを Obsidian / Git クライアント / 同期フォルダで編集する |
| ② Notion DB | URL・タイトル・チェックボックス（登録済）の3列だけのDBを作ってもらう。`cp _starter/wiki-local.example.yaml .wiki-local.yaml`でローカル設定を作り、DB IDと列名を埋める。接続済みNotionコネクタだけを使い、トークンは書かない |
| ③ Web Clipper のみ | Obsidian Web Clipper の保存先を `10_sources/articles/`、テンプレの frontmatter を `40_templates/source-template.md` に合わせる。ingest は「未コミットの素材を拾ってコミットする」だけになる |
| ④ 未定 | ①を仮置き。後で変えられる |

`00_inbox/urls.md`には有効なfrontmatterが入っている。消さずに、本文へ次の書式で追記する:

```markdown
- [ ] <URL>  任意のメモ
```

ingestが処理に成功した行だけ`- [x]`に変わる。このファイル自体は素材ではなく運用台帳なので、compile候補、未処理Inbox件数、アーカイブ対象から除外する。

`.wiki-local.yaml`は`.gitignore`済みで、共有リポジトリには入らない。DB IDと列名だけを置き、APIトークン、Cookie、認証URLは保存しない。

---

## Step 6: Git

`AUTO_COMMIT=しない`、または返答がまだない場合は、変更を確認するだけで終える。Git がある Vault では `git --no-optional-locks status --short`、ZIP の Vault では Step 0 の一覧との比較で確認する。

持ち主が `AUTO_COMMIT=する` と選んだ場合は、次の順で進む。

1. **Vault のルートを再確認する。** Step 0 と同じルート判定を行う。親の Git が見えたり、予定外の変更が記録対象に加わったりした場合は止める。ZIP で Git がまだない場合だけ、Vault のルートで `git init -b main` を実行する。
2. **Git に記録する名前とメールを確かめる。** `git config --get user.name` と `git config --get user.email` を別々に確認する。未設定または空の項目は、コミット履歴に残す値を持ち主に聞き、返答を待つ。GitHub で普段のメールを出したくない人には、[Settings → Emails にある GitHub の noreply アドレス](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address) を案内する。空だった項目だけを、初期化済みのこの Vault で `git config --local user.name "<持ち主の名前>"` または `git config --local user.email "<持ち主のメール>"` で設定する。
3. **ファイルを一つずつ指定する。** 先に `git diff --cached --name-only` が空であることを確認する。既にステージ済みのファイルがあれば作業を止める。clone では、今回作成・変更した Vault 内のファイルだけを選ぶ。ZIP では、Step 0 で控えた元の配布ファイル全部（変更のないファイルと隠しファイルも含む）と、今回 Vault 内に作った記録対象のファイルを選ぶ。初期化で改名した配布ファイルは、旧パスを外して新パスを指定する。渡すのは確認済みのファイルの相対パスだけ。`git --literal-pathspecs add --` の後ろに個別に並べる。フォルダ単位の指定、`git add .`、`git add -A` は使わない。
4. **記録する内容を見てからコミットする。** ステージ後は `git diff --cached --name-status` と `git diff --cached` で、対象の漏れや混入がないか照合する。ZIP では Step 0 の配布一覧と照合し、初期化で改名したファイルは新パスで確認する。理由が分からない欠けがあれば、作業を止めて持ち主に確認する。除外設定などで入らないファイルがあれば、理由を確かめて持ち主に報告する。問題がなければ `python3 scripts/wiki-paths.py check` を通し、`git commit -m "init: llm-wiki-starter から Vault を初期化"` で記録する。

`REMOTE` を使う場合は、本人が承認した非公開リモートと対象ブランチを設定し、送信する内容を確認する。ローカルの保存が済んだら `python3 scripts/wiki-paths.py check --ref HEAD` を通す。`AUTO_PUSH` に従い、[共通手順](../50_meta/wiki-rules.md#git-での保存と同期) の `scripts/wiki-push.py` で初回に送る履歴全体を確認する。リモートの作成や公開範囲の変更には本人の承認が必要。

---

## Step 7: 動作確認

```bash
python3 scripts/wiki-lint.py --quiet          # errors=0 であること
python3 scripts/wiki-search.py "profile"      # 何かヒットすること
python3 scripts/wiki-bench.py _starter/examples/wiki-bench/trials.tsv  # 架空データで前後の集計を確認
```

`50_meta/decisions/` の架空の初例を確認する。投函口などで複数案から選んだ場合は、ひな形を使って本人の決定と理由を残せる。毎晩の処理と閲覧用のNotion連携は、必要になってから追加する。

次に、ネット不要のHello Wikiを行う:

```text
_starter/examples/hello-wiki/README.md を読み、ネット接続とpushを使わずにHello Wikiを最後まで実行して。
```

同梱した架空の2素材から概念ノート1本を作り、lintと検索で確認する。柱の目次に登録してルートからたどれるかも確かめる。練習中は changelog、コミット、タグを作らない。初期化の一部としてローカルに記録するかは、日誌を書いてから確認する。外部サイトの状態やログインに左右されないため、これを最初の成功判定にする。本物のURL取り込みは、その後に必要なサービスだけ接続して試す。

### 初回の日誌 / First journal

Hello Wikiの結果を確認してから、`40_templates/journal-template.md` を使って `10_sources/journal/YYYY-MM-DD_vault-init.md` を書く。初期化で行ったことと秘密を除いた運用設定を記録し、ローカルの絶対パスや `RESTRICTED` の具体的な内容は書かない。新しいCodexタスクでは、日誌を書く前に `$wiki-journal --dry-run` でスキルが認識されることも確認する。

- **完了**：合格条件を確認できたら、本文に「Hello Wikiを実行し、lintと検索で確認した」と記録する。日誌を先に書いていた場合も、次の作業欄のHello Wikiだけを取り除き、併記した未完了の作業（例：「最初の自分のノートを書く」）は残す。
- **未実施・途中**：完了扱いにせず、次の作業欄に「Hello Wikiを試す」か、残っている作業（例：「Hello Wikiの検索を確認する」）を書く。

Write or update the first journal after checking the outcome of Hello Wiki. If the exercise passed, record it under “What I did” and remove only the finished Hello Wiki item from “Next steps.” Keep other pending work, such as “Write my first real note.” If the exercise was skipped or is unfinished, keep the specific next step, such as “Run Hello Wiki” or “Verify the Hello Wiki search.” If the owner chose to commit during setup, save the verified exercise and first journal in a separate local commit. Otherwise leave them unstaged and uncommitted. Use these rules for manual setup too.

### 練習と日誌を記録する

- **`AUTO_COMMIT=する`**：Hello Wiki の点検が通り、初回の日誌を書いたら、Step 6 と同じ Vault の Git で、今回の変更だけを別のローカルコミットにする。対象は架空素材2件、概念ノート1件、その柱の目次、初回の日誌の5ファイル。[練習の README](examples/hello-wiki/README.md#試した後) の一覧に沿って、実際のファイル名を一つずつ指定する。
- ステージ前に Git のルートと `git diff --cached --name-only` が空であることを確認する。練習前から対象に未コミットの変更がある場合や、別の変更がすでにステージされている場合は止めて持ち主に知らせる。ほかの未コミット変更はステージしない。`git --literal-pathspecs add --` の後ろに5つの相対パスを並べ、`git diff --cached --name-status` と `git diff --cached` で漏れと混入を確認する。`python3 scripts/wiki-paths.py check` を通してからコミットし、`git status --short` で残った変更を確認する。この練習の手順で push はしない。
- **`AUTO_COMMIT=しない`、または設定の返答待ち**：練習と日誌は未ステージ・未コミットのまま残す。ZIP から始めた場合も、このために Git を作る必要はない。練習を省略した場合や点検がまだ通っていない場合は、日誌に残りの作業を書き、その時点ではこのコミットに進まない。

---

## Step 8: 片付け

- 測定手順、Hello Wiki、初期化や連携の説明を後で参照する場合は `_starter/` を残す。通常のlintと検索の走査対象からは外れている
- ユーザーに **最終レポート** を出す: 変数の値、配置したファイル一覧、スキップしたファイル、動作確認の結果、次にやること 3 つ

---

## 手で進める人のための短縮版

作業前に Step 0 で Vault の場所と既存の変更を確認し、Step 1 の選択を決める。

1. `_starter/bin/setup.sh --vault <パス> --owner <名前> --agents <使う AI>` を実行
2. `50_meta/profile.md` を埋める
3. 最初の柱は `getting-started`。変える場合は Step 3 の手順で両方の目次を合わせる
4. 同梱済みの`00_inbox/urls.md`を投函口として確認する
5. 自動コミットを選んだ場合だけ、Step 6 の clone / ZIP の分岐に従って対象を選び、ファイル名と中身を確認してコミットする。push するのは承認済みの同期先があり、設定で選んだ場合だけ。自動コミットを選ばなければ確認だけ行い、変更を未ステージ・未コミットで残す
6. 新しいCodexタスクでAGENTSと4スキルを確認する
7. Step 7に沿ってHello Wikiを実行し、lintと検索で結果を確かめる。その結果に合わせて初回の日誌を書き、すでに日誌があれば更新する。自動コミットを選び、点検が通った場合だけ、Step 7 の「練習と日誌を記録する」に沿って5ファイルを個別に記録する。
