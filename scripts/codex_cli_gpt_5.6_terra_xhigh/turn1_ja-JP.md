# ターン1 — 事業体の換算

[`turn1.py`](turn1.py) を完成させました。FY2025 の ASC 830 に基づく事業体換算を行う単独のプログラムです。

プロジェクトのルートから次のコマンドで実行してください：

```powershell
python turn1.py
```

元の `data/` の CSV ファイルのみを読み込み、事業体別の貸借対照表、事業体別の損益計算書、検証チェックを表示し、次のファイルを書き出します：

- `output/turn1/entity_balance_sheet_usd.csv`
- `output/turn1/entity_income_statement_usd.csv`
- `output/turn1/checks.csv`

完了した実行では、30件の検証チェックすべてに合格しました。
