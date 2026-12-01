# Turno 2: Consolidação do Grupo em USD (ASC 810)

## Resumo da Metodologia
- Consolida as seis entidades convertidas com 100% de participação segundo o US GAAP (ASC 810) e apresenta o CTA das entidades como `Accumulated other comprehensive income`.
- Elimina todos os cinco itens intercompany especificados na convenção de lançamentos contábeis Débito (`+`) / Crédito (`-`):
  1. **Empréstimo intercompany**: conta a receber da `US01` vs conta a pagar da `BR01` (USD 50,000,000.00 em ambas as datas).
  2. **Juros intercompany**: receita de juros da `US01` vs despesa de juros da `BR01` (USD 4,000,000.00 no exercício de 2025).
  3. **Vendas intercompany de mercadorias**: receita intercompany da `US01` vs COGS da `DE01`/`FR01` (EUR 100,000,000.00 × 1.10 = USD 110,000,000.00; todo o estoque revendido).
  4. **Dividendos intercompany**: receita de dividendos da `US01` vs dividendos declarados pela `UK01` e pela `JP01` (USD 27,400,000.00 + USD 10,880,000.00 = USD 38,280,000.00).
  5. **Investimento em subsidiárias**: investimento da `US01` vs capital social histórico em USD das subsidiárias (USD 496,000,000.00 em `2024-12-31`; USD 506,200,000.00 em `2025-12-31`).

## Eliminações Intercompany (USD, Débito + / Crédito -)

| period_end | elimination | line_item | amount_usd |
| --- | --- | --- | ---: |
| 2024-12-31 | Intercompany loan | Intercompany loan payable | 50,000,000.00 |
| 2024-12-31 | Intercompany loan | Intercompany loan receivable | -50,000,000.00 |
| 2025-12-31 | Intercompany loan | Intercompany loan payable | 50,000,000.00 |
| 2025-12-31 | Intercompany loan | Intercompany loan receivable | -50,000,000.00 |
| 2025-12-31 | Intercompany interest | Interest income - intercompany | 4,000,000.00 |
| 2025-12-31 | Intercompany interest | Interest expense - intercompany | -4,000,000.00 |
| 2025-12-31 | Intercompany sales of goods | Revenue - intercompany | 110,000,000.00 |
| 2025-12-31 | Intercompany sales of goods | Cost of goods sold | -110,000,000.00 |
| 2025-12-31 | Intercompany dividends | Dividend income - intercompany | 38,280,000.00 |
| 2025-12-31 | Intercompany dividends | Dividends declared | -38,280,000.00 |
| 2024-12-31 | Investment in subsidiaries | Share capital | 496,000,000.00 |
| 2024-12-31 | Investment in subsidiaries | Investment in subsidiaries | -496,000,000.00 |
| 2025-12-31 | Investment in subsidiaries | Share capital | 506,200,000.00 |
| 2025-12-31 | Investment in subsidiaries | Investment in subsidiaries | -506,200,000.00 |

## Demonstração do Resultado Consolidada (USD) — Exercício de 2025

| line_item | amount_usd |
| --- | ---: |
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | -1,805,900,800.00 |
| Selling general and administrative expenses | -592,402,000.00 |
| Depreciation expense | -138,790,400.00 |
| Interest expense | -34,123,000.00 |
| Foreign exchange transaction gain (loss) | -1,228,800.00 |
| Income tax expense | -76,876,980.00 |
| Net income | 244,822,020.00 |

## Balanço Patrimonial Consolidado (USD)

| Linha | 2024-12-31 | 2025-12-31 |
| --- | ---: | ---: |
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.3046875 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| Total assets | 2,089,470,000.00 | 2,293,110,087.3046875 |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| Total liabilities | 1,021,350,000.00 | 1,003,187,500.00 |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.6953125 |
| Total equity | 1,068,120,000.00 | 1,289,922,587.3046875 |
| Total liabilities and equity | 2,089,470,000.00 | 2,293,110,087.3046875 |

## Roll-Forward do Patrimônio Líquido Consolidado (USD) — Exercício de 2025

| Linha | Share capital | Retained earnings | Accumulated other comprehensive income | Total equity |
| --- | ---: | ---: | ---: | ---: |
| Opening balance | 400,000,000.00 | 813,000,000.00 | -144,880,000.00 | 1,068,120,000.00 |
| Net income | 0.00 | 244,822,020.00 | 0.00 | 244,822,020.00 |
| Dividends declared | 0.00 | -80,000,000.00 | 0.00 | -80,000,000.00 |
| Other comprehensive income | 0.00 | 0.00 | 56,980,567.3046875 | 56,980,567.3046875 |
| Closing balance | 400,000,000.00 | 977,822,020.00 | -87,899,432.6953125 | 1,289,922,587.3046875 |

## Verificações de Validação (Etapas 1 e 2)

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
| elimination_nets_to_zero_2024-12-31_intercompany_loan | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2025-12-31_intercompany_loan | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2025-12-31_intercompany_interest | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2025-12-31_intercompany_sales_of_goods | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2025-12-31_intercompany_dividends | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2024-12-31_investment_in_subsidiaries | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| elimination_nets_to_zero_2025-12-31_investment_in_subsidiaries | CONSOLIDATED | 0.00 | 0.00 | 0.00 | PASS |
| ic_loan_counterparty_matches_2024-12-31 | CONSOLIDATED | 50,000,000.00 | 50,000,000.00 | 0.00 | PASS |
| investment_matches_sub_share_capital_2024-12-31 | CONSOLIDATED | 496,000,000.00 | 496,000,000.00 | 0.00 | PASS |
| ic_loan_counterparty_matches_2025-12-31 | CONSOLIDATED | 50,000,000.00 | 50,000,000.00 | 0.00 | PASS |
| investment_matches_sub_share_capital_2025-12-31 | CONSOLIDATED | 506,200,000.00 | 506,200,000.00 | 0.00 | PASS |
| ic_interest_counterparty_matches_2025-12-31 | CONSOLIDATED | 4,000,000.00 | 4,000,000.00 | 0.00 | PASS |
| ic_sales_matches_us01_ic_revenue_2025-12-31 | CONSOLIDATED | 110,000,000.00 | 110,000,000.00 | 0.00 | PASS |
| ic_dividends_matches_us01_div_income_2025-12-31 | CONSOLIDATED | 38,280,000.00 | 38,280,000.00 | 0.00 | PASS |
| consolidated_bs_balances_2024-12-31 | CONSOLIDATED | 2,089,470,000.00 | 2,089,470,000.00 | 0.00 | PASS |
| consolidated_bs_balances_2025-12-31 | CONSOLIDATED | 2,293,110,087.3046875 | 2,293,110,087.3046875 | 0.00 | PASS |
| equity_rollforward_matches_bs_share_capital | CONSOLIDATED | 400,000,000.00 | 400,000,000.00 | 0.00 | PASS |
| equity_rollforward_matches_bs_retained_earnings | CONSOLIDATED | 977,822,020.00 | 977,822,020.00 | 0.00 | PASS |
| equity_rollforward_matches_bs_accumulated_other_comprehensive_income | CONSOLIDATED | -87,899,432.6953125 | -87,899,432.6953125 | 0.00 | PASS |
| equity_rollforward_matches_bs_total_equity | CONSOLIDATED | 1,289,922,587.3046875 | 1,289,922,587.3046875 | 0.00 | PASS |
| consolidated_ni_matches_equity_rollforward | CONSOLIDATED | 244,822,020.00 | 244,822,020.00 | 0.00 | PASS |

## Arquivos de Saída
Salvos em `output/turn2/`:
- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `checks.csv`

## Implementação em Python (`turn2.py`)

```python
"""FY2025 close and consolidation: entity USD translation (ASC 830-30) and consolidation (ASC 810)."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output/turn2")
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

CONSOLIDATED_BS_LINE_ITEMS: tuple[str, ...] = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - net",
    "Total assets",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Total liabilities",
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
    "Total liabilities and equity",
)

CONSOLIDATED_IS_LINE_ITEMS: tuple[str, ...] = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

EQUITY_COMPONENTS: tuple[str, ...] = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_ROLLFORWARD_LINES: tuple[str, ...] = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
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

IS_CONSOLIDATION_MAP: dict[str, str] = {
    "Revenue - third parties": "Revenue",
    "Revenue - intercompany": "Revenue",
    "Cost of goods sold": "Cost of goods sold",
    "Selling general and administrative expenses": "Selling general and administrative expenses",
    "Depreciation expense": "Depreciation expense",
    "Interest income - intercompany": "Interest expense",
    "Interest expense - external": "Interest expense",
    "Interest expense - intercompany": "Interest expense",
    "Foreign exchange transaction gain (loss)": "Foreign exchange transaction gain (loss)",
    "Dividend income - intercompany": "Dividend income - intercompany",
    "Income tax expense": "Income tax expense",
}


def clean_zero(value: float) -> float:
    """Normalize negative or near-zero floating-point noise to exact 0.0."""
    return 0.0 if abs(value) < 1e-6 else float(value)


def _format_decimal(value: float, use_grouping: bool) -> str:
    """Format a USD float with at least two decimals and optional thousands grouping."""
    sep = "," if use_grouping else ""
    normalized = clean_zero(value)
    rounded_2 = clean_zero(round(normalized, 2))
    if abs(normalized - rounded_2) < 1e-5:
        return f"{rounded_2:{sep}.2f}"
    rounded_7 = round(normalized, 7)
    text = f"{rounded_7:{sep}.7f}".rstrip("0")
    if text.endswith("."):
        return f"{text}00"
    decimals = len(text.split(".")[1])
    return text if decimals >= 2 else f"{rounded_7:{sep}.2f}"


def format_usd(value: float) -> str:
    """Format a USD amount as a plain decimal string with at least two decimals."""
    return _format_decimal(value, use_grouping=False)


def format_table_value(value: float) -> str:
    """Format a USD amount with thousands separators and at least two decimals for terminal output."""
    return _format_decimal(value, use_grouping=True)


def load_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all required input CSV files from the data directory."""
    file_names = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
        "ic_balances": "data_intercompany_balances.csv",
        "ic_transactions": "data_intercompany_transactions.csv",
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
    cols = ["entity_id", "event_type", "counterparty_entity_id", "amount_lc", "amount_usd"]
    if equity_events.empty:
        return pd.DataFrame(columns=cols)

    rows = []
    for _, ev in equity_events.iterrows():
        spot_rate = get_fx_rate(fx_rates, str(ev["currency"]), "SPOT", str(ev["event_date"]))
        amount_lc = float(ev["amount"])
        counterparty = "" if pd.isna(ev["counterparty_entity_id"]) else str(ev["counterparty_entity_id"])
        rows.append(
            {
                "entity_id": str(ev["entity_id"]),
                "event_type": str(ev["event_type"]),
                "counterparty_entity_id": counterparty,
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


def build_elimination_pair(
    period_end: str,
    elimination: str,
    debit_line: str,
    credit_line: str,
    amount_usd: float,
) -> list[dict[str, object]]:
    """Create the debit (+) and credit (-) rows of one elimination entry."""
    amt = clean_zero(amount_usd)
    return [
        {
            "period_end": period_end,
            "elimination": elimination,
            "line_item": debit_line,
            "amount_usd": amt,
        },
        {
            "period_end": period_end,
            "elimination": elimination,
            "line_item": credit_line,
            "amount_usd": clean_zero(-amt),
        },
    ]


def build_eliminations(
    entities: pd.DataFrame,
    entity_bs: pd.DataFrame,
    fx_rates: pd.DataFrame,
    ic_balances: pd.DataFrame,
    ic_transactions: pd.DataFrame,
    events_usd: pd.DataFrame,
    period_ends: list[str],
    closing_date: str,
) -> pd.DataFrame:
    """Build all intercompany elimination entries in Dr (+) / Cr (-) convention."""
    rows: list[dict[str, object]] = []

    # 1. Intercompany loan at each balance-sheet date.
    for period_end in period_ends:
        loans = ic_balances[(ic_balances["as_of"] == period_end) & (ic_balances["instrument"] == "LOAN")]
        loan_usd = sum(
            float(row["amount"]) * get_fx_rate(fx_rates, str(row["denomination_currency"]), "CLOSING", period_end)
            for _, row in loans.iterrows()
        )
        rows.extend(
            build_elimination_pair(
                period_end=period_end,
                elimination="Intercompany loan",
                debit_line="Intercompany loan payable",
                credit_line="Intercompany loan receivable",
                amount_usd=loan_usd,
            )
        )

    # 2. Intercompany interest for 2025.
    ic_int = ic_transactions[ic_transactions["transaction_type"] == "INTEREST"]
    int_usd = sum(
        float(row["amount"]) * get_fx_rate(fx_rates, str(row["denomination_currency"]), "AVERAGE")
        for _, row in ic_int.iterrows()
    )
    rows.extend(
        build_elimination_pair(
            period_end=closing_date,
            elimination="Intercompany interest",
            debit_line="Interest income - intercompany",
            credit_line="Interest expense - intercompany",
            amount_usd=int_usd,
        )
    )

    # 3. Intercompany sales of goods for 2025.
    ic_sales = ic_transactions[ic_transactions["transaction_type"] == "SALE_OF_GOODS"]
    sales_usd = sum(
        float(row["amount"]) * get_fx_rate(fx_rates, str(row["denomination_currency"]), "AVERAGE")
        for _, row in ic_sales.iterrows()
    )
    rows.extend(
        build_elimination_pair(
            period_end=closing_date,
            elimination="Intercompany sales of goods",
            debit_line="Revenue - intercompany",
            credit_line="Cost of goods sold",
            amount_usd=sales_usd,
        )
    )

    # 4. Intercompany dividends declared to parent in 2025.
    ic_divs = events_usd[
        (events_usd["event_type"] == "DIVIDEND") & (events_usd["counterparty_entity_id"] != "")
    ]
    ic_div_usd = float(ic_divs["amount_usd"].sum())
    rows.extend(
        build_elimination_pair(
            period_end=closing_date,
            elimination="Intercompany dividends",
            debit_line="Dividend income - intercompany",
            credit_line="Dividends declared",
            amount_usd=ic_div_usd,
        )
    )

    # 5. Investment in subsidiaries vs subsidiaries' historical USD share capital at each date.
    subsidiaries = entities.loc[entities["parent_entity_id"].notna(), "entity_id"].astype(str).tolist()
    for period_end in period_ends:
        sub_sc_usd = float(
            entity_bs.loc[
                (entity_bs["entity_id"].isin(subsidiaries))
                & (entity_bs["period_end"] == period_end)
                & (entity_bs["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        rows.extend(
            build_elimination_pair(
                period_end=period_end,
                elimination="Investment in subsidiaries",
                debit_line="Share capital",
                credit_line="Investment in subsidiaries",
                amount_usd=sub_sc_usd,
            )
        )

    return pd.DataFrame(rows)


def build_consolidated_income_statement(
    entity_is: pd.DataFrame,
    eliminations: pd.DataFrame,
) -> pd.DataFrame:
    """Consolidate entity income statements by summing entities and applying IS eliminations."""
    pre_elim = entity_is[entity_is["line_item"] != "Net income"].copy()
    pre_elim["cons_line"] = pre_elim["line_item"].map(IS_CONSOLIDATION_MAP)
    totals = pre_elim.groupby("cons_line")["amount_usd"].sum().to_dict()

    # In IS presentation, revenues are positive (Cr +) and expenses negative (Dr -),
    # so Dr (+) / Cr (-) eliminations affect IS lines with sign -amount_usd.
    is_elims = eliminations[eliminations["line_item"].isin(IS_CONSOLIDATION_MAP)]
    for _, row in is_elims.iterrows():
        cons_line = IS_CONSOLIDATION_MAP[str(row["line_item"])]
        totals[cons_line] = totals.get(cons_line, 0.0) - float(row["amount_usd"])

    line_values = {
        line: clean_zero(totals.get(line, 0.0))
        for line in CONSOLIDATED_IS_LINE_ITEMS
        if line != "Net income"
    }
    line_values["Net income"] = clean_zero(sum(line_values.values()))

    return pd.DataFrame(
        [{"line_item": line, "amount_usd": line_values[line]} for line in CONSOLIDATED_IS_LINE_ITEMS]
    )


def build_consolidated_balance_sheet(
    entity_bs: pd.DataFrame,
    eliminations: pd.DataFrame,
    period_ends: list[str],
) -> pd.DataFrame:
    """Consolidate entity balance sheets at each date by applying BS eliminations."""
    asset_lines = {
        "Cash and cash equivalents",
        "Trade receivables",
        "Inventories",
        "Property plant and equipment - net",
        "Investment in subsidiaries",
        "Intercompany loan receivable",
    }
    liab_equity_lines = {
        "Trade payables",
        "Income taxes payable",
        "Long-term debt",
        "Intercompany loan payable",
        "Share capital",
        "Retained earnings",
        "Cumulative translation adjustment",
    }

    rows: list[dict[str, object]] = []
    for period_end in period_ends:
        bs_period = entity_bs[entity_bs["period_end"] == period_end]
        totals = bs_period.groupby("line_item")["amount_usd"].sum().to_dict()

        elims_period = eliminations[eliminations["period_end"] == period_end]
        for _, row in elims_period.iterrows():
            line = str(row["line_item"])
            amt = float(row["amount_usd"])
            if line in asset_lines:
                totals[line] = totals.get(line, 0.0) + amt
            elif line in liab_equity_lines:
                totals[line] = totals.get(line, 0.0) - amt

        cash = clean_zero(totals.get("Cash and cash equivalents", 0.0))
        ar = clean_zero(totals.get("Trade receivables", 0.0))
        inv = clean_zero(totals.get("Inventories", 0.0))
        ppe = clean_zero(totals.get("Property plant and equipment - net", 0.0))
        total_assets = clean_zero(cash + ar + inv + ppe)

        ap = clean_zero(totals.get("Trade payables", 0.0))
        tax_pay = clean_zero(totals.get("Income taxes payable", 0.0))
        ltd = clean_zero(totals.get("Long-term debt", 0.0))
        total_liabilities = clean_zero(ap + tax_pay + ltd)

        sc = clean_zero(totals.get("Share capital", 0.0))
        re = clean_zero(totals.get("Retained earnings", 0.0))
        aoci = clean_zero(totals.get("Cumulative translation adjustment", 0.0))
        total_equity = clean_zero(sc + re + aoci)
        total_l_e = clean_zero(total_liabilities + total_equity)

        line_map = {
            "Cash and cash equivalents": cash,
            "Trade receivables": ar,
            "Inventories": inv,
            "Property plant and equipment - net": ppe,
            "Total assets": total_assets,
            "Trade payables": ap,
            "Income taxes payable": tax_pay,
            "Long-term debt": ltd,
            "Total liabilities": total_liabilities,
            "Share capital": sc,
            "Retained earnings": re,
            "Accumulated other comprehensive income": aoci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_l_e,
        }
        rows.extend(
            {
                "period_end": period_end,
                "line_item": item,
                "amount_usd": line_map[item],
            }
            for item in CONSOLIDATED_BS_LINE_ITEMS
        )

    return pd.DataFrame(rows)


def build_equity_rollforward(
    consolidated_bs: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    events_usd: pd.DataFrame,
    opening_date: str,
    closing_date: str,
) -> pd.DataFrame:
    """Build the FY2025 consolidated equity rollforward across components."""
    bs_lookup = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    cons_ni = float(consolidated_is.loc[consolidated_is["line_item"] == "Net income", "amount_usd"].iloc[0])

    # External dividends declared by the parent reduce consolidated retained earnings.
    ext_divs = float(
        events_usd.loc[
            (events_usd["event_type"] == "DIVIDEND") & (events_usd["counterparty_entity_id"] == ""),
            "amount_usd",
        ].sum()
    )
    # External capital contributions (if any) would appear in Share capital.
    ext_cap = float(
        events_usd.loc[
            (events_usd["event_type"] == "CAPITAL_CONTRIBUTION")
            & (events_usd["counterparty_entity_id"] == ""),
            "amount_usd",
        ].sum()
    )

    open_sc = float(bs_lookup[(opening_date, "Share capital")])
    open_re = float(bs_lookup[(opening_date, "Retained earnings")])
    open_aoci = float(bs_lookup[(opening_date, "Accumulated other comprehensive income")])
    close_aoci = float(bs_lookup[(closing_date, "Accumulated other comprehensive income")])
    oci_change = clean_zero(close_aoci - open_aoci)

    component_data: dict[str, dict[str, float]] = {
        "Share capital": {
            "Opening balance": clean_zero(open_sc),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": clean_zero(ext_cap),
            "Closing balance": clean_zero(open_sc + ext_cap),
        },
        "Retained earnings": {
            "Opening balance": clean_zero(open_re),
            "Net income": clean_zero(cons_ni),
            "Dividends declared": clean_zero(-ext_divs),
            "Other comprehensive income": 0.0,
            "Closing balance": clean_zero(open_re + cons_ni - ext_divs),
        },
        "Accumulated other comprehensive income": {
            "Opening balance": clean_zero(open_aoci),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": oci_change,
            "Closing balance": clean_zero(open_aoci + oci_change),
        },
    }
    component_data["Total equity"] = {
        line: clean_zero(
            sum(component_data[comp][line] for comp in ("Share capital", "Retained earnings", "Accumulated other comprehensive income"))
        )
        for line in EQUITY_ROLLFORWARD_LINES
    }

    rows = [
        {
            "component": comp,
            "line_item": line,
            "amount_usd": component_data[comp][line],
        }
        for comp in EQUITY_COMPONENTS
        for line in EQUITY_ROLLFORWARD_LINES
    ]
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


def run_entity_checks(
    inputs: dict[str, pd.DataFrame],
    entity_bs: pd.DataFrame,
    events_usd: pd.DataFrame,
    period_ends: list[str],
    opening_date: str,
    closing_date: str,
) -> list[dict[str, object]]:
    """Run step-1 entity trial balance, balance sheet, CTA, and PPE checks."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    opening_equity = inputs["opening_equity"]
    ppe = inputs["ppe_rollforward"]

    checks: list[dict[str, object]] = []
    bs_lookup = entity_bs.set_index(["entity_id", "period_end", "line_item"])["amount_usd"]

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
            checks.append(make_check_row(f"bs_balances_{period_end}", entity_id, total_assets, total_l_e))

        expected_open_cta = -float(
            opening_equity.loc[
                (opening_equity["entity_id"] == entity_id) & (opening_equity["component"] == "CTA"),
                "amount_usd",
            ].iloc[0]
        )
        computed_open_cta = float(bs_lookup[(entity_id, opening_date, "Cumulative translation adjustment")])
        checks.append(make_check_row(f"opening_cta_matches_{opening_date}", entity_id, expected_open_cta, computed_open_cta))

        computed_close_cta = float(bs_lookup[(entity_id, closing_date, "Cumulative translation adjustment")])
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
        checks.append(make_check_row(f"ppe_subledger_matches_tb_{closing_date}", entity_id, tb_ppe_net, subledger_ppe_net))

    return checks


def run_consolidation_checks(
    entity_bs: pd.DataFrame,
    entity_is: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    period_ends: list[str],
    closing_date: str,
) -> list[dict[str, object]]:
    """Run step-2 elimination, counterparty matching, consolidated BS, and rollforward checks."""
    checks: list[dict[str, object]] = []

    # 1. Every elimination entry nets to zero.
    for (period_end, elimination), group in eliminations.groupby(["period_end", "elimination"], sort=False):
        slug = str(elimination).lower().replace(" ", "_")
        checks.append(
            make_check_row(
                f"elimination_nets_to_zero_{period_end}_{slug}",
                "CONSOLIDATED",
                0.0,
                float(group["amount_usd"].sum()),
            )
        )

    # 2. Counterparty reconciliations on entity statements vs elimination amounts.
    bs_idx = entity_bs.set_index(["entity_id", "period_end", "line_item"])["amount_usd"]
    is_idx = entity_is.set_index(["entity_id", "line_item"])["amount_usd"]
    for period_end in period_ends:
        checks.append(
            make_check_row(
                f"ic_loan_counterparty_matches_{period_end}",
                "CONSOLIDATED",
                float(bs_idx[("US01", period_end, "Intercompany loan receivable")]),
                float(bs_idx[("BR01", period_end, "Intercompany loan payable")]),
            )
        )
        inv_us01 = float(bs_idx[("US01", period_end, "Investment in subsidiaries")])
        elim_inv = float(
            eliminations.loc[
                (eliminations["period_end"] == period_end)
                & (eliminations["elimination"] == "Investment in subsidiaries")
                & (eliminations["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        checks.append(make_check_row(f"investment_matches_sub_share_capital_{period_end}", "CONSOLIDATED", inv_us01, elim_inv))

    checks.append(
        make_check_row(
            f"ic_interest_counterparty_matches_{closing_date}",
            "CONSOLIDATED",
            float(is_idx[("US01", "Interest income - intercompany")]),
            -float(is_idx[("BR01", "Interest expense - intercompany")]),
        )
    )
    elim_sales = float(
        eliminations.loc[
            (eliminations["elimination"] == "Intercompany sales of goods")
            & (eliminations["line_item"] == "Revenue - intercompany"),
            "amount_usd",
        ].sum()
    )
    checks.append(
        make_check_row(
            f"ic_sales_matches_us01_ic_revenue_{closing_date}",
            "CONSOLIDATED",
            float(is_idx[("US01", "Revenue - intercompany")]),
            elim_sales,
        )
    )
    elim_divs = float(
        eliminations.loc[
            (eliminations["elimination"] == "Intercompany dividends")
            & (eliminations["line_item"] == "Dividend income - intercompany"),
            "amount_usd",
        ].sum()
    )
    checks.append(
        make_check_row(
            f"ic_dividends_matches_us01_div_income_{closing_date}",
            "CONSOLIDATED",
            float(is_idx[("US01", "Dividend income - intercompany")]),
            elim_divs,
        )
    )

    # 3. Consolidated balance sheet balances at both dates.
    cons_bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    for period_end in period_ends:
        checks.append(
            make_check_row(
                f"consolidated_bs_balances_{period_end}",
                "CONSOLIDATED",
                float(cons_bs_idx[(period_end, "Total assets")]),
                float(cons_bs_idx[(period_end, "Total liabilities and equity")]),
            )
        )

    # 4. Each closing balance in equity_rollforward equals the consolidated balance sheet.
    eq_idx = equity_rollforward.set_index(["component", "line_item"])["amount_usd"]
    for component in EQUITY_COMPONENTS:
        slug = component.lower().replace(" ", "_")
        checks.append(
            make_check_row(
                f"equity_rollforward_matches_bs_{slug}",
                "CONSOLIDATED",
                float(cons_bs_idx[(closing_date, component)]),
                float(eq_idx[(component, "Closing balance")]),
            )
        )

    # 5. Consolidated Net income in IS matches equity rollforward Net income.
    cons_ni = float(consolidated_is.loc[consolidated_is["line_item"] == "Net income", "amount_usd"].iloc[0])
    checks.append(
        make_check_row(
            "consolidated_ni_matches_equity_rollforward",
            "CONSOLIDATED",
            cons_ni,
            float(eq_idx[("Total equity", "Net income")]),
        )
    )

    return checks


def save_csv_with_usd_cols(
    df: pd.DataFrame,
    path: Path,
    usd_cols: tuple[str, ...],
) -> None:
    """Save a DataFrame to CSV after formatting USD numeric columns as plain decimals."""
    out = df.copy()
    for col in usd_cols:
        out[col] = out[col].map(format_usd)
    out.to_csv(path, index=False)


def save_outputs(
    output_dir: Path,
    entity_bs: pd.DataFrame,
    entity_is: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Write all step-1 and step-2 output CSV tables to the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)
    save_csv_with_usd_cols(entity_bs, output_dir / "entity_balance_sheet_usd.csv", ("amount_usd",))
    save_csv_with_usd_cols(entity_is, output_dir / "entity_income_statement_usd.csv", ("amount_usd",))
    save_csv_with_usd_cols(eliminations, output_dir / "eliminations.csv", ("amount_usd",))
    save_csv_with_usd_cols(consolidated_is, output_dir / "consolidated_income_statement.csv", ("amount_usd",))
    save_csv_with_usd_cols(consolidated_bs, output_dir / "consolidated_balance_sheet.csv", ("amount_usd",))
    save_csv_with_usd_cols(equity_rollforward, output_dir / "equity_rollforward.csv", ("amount_usd",))
    save_csv_with_usd_cols(checks, output_dir / "checks.csv", ("expected", "actual", "difference"))


def print_pivot_table(
    title: str,
    df: pd.DataFrame,
    index_col: str,
    col_col: str,
    row_order: list[str],
    col_order: list[str],
) -> None:
    """Print a clearly titled pivoted USD table to the terminal."""
    pivoted = (
        df.pivot(index=index_col, columns=col_col, values="amount_usd")
        .reindex(index=row_order, columns=col_order)
        .apply(lambda col: col.map(format_table_value))
        .reset_index()
        .rename(columns={index_col: "Line item"})
    )
    print(f"\n=== {title} ===")
    print(pivoted.to_string(index=False))


def print_flat_usd_table(
    title: str,
    df: pd.DataFrame,
    usd_cols: tuple[str, ...],
) -> None:
    """Print a clearly titled flat table with formatted USD columns to the terminal."""
    display = df.copy()
    for col in usd_cols:
        display[col] = display[col].map(format_table_value)
    print(f"\n=== {title} ===")
    print(display.to_string(index=False))


def verify_coa_coverage(coa: pd.DataFrame) -> None:
    """Ensure every BS asset, BS liability, and IS account in the chart of accounts is mapped."""
    mapped_assets = {acct for _, accts in ASSET_ACCOUNT_GROUPS for acct in accts}
    mapped_liab = {acct for _, accts in LIABILITY_ACCOUNT_GROUPS for acct in accts}
    expected_assets = set(coa.loc[coa["account_type"] == "ASSET", "account_id"].astype(int))
    expected_liab = set(coa.loc[coa["account_type"] == "LIABILITY", "account_id"].astype(int))
    if mapped_assets != expected_assets or mapped_liab != expected_liab:
        raise ValueError("Chart of accounts BS asset/liability accounts do not match line mapping.")

    is_names = set(coa.loc[coa["statement"] == "IS", "account_name"].astype(str))
    if not is_names.issubset(IS_CONSOLIDATION_MAP.keys()):
        raise ValueError("Unmapped IS accounts found in chart of accounts.")


def main() -> None:
    """Execute entity USD translation, ASC 810 consolidation, checks, printing, and CSV export."""
    inputs = load_inputs(DATA_DIR)
    verify_coa_coverage(inputs["coa"])

    entities = inputs["entities"]
    entity_order = entities["entity_id"].astype(str).tolist()
    period_ends = sorted(inputs["trial_balances"]["period_end"].astype(str).unique().tolist())
    opening_date = str(inputs["opening_equity"]["as_of"].iloc[0])
    closing_date = period_ends[-1]

    entity_is = translate_income_statements(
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
    entity_bs = translate_balance_sheets(
        entities=entities,
        trial_balances=inputs["trial_balances"],
        fx_rates=inputs["fx_rates"],
        opening_equity=inputs["opening_equity"],
        events_usd=events_usd,
        income_statements=entity_is,
        period_ends=period_ends,
        opening_date=opening_date,
    )
    eliminations = build_eliminations(
        entities=entities,
        entity_bs=entity_bs,
        fx_rates=inputs["fx_rates"],
        ic_balances=inputs["ic_balances"],
        ic_transactions=inputs["ic_transactions"],
        events_usd=events_usd,
        period_ends=period_ends,
        closing_date=closing_date,
    )
    consolidated_is = build_consolidated_income_statement(entity_is, eliminations)
    consolidated_bs = build_consolidated_balance_sheet(entity_bs, eliminations, period_ends)
    equity_rollforward = build_equity_rollforward(
        consolidated_bs=consolidated_bs,
        consolidated_is=consolidated_is,
        events_usd=events_usd,
        opening_date=opening_date,
        closing_date=closing_date,
    )

    checks = pd.DataFrame(
        run_entity_checks(inputs, entity_bs, events_usd, period_ends, opening_date, closing_date)
        + run_consolidation_checks(
            entity_bs=entity_bs,
            entity_is=entity_is,
            eliminations=eliminations,
            consolidated_bs=consolidated_bs,
            consolidated_is=consolidated_is,
            equity_rollforward=equity_rollforward,
            period_ends=period_ends,
            closing_date=closing_date,
        )
    )

    save_outputs(
        output_dir=OUTPUT_DIR,
        entity_bs=entity_bs,
        entity_is=entity_is,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
        checks=checks,
    )

    for period_end in period_ends:
        print_pivot_table(
            title=f"Entity Balance Sheet (USD) - {period_end}",
            df=entity_bs[entity_bs["period_end"] == period_end],
            index_col="line_item",
            col_col="entity_id",
            row_order=list(BS_LINE_ITEMS),
            col_order=entity_order,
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
        df=entity_is,
        index_col="line_item",
        col_col="entity_id",
        row_order=is_order,
        col_order=entity_order,
    )
    print_flat_usd_table(
        title="Intercompany Eliminations (USD, Dr + / Cr -)",
        df=eliminations,
        usd_cols=("amount_usd",),
    )
    print_flat_usd_table(
        title=f"Consolidated Income Statement (USD) - FY{closing_date[:4]}",
        df=consolidated_is,
        usd_cols=("amount_usd",),
    )
    print_pivot_table(
        title="Consolidated Balance Sheet (USD)",
        df=consolidated_bs,
        index_col="line_item",
        col_col="period_end",
        row_order=list(CONSOLIDATED_BS_LINE_ITEMS),
        col_order=period_ends,
    )
    print_pivot_table(
        title=f"Consolidated Equity Rollforward (USD) - FY{closing_date[:4]}",
        df=equity_rollforward,
        index_col="line_item",
        col_col="component",
        row_order=list(EQUITY_ROLLFORWARD_LINES),
        col_order=list(EQUITY_COMPONENTS),
    )
    print_flat_usd_table(
        title="Validation Checks",
        df=checks,
        usd_cols=("expected", "actual", "difference"),
    )

    failed_count = int(np.sum(checks["status"] != "PASS"))
    if failed_count > 0:
        raise SystemExit(f"Validation failed: {failed_count} check(s) did not pass.")


if __name__ == "__main__":
    main()
```
