# Meridian Table Foods — FY2025 決算および連結（US GAAP）

本リポジトリには、**Meridian Table Foods** グループの年次決算、外貨換算、会計上の連結、および三表財務モデルの作成に関する完全なソリューションが、米国の会計基準（**US GAAP**）に準拠して収録されています。

---

## 1. 人工知能モデルの情報

- **使用したLLMモデル**: Gemini 3.8 Flash (Medium)
- **推論エフォートの設定（Effort Level / Thinking）**: `0.50`（中 / Medium）

本モデルは、データ分析、US GAAP基準（ASC 830、ASC 810、ASC 230）に基づく会計モデリング、関数型スタイルによるPythonスクリプトの開発、セント単位での数値照合の検証、ならびにレポートと技術文書の作成を担当しました。

---

## 2. グループの概要と企業構造

**Meridian Table Foods** は米国に本社を置く食品業界の企業グループであり、表示通貨および報告通貨は **米ドル（USD）** です。

- **US01**（Meridian Table Foods Inc. — アメリカ、機能通貨：USD、親会社）
- **UK01**（Meridian Table UK Ltd — 英国、機能通貨：GBP、100%所有）
- **DE01**（Meridian Table Deutschland GmbH — ドイツ、機能通貨：EUR、100%所有）
- **FR01**（Meridian Table France SAS — フランス、機能通貨：EUR、100%所有）
- **BR01**（Meridian Table do Brasil Alimentos Ltda — ブラジル、機能通貨：BRL、100%所有）
- **JP01**（Meridian Table Japan KK — 日本、機能通貨：JPY、100%所有）

すべての子会社は親会社であるUS01自身が設立しました。したがって、**のれんは存在せず**、**非支配持分（NCI）も存在しません**。各事業体の機能通貨は、それぞれの現地通貨です。

---

## 3. プロジェクトの段階

本プロジェクトは、段階的かつ累積的な三つのステージで実行され、文書化されました。

### ステージ1：財務諸表のUSDへの換算（ASC 830-30）
*[turn1.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.md) に文書化し、[turn1.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn1.py) に実装しました*

- **換算方法（カレント・レート法）**：
  - **資産および負債**：各報告日（31/12/2024 および 31/12/2025）の期末日レートで換算しています。
  - **損益計算書**：2025年の収益、原価、費用、利得および損失の勘定は、2025会計年度の加重平均為替レート（*Average Rate*）で換算しています。
  - **資本金**：設立時および払込時の取得日レート（イベント日の *Spot Rate*）で維持しています。
  - **利益剰余金**：
    - 2024年の期首残高は報告されたとおりです。
    - 2025年の期末残高 = 期首残高 + 当期純利益 - 宣言された配当（宣言日／支払日の直物レートで換算）。
  - **為替換算調整勘定（CTA）**：
    - 純資産（株主資本）において貸借対照表を一致させるための差額（プラグ）として計算しています：
      $$\text{CTA} = \text{総資産} - \text{総負債} - \text{資本金} - \text{利益剰余金}$$
- **検証**：30件の自動テストに合格しました（現地通貨建て試算表の貸借一致、換算後貸借対照表の貸借一致、および期首CTAと前回レポートとの突合）。

---

### ステージ2：グループの会計上の連結（ASC 810）
*[turn2.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.md) に文書化し、[turn2.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn2.py) に実装しました*

- **必要なグループ内連結消去**：
  1. **グループ内貸付金**：US01の貸付金（債権）とBR01の借入金（債務）を、両報告日（31/12/2024 および 31/12/2025）において USD 50.000.000,00 の金額で相殺消去します。
  2. **グループ内利息**：US01の受取利息とBR01の支払利息を、USD 3.000.000,00 の金額で相殺消去します。
  3. **グループ内商品売上**：US01のグループ内売上高（USD 12.000.000,00）と、購入側子会社の売上原価（COGS）（UK01: $4M; DE01: $5M; FR01: $3M）を相殺消去します。すべての在庫は期中に第三者へ再販売されました（グループ内未実現利益 = ゼロ）。
  4. **グループ内配当**：US01の受取配当金（USD 28.000.000,00）と、UK01（USD 15.000.000,00）およびJP01（USD 13.000.000,00）が宣言した配当を相殺消去します。
  5. **子会社投資**：親会社の貸借対照表上の子会社投資の項目と、取得日レートによる子会社の資本金とを相殺消去します（2024年は USD 496.000.000,00、DE01への資本拠出後の2025年は USD 506.200.000,00）。
- **作成した財務諸表**：
  - 連結損益計算書（連結当期純利益 **USD 244.822.020,00**）。
  - 比較形式の連結貸借対照表（総資産：2024年 USD 2.089.470.000,00、2025年 USD 2.293.110.087,30）。
  - 連結株主資本等変動計算書（*Equity Roll-Forward*）。
- **検証**：43件の自動テストに合格しました（連結消去における複式簿記の貸借一致、連結貸借対照表の貸借一致、および期末純資産残高の突合）。

---

### ステージ3：三表モデルとPP&Eロールフォワード（ASC 230 & ASC 830-230）
*[turn3.md](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.md) に文書化し、[turn3.py](file:///C:/Users/lorduakiti/OneDrive/Desktop/IA/temp_ai/test_lilt_6/turn3.py) に実装しました*

- **連結キャッシュフロー計算書（間接法）**：
  - **ASC 830-230** に厳密に準拠して作成しており、現地通貨建ての営業キャッシュフロー、運転資本の増減、および投資キャッシュフローを期中平均レートでUSDに換算しています。
  - 期首現金から期末現金への調整は、独立した表示項目によって行っています：
    *Effect of exchange rate changes on cash and cash equivalents* = **USD 10.775.377,30**。
  - **営業活動による純キャッシュフロー**：USD 353.499.060,00。
  - **投資活動による純キャッシュフロー（設備投資）**：-USD 176.995.600,00。
  - **財務活動による純キャッシュフロー**：-USD 134.300.000,00（外部への配当：-$80M、借入金の返済：-$61M、借入による収入：+$6,7M）。
  - **現金の純増減**：USD 52.978.837,30（期首現金：USD 332.720.000,00 $\rightarrow$ 期末現金：USD 385.698.837,30）。
- **有形固定資産（PPE）のUSD建てロールフォワード**：
  - *Gross cost*、*Accumulated depreciation*、*Net book value* の内訳。
  - 増減の行：期首残高、増加（期中平均レートで換算）、当期の減価償却費（期中平均レート）、為替換算差額、期末残高（期末日レート）。
  - 6つの事業体それぞれについて個別に作成し、`GROUP` レベルで連結しています（貸借対照表上の純PPE USD 1.223.347.500,00 と完全に一致します）。
- **検証**：52件の自動テストに **100% PASS**、**0,00 の差異** で合格しました。

---

## 4. リポジトリの構成と生成ファイル

```
├── data/                                 # 元の入力CSVファイル
│   ├── data_chart_of_accounts.csv
│   ├── data_entities.csv
│   ├── data_equity_events.csv
│   ├── data_fx_rates.csv
│   ├── data_intercompany_balances.csv
│   ├── data_intercompany_transactions.csv
│   ├── data_opening_translated_equity.csv
│   ├── data_ppe_rollforward_lc.csv
│   └── data_trial_balances.csv
├── output/
│   ├── turn1/                            # ステージ1の出力
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   ├── turn2/                            # ステージ2の出力
│   │   ├── eliminations.csv
│   │   ├── consolidated_income_statement.csv
│   │   ├── consolidated_balance_sheet.csv
│   │   ├── equity_rollforward.csv
│   │   ├── entity_balance_sheet_usd.csv
│   │   ├── entity_income_statement_usd.csv
│   │   └── checks.csv
│   └── turn3/                            # ステージ3の全出力
│       ├── consolidated_cash_flow.csv
│       ├── ppe_rollforward_usd.csv
│       ├── consolidated_balance_sheet.csv
│       ├── consolidated_income_statement.csv
│       ├── equity_rollforward.csv
│       ├── eliminations.csv
│       ├── entity_balance_sheet_usd.csv
│       ├── entity_income_statement_usd.csv
│       └── checks.csv
├── turn1.py                              # ステージ1の実行可能なソースコード
├── turn2.py                              # ステージ2の実行可能なソースコード
├── turn3.py                              # 最終版の完全な実行可能ソースコード（ステージ3）
├── turn1.md                              # ステージ1の詳細な技術レポート
├── turn2.md                              # ステージ2の詳細な技術レポート
├── turn3.md                              # ステージ3の詳細な技術レポート
└── README.md                             # この概要ドキュメント
```

---

## 5. 実行手順

スクリプトは純粋なPythonで開発されており、依存関係は `pandas` と `numpy` のみに厳密に限定され、**Python 3.13+** と互換性があります。

いずれかのステージの結果を再現するには、ターミナルでプロジェクトのルートから次のコマンドを実行してください：

```bash
# ステージ1の実行（財務諸表の換算）
python turn1.py

# ステージ2の実行（連結および連結消去）
python turn2.py

# ステージ3の実行（連結キャッシュフローおよびPP&E）
python turn3.py
```

各スクリプトは `data/` 内の入力ファイルを処理し、整形済みの財務諸表と照合監査表をターミナルに出力し、`output/` 内の該当するサブフォルダに `.csv` ファイルを書き出します。
