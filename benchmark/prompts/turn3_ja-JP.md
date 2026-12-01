連結はうまくいきました。最後のステップ：三表モデルを完成させます。

プログラムを次のように拡張してください：

1. 2025年の連結キャッシュフロー計算書。連結当期純利益から始める間接法により、US GAAP の ASC 230 と ASC 830-230 に基づいて作成し、独立した行 "Effect of exchange rate changes on cash and cash equivalents" を設けてください。
2. 各事業体とグループについての USD 建ての有形固定資産のロールフォワード。取得原価と減価償却累計額を別々に示し、2024-12-31 の残高から 2025-12-31 の残高までを、外貨換算差額を独立した行として表示してください。

どちらもステップ2の連結貸借対照表と一致しなければなりません。

**このステップの新しい出力ファイル**（数値の形式はこれまでと同じです。ステップ1と2のすべてのファイルも引き続き作成してください）

1. `consolidated_cash_flow.csv`、列 `section, line_item, amount_usd`。section は Operating、Investing、Financing、Reconciliation のいずれかです。現金の流入は正、流出は負とします。次の表示科目を、正確にこの名前で含めなければなりません：
   - Operating: Net income; Net cash from operating activities
   - Investing: Capital expenditures; Net cash used in investing activities
   - Financing: Dividends paid to shareholders; Net cash from financing activities
   - Reconciliation: Effect of exchange rate changes on cash and cash equivalents; Net change in cash and cash equivalents; Cash and cash equivalents at beginning of year; Cash and cash equivalents at end of year

   計算書に必要なその他の表示科目（調整項目、運転資本の増減、借入と返済）は、適切な区分に追加してください。
2. `ppe_rollforward_usd.csv`、列 `entity_id, component, line_item, amount_usd`。entity_id は六つの事業体のそれぞれと `GROUP` です。構成要素：Gross cost; Accumulated depreciation; Net book value。各構成要素の表示科目は次の順序とします：Opening balance; Additions; Depreciation; Foreign exchange translation difference; Closing balance。Accumulated depreciation の残高と Depreciation は負とし、Net book value = Gross cost + Accumulated depreciation とします。
3. `checks.csv`（列はこれまでと同じ）には、少なくとも次も含めてください：期首の現金 + 純増減 = 期末の現金 = 連結貸借対照表の現金。営業活動 + 投資活動 + 財務活動 + 為替レートの影響 = 現金の純増減。各期末の Net book value が貸借対照表の property, plant and equipment - net と等しい。

**このステップのコーディング要件**

1. `turn3.py` という名前の、完全で単独で動く Python ファイルを一つ返してください。私はそれをプロジェクトのルート（`data/` フォルダの隣）に保存し、`python turn3.py` で実行します。
2. `turn3.py` には、`turn2.py` が行うことをすべて含む、プログラム全体を含めてください。以前のスクリプトをインポートしないでください。
3. 入力は、この会話で挙げた `data/` の元の CSV ファイルからのみ読んでください。このスクリプトや以前のスクリプトが書き出したファイルは決して読まず、入力値（残高、レート、イベントの金額）をコードにハードコードしないでください。
4. コードは関数型のスタイルの小さな関数として書いてください：クラスなし、グローバルな可変状態なし、すべての関数に短い docstring を付け、`if __name__ == "__main__":` の下で `main()` を呼び出してください。
5. Python の標準ライブラリ、pandas、numpy のみを使ってください。コードは Python 3.13 以降で動作しなければなりません。`DataFrame.to_markdown()` は使わないでください（オプションの `tabulate` パッケージが必要です）。
6. すべての結果を、明確なタイトルを付けた表としてターミナルに出力し、続けて検証チェックの表（check, expected, actual, difference, PASS/FAIL）を出力してください。
7. ステップ1、2、3のすべての出力テーブルを、この会話で挙げたファイル名と列を使って `output/turn3/<file name>` に保存してください（フォルダが存在しない場合は作成してください）。
