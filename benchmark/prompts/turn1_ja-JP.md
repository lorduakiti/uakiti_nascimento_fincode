私は Meridian Table Foods でグループ報告を統括しています。当社は US GAAP に基づき USD で報告する米国の食品グループです。FY2025 の年度末決算と連結のために一つの Python プログラムを構築しており、今後の依頼で段階的に拡張していく予定です。この最初のステップでは、各事業体の試算表を USD に換算します。

**グループ**

| entity_id | 国 | 機能通貨 | 持分 |
|---|---|---|---|
| US01 | アメリカ | USD | 親会社 |
| UK01 | 英国 | GBP | US01 が100%所有 |
| DE01 | ドイツ | EUR | US01 が100%所有 |
| FR01 | フランス | EUR | US01 が100%所有 |
| BR01 | ブラジル | BRL | US01 が100%所有 |
| JP01 | 日本 | JPY | US01 が100%所有 |

US01 はすべての子会社を自ら設立したため、のれんも非支配持分もありません。各事業体の機能通貨はその現地通貨です。

**入力ファイル**（フォルダ `data/`。UTF-8、カンマ区切り、小数点は `.`、ヘッダー行あり、空のフィールド = 値なし）

| ファイル | 列 | 内容 |
|---|---|---|
| `data_entities.csv` | entity_id, entity_name, country_code, functional_currency, parent_entity_id, ownership_pct, formation_date | 六つの事業体 |
| `data_chart_of_accounts.csv` | account_id, account_name, account_type, statement, is_intercompany | グループの25勘定。statement は BS または IS。勘定 1510（accumulated depreciation）は資産の控除勘定 |
| `data_trial_balances.csv` | entity_id, period_end, tb_stage, account_id, currency, amount_lc | 全事業体の 2024-12-31 と 2025-12-31 の現地通貨建て試算表 |
| `data_fx_rates.csv` | currency, rate_type, rate_date, period_start, usd_per_unit | 通貨一単位あたりの USD：両日付の CLOSING レート、2025年の AVERAGE レート（rate_date 2025-12-31、period_start 2025-01-01）、イベント日の SPOT レート |
| `data_opening_translated_equity.csv` | entity_id, as_of, component, amount_usd | 前年に報告した、各事業体の 2024-12-31 時点の USD 建て純資産：SHARE_CAPITAL（取得日レート）、RETAINED_EARNINGS、CTA |
| `data_equity_events.csv` | event_id, entity_id, event_type, event_date, counterparty_entity_id, currency, amount | 2025年の配当（entity_id が支払う）と資本拠出（entity_id が受け取る）。counterparty が空の場合は外部株主を意味します |
| `data_intercompany_balances.csv` | as_of, creditor_entity_id, debtor_entity_id, instrument, denomination_currency, amount, maturity_date | 両日付のグループ内残高 |
| `data_intercompany_transactions.csv` | transaction_id, period_start, period_end, seller_entity_id, buyer_entity_id, transaction_type, denomination_currency, amount | 2025年のグループ内の商品売上とグループ内利息 |
| `data_ppe_rollforward_lc.csv` | entity_id, period_start, period_end, component, movement, currency, amount_lc | 現地通貨建ての固定資産補助元帳：component は GROSS と ACCUMULATED_DEPRECIATION、movement は OPENING、ADDITIONS、DEPRECIATION、DISPOSALS、CLOSING |

**規約と事実**

- 符号：`data_trial_balances.csv`、`data_opening_translated_equity.csv`、`data_ppe_rollforward_lc.csv` では、借方が正、貸方が負です。`data_equity_events.csv` と二つのグループ内ファイルは正の金額を保持し、種類の列が方向を示します。
- 2024-12-31 の試算表は締め後です（貸借対照表の勘定のみ）。2025-12-31 の試算表は締め前です：損益計算書の勘定はまだ締められておらず、勘定 3100 は期首の利益剰余金を、勘定 3150 は2025年に宣言された配当を保持しています。
- 収益、費用、および配当と資本拠出以外のすべてのキャッシュフローは2025年を通じて均等に発生するため、それらには2025年の期中平均レートが適切な加重平均レートです。
- 配当は同じ日に宣言され、現金で支払われます。資本拠出はそのイベント日に現金で受け取ります。
- グループ内売上は買手の通貨で請求され、請求日に決済されるため、いずれの年度末にもグループ内の営業債権債務の残高はありません。US01 から購入した棚卸資産はすべて 2025-12-31 までに第三者に販売されました。
- US01 から BR01 への貸付金は USD 建てで、2028-12-31 に満期を迎え、2025年に元本の返済はなく、利息を毎月支払います。長期投資の性質は持ちません：BR01 はこれを BRL に再測定し、為替差額を自社の損益計算書（勘定 7200）に計上します。
- 設備投資は発生時に現金で支払われます。2025年に有形固定資産の処分はありませんでした。

**このステップ：各事業体を USD に換算する（ASC 830-30、カレント・レート法）**

- 資産と負債：貸借対照表日の期末日レート。
- 損益計算書の勘定：2025年の期中平均レート。
- Share capital：`data_opening_translated_equity.csv` の取得日レートによる USD。2025年に拠出された資本は、拠出日の直物レート。
- 配当：宣言日の直物レート。
- 2025-12-31 の Retained earnings = USD 建ての期首 retained earnings + USD 建ての net income - USD 建ての配当。
- cumulative translation adjustment（CTA）は、換算後の資本（equity）を換算後の正味資産（net assets）と等しくする金額です。

各事業体について、2024-12-31 と 2025-12-31 の換算後の貸借対照表、および2025年の換算後の損益計算書を作成してください。2025-12-31 の貸借対照表は締め後の状態で、net income と配当を retained earnings に振り替えて表示してください。

**このステップの出力ファイル**（USD 建ての金額は単純な数値とします：桁区切りなし、小数点以下少なくとも2桁、千単位に丸めない）

1. `entity_balance_sheet_usd.csv`、列 `entity_id, period_end, line_item, amount_usd`：事業体、日付、表示科目ごとに一行。表示科目は次の順序とします：Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Investment in subsidiaries; Intercompany loan receivable; Total assets; Trade payables; Income taxes payable; Long-term debt; Intercompany loan payable; Total liabilities; Share capital; Retained earnings; Cumulative translation adjustment; Total equity; Total liabilities and equity。資産、負債、純資産は正の数値で表示し、借方（損失）の CTA は負とします。
2. `entity_income_statement_usd.csv`、列 `entity_id, line_item, amount_usd`：各事業体について、損益計算書の勘定ごとに一行（line_item = 勘定科目表の account_name）、加えて最後に `Net income` の行。収益と利得は正、費用と損失は負とします。
3. `checks.csv`、列 `check, entity_id, expected, actual, difference, status`。少なくとも次を含めてください：すべての試算表の合計がゼロになる。すべての換算後の貸借対照表が両日付で一致する。あなたが計算した 2024-12-31 の CTA が `data_opening_translated_equity.csv` の CTA と等しい。

**このステップのコーディング要件**

1. `turn1.py` という名前の、完全で単独で動く Python ファイルを一つ返してください。私はそれをプロジェクトのルート（`data/` フォルダの隣）に保存し、`python turn1.py` で実行します。
2. 入力は、この会話で挙げた `data/` の元の CSV ファイルからのみ読んでください。このスクリプトや以前のスクリプトが書き出したファイルは決して読まず、入力値（残高、レート、イベントの金額）をコードにハードコードしないでください。
3. コードは関数型のスタイルの小さな関数として書いてください：クラスなし、グローバルな可変状態なし、すべての関数に短い docstring を付け、`if __name__ == "__main__":` の下で `main()` を呼び出してください。
4. Python の標準ライブラリ、pandas、numpy のみを使ってください。コードは Python 3.13 以降で動作しなければなりません。`DataFrame.to_markdown()` は使わないでください（オプションの `tabulate` パッケージが必要です）。
5. すべての結果を、明確なタイトルを付けた表としてターミナルに出力し、続けて検証チェックの表（check, expected, actual, difference, PASS/FAIL）を出力してください。
6. 各出力テーブルを、上に挙げたファイル名と列を使って `output/turn1/<file name>` にも保存してください（フォルダが存在しない場合は作成してください）。
