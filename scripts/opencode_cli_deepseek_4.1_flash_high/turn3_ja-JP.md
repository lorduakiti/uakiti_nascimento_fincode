# ターン3：三表モデル、キャッシュフロー、PPEロールフォワード

## 回答の要約

モデルは完成しました。連結現金は
332,720,000.00から
385,698,837.30に増加し、増減額は
52,978,837.30で、そのうち
341,064,970.00が営業活動によるものです。
グループのPPEロールフォワードは、帳簿価額（純額）で1,143,200,000.00から1,223,347,500.00に
推移します。両方の計算書はステップ2の連結貸借対照表と一致し、
176のチェックはすべて合格しています。

## FY2025の連結キャッシュフロー計算書（USD）

| 区分 | 項目 | USD |
|---|---:|---:|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Foreign exchange transaction loss (non-cash) | 1,228,800.00 |
| Operating | Change in trade receivables | -40,155,000.00 |
| Operating | Change in inventories | -30,358,750.00 |
| Operating | Change in trade payables | 21,757,500.00 |
| Operating | Change in income taxes payable | 4,980,000.00 |
| Operating | Net cash from operating activities | 341,064,970.00 |
| Investing | Capital expenditures | -176,995,600.00 |
| Investing | Net cash used in investing activities | -176,995,600.00 |
| Financing | Proceeds from borrowings | 6,700,000.00 |
| Financing | Repayments of long-term debt | -61,000,000.00 |
| Financing | Dividends paid to shareholders | -80,000,000.00 |
| Financing | Net cash from financing activities | -134,300,000.00 |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 23,209,467.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

現金の流入はプラス、流出はマイナスです。為替レートの影響は、
換算後の営業活動、投資活動、財務活動のフローを
連結現金の増減と照合させる金額であり、これはASC 830-230が
換算後の財務諸表に求める処理です。

## PPEロールフォワード、グループ（USD）

| 項目 | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

## PPEロールフォワード、事業体別の帳簿価額（純額）（USD）

| 事業体 | 期首NBV | 追加 | 減価償却 | FX換算 | 期末NBV |
|---|---:|---:|---:|---:|---:|
| US01 | 550,000,000.00 | 70,000,000.00 | -60,000,000.00 | 0.00 | 560,000,000.00 |
| UK01 | 150,000,000.00 | 26,000,000.00 | -19,500,000.00 | 11,000,000.00 | 167,500,000.00 |
| DE01 | 176,800,000.00 | 33,000,000.00 | -24,200,000.00 | 20,880,000.00 | 206,480,000.00 |
| FR01 | 93,600,000.00 | 16,500,000.00 | -13,200,000.00 | 10,980,000.00 | 107,880,000.00 |
| BR01 | 83,200,000.00 | 14,745,600.00 | -9,830,400.00 | -2,177,700.00 | 85,937,500.00 |
| JP01 | 89,600,000.00 | 16,750,000.00 | -12,060,000.00 | 1,260,000.00 | 95,550,000.00 |
| GROUP | 1,143,200,000.00 | 176,995,600.00 | -138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

減価償却累計額の残高と減価償却はマイナスです。帳簿価額（純額）は
取得原価に減価償却累計額を加えたものに等しくなります。外貨
換算差額は、各構成要素について独立した行で示しています。

## 検証

`checks.csv` には **176のチェックが含まれ、すべてPASS** です。ステップ
1とステップ2のすべてのチェックに加えて、対象は次のとおりです：

- 期首の現金に増減額を加えたものが期末の
  現金に等しく、連結貸借対照表の現金にも等しいこと。
- 営業活動、投資活動、財務活動、為替レートの影響の合計が、
  現金の増減額に等しいこと。
- 各事業体とグループの期末の帳簿価額（純額）が、貸借対照表の property, plant
  and equipment - net に等しいこと。
- 各PPEロールフォワードが縦に合計一致し、帳簿価額（純額）が取得原価と
  減価償却累計額の合計に等しいこと。
- グループの減価償却が連結損益計算書と一致し、設備投資が
  PPEの追加と一致すること。

## 出力ファイル

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
