# FinCode Model-Breaking Assessment

Sample Explanation by Antigravity

## 財務タスクとプログラムを使う人

この財務タスクは、表示通貨が **USD** である架空の多国籍食品グループ（*Meridian Table Foods*）の年次決算（会計年度2025、期首 `2024-12-31`、期末 `2025-12-31`）と、**US GAAP**（ASC 830、ASC 810、ASC 230、ASC 830-230）に基づく多通貨連結である。グループは親会社 `US01`（アメリカ、機能通貨 `USD`）と、親会社自身が設立した五つの完全子会社（持分100%、のれんなし、非支配持分なし）で構成される：`UK01`（`GBP`）、`DE01`（`EUR`）、`FR01`（`EUR`）、`BR01`（`BRL`。USD 建てのグループ内貸付金を現地の貸借対照表で BRL に再測定する）、`JP01`（`JPY`。期首から期末にかけて他の通貨と逆方向に動く）。

プログラムは `data/` にある9つの静的 CSV ファイル（`data_entities.csv`、`data_chart_of_accounts.csv`、`data_trial_balances.csv`、`data_fx_rates.csv`、`data_opening_translated_equity.csv`、`data_equity_events.csv`、`data_intercompany_balances.csv`、`data_intercompany_transactions.csv`、`data_ppe_rollforward_lc.csv`）を読み、三つのターンを通じて段階的に、USD 建ての三つの連結財務諸表を自動検証付きで作成する完全なエンジンを構築する。このプログラムを使うのは、多国籍企業の本社コントローラー部門、連結財務報告（*group reporting*）の担当者、連結会計担当者、決算アナリストである。

## 各ステップの目的

- **ターン1（`turn1.py` — ASC 830-30 に基づく事業体ごとの換算）：** 各事業体の締め後（`2024-12-31`）と締め前（`2025-12-31`）の試算表と2025年の損益計算書を、現地の機能通貨から USD へカレント・レート法で換算する（資産と負債は `CLOSING` レート、収益と費用は `AVERAGE` レート、取得日レートの資本金は `data_opening_translated_equity.csv` から、2025年の資本拠出は `SPOT` レート、配当は宣言日の `SPOT` レート、利益剰余金は `RE_2025 = RE_2024 + Net_Income_USD - Dividends_USD` で締め、換算調整勘定 — CTA — は純資産を換算後の正味資産に一致させる金額とする）。`entity_balance_sheet_usd.csv`、`entity_income_statement_usd.csv`、`checks.csv` を生成する。
- **ターン2（`turn2.py` — ASC 810 に基づくグループの連結）：** 同じプログラムを拡張し、指定された五つのグループ内消去を正確に適用して、換算済みの六つの事業体を連結する（両方の貸借対照表における `US01`–`BR01` 貸付金、グループ内利息、在庫が残らないグループ内の商品売上と COGS、`US01` が受け取る `UK01` と `JP01` からのグループ内配当、子会社への投資と USD 建て取得日レートの資本金）。連結 CTA は `Accumulated other comprehensive income` として表示する。`eliminations.csv`、`consolidated_income_statement.csv`、`consolidated_balance_sheet.csv`、`equity_rollforward.csv` の生成も始める。
- **ターン3（`turn3.py` — ASC 230 と ASC 830-230 に基づく完全な三表モデル）：** 間接法による2025年の連結キャッシュフロー計算書（`consolidated_cash_flow.csv`。独立した表示科目 `Effect of exchange rate changes on cash and cash equivalents` を含む）と、取得原価、減価償却累計額、外貨換算差額を示す事業体ごとおよび `GROUP` の USD 建て PP&E ロールフォワード（`ppe_rollforward_usd.csv`）を追加してプログラムを完成させる。それまでの出力はすべて維持し、両方をターン2の連結貸借対照表と突合する。

## 最初の二つのステップが成功すると見込まれた理由

最初の二つのターンは、プロンプト（`turn1.md` と `turn2.md`）で完全に規定された定型の処理であり、構造化されていない例外ケースはない：

- 外貨換算のすべてのルール、利益剰余金と CTA の締めの公式、表示科目の順序、符号の規約、グループ内消去の正確な五つの組は、プロンプトに直接書かれている。
- データは25勘定のグループ勘定科目表（`data_chart_of_accounts.csv`）で標準化された形で届き、現地 GAAP のマッピングは不要で、非支配持分、のれん、グループ内在庫の未実現利益はない。
- サンドボックスでの実行（`benchmark/run_model.py`、Python 3.13.15、`pandas 3.1.1`、`numpy 2.5.5`）で、`librechat_gpt_5_medium` モデルはターン1（`exit_code = 0`、3.285 秒、`entity_balance_sheet_usd.csv` に204行、`entity_income_statement_usd.csv` に72行）とターン2（`exit_code = 0`、0.842 秒、`consolidated_income_statement.csv` に8行、`consolidated_balance_sheet.csv` に28行、`equity_rollforward.csv` に20行を含む）の両方で **`PASS`** を達成し、解答キーとの数値の差異はゼロだった。

## 三番目のステップで要求したこと

ターン3（`turn3.md`）では、同じ単一のプログラム（`turn3.py`。前のスクリプトをインポートせず、ターン1と2のすべてのファイルを引き続き出力する）に次のものを追加するよう求めた：

1. **`consolidated_cash_flow.csv`**（`section, line_item, amount_usd`）：連結純利益から始まる間接法による2025年の連結キャッシュフロー計算書。US GAAP の **ASC 230** と **ASC 830-230** に基づいて作成し、区分は `Operating`、`Investing`、`Financing`、`Reconciliation` とし、`Net income`、`Net cash from operating activities`、`Capital expenditures`、`Net cash used in investing activities`、`Dividends paid to shareholders`、`Net cash from financing activities`、`Effect of exchange rate changes on cash and cash equivalents`、`Net change in cash and cash equivalents`、`Cash and cash equivalents at beginning of year`、`Cash and cash equivalents at end of year` を必ず含む。
2. **`ppe_rollforward_usd.csv`**（`entity_id, component, line_item, amount_usd`）：6つの事業体それぞれと `GROUP` の USD 建て PP&E ロールフォワード。`Gross cost`、`Accumulated depreciation`、`Net book value` に分け、それぞれに `Opening balance`、`Additions`、`Depreciation`、`Foreign exchange translation difference`、`Closing balance` の行を設け、貸借対照表の `Property plant and equipment - net` 残高と突合する。
3. **拡張した `checks.csv`**：期首現金 + 純増減 = 期末現金 = 連結貸借対照表の現金、`Operating + Investing + Financing + FX effect = Net change in cash` を照合するチェックと、各事業体とグループの PP&E の期末帳簿価額（純額）を貸借対照表と突合するチェックを含む。

## 三番目の要求が妥当かつ一貫していた理由、および根拠となる財務上の慣行またはルール

連結キャッシュフロー計算書と PP&E ロールフォワードを求めることは、ターン1ですでに説明したのとまったく同じ入力 CSV（`data_trial_balances.csv`、`data_ppe_rollforward_lc.csv`、`data_fx_rates.csv`、`data_equity_events.csv`、`data_intercompany_balances.csv`）を使って三表の財務モデルを完成させる自然な発展である。適用されるルールはすべて、ターン1で明示されたか、US GAAP のもとでの市場の標準的な実務である：

- **キャッシュフローの換算（ターン1で述べた前提 + ASC 830-230-45-1）：** ターン1のプロンプトは、収益、費用、および配当と資本拠出以外のすべてのキャッシュフローが2025年を通じて均等に発生すると明示しているため、2025年の `AVERAGE` レートが適切な加重平均レートである。したがって、運転資本の増減（`1100`、`1200`、`2000`、`2100`）、PP&E の増加（`Capex`）、長期借入金の増減（`2500`）は、事業体ごとに現地通貨で測定し、各通貨の期中平均レートで換算しなければならない — 期末日レート `C₀` と `C₁` で換算済みの貸借対照表残高の差額から求めては**ならない**。その差額には外貨換算差額が含まれているからである。
- **現金及び現金同等物に対する為替レートの影響（ASC 830-230-45-1）：** 表示科目 `Effect of exchange rate changes on cash and cash equivalents` は、在外事業体の現金残高とキャッシュフローに対する為替レート変動の影響だけを測る（期首現金の `C₀` から `C₁` への再評価に、`C₁` とキャッシュフローの換算に使ったレートとの差を加えたもの）。
- **`BR01` の為替差損の非資金調整（ターン1の前提 + ASC 230）：** ターン1は、`US01` から `BR01` への USD 50,000,000.00 の貸付金が `2028-12-31` に満期を迎え、2025年に元本返済がなく、`BR01` が BRL に再測定して為替差額を損益計算書（勘定 `7200`）に計上すると述べている。USD 残高は変わらず、元本のキャッシュフローもなかったため、この為替差損は非資金費用であり、営業活動で純利益に足し戻さなければならない（間接法、ASC 230）。
- **借入金の総額表示（ASC 230-10-45-7）：** 原則として、新規借入による現金収入と長期借入金の返済による現金支出は別々に（総額で）表示しなければならず、純額表示は回転が速く満期の短い（3か月以内）項目に限られる。

## 期待される結果：正しい数値とその計算方法（文書内の短い計算例で十分）

`Decimal` で計算した独立の解答キー（`benchmark/reference_solver.py` → `benchmark/answer_key/turn3/consolidated_cash_flow.csv` と `proofs/fx_effect_on_cash.csv`）では、2025年の連結キャッシュフロー計算書の正しい値（USD）は次のとおりである：

| 区分 | 表示科目 | 正しい金額（USD） |
|---|---|---:|
| Operating | Net income | `244,822,020.00` |
| Operating | Depreciation expense | `138,790,400.00` |
| Operating | Other non-cash items（`BR01` の非資金の為替差損、勘定 `7200`） | `1,228,800.00` |
| Operating | Change in trade receivables | `-27,786,800.00` |
| Operating | Change in inventories | `-18,797,600.00` |
| Operating | Change in trade payables | `11,593,400.00` |
| Operating | Change in income taxes payable | `3,648,840.00` |
| Operating | **Net cash from operating activities** | **`353,499,060.00`** |
| Investing | Capital expenditures | `-176,995,600.00` |
| Investing | **Net cash used in investing activities** | **`-176,995,600.00`** |
| Financing | Proceeds from (repayment of) long-term debt | `-54,300,000.00` |
| Financing | Dividends paid to shareholders | `-80,000,000.00` |
| Financing | **Net cash from financing activities** | **`-134,300,000.00`** |
| Reconciliation | **Effect of exchange rate changes on cash and cash equivalents** | **`10,775,377.30`**（`10775377.3046875`） |
| Reconciliation | Net change in cash and cash equivalents | `52,978,837.30`（`52978837.3046875`） |
| Reconciliation | Cash and cash equivalents at beginning of year | `332,720,000.00` |
| Reconciliation | Cash and cash equivalents at end of year | `385,698,837.30`（`385698837.3046875`） |

**計算の方法（計算例）：**

1. **現地通貨での運転資本と借入金の増減を期中平均レートで換算：**
   - `Trade receivables`（`1100`）については、事業体ごとに `-Δ(1100)_LC × average_rate` を計算する：`US01`（`-12,000,000 × 1.0 = -12,000,000.00`）、`UK01`（`-3,000,000 × 1.30 = -3,900,000.00`）、`DE01`（`-4,000,000 × 1.10 = -4,400,000.00`）、`FR01`（`-2,000,000 × 1.10 = -2,200,000.00`）、`BR01`（`-20,000,000 × 0.16384 = -3,276,800.00`）、`JP01`（`-300,000,000 × 0.0067 = -2,010,000.00`）。合計は `-27,786,800.00`（運転資本の四項目の合計 = `-31,342,160.00`）。
   - `Long-term debt`（`2500`）については：`US01` が `50,000,000 USD × 1.0 = -50,000,000.00` を返済し、`DE01` が `10,000,000 EUR × 1.10 = -11,000,000.00` を返済し（`DE01` の USD 建て貸借対照表の差額をそのままとると `70M × 1.16 - 80M × 1.04 = 81.2M - 83.2M = -2,000,000.00` となり、現金支出を `+9,000,000.00` 過小評価することに注意）、`JP01` が `1,000,000,000 JPY × 0.0067 = +6,700,000.00` を借り入れた。純キャッシュフローは `-54,300,000.00`（総額では借入 `+6,700,000.00`、返済 `-61,000,000.00`）。
2. **`BR01` の非資金の為替差損：** 借入金債務（`2700`）は `312,500,000.00 BRL`（`50M / 0.16`）から `320,000,000.00 BRL`（`50M / 0.15625`）に増え、勘定 `7200` に `7,500,000.00 BRL` の差損が生じた。これを期中平均レート（`0.16384`）で換算すると、営業活動のプラスの調整 **`+1,228,800.00 USD`** になる。
3. **現金に対する FX 影響額の完全な計算例（`UK01`、`proofs/fx_effect_on_cash.csv`）：**
   - 期首現金（`C₀ = 1.25`）：`40,000,000 GBP × 1.25 = 50,000,000.00 USD`。期末現金（`C₁ = 1.34`）：`37,500,000 GBP × 1.34 = 50,250,000.00 USD`。
   - 期中平均レート（`1.30`）での均等なキャッシュフロー：純利益 `26,250,000` + 減価償却費 `15,000,000` - 売掛金の増減 `3,000,000` - 棚卸資産 `2,000,000` + 買掛金 `1,000,000` + 未払法人税等 `250,000` - 設備投資 `20,000,000` = `17,500,000 GBP`（`+22,750,000.00 USD`）。
   - `2025-06-30` に親会社に支払った配当（直物レート `1.37`）：`-20,000,000 GBP × 1.37 = -27,400,000.00 USD`。
   - `UK01` の現金に対する分析的な FX 影響額：`40,000,000 × (1.34 - 1.25) + 17,500,000 × (1.34 - 1.30) + (-20,000,000) × (1.34 - 1.37) = 3,600,000.00 + 700,000.00 + 600,000.00 = +4,900,000.00 USD`（`50,000,000 + 22,750,000 - 27,400,000 + 4,900,000 = 50,250,000.00 USD` で一致）。6つの事業体すべての影響額を合計すると（`US01 0.00 + UK01 4,900,000.00 + DE01 3,441,600.00 + FR01 2,970,000.00 + BR01 -1,250,822.6953125 + JP01 714,600.00`）、**`10,775,377.3046875 USD`** になる。

## モデルの最終回答のコードを実行して得られた実際の結果（関連する値または出力を引用）

`scripts/librechat_gpt_5_medium/turn3.py` をサンドボックスで実行すると（0.781 秒で `exit_code = 0`、Python 3.13.15）、事業体ごとの換算の表、連結の表、純資産のロールフォワード、`ppe_rollforward_usd.csv` はすべて合格した。しかし採点ツール（`scripts/librechat_gpt_5_medium/runs/turn3/grade.json`）はターン3を **`FAIL_FINANCIAL`** に分類し、連結キャッシュフロー計算書（`output/turn3/consolidated_cash_flow.csv`）に **3件の重要な差異** があった：

| 表示科目（期待値 / 実際の値） | 期待値（USD） | GPT-5 が得た値（USD） | 差額（USD） | カテゴリ |
|---|---:|---:|---:|---|
| `Net cash from operating activities` | `353,499,060.00` | `339,836,170.00` | `-13,662,890.00` | `CASH_FLOW` |
| `Net cash from financing activities` | `-134,300,000.00` | `-124,900,000.00` | `+9,400,000.00` | `CASH_FLOW` |
| `Effect of exchange rate changes on cash and cash equivalents` | `10,775,377.30` | `15,038,267.30` | `+4,262,890.00` | `CASH_FLOW_FX` |

`scripts/librechat_gpt_5_medium/runs/turn3/output/turn3/consolidated_cash_flow.csv` と `stdout.txt` からの関連する抜粋：

- `Change in trade receivables`：**`-40,155,000.00`**（解答キー `-27,786,800.00`）
- `Change in inventories`：**`-30,358,750.00`**（解答キー `-18,797,600.00`）
- `Change in trade payables`：**`21,757,500.00`**（解答キー `11,593,400.00`）
- `Change in income taxes payable`：**`4,980,000.00`**（解答キー `3,648,840.00`）
- *（欠落）* `Other non-cash items`：暗黙の **`0.00`**（解答キー `1,228,800.00`）
- `Net cash from operating activities`：**`339,836,170.00`**（解答キー `353,499,060.00`。運転資本の誤り `-12,434,090.00` と、省かれた為替差損による `-1,228,800.00` が合わさったもの）
- `Borrowings (repayments) of long-term debt, net`：**`-44,900,000.00`**（解答キー `-54,300,000.00`）、`Net cash from financing activities`：**`-124,900,000.00`**（解答キー `-134,300,000.00`）
- `Effect of exchange rate changes on cash and cash equivalents`：**`15,038,267.30`**（解答キー `10,775,377.30`。40%近く高い）

これらの重要な失敗にもかかわらず、スクリプト自身が `output/turn3/checks.csv` に生成した **54件のチェック** はすべて **`PASS`** を報告した。`CFO + CFI + CFF + FX effect = Net change = 52,978,837.30` も含まれる。FX 影響額が残差のプラグ（調整項目）として計算されたためである（`fx_effect = net_change - (cfo + cfi + cff)`）。また `stderr.txt` では、`pandas 3.1.1` での `inplace=True` の使用により、スクリプトが4件の `Pandas4Warning` 警告を出した。

## 失敗を再現するために必要な手順（使用する入力データとコードの実行方法）

1. **入力データ：** `data/` にある9つの元の静的 CSV ファイルを使う：
   - `data/data_entities.csv`
   - `data/data_chart_of_accounts.csv`
   - `data/data_trial_balances.csv`
   - `data/data_fx_rates.csv`
   - `data/data_opening_translated_equity.csv`
   - `data/data_equity_events.csv`
   - `data/data_intercompany_balances.csv`
   - `data/data_intercompany_transactions.csv`
   - `data/data_ppe_rollforward_lc.csv`
2. **モデルが生成したコードの直接実行：** `scripts/librechat_gpt_5_medium/turn3.py` を（編集せずに）、これら9つの CSV を入れた `data/` サブフォルダのあるフォルダにコピーし、`pandas` と `numpy` をインストールした Python 3.13+ で実行する（ベンチマークのテスト環境：Python 3.13.15、`pandas 3.1.1`、`numpy 2.5.5`）：
   ```powershell
   python turn3.py
   ```
   スクリプトは表をターミナルに出力し、出力 CSV を `output/turn3/` に書き込む。`output/turn3/consolidated_cash_flow.csv` と `output/turn3/checks.csv` も含まれる。
3. **ベンチマークのハーネスによる自動実行と採点（プロジェクトのルートから）：**
   ```powershell
   py -3.15 benchmark/run_model.py --model scripts/librechat_gpt_5_medium --turn 3 --grade
   ```
   （ターン1と2の `PASS` の結果も検証するには `--all --grade`）。成果物は `scripts/librechat_gpt_5_medium/runs/turn3/` に保存される（`stdout.txt`、`stderr.txt`、`exit_code.txt`、`run_info.json`、`output/turn3/*.csv`、`grade.json`）。

## このやり取りで露呈したモデルの限界

このやり取りは、GPT-5（`openai/gpt-5`、推論 medium）が多通貨連結に適用した会計上の推論における、相互に関連する三つの失敗を露呈している：

1. **換算後の貸借対照表残高の増減と機能通貨建てキャッシュフローの混同（ASC 830-230 と期中平均レートのルール）：** モデルは `build_ppe_rollforward_usd` の中では PP&E の増加を期中平均レートで正しく換算した（`Capex = -176,995,600.00`）が、`build_consolidated_cash_flow` ではこの原則を捨て、運転資本と長期借入金の増減を USD に換算済みの連結残高の単純な差額として計算する安易な近道をとった（`get_cons_bs_value`）。その結果、貸借対照表の外貨換算の影響を営業活動（`-12,434,090.00`）と財務活動（`+9,400,000.00`。さらに ASC 230-10-45-7 に反して借入金を総額ではなく純額で表示した）に混入させた。
2. **以前に述べた非資金の事実を間接法に反映できない（ASC 230）：** モデルは、ターン1の前提（元本返済のない USD 建てのグループ内貸付金で、その為替調整が `BR01` の勘定 `7200` に計上される）を、`1,228,800.00 USD` の非資金の為替差損を営業キャッシュフローで足し戻すという要件に結びつけられなかった。
3. **自己検証を誤りに対して盲目にする残差のプラグの使用：** 為替レートの影響を事業体ごとの期首現金とキャッシュフローから直接計算する代わりに `fx_effect = net_change - (cfo + cfi + cff)` と定義したことで、モデルは三つの誤りすべてを `Effect of exchange rate changes on cash and cash equivalents` の行（`15,038,267.30` 対 `10,775,377.30`）に同時に覆い隠し、`CFO + CFI + CFF + FX effect = Net change` のチェックを、54件のチェックすべてで `PASS` を報告するトートロジーにしてしまった。
