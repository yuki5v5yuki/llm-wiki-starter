# llm-wiki-starter

**何に使うかは、あとから決まっていい。**
気になった曲のリンク、いつか買いたいもの、前に試して分かったこと。残すときは、それが何の役に立つか分からなくても大丈夫です。
あとで何かやりたくなったとき、自分もAIも、そこから話を始められます。前に調べたことを探し直す時間や、自分の事情を説明し直す手間が減って、そのぶん「じゃあ、やってみよう」に早く進める。何をやりたくなるか分からないうちから、知ったことや試したことを、自分があとで見つけられる場所に残しておく。私にとって、それは暮らしのインフラのようなものです。このWikiはその一例です。いつものメモ帳でも、ブックマークでも、自分に合う形で始められます。

Wiki を作る前に、[いつもの AI に一問だけ聞いてもらう](./docs/first-question.md)ことができます。リンク先の文を普段のチャットに貼ってみてください。

**記事やメモを入れると、AI が読み比べて、あとから探せる自分用の Wiki にまとめてくれます。**

作者の実例は [今のAI構成図](./docs/my-ai-setup.md#routes)、[説明し直さずに済むまでの経緯](./docs/my-ai-setup.md#why-it-changed)、[現在地と、このあと](./docs/now.md) から読めます。

パソコンでセットアップする前に、[Git](https://git-scm.com/install/)（変更の記録）、[Python 3](https://www.python.org/downloads/)（Wiki の道具を動かす）、[ripgrep](https://github.com/BurntSushi/ripgrep#installation)（検索）を用意します。ターミナルで `git --version`、`python3 --version`、`rg --version` がそれぞれ表示されれば準備できています。Windows では Git Bash を開き、`python3` がなければ `python --version` で Python 3 を確認します。

## はじめ方

どの形でも大切にしてほしいのは、次の点です。使う道具や置き場所は、自分に合わせて変えてかまいません。

- 自分で持ち出せる形で保存し、元の資料とまとめを分けて出典を残す。
- 入口の目次は短く保ち、個別ノートはテーマ別の目次で案内する。集めた資料の受付箱は1つにする。
- 運用を決めたら、あとで見直せるよう理由を数行で残す。

パソコンがない人や、AI がフォルダを編集できない人も、まず [自分の形を決める](./docs/your-own-shape.md) へ。スマホとチャットから始める方法、週1回の整理、手元だけに置く方法を選べます。以下の5分セットアップは、パソコンで対象のフォルダを直接編集できる AI を使う場合の流れです。

まず1件、記事や曲を残してみるなら [気になったものを1件だけ保存する](./docs/first-capture.md) へ。感想は空欄のまま、あとで見返せます。

1. この GitHub ページの **Use this template** で自分用のリポジトリを作り、パソコンにコピー（clone）する。日記や仕事のメモを入れるなら **Private（非公開）** を選ぶ。GitHub のアカウントを使わずに始めるなら **Code → Download ZIP** で保存し、ほかの Git 管理フォルダの外に展開する。初回の記録を作るときに使うので、元の ZIP は残しておく。
2. ファイルを編集できる AI でそのフォルダ自体を開き、「`_starter/SETUP-AGENT.md` を読んで、このフォルダに私の Wiki を作って」と頼む。AI が設定を質問するので、答えてから作業を始めてもらう。
3. 初期化後、新しい AI タスクで `INDEX.md` と `50_meta/profile.md`、使う Wiki スキルが見えるか確かめる。[Hello Wiki](./_starter/examples/hello-wiki/README.md) で練習し、同じフォルダを Obsidian で開く。

長い仕事を AI に任せる人は、[自走の指針](50_meta/autonomy-rules.md) で途中報告と停止の目安を決められます。手元での[安全装置](./_starter/autonomy-guard/README.md)は、使う人が自分で確認して追加する部品です。

### 5分でセットアップを始める

```mermaid
flowchart TD
  T["テンプレを使う<br/>clone か ZIP"] --> P["AI で開く<br/>一文を貼る"]
  P --> Q["AI の質問<br/>必須 8 問<br/>任意 1 問"]
  Q --> R{"持ち主の回答<br/>そろった？"}
  R -->|いいえ| W["応答を終える<br/>書き込みなし<br/>返事を待つ"]
  W -.->|明示の返事| R
  R -->|はい| S["Wiki を初期化<br/>setup.sh など<br/>profile 記入<br/>テーマを決める"]
  S --> C{"自動コミット？"}
  C -->|する| G["初回コミット"]
  C -->|しない| N["未コミット<br/>変更は残す"]
  G --> H["Hello Wiki<br/>点検と検索"]
  N --> H
  H --> J["初回の日誌<br/>結果を書く"]
```

初回コミット後に送信するのは、持ち主が承認した非公開の同期先があり、自動 push を選んだ場合だけです。

### Hello Wiki の例

同梱の架空の素材2件を読み比べて、両方にリンクした概念ノートを1件作ります。

| 素材の抜粋 | まとめた概念ノートの抜粋 |
|---|---|
| 「1日の通知18件のうち、人が確認する必要があったのは完了2件と停止1件だけだった。」<br>「3日間に届いた24件を調べると、実際に状態が変わったのは4件だった。」 | **通知は時間ではなく状態変化で送る**<br>「前回と同じ状態なら通常は通知しない。ただし、長時間変化がないこと自体が異常になる作業では、状態変化とは別に期限超過の条件を置く。」 |

## Start here in English

For a phone-only or manual setup, see [Choose your own setup (Japanese)](./docs/your-own-shape.md).

This template helps you build a personal wiki that your AI assistants can share. Save an article or a note, then ask your AI to connect it to what you already know. It keeps the original and writes a **concept note** that brings together what different sources say about one topic. Any assistant you give access to the folder can pick up where the last one left off.

You can start with **one AI assistant** that can edit files. The wiki itself uses plain Markdown files and Git to track changes. You can read it in Obsidian or any text editor. You don’t need to write code.

Read [Nine months of building a wiki with AI](./docs/nine-months.en.md) for the story, or use the [guide to choosing components](./docs/components.md) to decide what you can skip.

Before setup, install [Git](https://git-scm.com/install/), [Python 3](https://www.python.org/downloads/), and [ripgrep](https://github.com/BurntSushi/ripgrep#installation). Check them with `git --version`, `python3 --version`, and `rg --version`. On Windows, open Git Bash and use `python --version` if `python3` is unavailable.

Use **Use this template** to create your own repository and clone it. Choose **Private** for personal notes. You can also choose **Code → Download ZIP**, extract it outside any existing Git repository, and keep the original ZIP for the optional first commit. Open the folder itself in your AI assistant and give it the [setup guide](./_starter/SETUP-AGENT.md) with this request.

> Read `_starter/SETUP-AGENT.md` and set up a personal wiki for me in this folder.

See [the author's current AI setup](./docs/my-ai-setup.en.md#routes) and [how the wiki cut down on retelling the backstory](./docs/my-ai-setup.en.md#why-it-changed).

In the bundled [Hello Wiki exercise](./_starter/examples/hello-wiki/README.md), one fictional source reports 18 notifications, only three of which needed attention. A second reports 24 notifications and only four actual changes. The sample concept note links both sources and suggests notifying people when work changes state, with a separate alert for overdue work.

You can add as many editors as you need and give them the same wiki permissions. The author used three.

Cloud-based assistants can also contribute. An assistant with connector write access can add a draft to `00_inbox/`. An assistant that reads a copy can give you a draft to add yourself.

The repository's AI instructions point to the setup guide. The assistant should ask eight setup questions in your language, with an optional ninth, then end its turn and wait for your explicit reply before changing files or running setup. You can choose whether setup creates a local Git commit. If you choose to commit during setup, the verified Hello Wiki files and first journal are saved in a separate local commit.

**[Japanese is the source](./docs/nine-months.md). English parts are translations.** The component guide, setup instructions, rules, and templates are in Japanese.

---

## 全体像

素材を放り込む → AI が読み比べて「概念ノート」に編む → どの AI からも同じ記憶として参照できる。その全体がこれ。

```mermaid
flowchart TB
  subgraph you["👤 あなた"]
    phone["📱 スマホやブラウザ<br/>URL を投函"]
    talk["💬 会話・依頼"]
  end

  subgraph vault["📁 Vault（このリポジトリ）"]
    meta["INDEX / profile / rules<br/>AI が読む地図"]
    inbox["00_inbox<br/>投函口・未分類"]
    sources["10_sources<br/>素材の原文"]
    concepts["20_concepts<br/>概念ノート ★心臓"]
    journal["journal<br/>日誌と気づき"]
    skills[".agents/skills<br/>Codex 用スキル 4 本"]
  end

  subgraph editors["🤖 編纂者 AI（Vault を直接読み書き）"]
    cc["Claude Code<br/>~/.claude のスキル"]
    cx["Codex<br/>Vault 内のスキルを自動発見"]
    cu["Cursor<br/>AGENTS.md を読む"]
  end

  subgraph contrib["🗣 寄稿者 AI"]
    gpt["Web / ローカル AI"]
    subgraph cloud["クラウドの秘書型"]
      connector["連携先のファイルを扱う"]
      copy["写しを読む"]
    end
  end

  phone --> inbox
  talk --> editors
  inbox -->|ingest| sources
  sources -->|compile| concepts
  editors -->|ingest / compile / journal| vault
  meta -.->|毎セッション最初に読む| editors
  skills -.-> cx
  gpt -->|文案| talk
  connector -->|書き込める場合は投函| inbox
  copy -->|文案| talk
  vault <-->|commit 後に承認済みの同期先へ push| remote[("非公開の同期先<br/>任意")]
  private["🔒 別 Vault<br/>クラウド AI に見せない領域"] -.-x vault
```

- **編纂者 AI** はいくつでも対等。同じフォルダを Git 経由で更新する。作者は Claude Code、Codex、Cursor の3つを使っていた
- **寄稿者 AI** の文案は `00_inbox/` に集め、編纂者が統合する。連携先に書き込める型は直接投函でき、写しを読む型の文案は持ち主が投函する
- **見せてはいけない資料**は別 Vault に物理分離する。ルールではなく構造で守る

## これは何？

- 素材（記事・動画・メモ）を放り込む → AI がそれを読み比べて「概念ノート」に編み直す → どの AI からも同じ記憶として参照できる、という仕組みの**土台**
- Markdown と Git だけでできている。特別なサービスは不要
- Claude Code / Codex / Cursor のどれか（または複数）を「編纂者」として使う。ChatGPT や Gemini は「寄稿者」として参加できる

## 読み物

運用して初めて分かったことや、試して見直したことをまとめた読み物です。[LLM に Wiki を育てさせて9か月](./docs/nine-months.md)

困っている症状から、実例と自分の Wiki の点検方法を探せます。[LLM Wiki 失敗事例集](./docs/failures/README.md)

AI 1つ・手動で始める人も、書き込み権限の違う AI を使う人も、必要になった道具だけ足せます。[Wiki の部品の選び方](./docs/components.md)・[AI 別のスキルと作った経緯](./docs/skills.md)

## AI ごとの始め方

### Codexで始める場合

- Codex Desktopでは **Local** を選び、このVaultを**最初のフォルダ（primary folder）**として直接開く
- 初回セットアップにCloudは使わない。Cloudからは手元のObsidian Vaultやローカル設定を扱えない
- 初回はWorktreeも使わない。Obsidianが開く本体とは別コピーになり、書いたノートがすぐ見えないため
- Codex CLIなら、Vaultへ `cd` してから `codex` を起動する
- 初期化後に新しいタスクを開き、「このVaultの入口と使えるWikiスキルを教えて」と頼む。`AGENTS.md`、`INDEX.md`、`$wiki-ingest`、`$compile-wiki`、`$wiki-pipeline`、`$wiki-journal` が確認できれば準備完了

> セットアップスクリプトはmacOS / Linux / WSL向け。Windowsネイティブでは、WSLから実行するか `_starter/SETUP-AGENT.md` の手作業手順を使う。

### Claude Codeで始める場合

1. ターミナルで Wiki のフォルダへ移動し、`claude` を起動します。[Claude Code のクイックスタート](https://code.claude.com/docs/en/quickstart)
2. 「`_starter/SETUP-AGENT.md` を読んで、このフォルダに私の Wiki を作って」と頼みます。設定の質問で Claude Code を選びます。
3. 初期化後、同じフォルダで Claude Code を起動し直します。`/memory` で `CLAUDE.md` が見えるか確かめ、「`INDEX.md` を読んで、Wiki の入口を教えて」と頼みます。`/skills` で `wiki-ingest`、`compile-wiki`、`wiki-pipeline`、`wiki-journal` が見えれば準備完了です。[設定の読み込み](https://code.claude.com/docs/en/memory)・[スキルの確認](https://code.claude.com/docs/en/skills)

AI を使わずに手で進めたい場合は `_starter/SETUP-AGENT.md` を自分で上から読めばよい。同じ手順を人間向けにも書いてある。

## フォルダ構成

| パス | 役割 | 誰が書くか |
|---|---|---|
| `00_inbox/` | 未分類の着想・一時メモ。溜めない。`urls.md` が既定の投函口 | 人間・寄稿者 AI・bot |
| `10_sources/` | 記事、動画、会話ログ、日誌などの**生素材**（原文のまま） | 取り込みスキル・人間 |
| `20_concepts/` | 複数ソースを統合した**概念ノート**（心臓部） | 編纂者 AI・人間 |
| `30_projects/` | 進行中プロジェクトの README / 状態メモ | 編纂者 AI・人間 |
| `40_templates/` | ノート作成用テンプレート | 人間 |
| `50_meta/` | ルール、用語集、プロフィール、変更履歴、決定記録 | 人間（編纂者が追記） |
| `99_archive/` | 終了・退役したもの | 編纂者 AI |
| `.agents/skills/` | Codex 用の Wiki スキル4本（Vault と一緒に運ばれる） | — |
| `scripts/` | ノートとファイル名の検査、検索、変更前後の測定 | — |
| `docs/` | 読み物 | — |
| `_starter/` | セットアップ、点検用ツール、架空の練習素材 | — |

## 日々の使い方（初期化後）

セットアップが終わったら、[普段の AI で Wiki を開き、調べものを次の AI に渡す](./docs/first-week.md) を試せます。Web チャットだけで始める手順もあります。

```mermaid
flowchart LR
  A["① 投函<br/>URL を 1 か所に投げる<br/>（中身はまだ読まない）"] --> B["② $wiki-ingest<br/>本文・字幕・一次資料を取得<br/>→ 10_sources/"]
  B --> C["③ $compile-wiki<br/>前回タグ以降の素材を読み比べ<br/>→ 20_concepts/ を更新"]
  C --> D["④ $wiki-journal<br/>何をしたか・何を学んだか<br/>AI の気づき欄つき"]
  D --> E["⑤ 健康診断（週 1）<br/>lint・滞留・切れリンクを<br/>読むだけで報告"]
  E -.->|次の週| A
```

| やること | 頼み方（AI に言う） | 起きること |
|---|---|---|
| 素材を取り込む | 「`$wiki-ingest` で取り込んで」 | 投函口の URL を取得して `10_sources/articles/` に保存 |
| 知識に編む | 「`$compile-wiki` で編纂して」 | 前回以降の素材を読み、`20_concepts/` を更新、`compile-*` タグを打つ |
| ふだんの更新（取り込みから編纂まで） | 「`$wiki-pipeline` で全部更新して」 | ingest → compile を一気に |
| 作業を記録する | 「`$wiki-journal` で記録して」 | `10_sources/journal/` に日誌。AI からの気づき欄つき |
| 健康診断 | 「lint して」 | `scripts/wiki-lint.py` で規約違反を検出 |

**Wiki の質を決めるのは AI の賢さではなく、③ compile を回す頻度**。素材は勝手に増えるが、概念ノートはコンパイルした分しか増えない。

本人はふだんの更新に `wiki-pipeline` を使っています。個別の2本は一工程ずつ進める必要がある場合に選べます。[AI別の一覧と、スキルを選ぶ目安](docs/skills.md)

テンプレートのクローン元は、作ったWikiの同期先として使いません。同期したいときは、自分で用意した非公開の保存先とブランチをWikiの設定に記録します。

Codexでは書き込みを伴う4スキルを `$スキル名` で呼ぶ。既定の投函口は `00_inbox/urls.md`。変更は作業の区切りでコミットし、承認済みの非公開の同期先があれば push する。`50_meta/profile.md` でローカルのみの運用にも切り替えられる。

概念ノートは「今の答え」と「経緯」に分ける。運用を決めた理由は [決定記録（ADR）](./50_meta/decisions/README.md) へ。仕組みを変える前後は、同じ質問で正確さ・読む量・時間を比べられる。[wiki-bench の使い方](./_starter/examples/wiki-bench/README.md)

使い続けて探しにくさが出てきたら、[Wiki の仕組みを見直すひな形](./40_templates/wiki-mechanics-review-template.md)で、前回からの変化と試しの検索を記録できる。

### 手動運用に慣れたら

- 毎晩、投函箱からの取り込み → 概念ノートへの編纂を順に回す。初回は手動で試し、手元のAIやスケジューラに合わせて設定する。
- 別の端末から読む場合は、同期対象のWiki全体を非公開GitHubへ置き、Notionには共有できる知識の層だけを閲覧用に片方向で写す。最初はローカルだけで始められる。

Codexの安全確認（承認）設定によっては、ネット取得、commit、tagなどの直前に確認画面が出る。失敗ではないので、表示された対象と操作を読んで、その実行を許可する時だけ承認する。

## まずはネットなしで試す（Hello Wiki）

本物の記事やアカウント接続の前に、同梱した架空の素材2件で「素材から知識を編む」流れを試せる。

AIへ次の1行を頼む:

```
_starter/examples/hello-wiki/README.md を読み、ネット接続とpushを使わずにHello Wikiを最後まで実行して。
```

成功すると、2つのサンプル素材から1つの概念ノートができ、lintと検索も通る。詳しい合格条件と、試した後に残す／片付ける範囲はサンプルのREADMEに書いてある。

---

<details>
<summary>AI・エンジニア向け（引き継ぎ用）</summary>

### 読む順番

1. [`DESIGN.md`](./DESIGN.md) — 設計思想と、なぜそうなっているかの決定記録（as-built）
2. [`INDEX.md`](./INDEX.md) — Vault の地図。毎セッション最初に読む
3. [`AGENTS.md`](./AGENTS.md) — 編纂者 / 寄稿者の権限モデルと作法（Codex と Cursor はこれを自動で読む）
4. [`CONTRIBUTING.md`](./CONTRIBUTING.md) — 書き込みプロトコル
5. [`50_meta/wiki-rules.md`](./50_meta/wiki-rules.md) — frontmatter 規約とコンパイルルール
6. [`_starter/SETUP-AGENT.md`](./_starter/SETUP-AGENT.md) — 環境に合わせた初期化手順

### どこに何が置かれるか（エージェント連携）

Wiki の仕組みは Vault だけでは動かない。AI 側にスキルとルールが要る。Codex 用は Vault の中（`.agents/skills/`）に同梱されていて何も配置しない。Claude Code 用は `_starter/bin/setup.sh` が `~/.claude/` に配置する。

```mermaid
flowchart TB
  subgraph repo["このリポジトリ（テンプレ）"]
    v["Vault 本体<br/>骨格・ルール・雛形・lint / 検索"]
    ag[".agents/skills/<br/>Codex 用スキル 4 本（同梱）"]
    st["_starter/<br/>SETUP-AGENT.md + harness/ + bin/ + examples/"]
  end

  subgraph pc["あなたのパソコン"]
    vault2["📁 Vault<br/>（clone した場所）"]
    codex["Codex<br/>Vault を開くとスキルを自動発見<br/>ホームフォルダは変更しない"]
    claude["~/.claude/<br/>CLAUDE.md 断片 / rules 3 本 / skills 4 本"]
    cursor["Cursor<br/>追加なし（Vault の AGENTS.md を自動読込）"]
    cxg["~/.codex/AGENTS.md<br/>任意: --codex-global で案内を追記"]
    env["🔑 ~/.claude/.env など<br/>秘密は Vault の外の 1 か所"]
  end

  v --> vault2
  ag --> vault2
  vault2 -.->|自動発見| codex
  st -->|setup.sh<br/>既存は上書きしない| claude
  st -.->|opt-in| cxg
  st -.->|説明のみ| cursor
  claude -->|読み書き| vault2
  codex -->|読み書き| vault2
  cursor -->|読み書き| vault2
  env -.->|環境変数で読む| claude
```

| エージェント | 入るもの | 置き場所 |
|---|---|---|
| Claude Code | `CLAUDE.md` 断片、`rules/` 3本、スキル4本（wiki-journal / compile-wiki / wiki-ingest / wiki-pipeline） | `~/.claude/` |
| Codex | スキル4本（wiki-ingest / compile-wiki / wiki-pipeline / wiki-journal）、週次健康診断 automation の例 | Vault内の `.agents/skills/`（グローバル連携は任意） |
| Cursor | 追加なし（ルートの `AGENTS.md` を自動読込） | — |
| その他の LLM（クラウドの秘書型を含む） | 寄稿者としての参加方法 | `_starter/harness/other-llm/` |

Codexのrepo-localスキルはリポジトリのルートを自動検出するため、絶対パスを保存しない。Claude Code用ハーネスと任意のCodexグローバル案内にだけ`{{VAULT_PATH}}`があり、`_starter/bin/setup.sh`がコピー時に置換する。通常のCodex利用ではホームフォルダを変更しない。

### 役割モデル

| ロール | 誰 | できること |
|---|---|---|
| 編纂者 | Claude Code / Codex / Cursor | `20_concepts/` 直接編集、差分コンパイル、commit / tag / push |
| 寄稿者 | Web / ローカル AI など | `00_inbox/` に投函するか、持ち主に文案を返す |
| 寄稿者（クラウドの秘書型） | 連携先のファイルを扱う AI / 写しを読む AI | 書き込み権限があれば `00_inbox/` に投函できる。写しを読む型は持ち主に文案を返す |
| 人間 | 本人 | 全部。実際は「投げる・味見する・決める」の3つ |

### 依存

- git、python3、[ripgrep](https://github.com/BurntSushi/ripgrep)（検索）
- [PyYAML](https://pypi.org/project/PyYAML/) は任意。ノート冒頭の設定欄に複雑な書式があり、点検が「判定保留」になった場合に使う
- 任意: yt-dlp（YouTube 字幕の取り込み）、Obsidian Web Clipper（PC からの素材投函）

### 開発時の確認

初期化前のテンプレートで実行します。`test-setup.sh` は配布時のひな形を使って初期化を試すテストです。

```bash
python3 -m unittest discover -s tests
python3 scripts/wiki-lint.py --quiet
bash _starter/bin/test-setup.sh
bash _starter/bin/check-clean.sh
```

Codexの定期タスク例はDesktopアプリ用。実行時刻にコンピュータが起動し、Codexアプリが動いている必要がある。最初に同じ内容を手動で1回試してから登録する。

### テンプレ作者向けの道具

- `_starter/bin/check-clean.sh` — 個人情報・秘密・ローカルパスの既知パターンを機械検査（公開前に必ず。人の目の確認は残す）

### 出自

個人のWiki運用から、別の人も使える構成と手順を取り出したテンプレートです。設計の背景は `DESIGN.md` にあります。

### ライセンス

MIT。自由に改変してよい。改善したら Pull Request 歓迎（ただし個人情報は絶対に混ぜないこと。`_starter/bin/check-clean.sh`で既知のパターンを機械チェックできるが、公開前に人の目でも確認する）。

</details>
