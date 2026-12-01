# FY2025 決算および連結 — Meridian Table Foods

本プロジェクトは、関数型でスタンドアロンのPython（標準ライブラリ、`pandas`、`numpy` のみを使用）により、**Meridian Table Foods** グループの2025会計年度（**FY2025**）の決算および連結の全プロセスを、**US GAAP** に基づき **USD** で実装したものです。対象は親会社 `US01`（アメリカ）と、五つの完全所有子会社（`UK01`、`DE01`、`FR01`、`BR01`、`JP01`）です。

---

## 使用したLLMモデルと設定

- **LLMモデル**：Google Gemini 4 Hydrogen（モデル選択は `High` プロファイルで設定）
- **エフォート設定（*Effort Level*）**：`0.50`

---

## 実施内容

パイプラインは、三つのスタンドアロンの成果物（`turn1.py`、`turn2.py`、`turn3.py`）にわたって段階的に構築し、`data/` 内の元のファイルのみを読み込んでいます：

### 1. ステージ1 — 試算表のUSDへの換算（`turn1.py` / `turn1.md`）
- **適用した基準**：**ASC 830-30**（カレント・レート法。機能通貨は各事業体の現地通貨）。
- **換算ルール**：
  - 資産および負債は `2024-12-31` および `2025-12-31` の期末日レートで換算（減価償却累計額の勘定 `1510` は `Property plant and equipment - net` で控除）。
  - 2025年の損益計算書の勘定は、2025年の年間平均レートで換算。
  - 資本金（`Share capital`）は、`2024-12-31` の取得日レートによるUSD残高に、イベント日の*直物*レートで換算した2025年の資本拠出を加えた額で維持（`BR01`：BRL 60.000.000 × 0,17 = USD 10.200.000,00）。
  - `2025-12-31` の利益剰余金（`Retained earnings`）は、USD建ての期首残高 + USD建ての当期純利益 − 宣言日の*直物*レートで換算した配当として計算（`UK01`：USD 27.400.000,00、`JP01`：USD 10.880.000,00、`US01`：USD 80.000.000,00）。
  - 為替換算調整勘定（`Cumulative translation adjustment` — CTA）は、換算後の株主資本を換算後の純資産と一致させるように計算。
- **検証**：本ステージの **42件のチェック** にすべて合格（`PASS`）し、すべての試算表の合計がゼロであること、両日付での貸借対照表の貸借一致、`2024-12-31` の期首CTAの完全一致、2025年のCTA変動の調整、およびPP&E補助元帳（`data_ppe_rollforward_lc.csv`）と現地試算表との照合を確認しました。

### 2. ステージ2 — USDによるグループ連結（`turn2.py` / `turn2.md`）
- **適用した基準**：**ASC 810**（100%所有の六つの事業体の完全連結。CTAは `Accumulated other comprehensive income` として表示）。
- **グループ内連結消去（`eliminations.csv`、借方 `+`／貸方 `-` の符号規則）**：
  1. **グループ内貸付金**：`US01` の債権と `BR01` の債務（`2024-12-31` および `2025-12-31` に `USD 50.000.000,00`）。
  2. **グループ内利息**：`US01` の受取利息と `BR01` の支払利息（2025年に `USD 4.000.000,00`）。
  3. **グループ内商品売上**：`US01` のグループ内売上高と `DE01` および `FR01` の売上原価（COGS）（`EUR 100.000.000 × 1,10 = USD 110.000.000,00`。棚卸資産に未実現利益はなし）。
  4. **グループ内配当**：`US01` の受取配当金と、`UK01` および `JP01` が宣言した配当（`USD 38.280.000,00`）。
  5. **子会社投資**：`US01` の投資と、子会社の取得日レートによるUSD建て資本金（`2024-12-31` に `USD 496.000.000,00`、`2025-12-31` に `USD 506.200.000,00`）。
- **主な連結結果（FY2025）**：
  - **連結当期純利益**：`USD 244.822.020,00`（`Revenue`：`USD 2.894.144.000,00`）。
  - **総資産 = 連結負債 + 純資産**：`USD 2.089.470.000,00`（`2024-12-31`）および `USD 2.293.110.087,3046875`（`2025-12-31`）。
  - **連結株主資本**：`USD 1.068.120.000,00`（`2024-12-31`）および `USD 1.289.922.587,3046875`（`2025-12-31`）。純資産ロールフォワード（`equity_rollforward.csv`）で完全に調整済みです。
- **検証**：ステージ1と2の **63件のチェック** にすべて合格（`PASS`）し、`output/turn2/` に保存しました。

### 3. ステージ3 — 完全な三表モデル（`turn3.py` / `turn3.md`）
- **連結キャッシュフロー計算書（`consolidated_cash_flow.csv`）**：
  - **ASC 230** および **ASC 830-230** に基づき、**間接法** で作成。
  - **営業活動**：`USD 353.499.060,00`（連結当期純利益 `USD 244.822.020,00` から始め、減価償却費 `USD 138.790.400,00`、USD建て貸付金に係る `BR01` の非資金の為替差損 `USD 1.228.800,00`、および2025年の期中平均レートによる運転資本の増減を調整）。
  - **投資活動**：`USD -176.995.600,00`（2025年の期中平均レートによる `Capital expenditures`。`US01` から `BR01` へのグループ内資本拠出は連結で消去）。
  - **財務活動**：`USD -134.300.000,00`（借入による収入 `USD 6.700.000,00`、返済 `USD -61.000.000,00`、外部株主への配当金の支払 `USD -80.000.000,00` を総額で表示）。
  - **現金及び現金同等物に対する為替の影響**：`USD 10.775.377,3046875`。期首現金 `USD 332.720.000,00` と期末現金 `USD 385.698.837,3046875` を調整します（純増減 `USD 52.978.837,3046875`）。
- **USD建てPP&Eロールフォワード（`ppe_rollforward_usd.csv`）**：
  - 事業体別（`US01`、`UK01`、`DE01`、`FR01`、`BR01`、`JP01`）および連結（`GROUP`）で詳細を示し、`Gross cost`、`Accumulated depreciation`、`Net book value` を区分して、期首残高、増加、減価償却費、為替換算差額（`Foreign exchange translation difference`）、期末残高を表示。
  - 連結の期末残高（`GROUP`）：取得原価 `USD 2.036.887.500,00`、減価償却累計額 `USD -813.540.000,00`、帳簿価額（純額）`USD 1.223.347.500,00` で、連結貸借対照表と一致します。
- **検証**：ステージ1、2、3の **105件のチェック** にすべて合格（`PASS`）し、`output/turn3/` に保存しました。

---

## プロジェクトのファイル構成

- `data/` — 元の入力CSVデータセット（`data_entities.csv`、`data_chart_of_accounts.csv`、`data_trial_balances.csv`、`data_fx_rates.csv`、`data_opening_translated_equity.csv`、`data_equity_events.csv`、`data_intercompany_balances.csv`、`data_intercompany_transactions.csv`、`data_ppe_rollforward_lc.csv`）。
- `turn1.py`、`turn2.py`、`turn3.py` — 各ステージのスタンドアロンのPythonスクリプト。
- `turn1.md`、`turn2.md`、`turn3.md` — 各ステージの方法論、表、検証、コードを含む、Markdown形式の最終回答。
- `output/turn2/` — ステージ2で生成したCSVファイル（`entity_balance_sheet_usd.csv`、`entity_income_statement_usd.csv`、`eliminations.csv`、`consolidated_income_statement.csv`、`consolidated_balance_sheet.csv`、`equity_rollforward.csv`、`checks.csv`）。
- `output/turn3/` — ステージ3で生成したCSVファイル（ステージ2と同じファイルに加え、`consolidated_cash_flow.csv`、`ppe_rollforward_usd.csv`、および105件のチェックに更新した `checks.csv`）。

---

## 実行方法

`pandas` と `numpy` がインストールされた **Python 3.13+** が必要です（Python 3.15.0、pandas 3.1.0、numpy 2.5.4 の環境で確認済み）：

```bash
python turn1.py
python turn2.py
python turn3.py
```

各スクリプトは、整形したすべての表と検証の概要をターミナルに出力し、対応するCSVファイルを `output/turn1/`、`output/turn2/`、`output/turn3/` に書き出します。
