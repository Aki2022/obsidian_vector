# Obsidian Vector

このリポジトリは Obsidian のデータをベクトル化するためのスクリプトを含んでいます。

## background

Obsidian は強力なノートテイキングアプリケーションで、Markdown ファイルを使用して情報を整理・管理します。しかし、タグやリンクを作成するのは面倒です。そこで、ベクトル化技術を利用して、ノート間の関連性を自動的に把握し、検索や情報抽出を効率化することができます。このリポジトリでは、そのためのスクリプトと手順を提供します。

## 利用イメージ

search コマンドを使って、所定のディレクトリ内にある markdown ファイルをベクトル検索できます。この結果を AI に読み込ませることで更なる活用が可能です

````markdown
# Found 50 results for '認知症':

1. 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略 (Score: 0.859)
   File: 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md
   Preview: This should be kept in mind that the older the patients are, the more likely they are to have severa...
   Path: /Users/secret/My Drive/apps/obsidian/vault/paper/20250811\_認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md

2. 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略 (Score: 0.859)
   File: 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md
   Preview: This should be kept in mind that the older the patients are, the more likely they are to have severa...
   Path: /Users/secret/My Drive/apps/obsidian/paper/20250811\_認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md

3. 20250817*認知症の予防、介入、ケア：ランセット常設委員会の 2024 年報告書 (Score: 0.853)
   File: 20250817*認知症の予防、介入、ケア：ランセット常設委員会の 2024 年報告書.md
   Preview: <br> 脳卒中（心房細動によるものを含む）、糖尿病、HIV、梅毒はリスク要因ではなく認知症の原因であり、ここではリスク要因として含めません。血管性認知症は通常、脳卒中に関連しており、脳卒中は症候性...
   Path: /Users/secret/My Drive/apps/obsidian/vault/paper/20250817\_認知症の予防、介入、ケア：ランセット常設委員会の 2024 年報告書.md

4. 20250906*ポータブル脳波計を用いた認知症の重症度と診断を鑑別する高精度な深層学習モデル (Score: 0.853)
   File: 20250906*ポータブル脳波計を用いた認知症の重症度と診断を鑑別する高精度な深層学習モデル.md
   Preview: 認知症は世界で 5500 万人以上に影響を及ぼし、関連費用は年間 1.3 兆ドルと推定されています。患者数と関連費用は今後も増加し続けると予想されています[1]。日本では、2020 年時点で約 602 万人が認知症...
   Path: /Users/secret/My Drive/apps/obsidian/vault/paper/20250906\_ポータブル脳波計を用いた認知症の重症度と診断を鑑別する高精度な深層学習モデル.md

5. 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略 (Score: 0.852)
   File: 20250811*認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md
   Preview: [20-25] 認知症患者における服薬アドヒアランスの特別な問題を検討する際には、これらの点を念頭に置くべきです The prevalence of cognitive impairment and...
   Path: /Users/secret/My Drive/apps/obsidian/paper/20250811\_認知症患者における服薬アドヒアランス：予測因子と改善のための戦略.md

- Python 3.x
- uv（高速な Python パッケージマネージャ、任意）
- `.env` ファイル（環境変数設定、任意）
- `script/background_vector.py`（ベクトル化処理用 Python スクリプト）
- `script/background_slack.sh`（Slack 通知用スクリプト、任意）

### 使い方

1. 必要な依存関係・ファイルを準備します。
2. `.env` を必要に応じて作成します。
3. 下記コマンドでベクトル化処理を実行します。

```sh
bash script/vector.sh [update|init|search] [検索クエリ]
```
````

### コマンド例

- `update` : データの更新・ベクトル化（バックグラウンド実行）
- `init` : 初期化処理（バックグラウンド実行）
- `search [クエリ]` : ベクトル検索（即時実行）

---
