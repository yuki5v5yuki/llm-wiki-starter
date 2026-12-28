# 私はどこから、どの AI に頼んでいるか

2026年12月28日時点。私は Mac を普段の作業机にして、Windows の OMEN に重い処理を任せている。外出中はスマホからも話す。どの入口を使っても同じ Bot に着くわけではない。たとえば、同じ Slack の中に、Mac で動く Bot とクラウドで動く Bot がいる。

[「9か月」第6節へ戻る](nine-months.md#6-私の今の構成まねしなくていい) · [English](my-ai-setup.en.md)

<a id="routes"></a>

## 入口から記録まで

矢印をたどると、話しかける画面、担当の Bot、動かす土台、読めるもの、結果の置き場、使うモデルの順に読める。［読む］と［残す］は、その入口から使う経路。

```text
私
├ Mac の Orca チャット → Ray、または担当を直接指名
│  ├ Ray → Mac の Orca → Wiki 正本を読む・記録 → Claude
│  ├ Otter → Mac の Orca → 作業ファイル・差分 → Codex
│  ├ Beluga / Aurelia → Mac の Orca → 設計・試作 → Claude
│  ├ Europa → Mac の Orca → X・Web → 調査結果を返す → Grok
│  ├ Drift → Mac の Orca → 動画・音声・試作 → Gemini
│  └ Ray から Windows の Orca へ仕事を渡す
│     ├ Nautilus → 現地の素材を読み、生成物を返す → Claude
│     │  └ 音や画像そのものの生成 → OMEN の GPU
│     └ Kraken → Windows のファイルで開発・検証 → Codex
│        └ Mac への応答を確認済み。開発の実例とは別
├ Slack → フチコマ → Mac の OpenClaw → Claude
│  └［読む］Wiki 正本の許可範囲 →［残す］チャットに返す
├ Slack / Telegram / スマホの Hermes Mobile
│  └ タチコマ → Mac の Hermes Agent → GPT-6.1 Sol
│     └［読む］Bot 自身の記憶・許可範囲の Wiki
│       ［残す］会話・記憶。頼んだメモは Mac の Wiki 受付箱
├ ChatGPT / Slack → Ada → クラウドの dots → GPT 系
│  └［読む］会話・接続先 →［残す］Notion の受付箱
├ Muse → Nereid → Meta のクラウド → Muse 系
│  └［読む］許可したものは Mac アプリ経由でも参照
│    ［残す］会話。Wiki に残すなら Mac の編集担当に渡す
├ スマホ / Web → Claude Duet → Anthropic のクラウド → Claude
│  └［読む］GitHub の Wiki → 必要なら Notion の写し
│    ［残す］Notion の受付箱、または Mac の Claude Code に依頼
└ Grok Bot アプリ → Delamain → クラウドの Grok Bot
   └［読む］GitHub の Wiki →［残す］Notion の受付箱
      → モデルはサービスが仕事ごとに選ぶ

Mac の Wiki 受付箱 → 編集担当が取り込む → Mac の Wiki 正本
Mac の Wiki 正本 → GitHub（非公開）・Notion（読む専用）
Notion の受付箱 → 泡メモは毎時＋夜、AI ジャーナルは夜 → Mac の Wiki 正本
```

Orca・OpenClaw・Hermes は、ファイルを開いたり道具を動かしたりする土台。図の Claude・Codex・Grok・Gemini などは、依頼を読んで答えを考えるモデルだ。この構成では、その計算は各社のクラウドで行う。Nautilus が音を作るときは、Claude が作業を進め、音の生成モデルは OMEN の GPU で走る。

Wiki に残す道も二つある。Mac の編集担当は手元の原本を編集できる。受付箱の泡メモは毎時と夜に同じ処理で取り込み、保存済みのものは再取り込みしない。AI ジャーナルは日本時間23時からの夜の処理で取り込む。Notion の閲覧用の写しは別に15分ごとに更新する。iCloud にも音声アシスタントから読むための写しがある。音源やコードなどの成果物にはそれぞれの置き場があり、Wiki には経緯や判断を作業記録として残す。

## 名前で選ぶとき

| 担当 | 私が頼むこと |
|---|---|
| Ray・Otter・Beluga | Wiki の整理や取りまとめは Ray。実装なら Otter、Claude の目でも設計や実装を確認したいときは Beluga。 |
| Europa・Drift・Aurelia | X や Web の最近の話題は Europa。動画や音声の直しどころ、小さな Web の試作や日本語の下書きは Drift（Antigravity）。3D・映像・触って楽しめる表現は Aurelia。 |
| Nautilus・Kraken | PC の管理、画像・音楽などの重い生成は Nautilus。Windows でコードを作って動かす担当は Kraken。12月20日の Mac からの質問に Kraken が返したことまで確認済み。 |
| フチコマ・タチコマ | フチコマは Slack で関心のある話題を見つけたり、話し相手になったりする。趣味の話はタチコマにも。12月にはスマホの Hermes Mobile からも接続を確認した。 |
| Ada・Nereid・Claude Duet・Delamain | 比較や期限の確認は Ada。日常の相談は Nereid。外から Wiki を参照しながら予定や用事を整理するなら Claude Duet。Grok Bot の中で担当に振り分ける入口は Delamain。 |

## Discord から Slack、Orca へ

4月は Discord に Bot を並べた。手元の小さなモデルでは返事に時間がかかり、旧タチコマとウチコマは4月に退役した。今のタチコマは、そのあと Hermes で始めた別の Bot。フチコマの Discord 版も10月に止め、Slack で作り直した。

10月に Slack へ Ada・フチコマ・タチコマを並べた時点では、3体とも GPT 系だった。今のフチコマは Claude を使う。11月に Orca の Mac と OMEN をつなぎ、12月には違うモデルの担当を Ray が呼んで結果を返す形を試し始めた。Slack の窓口も使っている。

12月16日の図では Orca は9体。21日に確認した登録は Mac に9体、OMEN に2体で、後から増えたのは Beluga と Kraken。図には代表だけを載せた。受付の Ray は、Claude Code から Codex（Astra）に替えて試したあと、12月28日の時点では Claude を使っている。Drift の Antigravity は、Google AI Pro を続けるか見ている途中だ。今後も ChatGPT と Claude の両方を使い続けることにした。

<a id="why-it-changed"></a>

## 毎回、前の話を説明し直さなくなるまで

[「9か月」第8節](nine-months.md#8-私の側で変わったこと)に書いたのは、AI を乗り換えても、Wiki にある前提から話を続けられたという私の実感だ。何を保存し、誰が次に読み、どこで私の判断が要るかは、失敗するたびに決め直してきた。

| いつ | 困ったこと → 変えたこと | 私の手間と判断 |
|---|---|---|
| 7月24日 | 相談がまとまっても日誌が残らず、書いてほしいと3回目に指摘した。結論が出たその場で日誌に残す決まりにした。 [日誌を変えた経緯](nine-months.md#5-2-ジャーナルは記録ではなく鏡) | 書いてあれば、次の AI には会話を再現する代わりに日誌を読んでもらえる。残した結論が私の判断と合っているかは、必要に応じて確かめる。 |
| 11月27日 | 買い物の相談をしたとき、前月に Wiki に残した未購入リストから AI が候補を拾った。 [買い物の実例](first-question.md#前の説明を引き継げた実例) | このときは、何が必要だったかを最初から説明せずに候補の比較に進めた。選ぶことと注文は私がした。 |
| 12月10日 | 見回りの専用一覧では、50件中46件が未読のまま置き換わっていた。結果を朝いちばんに開くチャットへ移した。 [失敗事例 F-015](failures/f-015-unread-patrol-proposals.md) | 提案を見るために別の一覧を開く手順がなくなった。何に着手するかは私が決める。変更後の採用率は集計していない。 |
| 12月16日 | 別のチャットに回答だけ渡したら、別の質問への答えとして扱われた。次の引き継ぎでは元の質問と回答を一緒に渡した。 [その後に更新した資料](skills.md) | 次の担当は、どの問いに答えたのかを同じ記録からたどれる。意味が複数に取れる箇所は私に確認する。 |

50件中46件は、配信先を変える前に数えた未読件数だ。言い直しや補足、日誌の書き忘れがどれだけ減ったかを示す前後の数字はない。

<a id="examples"></a>

## 実際に通った道

- **12月20日、README の入口を動かした。** Mac の Orca で Ray に頼み、Otter が作業用を直して公開版に反映した。Ray は公開ページで一問の案内が最初のリンクになったことと、日本語の依頼文が開くことを確かめて返した。[公開された変更](https://github.com/yuki5v5yuki/llm-wiki-starter/commit/323a6d72c10b2a18d2d09ae3d00f644fee40f898)
- **12月21日、曲のノリを変えて試聴した。** リズムの変化を聴き比べる試作を頼んだ。Mac の Ray から OMEN の Nautilus に別のリズムでの試作を頼み、Nautilus が ACE Music v1 Flash を GPU で動かした。音源が Mac に戻り、Ray がファイルを照合して試聴用の音量をそろえた。私が聴いた感想と Ray の候補は、別々に Wiki の日誌に残した。
