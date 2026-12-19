# NovaSolver Studio

**AIに設計案を渡すと、どこまで確かめられる？**

構造・熱・流れを手元のPCで解析できる無料のオープンソースソフトです。単独でも、MCPでAIアシスタントとつないでも使えます。

[English](README.md) · [中文](README.zh.md) ·
**[ブラウザで試す（インストール不要）](https://novasolver.jp/studio/demo/)** ·
[Windows 版をダウンロード](https://github.com/novasolver/novasolver-studio/releases/latest) ·
[novasolver.jp/studio](https://novasolver.jp/studio/)

[**Claude Code・Codex・Qwen Codeとの接続手順**](docs/QUICKSTART.ja.md)

## 実演｜AIがブラケット3案を比較する

[40秒の動画を見る](https://novasolver.jp/studio/video/novasolver-studio-design-loop-ja.mp4)　AIがSolidCraftで形状を作り、Studioで3案を解析します。どの案もメッシュ収束を確認できず、AIは合格の判断を保留しました。

[![AI が SolidCraft でブラケットを作って Studio で解析し、メッシュ確認が通らないため合格とは言わなかった実行](assets/readme/design-loop.gif)](https://novasolver.jp/studio/video/novasolver-studio-design-loop-ja.mp4)

## 自分で試す｜荷重が2倍でも、梁を高くすればたわみは元に戻る？

**ほぼ戻ります。** 荷重を2倍にすると先端のたわみも2倍になります。断面の高さを5 mm増やすと、たわみは元の値との差が3%以内に収まりました。

| 荷重 (N) | 高さ (mm) | FEM (mm) | 理論値 (mm) | 理論値との差 |
|---:|---:|---:|---:|---:|
| 1000 | 20 | 0.9755 | 0.9831 | -0.77% |
| 2000 | 20 | 1.9511 | 1.9661 | -0.77% |
| 2000 | 25 | 1.0031 | 1.0110 | -0.77% |

Studio 0.8.0の内蔵線形FEMをMCP経由で実行したプレビュー結果です。長さ200 mm、幅20 mmの鋼製片持ち梁をティモシェンコ梁理論と比較しました。この例ではメッシュ収束と設計の安全性は未確認です。

<details>
<summary>AIに貼り付ける指示文を開く</summary>

[**Claude Code・Codex・Qwen Codeとの接続手順**](docs/QUICKSTART.ja.md)

```text
標準テンプレートから鋼製の片持ち梁を新規作成。
長さ200 mm、幅20 mmでx0面を固定し、x1面に下向き（−Z）の合力をかけてください。
（荷重、断面高さ）を（1000 N、20 mm）、（2000 N、20 mm）、（2000 N、25 mm）とする3ケースを分けて作り、各条件を検証してからプレビュー解析してください。
先端たわみをmmで理論値と比較し、符号付きの差を%で示してください。
未確認の項目も明記し、既存ケースは変更しないでください。
```

</details>

## 実演｜歯車のメッシュを細かくして手計算と比べる

![AI が歯車の歯を設定して解き、メッシュを3段階で細かくし、手計算と比べるまで](assets/readme/studio-demo.gif)

*AIが歯車の歯を解析し、メッシュを細分化して手計算と比較します。GCI 1.5%はこの例のメッシュ依存性の指標です。*

## Studio の特長

- 3段階のメッシュとGCIで、分割の細かさによる結果の変化を見積もります。付属の例題では解析解や文献値とも比較できます。荷重や拘束の妥当性、設計の安全性は別途確認してください。
- **計算は手元のPCで実行します。** クラウドAIを使う場合、会話やツールの応答に含まれる情報はAI提供元に送られます。数値のみモードでは画像を除外できます。 [docs/PRIVACY.md](docs/PRIVACY.md)
- **本物のソルバを無料で。** 構造・熱は CalculiX、流れ・水冷は OpenFOAM®、数秒で答える内蔵 FEM。画面は日本語・英語・中国語。
- **AI 用の道具は型付きの 37 ツール、シェル実行なし。** AI は解析条件の表を埋めるだけで、ソルバの入力は Studio が書きます。
  AI の変更は画面にそのまま表示され、元に戻せます。

## 確かめている例

| 例 | 比べる相手 | Studio |
|---|---|---|
| 片持ち梁の先端たわみ | 梁理論（曲げ＋せん断） | −0.9%（内蔵 FEM。[ブラウザ体験版](https://novasolver.jp/studio/demo/)でも同じ） |
| 円柱と平板の接触圧 | ヘルツの線接触 | −0.04%（0.7 の接触解析） |
| 球の抗力（外部流れ） | Schiller–Naumann の式 | +0.3%（OpenFOAM®） |
| 水冷プレート | 熱収支 | 0.03% |

全件の一覧（許容誤差・メッシュ収束の列つき）は、リリースごとに `docs/VALIDATION.md` として公開します。

## できること

構造（線形静解析・固有値・塑性や大変形の非線形・座屈・接触・疲労）、熱伝導と熱応力、静電場・直流電流とジュール発熱、
内部流れ・外部流れ・水冷（伝熱連成）。STEP / IGES / BREP / STL を読み込めます。
[Blender アドオン](integrations/blender/)、3D プリントの強度チェック（PLA・PETG・ABS で、印刷の向きごとに積層の弱さも考えた安全率を出し、最も強い向きを示します）、ParaView 用 VTU・CSV・印刷できる HTML レポートの出力、
`.nscase` の関連付けつきインストーラもあります。

## 使い方

- **Windows**: [Releases](https://github.com/novasolver/novasolver-studio/releases/latest) からインストーラか zip を入手。
- **Linux**: Releases の `NovaSolverStudio-<version>-linux-x86_64.tar.gz` を展開して `./NovaSolverStudio` を実行します（Python は不要）。リリース前に Ubuntu 22.04（x86-64）で起動と試し解析を確認しています。
- **Claude Desktop**: Releases の `.mcpb` を開くと拡張機能として入ります。MCP Registry にも `io.github.novasolver/novasolver-studio` で登録しています。
- **Python（macOS / Linux / Windows）**、ソースからの起動、ほかの MCP クライアントの設定は [README（英語）](README.md#install-with-python-macos--linux--windows) を見てください。

ライセンスは GPL-3.0 です。OpenFOAM® は OpenCFD Ltd. の登録商標で、本ソフトは OpenCFD の承認を受けたものではありません。
