換算はうまくいきました。次のステップ：グループを USD で連結します。

プログラムを拡張し、換算後の六つの事業体を US GAAP（ASC 810）に基づいて連結するようにしてください。すべての子会社は100%所有です。次のグループ内項目を、これだけ正確に消去してください：

1. グループ内貸付金：US01 の intercompany loan receivable と BR01 の intercompany loan payable を、両方の貸借対照表日で相殺。
2. グループ内利息：US01 の intercompany interest income と BR01 の intercompany interest expense を相殺。
3. グループ内の商品売上：US01 の intercompany revenue と購入側事業体の cost of goods sold を相殺。その棚卸資産はすべて再販売されたため、未実現利益はありません。
4. グループ内配当：US01 の intercompany dividend income と、UK01 および JP01 が US01 に対して宣言した配当を相殺。
5. 子会社への投資：US01 の investment in subsidiaries と、取得日レートによる USD 建ての子会社の share capital を、両方の貸借対照表日で相殺。

上に挙げたグループ内の残高または取引でないものは、すべて連結財務諸表に残ります。連結貸借対照表では、CTA を accumulated other comprehensive income として表示します。

**このステップの新しい出力ファイル**（数値の形式と符号の表示はステップ1と同じです。ステップ1の三つのファイルも引き続き作成してください）

1. `eliminations.csv`、列 `period_end, elimination, line_item, amount_usd`：各消去仕訳の片側ごとに一行。
2. `consolidated_income_statement.csv`、列 `line_item, amount_usd`。表示科目は次の順序とします：Revenue; Cost of goods sold; Selling general and administrative expenses; Depreciation expense; Interest expense; Foreign exchange transaction gain (loss); Income tax expense; Net income。収益と利得は正、費用と損失は負とします。
3. `consolidated_balance_sheet.csv`、列 `period_end, line_item, amount_usd`、2024-12-31 と 2025-12-31 について。表示科目は次の順序とします：Cash and cash equivalents; Trade receivables; Inventories; Property plant and equipment - net; Total assets; Trade payables; Income taxes payable; Long-term debt; Total liabilities; Share capital; Retained earnings; Accumulated other comprehensive income; Total equity; Total liabilities and equity。
4. `equity_rollforward.csv`、列 `component, line_item, amount_usd`。構成要素：Share capital; Retained earnings; Accumulated other comprehensive income; Total equity。各構成要素の表示科目は次の順序とします：Opening balance; Net income; Dividends declared; Other comprehensive income; Closing balance。残高と増加は正、配当は負とします。
5. `checks.csv`（列はステップ1と同じ）には、少なくとも次も含めてください：すべての消去仕訳の合計がゼロになる。連結貸借対照表が両日付で一致する。純資産のロールフォワードの各期末残高が連結貸借対照表と等しい。

**このステップのコーディング要件**

1. `turn2.py` という名前の、完全で単独で動く Python ファイルを一つ返してください。私はそれをプロジェクトのルート（`data/` フォルダの隣）に保存し、`python turn2.py` で実行します。
2. `turn2.py` には、`turn1.py` が行うことをすべて含む、プログラム全体を含めてください。以前のスクリプトをインポートしないでください。
3. 入力は、この会話で挙げた `data/` の元の CSV ファイルからのみ読んでください。このスクリプトや以前のスクリプトが書き出したファイルは決して読まず、入力値（残高、レート、イベントの金額）をコードにハードコードしないでください。
4. コードは関数型のスタイルの小さな関数として書いてください：クラスなし、グローバルな可変状態なし、すべての関数に短い docstring を付け、`if __name__ == "__main__":` の下で `main()` を呼び出してください。
5. Python の標準ライブラリ、pandas、numpy のみを使ってください。コードは Python 3.13 以降で動作しなければなりません。`DataFrame.to_markdown()` は使わないでください（オプションの `tabulate` パッケージが必要です）。
6. すべての結果を、明確なタイトルを付けた表としてターミナルに出力し、続けて検証チェックの表（check, expected, actual, difference, PASS/FAIL）を出力してください。
7. ステップ1と2のすべての出力テーブルを、この会話で挙げたファイル名と列を使って `output/turn2/<file name>` に保存してください（フォルダが存在しない場合は作成してください）。
