完全なスタンドアロン Python プログラムをダウンロード — turn3.py

このプログラムは、以前のスクリプトをインポートせずに、**ステップ1、2、3のすべての機能**を組み込んでいます。

### **1. 連結キャッシュフロー計算書**

ASC 230 および ASC 830-230 に基づいて実装しています。

- 連結当期純利益から始める間接法。
- 減価償却費と、資金の動きを伴わない為替調整。
- 営業運転資本の増減。
- 期中平均レートで換算した設備投資。
- 事象発生日の直物レートで換算した外部配当と資本拠出。
- 財務活動に分類した長期借入金の純増減。
- 現金の調整における独立した為替影響額。

独立した FX の行は ASC 830-230-45-1 に従っています。[BDO accounting guidance](https://arch.bdo.com/getContentAsset/8ea5ea50-68cb-4a78-957e-5202bed44a64/bb620d56-5e9c-4774-8d17-fb9323eefdf4/Statement-of-Cash-flows-Under-ASC-230-BDO-Blueprint-12-2025.pdf?utm_source=chatgpt.com)。

注：提供された入力スキーマには借入と返済の個別のスケジュールが含まれていないため、借入金のキャッシュフローは現地通貨建て借入金残高の純増減から導出しています。

### **2. PPE のロールフォワード**

六つの事業体すべてと連結グループについて実装しています。

| 構成要素                  | 換算方法              |
| ------------------------- | --------------------- |
| Opening balance           | 2024年の期末日レート  |
| Additions                 | 2025年の期中平均レート |
| Depreciation              | 2025年の期中平均レート |
| FX translation difference | 個別に計算            |
| Closing balance           | 2025年の期末日レート  |

取得原価と減価償却累計額は区分したまま保持します。帳簿価額（純額）はその合計です。

### **3. 出力ファイル**

CSV ファイル 9 個を実装済み

```
output/
└── turn3/
    ├── entity_balance_sheet_usd.csv
    ├── entity_income_statement_usd.csv
    ├── eliminations.csv
    ├── consolidated_income_statement.csv
    ├── consolidated_balance_sheet.csv
    ├── equity_rollforward.csv
    ├── consolidated_cash_flow.csv
    ├── ppe_rollforward_usd.csv
    └── checks.csv
```

### **4. 検証**



Python の構文検証に合格

合成データによる結合チェック 50 件に合格



検証の枠組みには次の内容が含まれます。

- 期首と期末の現金の調整。
- キャッシュフローの各活動と FX の調整。
- 事業体とグループの PPE と貸借対照表との調整。
- PPE の減価償却と損益計算書との調整。
- これまでの換算と連結のチェックすべて。

**実行上の制約：** 元の入力ファイルのうち三つが、アップロードされたワークスペースにまだ含まれていません。

1. `data_entities.csv`
2. `data_fx_rates.csv`
3. `data_equity_events.csv`

そのため、完成したプログラムは、Meridian の実際の FY2025 データに対してはまだ実行されていません。

### **実行**

`turn3.py` を、元の九つの CSV ファイルをすべて含む `data/` ディレクトリと並べて、プロジェクトのルートに保存してください。

```
python turn3.py
```

九つの出力ファイルはすべて `output/turn3/` に生成されます。