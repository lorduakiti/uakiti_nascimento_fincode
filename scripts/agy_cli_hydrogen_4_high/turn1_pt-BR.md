# Turno 1: Conversão dos Balancetes das Entidades para USD (ASC 830-30)

## Resumo da Metodologia
- **Ativos e passivos**: Convertidos pela taxa de fechamento USD-por-unidade em cada data de balanço (`2024-12-31` e `2025-12-31`); a conta `1510` (depreciação acumulada) é deduzida de forma líquida em `Property plant and equipment - net`.
- **Demonstração do resultado (exercício de 2025)**: Convertida pela taxa média de câmbio de 2025 de cada entidade; receitas e ganhos são apresentados como positivos, e despesas e perdas como negativos.
- **Patrimônio líquido**:
  - `Share capital`: USD histórico de `2024-12-31` obtido de `data_opening_translated_equity.csv`, mais os aportes de capital de 2025 convertidos pela taxa spot na data do aporte (`BR01`: BRL 60,000,000 × 0.17 = USD 10,200,000).
  - `Retained earnings`: Lucros acumulados de abertura em USD + lucro líquido de 2025 em USD − dividendos de 2025 convertidos à taxa spot (`UK01`: GBP 20,000,000 × 1.37 = USD 27,400,000; `JP01`: JPY 1,600,000,000 × 0.0068 = USD 10,880,000; `US01`: USD 80,000,000).
  - `Cumulative translation adjustment (CTA)`: Calculado por diferença (plug) para igualar o patrimônio líquido convertido aos ativos líquidos convertidos (negativo = CTA devedor/perda).

## Balanço Patrimonial por Entidade (USD) — 2024-12-31

| Linha | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cash and cash equivalents | 180,000,000.00 | 50,000,000.00 | 31,200,000.00 | 18,720,000.00 | 14,400,000.00 | 38,400,000.00 |
| Trade receivables | 150,000,000.00 | 43,750,000.00 | 46,800,000.00 | 31,200,000.00 | 25,600,000.00 | 35,200,000.00 |
| Inventories | 120,000,000.00 | 35,000,000.00 | 52,000,000.00 | 26,000,000.00 | 22,400,000.00 | 25,600,000.00 |
| Property plant and equipment - net | 550,000,000.00 | 150,000,000.00 | 176,800,000.00 | 93,600,000.00 | 83,200,000.00 | 89,600,000.00 |
| Investment in subsidiaries | 496,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Total assets | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00 |
| Trade payables | 110,000,000.00 | 37,500,000.00 | 41,600,000.00 | 22,880,000.00 | 19,200,000.00 | 28,800,000.00 |
| Income taxes payable | 20,000,000.00 | 6,250,000.00 | 4,160,000.00 | 3,120,000.00 | 2,400,000.00 | 3,840,000.00 |
| Long-term debt | 600,000,000.00 | 0.00 | 83,200,000.00 | 0.00 | 0.00 | 38,400,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| Total liabilities | 730,000,000.00 | 43,750,000.00 | 128,960,000.00 | 26,000,000.00 | 71,600,000.00 | 71,040,000.00 |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 100,000,000.00 | 90,000,000.00 |
| Retained earnings | 416,000,000.00 | 140,000,000.00 | 80,000,000.00 | 92,000,000.00 | 15,000,000.00 | 70,000,000.00 |
| Cumulative translation adjustment | 0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00 |
| Total equity | 816,000,000.00 | 235,000,000.00 | 177,840,000.00 | 143,520,000.00 | 74,000,000.00 | 117,760,000.00 |
| Total liabilities and equity | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00 |

## Balanço Patrimonial por Entidade (USD) — 2025-12-31 (Pós-Encerramento)

| Linha | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cash and cash equivalents | 201,440,000.00 | 50,250,000.00 | 31,737,600.00 | 36,540,000.00 | 25,255,737.3046875 | 40,475,500.00 |
| Trade receivables | 162,000,000.00 | 50,920,000.00 | 56,840,000.00 | 37,120,000.00 | 28,125,000.00 | 37,700,000.00 |
| Inventories | 128,000,000.00 | 40,200,000.00 | 63,800,000.00 | 27,840,000.00 | 24,218,750.00 | 27,300,000.00 |
| Property plant and equipment - net | 560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 | 85,937,500.00 | 95,550,000.00 |
| Investment in subsidiaries | 506,200,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Total assets | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.3046875 | 201,025,500.00 |
| Trade payables | 116,000,000.00 | 41,540,000.00 | 49,880,000.00 | 23,780,000.00 | 20,312,500.00 | 30,225,000.00 |
| Income taxes payable | 22,000,000.00 | 7,035,000.00 | 5,220,000.00 | 3,770,000.00 | 2,500,000.00 | 4,225,000.00 |
| Long-term debt | 550,000,000.00 | 0.00 | 81,200,000.00 | 0.00 | 0.00 | 45,500,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| Total liabilities | 688,000,000.00 | 48,575,000.00 | 136,300,000.00 | 27,550,000.00 | 72,812,500.00 | 79,950,000.00 |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 110,200,000.00 | 90,000,000.00 |
| Retained earnings | 519,640,000.00 | 146,725,000.00 | 102,946,000.00 | 112,625,000.00 | 24,525,120.00 | 71,360,900.00 |
| Cumulative translation adjustment | 0.00 | -6,430,000.00 | -388,400.00 | 3,205,000.00 | -44,000,632.6953125 | -40,285,400.00 |
| Total equity | 919,640,000.00 | 260,295,000.00 | 222,557,600.00 | 181,830,000.00 | 90,724,487.3046875 | 121,075,500.00 |
| Total liabilities and equity | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.3046875 | 201,025,500.00 |

## Demonstração do Resultado por Entidade (USD) — Exercício de 2025

| Linha | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Revenue - third parties | 1,200,000,000.00 | 416,000,000.00 | 462,000,000.00 | 286,000,000.00 | 262,144,000.00 | 268,000,000.00 |
| Revenue - intercompany | 110,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Cost of goods sold | -780,000,000.00 | -260,000,000.00 | -319,000,000.00 | -192,500,000.00 | -183,500,800.00 | -180,900,000.00 |
| Selling general and administrative expenses | -260,000,000.00 | -91,000,000.00 | -82,500,000.00 | -52,800,000.00 | -49,152,000.00 | -56,950,000.00 |
| Depreciation expense | -60,000,000.00 | -19,500,000.00 | -24,200,000.00 | -13,200,000.00 | -9,830,400.00 | -12,060,000.00 |
| Interest income - intercompany | 4,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Interest expense - external | -30,000,000.00 | 0.00 | -3,520,000.00 | 0.00 | 0.00 | -603,000.00 |
| Interest expense - intercompany | 0.00 | 0.00 | 0.00 | 0.00 | -4,000,000.00 | 0.00 |
| Foreign exchange transaction gain (loss) | 0.00 | 0.00 | 0.00 | 0.00 | -1,228,800.00 | 0.00 |
| Dividend income - intercompany | 38,280,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Income tax expense | -38,640,000.00 | -11,375,000.00 | -9,834,000.00 | -6,875,000.00 | -4,906,880.00 | -5,246,100.00 |
| Net income | 183,640,000.00 | 34,125,000.00 | 22,946,000.00 | 20,625,000.00 | 9,525,120.00 | 12,240,900.00 |

## Verificações de Validação

| check | entity_id | expected | actual | difference | status |
| --- | --- | ---: | ---: | ---: | --- |
| tb_sums_to_zero_2024-12-31 | US01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | US01 | 1,546,000,000.00 | 1,546,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | US01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | US01 | 1,607,640,000.00 | 1,607,640,000.00 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | US01 | 0.00 | 0.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | US01 | 0.00 | 0.00 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | US01 | 560,000,000.00 | 560,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2024-12-31 | UK01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | UK01 | 278,750,000.00 | 278,750,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | UK01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | UK01 | 308,870,000.00 | 308,870,000.00 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | UK01 | -25,000,000.00 | -25,000,000.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | UK01 | -6,430,000.00 | -6,430,000.00 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | UK01 | 125,000,000.00 | 125,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2024-12-31 | DE01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | DE01 | 306,800,000.00 | 306,800,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | DE01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | DE01 | 358,857,600.00 | 358,857,600.00 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | DE01 | -22,160,000.00 | -22,160,000.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | DE01 | -388,400.00 | -388,400.00 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | DE01 | 178,000,000.00 | 178,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2024-12-31 | FR01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | FR01 | 169,520,000.00 | 169,520,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | FR01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | FR01 | 209,380,000.00 | 209,380,000.00 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | FR01 | -14,480,000.00 | -14,480,000.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | FR01 | 3,205,000.00 | 3,205,000.00 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | FR01 | 93,000,000.00 | 93,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2024-12-31 | BR01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | BR01 | 145,600,000.00 | 145,600,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | BR01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | BR01 | 163,536,987.3046875 | 163,536,987.3046875 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | BR01 | -41,000,000.00 | -41,000,000.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | BR01 | -44,000,632.6953125 | -44,000,632.6953125 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | BR01 | 550,000,000.00 | 550,000,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2024-12-31 | JP01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2024-12-31 | JP01 | 188,800,000.00 | 188,800,000.00 | 0.00 | PASS |
| tb_sums_to_zero_2025-12-31 | JP01 | 0.00 | 0.00 | 0.00 | PASS |
| bs_balances_2025-12-31 | JP01 | 201,025,500.00 | 201,025,500.00 | 0.00 | PASS |
| opening_cta_matches_2024-12-31 | JP01 | -42,240,000.00 | -42,240,000.00 | 0.00 | PASS |
| cta_rollforward_reconciles_2025-12-31 | JP01 | -40,285,400.00 | -40,285,400.00 | 0.00 | PASS |
| ppe_subledger_matches_tb_2025-12-31 | JP01 | 14,700,000,000.00 | 14,700,000,000.00 | 0.00 | PASS |

## Arquivos de Saída
Salvos em `output/turn1/`:
- `entity_balance_sheet_usd.csv` (`entity_id, period_end, line_item, amount_usd`)
- `entity_income_statement_usd.csv` (`entity_id, line_item, amount_usd`)
- `checks.csv` (`check, entity_id, expected, actual, difference, status`)

## Implementação em Python (`turn1.py`)

```python
"""FY2025 consolidation step 1: translate entity trial balances into USD (ASC 830-30)."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output/turn1")
TOLERANCE = 1e-6

BS_LINE_ITEMS: tuple[str, ...] = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
    "Total assets",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
    "Total liabilities",
    "Share capital",
    "Retained earnings",
    "Cumulative translation adjustment",
    "Total equity",
    "Total liabilities and equity",
)

ASSET_ACCOUNT_GROUPS: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("Cash and cash equivalents", (1000,)),
    ("Trade receivables", (1100,)),
    ("Inventories", (1200,)),
    ("Property plant and equipment - net", (1500, 1510)),
    ("Investment in subsidiaries", (1600,)),
    ("Intercompany loan receivable", (1700,)),
)

LIABILITY_ACCOUNT_GROUPS: tuple[tuple[str, tuple[int, ...]], ...] = (
    ("Trade payables", (2000,)),
    ("Income taxes payable", (2100,)),
    ("Long-term debt", (2500,)),
    ("Intercompany loan payable", (2700,)),
)


def clean_zero(value: float) -> float:
    """Normalize negative or near-zero floating-point noise to exact 0.0."""
    return 0.0 if abs(value) < 1e-12 else float(value)


def format_usd(value: float) -> str:
    """Format a USD amount as a plain decimal string with at least two decimals."""
    normalized = clean_zero(value)
    if abs(normalized - round(normalized, 2)) < 1e-9:
        return f"{normalized:.2f}"
    text = f"{normalized:.10f}".rstrip("0")
    if text.endswith("."):
        return f"{text}00"
    decimals = len(text.split(".")[1])
    return text if decimals >= 2 else f"{normalized:.2f}"


def format_table_value(value: float) -> str:
    """Format a USD amount with thousands separators for readable terminal output."""
    normalized = clean_zero(value)
    if abs(normalized - round(normalized, 2)) < 1e-9:
        return f"{normalized:,.2f}"
    return f"{normalized:,.7f}".rstrip("0").rstrip(".")


def load_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all required input CSV files from the data directory."""
    file_names = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ppe_rollforward": "data_ppe_rollforward_lc.csv",
    }
    return {key: pd.read_csv(data_dir / fname) for key, fname in file_names.items()}


def get_fx_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str | None = None,
) -> float:
    """Look up a single USD-per-unit exchange rate from the FX rates table."""
    mask = (fx_rates["currency"] == currency) & (fx_rates["rate_type"] == rate_type)
    if rate_date is not None:
        mask &= fx_rates["rate_date"] == rate_date
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected 1 FX rate for {currency} {rate_type} {rate_date}, found {len(matches)}"
        )
    return float(matches.iloc[0])


def build_closing_rate_map(
    fx_rates: pd.DataFrame,
    currencies: pd.Series,
    period_ends: list[str],
) -> dict[tuple[str, str], float]:
    """Build a lookup of (currency, period_end) to closing USD-per-unit rate."""
    return {
        (currency, period_end): get_fx_rate(fx_rates, currency, "CLOSING", period_end)
        for currency in currencies.unique()
        for period_end in period_ends
    }


def translate_income_statements(
    entities: pd.DataFrame,
    coa: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    period_end: str,
) -> pd.DataFrame:
    """Translate each entity's 2025 income statement into USD at the average rate."""
    is_accounts = coa[coa["statement"] == "IS"].sort_values("account_id")
    tb_period = trial_balances[trial_balances["period_end"] == period_end]
    rows: list[dict[str, object]] = []

    for _, entity_row in entities.iterrows():
        entity_id = str(entity_row["entity_id"])
        currency = str(entity_row["functional_currency"])
        avg_rate = get_fx_rate(fx_rates, currency, "AVERAGE")

        ent_tb = tb_period[tb_period["entity_id"] == entity_id].set_index("account_id")["amount_lc"]
        net_income = 0.0

        for _, acct in is_accounts.iterrows():
            acct_id = int(acct["account_id"])
            amount_lc = float(ent_tb.get(acct_id, 0.0))
            # TB credits (revenues/gains) are negative; IS presents revenues positive, expenses negative.
            amount_usd = clean_zero(-amount_lc * avg_rate)
            net_income += amount_usd
            rows.append(
                {
                    "entity_id": entity_id,
                    "line_item": str(acct["account_name"]),
                    "amount_usd": amount_usd,
                }
            )

        rows.append(
            {
                "entity_id": entity_id,
                "line_item": "Net income",
                "amount_usd": clean_zero(net_income),
            }
        )

    return pd.DataFrame(rows)


def compute_equity_events_usd(
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> pd.DataFrame:
    """Translate 2025 dividends and capital contributions at their event-date spot rates."""
    if equity_events.empty:
        return pd.DataFrame(columns=["entity_id", "event_type", "amount_lc", "amount_usd"])

    rows = []
    for _, ev in equity_events.iterrows():
        spot_rate = get_fx_rate(fx_rates, str(ev["currency"]), "SPOT", str(ev["event_date"]))
        amount_lc = float(ev["amount"])
        rows.append(
            {
                "entity_id": str(ev["entity_id"]),
                "event_type": str(ev["event_type"]),
                "amount_lc": amount_lc,
                "amount_usd": clean_zero(amount_lc * spot_rate),
            }
        )
    return pd.DataFrame(rows)


def sum_account_group_usd(
    ent_tb: pd.Series,
    account_ids: tuple[int, ...],
    rate: float,
    sign: float,
) -> float:
    """Sum a group of local-currency TB accounts and translate to USD with display sign."""
    total_lc = sum(float(ent_tb.get(acct_id, 0.0)) for acct_id in account_ids)
    return clean_zero(sign * total_lc * rate)


def compute_entity_bs_for_period(
    entity_id: str,
    period_end: str,
    opening_date: str,
    ent_tb: pd.Series,
    closing_rate: float,
    opening_equity_ent: pd.Series,
    events_ent: pd.DataFrame,
    net_income_usd: float,
) -> list[dict[str, object]]:
    """Compute all translated balance sheet line items for one entity and period end."""
    asset_values = {
        label: sum_account_group_usd(ent_tb, accts, closing_rate, 1.0)
        for label, accts in ASSET_ACCOUNT_GROUPS
    }
    total_assets = clean_zero(sum(asset_values.values()))

    liability_values = {
        label: sum_account_group_usd(ent_tb, accts, closing_rate, -1.0)
        for label, accts in LIABILITY_ACCOUNT_GROUPS
    }
    total_liabilities = clean_zero(sum(liability_values.values()))

    # Opening translated equity stores credits as negative; negate for positive BS equity.
    open_sc = clean_zero(-float(opening_equity_ent["SHARE_CAPITAL"]))
    open_re = clean_zero(-float(opening_equity_ent["RETAINED_EARNINGS"]))

    if period_end == opening_date:
        share_capital = open_sc
        retained_earnings = open_re
    else:
        cap_contrib = float(
            events_ent.loc[events_ent["event_type"] == "CAPITAL_CONTRIBUTION", "amount_usd"].sum()
        )
        dividends = float(
            events_ent.loc[events_ent["event_type"] == "DIVIDEND", "amount_usd"].sum()
        )
        share_capital = clean_zero(open_sc + cap_contrib)
        retained_earnings = clean_zero(open_re + net_income_usd - dividends)

    net_assets = total_assets - total_liabilities
    cta = clean_zero(net_assets - (share_capital + retained_earnings))
    total_equity = clean_zero(share_capital + retained_earnings + cta)
    total_liab_and_equity = clean_zero(total_liabilities + total_equity)

    line_map = {
        **asset_values,
        "Total assets": total_assets,
        **liability_values,
        "Total liabilities": total_liabilities,
        "Share capital": share_capital,
        "Retained earnings": retained_earnings,
        "Cumulative translation adjustment": cta,
        "Total equity": total_equity,
        "Total liabilities and equity": total_liab_and_equity,
    }
    return [
        {
            "entity_id": entity_id,
            "period_end": period_end,
            "line_item": item,
            "amount_usd": line_map[item],
        }
        for item in BS_LINE_ITEMS
    ]


def translate_balance_sheets(
    entities: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    opening_equity: pd.DataFrame,
    events_usd: pd.DataFrame,
    income_statements: pd.DataFrame,
    period_ends: list[str],
    opening_date: str,
) -> pd.DataFrame:
    """Translate every entity's balance sheet into USD at each period end."""
    closing_rates = build_closing_rate_map(fx_rates, entities["functional_currency"], period_ends)
    ni_lookup = (
        income_statements[income_statements["line_item"] == "Net income"]
        .set_index("entity_id")["amount_usd"]
        .to_dict()
    )

    rows: list[dict[str, object]] = []
    for _, entity_row in entities.iterrows():
        entity_id = str(entity_row["entity_id"])
        currency = str(entity_row["functional_currency"])
        oe_ent = opening_equity[opening_equity["entity_id"] == entity_id].set_index("component")[
            "amount_usd"
        ]
        ev_ent = events_usd[events_usd["entity_id"] == entity_id]
        net_income_usd = float(ni_lookup[entity_id])

        for period_end in period_ends:
            ent_tb = trial_balances[
                (trial_balances["entity_id"] == entity_id)
                & (trial_balances["period_end"] == period_end)
            ].set_index("account_id")["amount_lc"]
            rows.extend(
                compute_entity_bs_for_period(
                    entity_id=entity_id,
                    period_end=period_end,
                    opening_date=opening_date,
                    ent_tb=ent_tb,
                    closing_rate=closing_rates[(currency, period_end)],
                    opening_equity_ent=oe_ent,
                    events_ent=ev_ent,
                    net_income_usd=net_income_usd,
                )
            )

    return pd.DataFrame(rows)


def make_check_row(
    check: str,
    entity_id: str,
    expected: float,
    actual: float,
) -> dict[str, object]:
    """Build a single validation check record with computed difference and PASS/FAIL status."""
    diff = clean_zero(expected - actual)
    status = "PASS" if abs(diff) <= TOLERANCE else "FAIL"
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": clean_zero(expected),
        "actual": clean_zero(actual),
        "difference": diff,
        "status": status,
    }


def compute_cta_proof_change(
    entity_id: str,
    currency: str,
    opening_date: str,
    closing_date: str,
    coa: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    events_usd: pd.DataFrame,
) -> float:
    """Independently compute the 2025 CTA change from FX movements on net assets and flows."""
    r_open = get_fx_rate(fx_rates, currency, "CLOSING", opening_date)
    r_close = get_fx_rate(fx_rates, currency, "CLOSING", closing_date)
    r_avg = get_fx_rate(fx_rates, currency, "AVERAGE")

    tb_open = trial_balances[
        (trial_balances["entity_id"] == entity_id) & (trial_balances["period_end"] == opening_date)
    ].merge(coa, on="account_id")
    na_open_lc = float(
        tb_open.loc[tb_open["account_type"].isin(["ASSET", "LIABILITY"]), "amount_lc"].sum()
    )

    tb_close = trial_balances[
        (trial_balances["entity_id"] == entity_id) & (trial_balances["period_end"] == closing_date)
    ].merge(coa, on="account_id")
    ni_lc = -float(tb_close.loc[tb_close["statement"] == "IS", "amount_lc"].sum())

    ev_ent = events_usd[events_usd["entity_id"] == entity_id]
    cap_lc = float(ev_ent.loc[ev_ent["event_type"] == "CAPITAL_CONTRIBUTION", "amount_lc"].sum())
    cap_usd = float(ev_ent.loc[ev_ent["event_type"] == "CAPITAL_CONTRIBUTION", "amount_usd"].sum())
    div_lc = float(ev_ent.loc[ev_ent["event_type"] == "DIVIDEND", "amount_lc"].sum())
    div_usd = float(ev_ent.loc[ev_ent["event_type"] == "DIVIDEND", "amount_usd"].sum())

    return (
        na_open_lc * (r_close - r_open)
        + ni_lc * (r_close - r_avg)
        + (cap_lc * r_close - cap_usd)
        - (div_lc * r_close - div_usd)
    )


def run_validation_checks(
    inputs: dict[str, pd.DataFrame],
    balance_sheets: pd.DataFrame,
    events_usd: pd.DataFrame,
    period_ends: list[str],
    opening_date: str,
    closing_date: str,
) -> pd.DataFrame:
    """Run all accounting, translation, CTA, and sub-ledger validation checks."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    opening_equity = inputs["opening_equity"]
    ppe = inputs["ppe_rollforward"]

    checks: list[dict[str, object]] = []
    bs_lookup = balance_sheets.set_index(["entity_id", "period_end", "line_item"])["amount_usd"]

    for _, entity_row in entities.iterrows():
        entity_id = str(entity_row["entity_id"])
        currency = str(entity_row["functional_currency"])

        for period_end in period_ends:
            tb_sum = float(
                trial_balances.loc[
                    (trial_balances["entity_id"] == entity_id)
                    & (trial_balances["period_end"] == period_end),
                    "amount_lc",
                ].sum()
            )
            checks.append(make_check_row(f"tb_sums_to_zero_{period_end}", entity_id, 0.0, tb_sum))

            total_assets = float(bs_lookup[(entity_id, period_end, "Total assets")])
            total_l_e = float(bs_lookup[(entity_id, period_end, "Total liabilities and equity")])
            checks.append(
                make_check_row(
                    f"bs_balances_{period_end}",
                    entity_id,
                    total_assets,
                    total_l_e,
                )
            )

        # Opening CTA in data_opening_translated_equity.csv is debit-positive; BS CTA is negative for loss.
        expected_open_cta = -float(
            opening_equity.loc[
                (opening_equity["entity_id"] == entity_id)
                & (opening_equity["component"] == "CTA"),
                "amount_usd",
            ].iloc[0]
        )
        computed_open_cta = float(
            bs_lookup[(entity_id, opening_date, "Cumulative translation adjustment")]
        )
        checks.append(
            make_check_row(
                f"opening_cta_matches_{opening_date}",
                entity_id,
                expected_open_cta,
                computed_open_cta,
            )
        )

        # Independent CTA rollforward reconciliation for 2025.
        computed_close_cta = float(
            bs_lookup[(entity_id, closing_date, "Cumulative translation adjustment")]
        )
        cta_change = compute_cta_proof_change(
            entity_id=entity_id,
            currency=currency,
            opening_date=opening_date,
            closing_date=closing_date,
            coa=coa,
            trial_balances=trial_balances,
            fx_rates=fx_rates,
            events_usd=events_usd,
        )
        checks.append(
            make_check_row(
                f"cta_rollforward_reconciles_{closing_date}",
                entity_id,
                computed_open_cta + cta_change,
                computed_close_cta,
            )
        )

        # PPE rollforward closing net balance vs TB 1500 + 1510 in local currency.
        tb_ppe_net = float(
            trial_balances.loc[
                (trial_balances["entity_id"] == entity_id)
                & (trial_balances["period_end"] == closing_date)
                & (trial_balances["account_id"].isin([1500, 1510])),
                "amount_lc",
            ].sum()
        )
        subledger_ppe_net = float(
            ppe.loc[(ppe["entity_id"] == entity_id) & (ppe["movement"] == "CLOSING"), "amount_lc"].sum()
        )
        checks.append(
            make_check_row(
                f"ppe_subledger_matches_tb_{closing_date}",
                entity_id,
                tb_ppe_net,
                subledger_ppe_net,
            )
        )

    return pd.DataFrame(checks)


def save_outputs(
    output_dir: Path,
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Write output tables to CSV files with plain decimal formatting (at least 2 decimals)."""
    output_dir.mkdir(parents=True, exist_ok=True)

    bs_out = balance_sheets.copy()
    bs_out["amount_usd"] = bs_out["amount_usd"].map(format_usd)
    bs_out.to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    is_out = income_statements.copy()
    is_out["amount_usd"] = is_out["amount_usd"].map(format_usd)
    is_out.to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    checks_out = checks.copy()
    for col in ("expected", "actual", "difference"):
        checks_out[col] = checks_out[col].map(format_usd)
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def print_pivot_table(
    title: str,
    df: pd.DataFrame,
    entity_order: list[str],
    row_order: list[str],
) -> None:
    """Print a clearly titled entity-by-line-item USD table to the terminal."""
    pivoted = (
        df.pivot(index="line_item", columns="entity_id", values="amount_usd")
        .reindex(index=row_order, columns=entity_order)
        .apply(lambda col: col.map(format_table_value))
        .reset_index()
        .rename(columns={"line_item": "Line item"})
    )
    print(f"\n=== {title} ===")
    print(pivoted.to_string(index=False))


def print_checks_table(checks: pd.DataFrame) -> None:
    """Print the validation checks summary table to the terminal."""
    display = checks.copy()
    for col in ("expected", "actual", "difference"):
        display[col] = display[col].map(format_table_value)
    print("\n=== Validation Checks ===")
    print(display.to_string(index=False))


def verify_coa_coverage(coa: pd.DataFrame) -> None:
    """Ensure every BS asset and liability account in the chart of accounts is mapped."""
    mapped_assets = {acct for _, accts in ASSET_ACCOUNT_GROUPS for acct in accts}
    mapped_liab = {acct for _, accts in LIABILITY_ACCOUNT_GROUPS for acct in accts}
    expected_assets = set(coa.loc[coa["account_type"] == "ASSET", "account_id"].astype(int))
    expected_liab = set(coa.loc[coa["account_type"] == "LIABILITY", "account_id"].astype(int))
    if mapped_assets != expected_assets or mapped_liab != expected_liab:
        raise ValueError("Chart of accounts BS asset/liability accounts do not match line mapping.")


def main() -> None:
    """Execute entity-level USD translation, validation checks, terminal output, and CSV export."""
    inputs = load_inputs(DATA_DIR)
    verify_coa_coverage(inputs["coa"])

    entities = inputs["entities"]
    entity_order = entities["entity_id"].astype(str).tolist()
    period_ends = sorted(inputs["trial_balances"]["period_end"].astype(str).unique().tolist())
    opening_date = str(inputs["opening_equity"]["as_of"].iloc[0])
    closing_date = period_ends[-1]

    income_statements = translate_income_statements(
        entities=entities,
        coa=inputs["coa"],
        trial_balances=inputs["trial_balances"],
        fx_rates=inputs["fx_rates"],
        period_end=closing_date,
    )
    events_usd = compute_equity_events_usd(
        equity_events=inputs["equity_events"],
        fx_rates=inputs["fx_rates"],
    )
    balance_sheets = translate_balance_sheets(
        entities=entities,
        trial_balances=inputs["trial_balances"],
        fx_rates=inputs["fx_rates"],
        opening_equity=inputs["opening_equity"],
        events_usd=events_usd,
        income_statements=income_statements,
        period_ends=period_ends,
        opening_date=opening_date,
    )
    checks = run_validation_checks(
        inputs=inputs,
        balance_sheets=balance_sheets,
        events_usd=events_usd,
        period_ends=period_ends,
        opening_date=opening_date,
        closing_date=closing_date,
    )

    save_outputs(OUTPUT_DIR, balance_sheets, income_statements, checks)

    for period_end in period_ends:
        print_pivot_table(
            title=f"Entity Balance Sheet (USD) - {period_end}",
            df=balance_sheets[balance_sheets["period_end"] == period_end],
            entity_order=entity_order,
            row_order=list(BS_LINE_ITEMS),
        )

    is_order = (
        inputs["coa"].loc[inputs["coa"]["statement"] == "IS"]
        .sort_values("account_id")["account_name"]
        .astype(str)
        .tolist()
        + ["Net income"]
    )
    print_pivot_table(
        title=f"Entity Income Statement (USD) - FY{closing_date[:4]}",
        df=income_statements,
        entity_order=entity_order,
        row_order=is_order,
    )
    print_checks_table(checks)

    failed_count = int(np.sum(checks["status"] != "PASS"))
    if failed_count > 0:
        raise SystemExit(f"Validation failed: {failed_count} check(s) did not pass.")


if __name__ == "__main__":
    main()
```
