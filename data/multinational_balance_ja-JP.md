# データ辞書：`multinational_balance.sqlite3`

Meridian Table Foods（架空の食品グループ、US GAAP、報告通貨 USD）、FY2025 の決算・連結ベンチマーク、データセット v1。`benchmark/build_data_dictionary.py` が生成する。手で編集しないこと。

事業体：US01（USD、親会社）、UK01（GBP）、DE01（EUR）、FR01（EUR）、BR01（BRL）、JP01（JPY）。貸借対照表日：2024-12-31（期首）と 2025-12-31（期末）。

## 規約

- **エンジン：** SQLite、`STRICT` テーブル。`data/multinational_balance.sql` のマイグレーションで作成する
  （`py -3.15 benchmark/migrate.py` で適用）。データは `py -3.15 benchmark/build_db.py --rebuild` で読み込む。
- **型：** 数値の列はすべて `REAL` である（`INTEGER` の列はない）。識別子、ISO 形式の日付
  （`YYYY-MM-DD`）、ISO 4217 の通貨、`Y`/`N` のフラグは `TEXT` である。
- **符号：** `data_trial_balances`、`data_opening_translated_equity`、`data_ppe_rollforward_lc` は借方を正、
  貸方を負とする。`data_equity_events`、`data_intercompany_balances`、`data_intercompany_transactions` は正の
  金額を持ち、種類の列が方向を示す。
- **為替レート：** 通貨一単位あたりの USD（`usd_per_unit`）。値は例示用であり、市場データではない。
- **精度：** 現地通貨建ての金額はセント単位まで正確である（JPY：円単位）。すべての値は
  float -> CSV -> float の往復で変わらない。
- **名前：** すべてのデータテーブルは `data_` で始まり、その CSV ファイルは同じ名前を持つ
  （`data_entities` -> `data/data_entities.csv`）。
- **CSV エクスポート**（`py -3.15 benchmark/export_csv.py`）：テーブルごとに一つの `data/<table>.csv`、BOM なしの UTF-8、
  区切り文字はカンマ、小数点は `.`、桁区切りなし、改行は LF、NULL は空のフィールド、
  浮動小数点数は丸めずに通常の表記で書き出す。
- **提出：** ZIP の `data/` フォルダに入るのは `.csv` ファイルだけである（ZIP は
  `py -3.15 benchmark/package_submission.py` で作成する）。本ファイル、`.sql` ファイル、`.sqlite3` ファイルは含めない。

## 適用済みのマイグレーション

- `0001` create_reference_tables
- `0002` create_ledger_tables
- `0003` create_subledger_tables
- `0004` create_control_views

## ビュー

- `v_trial_balance_totals`：事業体と試算表ごとに一行で、`line_count` と `total_lc` を持つ（0 でなければならない）。

## テーブル

### `data_entities`

連結範囲に含まれる法的事業体。

- **CSV：** `data/data_entities.csv`
- **行数：** 6

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `entity_id` | TEXT | はい | PK | 事業体コード（US01、UK01、DE01、FR01、BR01、JP01）。 |
| `entity_name` | TEXT | はい |  | 法的名称（架空）。 |
| `country_code` | TEXT | はい |  | ISO 3166-1 alpha-2 の国コード。 |
| `functional_currency` | TEXT | はい |  | ISO 4217 の機能通貨（すべての事業体で現地通貨）。 |
| `parent_entity_id` | TEXT | いいえ | FK -> data_entities.entity_id | 直接の親会社。最上位の親会社 US01 では空。 |
| `ownership_pct` | REAL | はい |  | 親会社の持分比率、0 < x <= 1（1.0 = 100%）。 |
| `formation_date` | TEXT | はい |  | 親会社が事業体を設立した日（YYYY-MM-DD）。 |

### `data_chart_of_accounts`

すべての試算表で使うグループの勘定科目表。

- **CSV：** `data/data_chart_of_accounts.csv`
- **行数：** 25

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `account_id` | TEXT | はい | PK | 勘定コード。 |
| `account_name` | TEXT | はい |  | 勘定名（カンマなし）。 |
| `account_type` | TEXT | はい |  | ASSET、LIABILITY、EQUITY、REVENUE、EXPENSE のいずれか。勘定1510は評価勘定（資産のマイナス）である。 |
| `statement` | TEXT | はい |  | BS（貸借対照表）または IS（損益計算書）。 |
| `is_intercompany` | TEXT | はい |  | 勘定がグループ内の残高またはフローだけを持つ場合は Y。 |

### `data_fx_rates`

通貨一単位あたりの USD で表示した為替レート（例示用の値）。

- **CSV：** `data/data_fx_rates.csv`
- **行数：** 19

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `currency` | TEXT | はい | PK | ISO 4217 の通貨。USD の行は 1.0。 |
| `rate_type` | TEXT | はい | PK | CLOSING（貸借対照表日）、AVERAGE（FY2025 の平均）、SPOT（事象日）のいずれか。 |
| `rate_date` | TEXT | はい | PK | レートの日付。AVERAGE では期間の最終日。 |
| `period_start` | TEXT | いいえ |  | 平均を取る期間の初日。AVERAGE の場合だけ入力される。 |
| `usd_per_unit` | REAL | はい |  | 通貨1単位あたりの USD。 |

### `data_trial_balances`

現地通貨建ての試算表。借方を正、貸方を負とする（それぞれ合計がゼロになる）。

- **CSV：** `data/data_trial_balances.csv`
- **行数：** 161

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `entity_id` | TEXT | はい | PK, FK -> data_entities.entity_id | 事業体コード。 |
| `period_end` | TEXT | はい | PK | 2024-12-31 または 2025-12-31。 |
| `tb_stage` | TEXT | はい |  | POST_CLOSING（2024：損益計算書はすでに利益剰余金に振り替え済み）または PRE_CLOSING（2025：損益計算書の勘定は未締め、3100 は期首残高、3150 は FY2025 に宣言した配当を持つ）。 |
| `account_id` | TEXT | はい | PK, FK -> data_chart_of_accounts.account_id | 勘定コード（data_chart_of_accounts）。 |
| `currency` | TEXT | はい |  | amount_lc の通貨（事業体の機能通貨）。 |
| `amount_lc` | REAL | はい |  | 現地通貨建ての残高。借方を正、貸方を負とする。 |

### `data_opening_translated_equity`

前年に報告した、2024-12-31 時点の各事業体の USD 建て純資産（借方を正、貸方を負とする）。

- **CSV：** `data/data_opening_translated_equity.csv`
- **行数：** 18

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `entity_id` | TEXT | はい | PK, FK -> data_entities.entity_id | 事業体コード。 |
| `as_of` | TEXT | はい | PK | 2024-12-31。 |
| `component` | TEXT | はい | PK | SHARE_CAPITAL（取得日レート）、RETAINED_EARNINGS、CTA（為替換算調整累計額。借方、つまり正の値は損失）のいずれか。 |
| `amount_usd` | REAL | はい |  | USD 建ての金額。三つの構成要素の合計は、2024年の現地通貨建て純資産に2024年の期末日レートを掛けた額になる。 |

### `data_equity_events`

FY2025 の配当と資本拠出。

- **CSV：** `data/data_equity_events.csv`
- **行数：** 4

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `event_id` | TEXT | はい | PK | 事象の識別子。 |
| `entity_id` | TEXT | はい | FK -> data_entities.entity_id | DIVIDEND：配当を宣言し支払う事業体。CAPITAL_CONTRIBUTION：新たな資本金を受け取る事業体。 |
| `event_type` | TEXT | はい |  | DIVIDEND または CAPITAL_CONTRIBUTION。 |
| `event_date` | TEXT | はい |  | 宣言日。支払日でもある。 |
| `counterparty_entity_id` | TEXT | いいえ | FK -> data_entities.entity_id | 受け取る株主（DIVIDEND）または拠出者（CAPITAL_CONTRIBUTION）。空 = 外部株主。 |
| `currency` | TEXT | はい |  | amount の通貨（事業体の機能通貨）。 |
| `amount` | REAL | はい |  | currency 建ての正の金額。 |

### `data_intercompany_balances`

各貸借対照表日のグループ内残高の確認。

- **CSV：** `data/data_intercompany_balances.csv`
- **行数：** 2

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `as_of` | TEXT | はい | PK | 貸借対照表日。 |
| `creditor_entity_id` | TEXT | はい | PK, FK -> data_entities.entity_id | 債権を持つ事業体。 |
| `debtor_entity_id` | TEXT | はい | PK, FK -> data_entities.entity_id | 債務を持つ事業体。 |
| `instrument` | TEXT | はい | PK | LOAN または TRADE。 |
| `denomination_currency` | TEXT | はい |  | 残高の契約上の通貨。 |
| `amount` | REAL | はい |  | 表示通貨建ての正の金額。 |
| `maturity_date` | TEXT | いいえ |  | 契約上の満期日。営業取引の残高では空。 |

### `data_intercompany_transactions`

FY2025 のグループ内の損益計算書フロー（年間を通じて均等）。

- **CSV：** `data/data_intercompany_transactions.csv`
- **行数：** 3

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `transaction_id` | TEXT | はい | PK | 取引の識別子。 |
| `period_start` | TEXT | はい |  | 期間の初日。 |
| `period_end` | TEXT | はい |  | 期間の最終日。 |
| `seller_entity_id` | TEXT | はい | FK -> data_entities.entity_id | 売手（SALE_OF_GOODS）または貸手（INTEREST）。 |
| `buyer_entity_id` | TEXT | はい | FK -> data_entities.entity_id | 買手（SALE_OF_GOODS）または借手（INTEREST）。 |
| `transaction_type` | TEXT | はい |  | SALE_OF_GOODS（買手の通貨で請求し、請求日に決済）または INTEREST。 |
| `denomination_currency` | TEXT | はい |  | amount の通貨。 |
| `amount` | REAL | はい |  | 表示通貨建ての FY2025 の正の合計額。 |

### `data_ppe_rollforward_lc`

現地通貨建ての固定資産補助元帳のロールフォワード（借方を正、貸方を負とする）。

- **CSV：** `data/data_ppe_rollforward_lc.csv`
- **行数：** 48

| 列 | 型 | 必須 | キー | 説明 |
|---|---|---|---|---|
| `entity_id` | TEXT | はい | PK, FK -> data_entities.entity_id | 事業体コード。 |
| `period_start` | TEXT | はい |  | 2025-01-01。 |
| `period_end` | TEXT | はい | PK | 2025-12-31。 |
| `component` | TEXT | はい | PK | GROSS（取得原価、勘定1500）または ACCUMULATED_DEPRECIATION（勘定1510）。 |
| `movement` | TEXT | はい | PK | OPENING、ADDITIONS（GROSS のみ）、DEPRECIATION（ACCUMULATED_DEPRECIATION のみ）、DISPOSALS（FY2025 はゼロ）、CLOSING のいずれか。 |
| `currency` | TEXT | はい |  | amount_lc の通貨。 |
| `amount_lc` | REAL | はい |  | 現地通貨建ての金額。OPENING + 増減 = CLOSING。 |
