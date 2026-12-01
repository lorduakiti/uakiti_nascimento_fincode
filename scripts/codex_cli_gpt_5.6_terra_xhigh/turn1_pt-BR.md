# Turno 1 — Conversão das entidades

Concluído o [`turn1.py`](turn1.py), o programa autônomo de conversão por entidade do FY2025 segundo ASC 830.

Execute-o a partir da raiz do projeto com:

```powershell
python turn1.py
```

Ele lê apenas os arquivos CSV originais de `data/`, imprime os balanços patrimoniais por entidade, as demonstrações de resultado por entidade e as verificações de validação, e grava:

- `output/turn1/entity_balance_sheet_usd.csv`
- `output/turn1/entity_income_statement_usd.csv`
- `output/turn1/checks.csv`

A execução concluída passou em todas as 30 verificações de validação.
