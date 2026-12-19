# AIで片持ち梁を解析し、理論値と照合する

[English](QUICKSTART.en.md) · [简体中文](QUICKSTART.zh-CN.md) · [ブラウザ体験](https://novasolver.jp/studio/demo/?lang=ja)

ブラウザ体験はインストール不要です。以下はPC上でAIとStudioをつなぐ手順です。組み込み例題を使うため、手元のCADファイルは不要です。クラウドAIを使うと会話に含まれる数値や画像が提供元に送られます。

## 1. AIを一つ選ぶ

使うAIクライアント、Python 3.10以上、[uv](https://docs.astral.sh/uv/getting-started/installation/) を用意します。初回接続時に依存パッケージを取得します。設定済みなら手順2に進みます。

### [Claude Code](../plugins/novasolver-studio/README.md)

NovaSolverのGitHubマーケットプレイスからインストールします。再起動後に `/mcp` で接続を確認してください。

```sh
claude plugin marketplace add https://github.com/novasolver/novasolver-studio.git
claude plugin install novasolver-studio@novasolver
```

### [Codex](CODEX_MCP.md)

先に `codex mcp list` で確認し、未登録の場合だけ追加します。再起動後に `/mcp` で確認してください。

```sh
codex mcp add novasolver-studio -- uvx novasolver-studio==0.8.0 mcp
```

### [Qwen Code](QWEN_CODE.md)

テスト用プロジェクトで実行し、最後のコマンドで接続を確認します。

```sh
qwen extensions install https://github.com/novasolver/novasolver-studio:novasolver-studio --ref main --scope project
qwen extensions list
qwen mcp list
```

## 2. まず1件だけ実行する

> environment_check を実行してください。片持ち梁の標準テンプレートで新規ケースを作り、材料、寸法、荷重、単位、拘束を表示してください。入力を検証し、プレビューを実行してください。先端たわみをmmで理論値と比較し、相対誤差、計算の完了、数値収束、メッシュ収束の判定をそれぞれ報告してください。未確認項目は未確認と書き、既存のケースは変更しないでください。

ツール一覧の表示だけでは解析は完了していません。新しいケースIDと実行IDを確認します。次に[READMEの3条件](../README.ja.md)で荷重と断面高さの影響を比べられます。

[プライバシー](PRIVACY.md) · [デスクトップ版](https://github.com/novasolver/novasolver-studio/releases/latest)

## 3. 理論値を手計算で確かめる

荷重 F は N、断面高さ h は mm で代入します。最初の条件は1000 N、20 mmで、先端たわみ d の理論値は0.9831 mmです。符号付きの差は、丸める前の値で 100 × (FEM / d − 1) と計算します。解析値はメッシュやソルバによって変わります。

```text
L = 200 mm    b = 20 mm    E = 205000 N/mm²    nu = 0.30
G = E / (2 * (1 + nu))     k = 10 * (1 + nu) / (12 + 11 * nu)
A = b * h                 I = b * h³ / 12
d = F * L³ / (3 * E * I) + F * L / (k * G * A)
```
