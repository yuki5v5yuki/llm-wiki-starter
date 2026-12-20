# セットアップの翌日から、AI と Wiki を使う

昨日つくった Wiki に、今日の調べものを1件残してみましょう。次に別の AI を開いたとき、前の会話を覚えていなくても、メモから話を続けられます。Wiki は、Obsidian で開いている Markdown ファイルのフォルダです。このページで「Wiki フォルダ」と呼ぶのは、直下に `INDEX.md` と `AGENTS.md` がある場所です。

- PC でそのフォルダを開けるなら [手元の Wiki から始める](#手元の-wiki-から始める)。
- ブラウザだけで始めるなら [調べて、別の AI に続きを渡す](#調べて別の-ai-に続きを渡す)。Notion がなくても試せます。
- いつもの窓口が dots、Muse、Orca Bot なら [普段の窓口から頼む](#普段の窓口から頼む)。

製品の操作と提供条件は **2026年12月20日** にリンク先の公式資料で確認しました。表示や利用できる操作は、アプリの版・地域・契約・管理者の設定で変わります。

## 手元の Wiki から始める

### Claude Code のデスクトップアプリ

1. Claude アプリの **Code** を開き、**New session** を選びます。
2. 入力欄の環境メニューで **Local** の自分の PC を選び、隣のフォルダ選択で Wiki フォルダを開きます。入力欄の上に環境メニューがある版もあります。作業場所の選択がある場合は元のフォルダを使います。
3. 下の確認文を入力して送ります。答えは Code の会話欄に、開いた会話はサイドバーに出ます。後で保存を頼んだファイルは Obsidian から確認します。 [Claude Code Desktop 公式手順](https://code.claude.com/docs/en/desktop)

### Codex アプリ

1. ChatGPT デスクトップアプリで **Codex** を選び、Wiki フォルダをローカルのプロジェクトとして開きます。すでにプロジェクトがあるなら、そのメニューの **Edit project** からフォルダを確認し、複数ある場合は Wiki を **Make primary** で先頭にします。
2. そのプロジェクトで新しいチャットを開きます。環境は **Local** を選びます。**Work in** が表示される版では **This computer** を選び、**Worktree**（Git の別コピー）を使う設定は切ります。こうすると Obsidian で開いているファイルに結果が届きます。
3. 下の確認文を送ります。返事は Codex のスレッドに出ます。保存を頼んだらスレッドでファイル名を確認し、Obsidian でも開きます。 [公式の操作例](https://developers.openai.com/blog/build-a-game-with-modretro-chromatic)、[プロジェクトとチャット](https://learn.chatgpt.com/docs/projects)、[Codex の作業環境](https://learn.chatgpt.com/docs/environments/modes)

### ターミナルの Claude Code

1. ターミナルで `cd ` と入力し、末尾に半角スペースを入れます。Mac では Finder から Wiki フォルダをターミナルへドラッグすると場所が入ります。Enter を押し、`pwd` と `ls` で場所と `INDEX.md` を確かめます。
2. `claude` を実行すると新しい会話が始まります。すでに開いている会話を切り替えるなら、新しいターミナルで移動して起動し直せます。
3. 下の確認文を `claude` の入力欄に送ります。答えは同じターミナルに出ます。保存したファイルは Obsidian でも開けます。 [Claude Code クイックスタート](https://code.claude.com/docs/en/quickstart)

### ターミナルの Codex

1. ターミナルで `cd ` の後に Wiki の場所を入れて Enter を押します。例えば `cd "$HOME/Documents/My Wiki"` のフォルダ名と場所を自分のものに置き換えます。続けて `pwd` と `ls` で場所と `INDEX.md` を確認します。
2. `codex` を実行します。すでに同じ Wiki で起動中なら、Codex の入力欄で `/new` を送ると新しい会話を始められます。
3. 下の確認文を Codex に送ります。答えは同じターミナルに出ます。場所が違いそうなら `/status` を確認します。保存したファイルは Obsidian でも開けます。 [Codex のコマンド](https://learn.chatgpt.com/docs/developer-commands?surface=cli)

### 最初に貼る文

> 今開いている Wiki の `INDEX.md` と `AGENTS.md` を実際に読んでください。開けたファイルごとに、相対パスと見出しを一つずつ教えてください。`00_inbox/urls.md` に私が保存した項目があれば、その中の1件を見つけ、どこで見つけたかを教えてください。まだ空ならそう教えてください。今回は読むだけで、ファイルの変更や外部への送信はしないでください。

Obsidian で同じファイルを開き、見出しや保存した項目が一致するか確認します。別の場所が出たり、見出しが合わなかったりしたら、フォルダ選択に戻ります。アクセスの確認が出たら、対象が選んだ Wiki か見てから判断します。手元のフォルダを開く製品でも、AI が処理するデータの扱いは利用サービスの設定・規約に従います。

手元に残して次回も使いたいときは、貼ってよい内容だけを渡し、こう頼めます。

> 下のメモを Wiki の決まりに沿って `00_inbox/` に新しい Markdown で1件保存して、ファイル名を教えてください。既存のノートは変更しないでください。

## 普段の窓口から頼む

| 入口 | 手元の Wiki に触れる経路 | 裏で作業する担当への頼み方と結果 | クラウドで資料を読む経路 |
| --- | --- | --- | --- |
| **ChatGPT dots** | ChatGPT デスクトップで dot のプロフィールを開き、**Computers** から対象 PC へのアクセスを確認して許可します。PC はオンライン、アプリは起動中にします。本体を使う依頼では、接続済み PC のローカルプロジェクトを指定します。 | 設定済みプロジェクトを指定して「Codex に、この Wiki の入口を読み取りだけで確認してもらって」と頼めます。dot の **Activity** で作業を確認し、ローカルの仕事は開始した PC で開きます。クラウドの Codex を指定する場合は、その環境に届く資料を使います。 | ChatGPT で接続したアプリを、付与した権限の範囲で使えます。Notion を使える環境では、下の読み取りテストで対象ページを確認します。 [dots の利用条件](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)、[PC 接続とデータの扱い](https://openai.com/security-and-privacy/dots-privacy/)、[Codex への引き継ぎ](https://developers.openai.com/training/walkthroughs/dots/work-and-codex) |
| **Meta Muse** | **Muse on Mac** で公開されているのは、macOS と Muse の両方で許可した範囲の操作です。例えば表示済みの架空のノートを対象に「画面にある見出しを教えて」と頼みます。Wiki フォルダを作業場所にした Claude Code / Codex と同じファイル操作やシェル接続は、この手順では前提にしません。 | Muse 自身のクラウド側の作業として「公開情報を調べ、出典と分からなかったことをこの会話に返して」と頼めます。手元の別の担当へは、出来上がった短いメモをコピーして渡せます。 | Meta は Muse for Small Business の接続先に Notion を掲載しています。自分のアカウントで接続が提供され、承認したページが実際に読める場合に使えます。下の読み取りテストで確かめ、書き込みは使える操作を別途確認します。 [日本提供の発表](https://about.fb.com/ja/news/2026/10/muse-personal-ai-agent-launches-in-japan/)、[Mac の許可](https://muse.ai/security-and-privacy)、[クラウドでの作業](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/)、[Notion 対応の発表](https://about.fb.com/news/2026/09/introducing-muse-small-business/) |
| **Orca Bot** | Bot は設定した PC で、ログイン済みの Claude Code、Codex などを使います。Orca のサイドバーの **Bots** の **+** から **New bot → Start from scratch**。Bot 自身のフォルダと Wiki の場所を区別し、Bot のチャットで「許可した Wiki の `INDEX.md` の見出しを教えて」と頼みます。 | Bot のチャットや Orca チャットの `@` から依頼できます。別の担当に渡す場合は、使う担当・作業場所・返してほしい結果を指定します。コード変更を任せる worker の作業場所は別の Git 作業コピーになる場合があるので、本体に保存されたかは報告と Obsidian で確認します。稼働には PC が起きてオンラインであることが必要です。 | Slack などを接続しても、それは依頼窓口です。Notion の資料が要る場合は、Bot が使う Claude Code / Codex 側に許可済みの Notion 接続を用意し、Bot の実行環境で使えるか確認します。接続がなければ必要な抜粋を渡します。 [Orca の Bot 手順](https://orca.dev/docs/bots)、[接続先](https://orca.dev/docs/bots/connectors)、[Claude Code / Codex への Notion 接続](https://developers.notion.com/guides/mcp/get-started-with-mcp) |

dots の対象は、公式案内では対応地域の18歳以上の Plus・Pro と、条件を満たす Business・Enterprise・Edu・Healthcare のアカウントです。Codex などに任せた作業には、その製品の利用枠が適用されます。Muse は日本での提供が発表されています。Mac や業務向け接続の提供は、使うアカウントで確かめてください。Orca Bot の作業は、選んだ AI の利用枠を使います。 [dots の対象と利用枠](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)、[Muse の日本提供](https://about.fb.com/ja/news/2026/10/muse-personal-ai-agent-launches-in-japan/)、[Orca Bot の前提条件](https://orca.dev/docs/bots)

作者の使い分けの記録では、dots は日常の相談・調べものの窓口、Muse は日常の窓口と許可した Mac アプリの操作、Orca Bot は手元の Wiki を読む係や調査・実装を受け持つ分業係です。表の依頼文は読者が試せる例です。

## Web チャットから Notion を使う準備

**どのページを AI に渡すかは自分で決めます。** Notion を使う場合は、見せたいノートだけを置く非公開ページと、書き込みを受ける「AIジャーナル」（メモを1件ずつ入れるデータベース）を用意できます。最初は架空の1ページで十分です。Notion を使わない場合は [手で渡す例](#連携なしで手で渡す)へ進めます。

### Wiki の写しを読む

1. Web 版 ChatGPT の **設定 → Plugins** で **Notion** を探し、**Connect** または **Install plugin** からつなぎます。利用可否はプランや組織の設定で変わります。Notion の認可画面で、アカウント、ワークスペース、許可する内容を確認します。別の Web AI では、その製品の接続一覧か Notion の **設定 → Notion MCP** の対応一覧から始めます。
2. 限定共有したページで「Notion の『Wiki の写し』の『引き継ぎテスト』を開き、見出しと本文にある合言葉、ページのリンクを返してください。編集はしないでください」と頼みます。合言葉は依頼に書かず、回答を原文と照らします。見つからなければ、同じアカウントでそのページが開けるか、接続がその範囲を許可されているかを確認します。
3. ChatGPT の現行 Notion アプリは許可済みページを検索・参照でき、以前の個人向け同期の準備は不要です。手元の Markdown を Notion へ写す処理は別途必要です。 [ChatGPT の Notion 接続手順](https://help.openai.com/en/articles/12532955-notion-app-and-setup-in-chatgpt)、[Notion の対応クライアント](https://www.notion.com/help/notion-mcp)

### AIジャーナルに寄稿する

- メモは「タイトル、分かったこと、出典 URL、未決事項、次に聞くこと」の形にします。ChatGPT の Notion 接続にページ作成があり、Notion 側でジャーナルへの追加権限がある場合は、そのデータベースを指定して下書きを確認し、1件の追加を承認できます。元の Wiki の写しには書き込まず、追加後は Notion のジャーナルにできたページを自分で開いて確認します。
- 書き込み手段として **Notion MCP**（AI に検索やページ作成を提供する接続）もあります。まず対応 AI の標準連携を確認します。独自 MCP を登録する場合は対応クライアントに `https://mcp.notion.com/mcp` を登録し、Notion の認可画面で許可します。Web 版 ChatGPT で独自 MCP の読み書きを設定する公式手順は Business・Enterprise/Edu が対象で、管理者などの許可された役割が必要です。標準 Notion プラグインとは利用条件が別です。接続先がページを作成できるかは、使える操作一覧とページ権限の両方で確認します。MCP は接続した Notion アカウントの権限を使うため、認可される範囲が広すぎるなら、必要なページだけ閲覧・編集できるアカウントでつなぐか手で貼ります。
- 接続がない、追加できない、共有範囲が広すぎる場合は、AI に本文をチャットに出してもらい、自分で Notion のジャーナルへ貼ります。データベースへの追加権限もなければ、自分のメモや Wiki の受付箱に保存できます。 [ChatGPT の書き込み条件](https://help.openai.com/en/articles/12532955-notion-app-and-setup-in-chatgpt)、[ChatGPT の独自 MCP の条件](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)、[Notion MCP の設定](https://developers.notion.com/guides/mcp/get-started-with-mcp)、[Notion MCP の操作一覧](https://developers.notion.com/guides/mcp/mcp-supported-tools)

### 自動で届くようにしたいとき

| 向き | 作者の運用例 | 自分の Wiki で必要なもの |
| --- | --- | --- |
| 手元の Wiki → Notion の読むための写し | 見せると決めた知識ノートを **15分ごと**にコピー。 | 写すノートの選定、Notion の置き場、書き込みを許可した専用接続、コピー処理と定期実行。まずは見せたい1ページを手で写せます。 |
| Notion の AIジャーナル → 手元の Wiki | 取り込み可能にした項目（`ready`）を **毎晩23時（作者の現地時刻）**の Wiki 更新で取り込む。調査・会話は `10_sources/chats/`、作業日誌は `10_sources/journal/`。 | ジャーナルと項目の書式、読める接続、Markdown として保存する処理と実行時刻の設定。取り込み後に保存場所と本文を確認します。 |

これは作者が別途組んだ二つの処理です。テンプレートで始められるのは、手元のファイルを読み、Markdown を受付箱に置き、手動で見つけ直すところまでです。Notion 連携や定期実行は自分で用意します。AIジャーナルの生メモが Notion の読むための写しに載るかは、写す範囲の設定で決まります。

## 調べて、別の AI に続きを渡す

題材は架空の学校の「放課後の暑さ対策」です。調べる対象は公開資料だけで試せます。

1. **Web チャットで調べる。** 検索できる AI に次を貼ります。返事のリンクを開き、図や要点が資料と合っているか見ます。
   > 架空の学校で、放課後に屋外で活動するか判断するため、暑さ指数（WBGT）と気温の違いを調べてください。環境省などの一次資料を確認し、出典のページ名と URL をつけてください。「測る → 資料と照らす → 判断を担当者に相談する」を矢印でつないだ短い図にし、学校の基準など、資料だけでは決められないことを別に挙げてください。
2. **AIジャーナルへ置く。** 「放課後の暑さ対策｜WBGT」というタイトルで、分かったこと・資料の URL・未決事項・次に聞くことを1件にします。接続で追加できるなら承認して保存し、手動なら自分で貼ります。定期取り込みを設定済みなら、その環境の取り込み対象にして、実行後に Wiki でメモが開けることを確かめます。
3. **別の入口から続きを頼む。** 例えば Web 版 ChatGPT で調べたら、翌日は Claude Code の **Code** で Wiki を開き、次を貼ります。
   > Wiki から「放課後の暑さ対策｜WBGT」を探してください。読めたノートの場所、前回の出典 URL、残っていた質問を先に示してください。それから「活動するか誰が決めるか」を確認するため、顧問に聞く質問を二つ提案してください。見つからなければ、探した場所を教えてください。

   元のメモにある出典と未決事項が返ってくれば、引き継ぎを確認できます。出てこなければ、保存先・取り込み結果・Wiki フォルダの順に確認し、急ぐときは次の手順でメモそのものを渡します。

## 連携なしで手で渡す

一つ目の Web チャットから、たとえば次の短いメモをコピーします。これは架空の引き継ぎ例です。

```text
題名　放課後の暑さ対策｜WBGT
分かったこと　暑さ指数（WBGT）は気温だけでなく湿度や日射・輻射なども考慮する。
出典　環境省「暑さ指数（WBGT）について」 https://www.wbgt.env.go.jp/wbgt.php
未決　学校で誰が中止を決めるか。学校が使う基準は未確認。
次に頼むこと　顧問に確認する質問を二つ考える。
```

[環境省の出典ページ](https://www.wbgt.env.go.jp/wbgt.php)

別の Web AI の新しい会話に、メモと「メモの出典と未決事項を先に言い直して、そのうえで『次に頼むこと』を手伝ってください」を貼ります。PC が使えるようになったら、同じメモを自分で `00_inbox/` に保存して、手元の AI からも引けます。[気になったものを1件だけ保存する](first-capture.md)
