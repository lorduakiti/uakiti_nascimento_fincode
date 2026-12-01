# ステップ3：キャッシュフロー計算書と PP&E ロールフォワード

スクリプトはプロジェクトのルートにある [`turn3.py`](turn3.py) です。`python turn3.py` で単独で実行でき、Python 3.13.5 で **168件のチェックすべてが合格します**。`turn1.py` と `turn2.py` も 3.13.5 で合格し、その出力は以前の 3.15.0 での実行と同一です。ステップ2の六つの計算書ファイルと最初の81件のチェックは、ステップ3でも変わりません。

## 連結キャッシュフロー、2025年（USD）

| 行 | 金額 |
|---|---:|
| Net cash from operating activities | 353,499,060.00 |
| Net cash used in investing activities | -176,995,600.00 |
| Net cash from financing activities | -134,300,000.00 |
| Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| **Net change in cash and cash equivalents** | **52,978,837.30** |
| Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Cash and cash equivalents at end of year | 385,698,837.30 |

## グループの有形固定資産、2025年（USD）

| 行 | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

現金と帳簿価額（純額）は、いずれも連結貸借対照表と一致します。

## 主要な数値の算出方法

- **為替レートの影響：** 現金への影響と PP&E の換算差額は、差額調整の数値としてではなくレートから計算しているため、照合チェックは実質的な検証になります。
- **グループ内のフロー：** 配当、BR01 への資本拠出、利息、商品の販売は連結計算書に表示されません。配当と資本拠出がそれぞれ相殺されてゼロになることを、チェックで確認しています。
- **貸付金の損失：** USD 建て貸付金に係る BR01 の 1,228,800.00 の為替差損は、現金が動いていないため、営業活動で加算調整します。

## 公表前に確認すべき点

- **借入と返済：** データには借入金の残高しかないため、各事業体の純増減を借入による収入（6,700,000.00）または返済（61,000,000.00）として表示しています。2025年に借入と返済の両方を行った事業体がある場合は、総額が必要です。
- **補足開示：** 利息の支払額（34,123,000.00）と法人税等の支払額（73,228,140.00）は、キャッシュフローのファイルにそれらのセクションがないため、ターミナルにのみ表示されます。利息の支払額は、勘定科目表に未払利息の勘定がないため、未払利息がないことを前提としています。法人税等について追加で求められる詳細がないか、開示チェックリストを確認してください。
- **対応していないケース：** PP&E の処分、外部株主からの資本拠出、またはグループ内貸付金の元本の変動があると、スクリプトはエラーで停止します。このデータにはいずれも存在しません。

## `output/turn3/` 内のファイル

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
