# モデル、データ、調査のスキル

[一覧の読み方と自作スキル](../skills.md)

同じ名前は一行にまとめ、確認された読み込み先を見出しに記載しています。

## 製品付属・外部配布

### Claude Code・Codex（プラグイン）

| 名前 | できること |
| --- | --- |
| `hf-cli` | Hugging FaceのモデルやデータをCLIで扱う |
| `huggingface-community-evals` | コミュニティのモデル評価を扱う |
| `huggingface-datasets` | Hugging Faceのデータセットを作成、整理する |
| `huggingface-gradio` | Gradioでモデルの試用画面を作る |
| `huggingface-llm-trainer` | 言語モデルの学習を設定、確認する |
| `huggingface-paper-publisher` | Hugging Faceで研究成果の公開用情報を整える |
| `huggingface-papers` | Hugging Faceで論文を探す |
| `huggingface-trackio` | Trackioでモデル実験の数値を記録する |
| `huggingface-vision-trainer` | 画像を扱うモデルを学習させる |

### Claude Code（プラグイン）

| 名前 | できること |
| --- | --- |
| `hf-cloud-aws-context-discovery` | クラウドで学習を進めるための既存AWS構成を調べる |
| `hf-cloud-python-env-setup` | モデル用のPython実行環境を用意する |
| `hf-cloud-sagemaker-deployment-planner` | SageMaker上のモデル配備を計画する |
| `hf-cloud-sagemaker-iam-preflight` | SageMakerに必要なアクセス権を事前に確認する |
| `hf-cloud-sagemaker-production-defaults` | SageMakerで継続運用する際の設定を見直す |
| `hf-cloud-serving-image-selection` | モデルを動かすクラウド実行イメージを選ぶ |
| `hf-mem` | Hugging Faceのモデルを動かすのに必要なメモリを見積もる |
| `huggingface-best` | Hugging Face上で条件に合うモデルを探す |
| `huggingface-local-models` | Hugging Faceのモデルを手元で動かす |
| `huggingface-spaces` | Hugging Face上の試用アプリを扱う |
| `huggingface-tool-builder` | Hugging Face関連の操作を再利用できる道具にする |
| `huggingface-zerogpu` | Hugging Faceで共有GPUを使うアプリを準備する |
| `train-sentence-transformers` | 文の近さを測るモデルを学習させる |
| `trl-training` | TRLで言語モデルの追加学習を行う |

### Codex（プラグイン）

| 名前 | できること |
| --- | --- |
| `huggingface-jobs` | Hugging Faceの計算ジョブを扱う |
| `transformers-js` | JavaScriptで機械学習モデルを動かす |

### 常駐 AI

| 名前 | できること |
| --- | --- |
| `blogwatcher` | 登録したブログや配信の更新を確認する |
| `evaluating-llms-harness` | 評価ツールで言語モデルを採点する |
| `llama-cpp` | 軽量化した言語モデルを手元で実行する |
| `research-paper-writing` | 研究報告や論文の構成を整理する |
| `serving-llms-vllm` | vLLMで言語モデルへの応答窓口を用意する |
| `weights-and-biases` | モデル実験の設定と数値を記録する |

### 常駐 AI 構成 1

| 名前 | できること |
| --- | --- |
| `xurl` | Xの投稿や公開情報を扱う |

### 常駐 AI・常駐 AI 構成 1

| 名前 | できること |
| --- | --- |
| `arxiv` | arXivで論文を検索し確認する |
| `competitor-news-monitor` | 競合の公開情報を定期的に調べる |
| `grounded-citations` | 回答の主張ごとに引用元を確かめる |
| `maps` | 地図で場所や経路の候補を確認する |
| `product-price-monitor` | 商品の公開価格の変化を確認する |
| `youtube-content` | YouTubeの公開動画から要点を整理する |

## 由来を確認できていない手順

### Claude Code

| 名前 | できること |
| --- | --- |
| `ai-news` | AI分野の公開情報を集めて整理する |
| `deep-research` | 一つの問いについて複数の資料を調べて報告する |
| `ig-search` | Instagramで公開されている投稿を探す |
| `shop-check` | 商品候補の在庫、発送日、販売元を売り場で確認する |
| `x-search` | Xの公開投稿を探す |
| `youtube-fetch` | YouTubeの公開動画情報や字幕を取得する |

### 常駐 AI

| 名前 | できること |
| --- | --- |
| `huggingface-hub` | Hugging Face Hubでモデル・データ・資料を探す |
| `jupyter-live-kernel` | 実行中のJupyterで計算や変数を調べる |
| `segment-anything-model` | 画像内の対象の範囲をマスクにする |

### 常駐 AI 構成 2

| 名前 | できること |
| --- | --- |
| `mlops-tools` | モデルの学習、評価、運用の道具を選ぶ |
| `research-tools` | 論文や公開資料を探して整理する |

### 常駐 AI・常駐 AI 構成 2

| 名前 | できること |
| --- | --- |
| `dspy` | DSPyで言語モデルを使う処理を構成し評価する |
