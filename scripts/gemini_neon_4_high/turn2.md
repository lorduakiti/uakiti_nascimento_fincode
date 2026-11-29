```python
from decimal import Decimal
import pandas as pd
from pathlib import Path

# Load all data files from data/
data_dir = Path("data")
entities = pd.read_csv(data_dir / "data_entities.csv", dtype=str, keep_default_na=False)
coa = pd.read_csv(data_dir / "data_chart_of_accounts.csv", dtype=str, keep_default_na=False)
tb = pd.read_csv(data_dir / "data_trial_balances.csv", dtype=str, keep_default_na=False)
fx = pd.read_csv(data_dir / "data_fx_rates.csv", dtype=str, keep_default_na=False)
open_eq = pd.read_csv(data_dir / "data_opening_translated_equity.csv", dtype=str, keep_default_na=False)
events = pd.read_csv(data_dir / "data_equity_events.csv", dtype=str, keep_default_na=False)
ic_bal = pd.read_csv(data_dir / "data_intercompany_balances.csv", dtype=str, keep_default_na=False)
ic_tx = pd.read_csv(data_dir / "data_intercompany_transactions.csv", dtype=str, keep_default_na=False)

# Also run turn1 functions to inspect entity BS and IS
import turn1
inputs = turn1.load_inputs(data_dir)
opening_period, closing_period, period_start = turn1.identify_periods(inputs["trial_balances"], inputs["fx_rates"])
bs_df, is_df, bs_summary = turn1.translate_all_entities(inputs, opening_period, closing_period, period_start)

print("=== CHECK 1: Intercompany Loan ===")
for pe in (opening_period, closing_period):
    us_rec = bs_summary[("US01", pe)]["Intercompany loan receivable"]
    br_pay = bs_summary[("BR01", pe)]["Intercompany loan payable"]
    ic_row = ic_bal[ic_bal["as_of"] == pe]
    print(f"{pe}: US01 rec={us_rec}, BR01 pay={br_pay}, ic_bal={ic_row['amount'].tolist()}")

print("\n=== CHECK 2: Intercompany Interest ===")
is_lookup = {(r["entity_id"], r["line_item"]): r["amount_usd"] for _, r in is_df.iterrows()}
print("US01 interest income IC:", is_lookup[("US01", "Interest income - intercompany")])
print("BR01 interest expense IC:", is_lookup[("BR01", "Interest expense - intercompany")])
print("IC tx interest:", ic_tx[ic_tx["transaction_type"] == "INTEREST"].to_dict(orient="records"))

print("\n=== CHECK 3: Intercompany Sales of Goods ===")
print("US01 Revenue - intercompany:", is_lookup[("US01", "Revenue - intercompany")])
sales_tx = ic_tx[ic_tx["transaction_type"] == "SALE_OF_GOODS"]
tot_sales_usd = Decimal("0")
for _, r in sales_tx.iterrows():
    rate = turn1.get_fx_rate(fx, r["denomination_currency"], "AVERAGE", closing_period, period_start)
    usd = Decimal(r["amount"]) * rate
    tot_sales_usd += usd
    print(f"  {r['transaction_id']}: {r['seller_entity_id']} -> {r['buyer_entity_id']}, {r['amount']} {r['denomination_currency']} * {rate} = {usd}")
print("Total IC sales translated at avg rate:", tot_sales_usd)

print("\n=== CHECK 4: Intercompany Dividends ===")
print("US01 Dividend income - intercompany:", is_lookup[("US01", "Dividend income - intercompany")])
ic_divs = events[(events["event_type"] == "DIVIDEND") & (events["counterparty_entity_id"] != "")]
tot_ic_div_usd = Decimal("0")
for _, r in ic_divs.iterrows():
    spot = turn1.get_fx_rate(fx, r["currency"], "SPOT", r["event_date"])
    usd = Decimal(r["amount"]) * spot
    tot_ic_div_usd += usd
    print(f"  {r['event_id']}: {r['entity_id']} -> {r['counterparty_entity_id']}, {r['amount']} {r['currency']} * {spot} = {usd}")
print("Total IC dividends translated at spot:", tot_ic_div_usd)

print("\n=== CHECK 5: Investment in Subsidiaries vs Subsidiaries' Share Capital ===")
subs = entities[entities["parent_entity_id"] != ""]["entity_id"].tolist()
for pe in (opening_period, closing_period):
    us_inv = bs_summary[("US01", pe)]["Investment in subsidiaries"]
    sub_sc = sum((bs_summary[(s, pe)]["Share capital"] for s in subs), Decimal("0"))
    print(f"{pe}: US01 Investment in subs={us_inv}, Sum of sub Share Capital={sub_sc}, diff={us_inv - sub_sc}")
    for s in subs:
        print(f"    {s} SC: {bs_summary[(s, pe)]['Share capital']}")


```

```text
=== CHECK 1: Intercompany Loan ===
2024-12-31: US01 rec=50000000.00, BR01 pay=50000000.000, ic_bal=['50000000.0']
2025-12-31: US01 rec=50000000.00, BR01 pay=50000000.000000, ic_bal=['50000000.0']

=== CHECK 2: Intercompany Interest ===
US01 interest income IC: 4000000.00
BR01 interest expense IC: -4000000.000000
IC tx interest: [{'transaction_id': 'IC-2025-003', 'period_start': '2025-01-01', 'period_end': '2025-12-31', 'seller_entity_id': 'US01', 'buyer_entity_id': 'BR01', 'transaction_type': 'INTEREST', 'denomination_currency': 'USD', 'amount': '4000000.0'}]

=== CHECK 3: Intercompany Sales of Goods ===
US01 Revenue - intercompany: 110000000.00
  IC-2025-001: US01 -> DE01, 60000000.0 EUR * 1.1 = 66000000.00
  IC-2025-002: US01 -> FR01, 40000000.0 EUR * 1.1 = 44000000.00
Total IC sales translated at avg rate: 110000000.00

=== CHECK 4: Intercompany Dividends ===
US01 Dividend income - intercompany: 38280000.00
  EV-2025-001: UK01 -> US01, 20000000.0 GBP * 1.37 = 27400000.000
  EV-2025-003: JP01 -> US01, 1600000000.0 JPY * 0.0068 = 10880000.00000
Total IC dividends translated at spot: 38280000.00000

=== CHECK 5: Investment in Subsidiaries vs Subsidiaries' Share Capital ===
2024-12-31: US01 Investment in subs=496000000.00, Sum of sub Share Capital=496000000.0, diff=0.00
    UK01 SC: 120000000.0
    DE01 SC: 120000000.0
    FR01 SC: 66000000.0
    BR01 SC: 100000000.0
    JP01 SC: 90000000.0
2025-12-31: US01 Investment in subs=506200000.00, Sum of sub Share Capital=506200000.000, diff=0.000
    UK01 SC: 120000000.0
    DE01 SC: 120000000.0
    FR01 SC: 66000000.0
    BR01 SC: 110200000.000
    JP01 SC: 90000000.0


```

```python
from decimal import Decimal
import pandas as pd
from pathlib import Path
import turn1

data_dir = Path("data")
inputs = turn1.load_inputs(data_dir)
inputs["ic_balances"] = pd.read_csv(data_dir / "data_intercompany_balances.csv", dtype=str, keep_default_na=False)
inputs["ic_transactions"] = pd.read_csv(data_dir / "data_intercompany_transactions.csv", dtype=str, keep_default_na=False)

opening_period, closing_period, period_start = turn1.identify_periods(inputs["trial_balances"], inputs["fx_rates"])
bs_df, is_df, bs_summary = turn1.translate_all_entities(inputs, opening_period, closing_period, period_start)

entities = inputs["entities"]
entity_ids = entities["entity_id"].tolist()
parent_ids = entities.loc[entities["parent_entity_id"] == "", "entity_id"].tolist()
sub_ids = entities.loc[entities["parent_entity_id"] != "", "entity_id"].tolist()

# Combined IS by line item
is_by_line = is_df.groupby("line_item")["amount_usd"].sum().to_dict()
print("=== COMBINED IS ===")
for k, v in is_by_line.items():
    print(f"  {k:45s}: {v:>18,.2f}")

# Eliminations
ic_loan_24_dr = sum((bs_summary[(e, opening_period)]["Intercompany loan payable"] for e in entity_ids), Decimal("0"))
ic_loan_24_cr = -sum((bs_summary[(e, opening_period)]["Intercompany loan receivable"] for e in entity_ids), Decimal("0"))

inv_24_dr = sum((bs_summary[(s, opening_period)]["Share capital"] for s in sub_ids), Decimal("0"))
inv_24_cr = -sum((bs_summary[(p, opening_period)]["Investment in subsidiaries"] for p in parent_ids), Decimal("0"))

ic_loan_25_dr = sum((bs_summary[(e, closing_period)]["Intercompany loan payable"] for e in entity_ids), Decimal("0"))
ic_loan_25_cr = -sum((bs_summary[(e, closing_period)]["Intercompany loan receivable"] for e in entity_ids), Decimal("0"))

ic_int_dr = is_by_line["Interest income - intercompany"]
ic_int_cr = is_by_line["Interest expense - intercompany"]

ic_sales_dr = is_by_line["Revenue - intercompany"]
sales_tx = inputs["ic_transactions"].loc[inputs["ic_transactions"]["transaction_type"] == "SALE_OF_GOODS"]
ic_sales_cr = -sum(
    (Decimal(r["amount"]) * turn1.get_fx_rate(inputs["fx_rates"], r["denomination_currency"], "AVERAGE", closing_period, period_start)
     for _, r in sales_tx.iterrows()),
    Decimal("0")
)

ic_div_dr = is_by_line["Dividend income - intercompany"]
ic_div_ev = inputs["equity_events"].loc[
    (inputs["equity_events"]["event_type"] == "DIVIDEND")
    & (inputs["equity_events"]["counterparty_entity_id"] != "")
]
ic_div_cr = -sum(
    (Decimal(r["amount"]) * turn1.get_fx_rate(inputs["fx_rates"], r["currency"], "SPOT", r["event_date"])
     for _, r in ic_div_ev.iterrows()),
    Decimal("0")
)

inv_25_dr = sum((bs_summary[(s, closing_period)]["Share capital"] for s in sub_ids), Decimal("0"))
inv_25_cr = -sum((bs_summary[(p, closing_period)]["Investment in subsidiaries"] for p in parent_ids), Decimal("0"))

# Consolidated IS
cons_is = {
    "Revenue": is_by_line["Revenue - third parties"] + is_by_line["Revenue - intercompany"] - ic_sales_dr,
    "Cost of goods sold": is_by_line["Cost of goods sold"] - ic_sales_cr,
    "Selling general and administrative expenses": is_by_line["Selling general and administrative expenses"],
    "Depreciation expense": is_by_line["Depreciation expense"],
    "Interest expense": is_by_line["Interest income - intercompany"] + is_by_line["Interest expense - external"] + is_by_line["Interest expense - intercompany"] - (ic_int_dr + ic_int_cr),
    "Foreign exchange transaction gain (loss)": is_by_line["Foreign exchange transaction gain (loss)"],
    "Income tax expense": is_by_line["Income tax expense"],
}
cons_is["Net income"] = sum(cons_is.values(), Decimal("0"))

print("\n=== CONSOLIDATED INCOME STATEMENT ===")
for k, v in cons_is.items():
    print(f"  {k:45s}: {v:>18,.2f}")

# Check Consolidated NI vs Combined NI - IC div elim - (all IS elims)
comb_ni = is_by_line["Net income"]
print(f"Combined NI: {comb_ni:,.2f}, Combined NI - IC Div ({ic_div_dr:,.2f}) = {comb_ni - ic_div_dr:,.2f}, Cons NI = {cons_is['Net income']:,.2f}")

# Consolidated BS for 2024 and 2025
cons_bs = {}
for pe, loan_dr, loan_cr, inv_dr, inv_cr in [
    (opening_period, ic_loan_24_dr, ic_loan_24_cr, inv_24_dr, inv_24_cr),
    (closing_period, ic_loan_25_dr, ic_loan_25_cr, inv_25_dr, inv_25_cr),
]:
    comb = {
        line: sum((bs_summary[(e, pe)][line] for e in entity_ids), Decimal("0"))
        for line in turn1.BALANCE_SHEET_LINE_ORDER
    }
    bs_p = {}
    bs_p["Cash and cash equivalents"] = comb["Cash and cash equivalents"]
    bs_p["Trade receivables"] = comb["Trade receivables"]
    bs_p["Inventories"] = comb["Inventories"]
    bs_p["Property plant and equipment - net"] = comb["Property plant and equipment - net"]
    # Verify eliminated assets are zero
    rem_inv = comb["Investment in subsidiaries"] + inv_cr
    rem_loan_rec = comb["Intercompany loan receivable"] + loan_cr
    assert rem_inv == 0 and rem_loan_rec == 0
    bs_p["Total assets"] = (
        bs_p["Cash and cash equivalents"]
        + bs_p["Trade receivables"]
        + bs_p["Inventories"]
        + bs_p["Property plant and equipment - net"]
    )
    bs_p["Trade payables"] = comb["Trade payables"]
    bs_p["Income taxes payable"] = comb["Income taxes payable"]
    bs_p["Long-term debt"] = comb["Long-term debt"]
    rem_loan_pay = comb["Intercompany loan payable"] - loan_dr
    assert rem_loan_pay == 0
    bs_p["Total liabilities"] = (
        bs_p["Trade payables"]
        + bs_p["Income taxes payable"]
        + bs_p["Long-term debt"]
    )
    bs_p["Share capital"] = comb["Share capital"] - inv_dr
    bs_p["Retained earnings"] = comb["Retained earnings"]
    bs_p["Accumulated other comprehensive income"] = comb["Cumulative translation adjustment"]
    bs_p["Total equity"] = (
        bs_p["Share capital"]
        + bs_p["Retained earnings"]
        + bs_p["Accumulated other comprehensive income"]
    )
    bs_p["Total liabilities and equity"] = bs_p["Total liabilities"] + bs_p["Total equity"]
    cons_bs[pe] = bs_p
    print(f"\n=== CONSOLIDATED BALANCE SHEET ({pe}) ===")
    for k, v in bs_p.items():
        print(f"  {k:45s}: {v:>18,.2f}")
    print(f"  Check Assets - L&E = {bs_p['Total assets'] - bs_p['Total liabilities and equity']}")

# Equity Rollforward
ext_div_ev = inputs["equity_events"].loc[
    (inputs["equity_events"]["event_type"] == "DIVIDEND")
    & (inputs["equity_events"]["counterparty_entity_id"] == "")
]
ext_div_usd = sum(
    (Decimal(r["amount"]) * turn1.get_fx_rate(inputs["fx_rates"], r["currency"], "SPOT", r["event_date"])
     for _, r in ext_div_ev.iterrows()),
    Decimal("0")
)
# Also check total entity dividends - IC dividend elim
tot_ent_div = sum(
    (turn1.translate_equity_events(inputs["equity_events"], inputs["fx_rates"], e, period_start, closing_period)["dividends_usd"]
     for e in entity_ids),
    Decimal("0")
)
cons_div_usd = tot_ent_div + ic_div_cr  # ic_div_cr is negative
print(f"\nExternal dividends: {ext_div_usd:,.2f}, Total entity divs ({tot_ent_div:,.2f}) + IC div cr ({ic_div_cr:,.2f}) = {cons_div_usd:,.2f}")

oci_2025 = cons_bs[closing_period]["Accumulated other comprehensive income"] - cons_bs[opening_period]["Accumulated other comprehensive income"]
print(f"2025 OCI (FX translation adjustment): {oci_2025:,.2f} (exact: {oci_2025})")

# Check RE closing via rollforward
re_open = cons_bs[opening_period]["Retained earnings"]
re_close_rf = re_open + cons_is["Net income"] - cons_div_usd
print(f"RE rollforward closing: {re_close_rf:,.2f} vs BS RE: {cons_bs[closing_period]['Retained earnings']:,.2f}, diff={re_close_rf - cons_bs[closing_period]['Retained earnings']}")


```

```text
=== COMBINED IS ===
  Cost of goods sold                           :  -1,915,900,800.00
  Depreciation expense                         :    -138,790,400.00
  Dividend income - intercompany               :      38,280,000.00
  Foreign exchange transaction gain (loss)     :      -1,228,800.00
  Income tax expense                           :     -76,876,980.00
  Interest expense - external                  :     -34,123,000.00
  Interest expense - intercompany              :      -4,000,000.00
  Interest income - intercompany               :       4,000,000.00
  Net income                                   :     283,102,020.00
  Revenue - intercompany                       :     110,000,000.00
  Revenue - third parties                      :   2,894,144,000.00
  Selling general and administrative expenses  :    -592,402,000.00

=== CONSOLIDATED INCOME STATEMENT ===
  Revenue                                      :   2,894,144,000.00
  Cost of goods sold                           :  -1,805,900,800.00
  Selling general and administrative expenses  :    -592,402,000.00
  Depreciation expense                         :    -138,790,400.00
  Interest expense                             :     -34,123,000.00
  Foreign exchange transaction gain (loss)     :      -1,228,800.00
  Income tax expense                           :     -76,876,980.00
  Net income                                   :     244,822,020.00
Combined NI: 283,102,020.00, Combined NI - IC Div (38,280,000.00) = 244,822,020.00, Cons NI = 244,822,020.00

=== CONSOLIDATED BALANCE SHEET (2024-12-31) ===
  Cash and cash equivalents                    :     332,720,000.00
  Trade receivables                            :     332,550,000.00
  Inventories                                  :     281,000,000.00
  Property plant and equipment - net           :   1,143,200,000.00
  Total assets                                 :   2,089,470,000.00
  Trade payables                               :     259,980,000.00
  Income taxes payable                         :      39,770,000.00
  Long-term debt                               :     721,600,000.00
  Total liabilities                            :   1,021,350,000.00
  Share capital                                :     400,000,000.00
  Retained earnings                            :     813,000,000.00
  Accumulated other comprehensive income       :    -144,880,000.00
  Total equity                                 :   1,068,120,000.00
  Total liabilities and equity                 :   2,089,470,000.00
  Check Assets - L&E = 0.00000

=== CONSOLIDATED BALANCE SHEET (2025-12-31) ===
  Cash and cash equivalents                    :     385,698,837.30
  Trade receivables                            :     372,705,000.00
  Inventories                                  :     311,358,750.00
  Property plant and equipment - net           :   1,223,347,500.00
  Total assets                                 :   2,293,110,087.30
  Trade payables                               :     281,737,500.00
  Income taxes payable                         :      44,750,000.00
  Long-term debt                               :     676,700,000.00
  Total liabilities                            :   1,003,187,500.00
  Share capital                                :     400,000,000.00
  Retained earnings                            :     977,822,020.00
  Accumulated other comprehensive income       :     -87,899,432.70
  Total equity                                 :   1,289,922,587.30
  Total liabilities and equity                 :   2,293,110,087.30
  Check Assets - L&E = 0E-7

External dividends: 80,000,000.00, Total entity divs (118,280,000.00) + IC div cr (-38,280,000.00) = 80,000,000.00
2025 OCI (FX translation adjustment): 56,980,567.30 (exact: 56980567.3046875)
RE rollforward closing: 977,822,020.00 vs BS RE: 977,822,020.00, diff=0E-7


```

```python
from decimal import Decimal
import turn1
from pathlib import Path
import pandas as pd

data_dir = Path("data")
inputs = turn1.load_inputs(data_dir)
opening_period, closing_period, period_start = turn1.identify_periods(inputs["trial_balances"], inputs["fx_rates"])
bs_df, is_df, bs_summary = turn1.translate_all_entities(inputs, opening_period, closing_period, period_start)

entities = inputs["entities"]
coa = inputs["coa"]
tb = inputs["trial_balances"]
fx = inputs["fx_rates"]
events = inputs["equity_events"]

asset_accs = set(coa.loc[(coa["statement"] == "BS") & (coa["account_type"] == "ASSET"), "account_id"])
liab_accs = set(coa.loc[(coa["statement"] == "BS") & (coa["account_type"] == "LIABILITY"), "account_id"])
is_accs = set(coa.loc[coa["statement"] == "IS", "account_id"])

total_oci_proof = Decimal("0")
total_cta_change = Decimal("0")

for _, ent in entities.iterrows():
    eid = ent["entity_id"]
    curr = ent["functional_currency"]
    r24 = turn1.get_fx_rate(fx, curr, "CLOSING", opening_period)
    r25 = turn1.get_fx_rate(fx, curr, "CLOSING", closing_period)
    ravg = turn1.get_fx_rate(fx, curr, "AVERAGE", closing_period, period_start)
    
    tb24 = turn1.build_tb_lookup(tb, eid, opening_period)
    tb25 = turn1.build_tb_lookup(tb, eid, closing_period)
    
    # Opening NA in LC = Assets - Liabilities (in LC, assets are +, liab are -, so sum(assets) + sum(liab))
    na24_lc = sum((tb24.get(a, Decimal("0")) for a in asset_accs | liab_accs), Decimal("0"))
    # NI in LC = -sum(IS accounts)
    ni25_lc = -sum((tb25.get(a, Decimal("0")) for a in is_accs), Decimal("0"))
    
    oci_open = na24_lc * (r25 - r24)
    oci_ni = ni25_lc * (r25 - ravg)
    
    oci_ev = Decimal("0")
    ev_sub = events.loc[
        (events["entity_id"] == eid)
        & (events["event_date"] >= period_start)
        & (events["event_date"] <= closing_period)
    ]
    for _, ev in ev_sub.iterrows():
        amt = Decimal(ev["amount"])
        rspot = turn1.get_fx_rate(fx, ev["currency"], "SPOT", ev["event_date"])
        if ev["event_type"] == "DIVIDEND":
            oci_ev -= amt * (r25 - rspot)
        elif ev["event_type"] == "CAPITAL_CONTRIBUTION":
            oci_ev += amt * (r25 - rspot)
            
    oci_proof = oci_open + oci_ni + oci_ev
    cta_change = bs_summary[(eid, closing_period)]["Cumulative translation adjustment"] - bs_summary[(eid, opening_period)]["Cumulative translation adjustment"]
    total_oci_proof += oci_proof
    total_cta_change += cta_change
    print(f"{eid}: proof={oci_proof:,.4f}, cta_change={cta_change:,.4f}, diff={oci_proof - cta_change}")

print(f"\nTOTAL: proof={total_oci_proof}, cta_change={total_cta_change}, diff={total_oci_proof - total_cta_change}")


```

```text
US01: proof=0.0000, cta_change=0.0000, diff=0.00
UK01: proof=18,570,000.0000, cta_change=18,570,000.0000, diff=0.000
DE01: proof=21,771,600.0000, cta_change=21,771,600.0000, diff=0.000
FR01: proof=17,685,000.0000, cta_change=17,685,000.0000, diff=0.000
BR01: proof=-3,000,632.6953, cta_change=-3,000,632.6953, diff=0E-7
JP01: proof=1,954,600.0000, cta_change=1,954,600.0000, diff=0.00000

TOTAL: proof=56980567.3046875, cta_change=56980567.3046875, diff=0E-7


```

```python
from pathlib import Path
import subprocess
import sys

turn2_code = '''"""FY2025 Year-End Close & Consolidation - Steps 1 & 2: Translation & Consolidation.

Step 1: Translates each Meridian Table Foods group entity's 2024-12-31 and
2025-12-31 trial balances into USD under ASC 830-30 (current-rate method).
Step 2: Consolidates the six translated entities under ASC 810, records all
intercompany eliminations, produces consolidated financial statements and the
consolidated equity roll-forward, and runs full validation checks.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ASSET_LINE_ACCOUNTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", ("1600",)),
    ("Intercompany loan receivable", ("1700",)),
)

LIABILITY_LINE_ACCOUNTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", ("2700",)),
)

ENTITY_BS_LINE_ORDER: tuple[str, ...] = (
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

CONSOLIDATED_IS_LINE_ORDER: tuple[str, ...] = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

CONSOLIDATED_BS_LINE_ORDER: tuple[str, ...] = (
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

TOLERANCE: Decimal = Decimal("0.000001")
ZERO: Decimal = Decimal("0")


def to_decimal(value: Any) -> Decimal:
    """Convert a scalar value to an exact Decimal."""
    if isinstance(value, Decimal):
        return value
    text = str(value).strip()
    if text == "" or text.lower() == "nan":
        return ZERO
    return Decimal(text)


def format_csv_amount(value: Decimal) -> str:
    """Format a Decimal as a plain number with no separators and at least 2 decimals."""
    if value == ZERO:
        return "0.00"
    text = f"{value.normalize():f}"
    if "." not in text:
        return f"{text}.00"
    integer_part, fractional_part = text.split(".")
    if len(fractional_part) < 2:
        fractional_part = fractional_part.ljust(2, "0")
    return f"{integer_part}.{fractional_part}"


def format_display_amount(value: Decimal) -> str:
    """Format a Decimal with thousands separators and 2 decimals for terminal tables."""
    rounded = value.quantize(Decimal("0.01"))
    if rounded == ZERO:
        rounded = Decimal("0.00")
    return f"{rounded:,.2f}"


def load_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all nine source CSV files from the data directory as raw strings."""
    file_map = {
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
    return {
        key: pd.read_csv(data_dir / filename, dtype=str, keep_default_na=False)
        for key, filename in file_map.items()
    }


def identify_periods(
    trial_balances: pd.DataFrame, fx_rates: pd.DataFrame
) -> tuple[str, str, str]:
    """Derive opening period-end, closing period-end, and reporting period-start dates."""
    post_dates = sorted(
        trial_balances.loc[
            trial_balances["tb_stage"] == "POST_CLOSING", "period_end"
        ].unique()
    )
    pre_dates = sorted(
        trial_balances.loc[
            trial_balances["tb_stage"] == "PRE_CLOSING", "period_end"
        ].unique()
    )
    if len(post_dates) != 1 or len(pre_dates) != 1:
        raise ValueError(
            f"Expected 1 POST_CLOSING and 1 PRE_CLOSING period; got {post_dates}, {pre_dates}"
        )
    opening_period = post_dates[0]
    closing_period = pre_dates[0]
    avg_starts = sorted(
        fx_rates.loc[
            (fx_rates["rate_type"] == "AVERAGE")
            & (fx_rates["rate_date"] == closing_period),
            "period_start",
        ].unique()
    )
    if len(avg_starts) != 1:
        raise ValueError(f"Expected 1 average-rate period_start; got {avg_starts}")
    return opening_period, closing_period, avg_starts[0]


def get_fx_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str,
    period_start: str | None = None,
) -> Decimal:
    """Look up a single USD-per-unit FX rate for the requested currency and date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == rate_type)
        & (fx_rates["rate_date"] == rate_date)
    )
    if period_start is not None:
        mask = mask & (fx_rates["period_start"] == period_start)
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        raise ValueError(
            f"Expected 1 FX rate for ({currency}, {rate_type}, {rate_date}, {period_start}), "
            f"found {len(matches)}"
        )
    return to_decimal(matches.iloc[0])


def build_tb_lookup(
    trial_balances: pd.DataFrame, entity_id: str, period_end: str
) -> dict[str, Decimal]:
    """Build an account_id to local-currency balance lookup for one entity and date."""
    subset = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ]
    lookup: dict[str, Decimal] = {}
    for _, row in subset.iterrows():
        account_id = row["account_id"]
        lookup[account_id] = lookup.get(account_id, ZERO) + to_decimal(row["amount_lc"])
    return lookup


def get_opening_equity_usd(
    opening_equity: pd.DataFrame, entity_id: str, as_of: str
) -> dict[str, Decimal]:
    """Return opening USD equity components in presentation sign (credit positive)."""
    subset = opening_equity.loc[
        (opening_equity["entity_id"] == entity_id) & (opening_equity["as_of"] == as_of)
    ]
    return {
        row["component"]: -to_decimal(row["amount_usd"])
        for _, row in subset.iterrows()
    }


def translate_equity_events(
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    entity_id: str,
    period_start: str,
    period_end: str,
) -> dict[str, Decimal]:
    """Compute period dividends and capital contributions in local currency and USD."""
    subset = equity_events.loc[
        (equity_events["entity_id"] == entity_id)
        & (equity_events["event_date"] >= period_start)
        & (equity_events["event_date"] <= period_end)
    ]
    totals = {
        "dividends_lc": ZERO,
        "dividends_usd": ZERO,
        "contributions_lc": ZERO,
        "contributions_usd": ZERO,
    }
    for _, row in subset.iterrows():
        amount_lc = to_decimal(row["amount"])
        spot_rate = get_fx_rate(fx_rates, row["currency"], "SPOT", row["event_date"])
        amount_usd = amount_lc * spot_rate
        if row["event_type"] == "DIVIDEND":
            totals["dividends_lc"] += amount_lc
            totals["dividends_usd"] += amount_usd
        elif row["event_type"] == "CAPITAL_CONTRIBUTION":
            totals["contributions_lc"] += amount_lc
            totals["contributions_usd"] += amount_usd
        else:
            raise ValueError(f"Unsupported equity event_type: {row['event_type']}")
    return totals


def translate_entity_income_statement(
    entity_id: str,
    currency: str,
    period_start: str,
    closing_period: str,
    tb_lookup: dict[str, Decimal],
    coa: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[list[dict[str, Any]], Decimal]:
    """Translate all income-statement accounts for one entity at the average rate."""
    avg_rate = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)
    is_accounts = coa.loc[coa["statement"] == "IS"].sort_values(
        by="account_id", key=lambda col: col.astype(int)
    )
    rows: list[dict[str, Any]] = []
    net_income_usd = ZERO
    for _, account in is_accounts.iterrows():
        amount_lc = tb_lookup.get(account["account_id"], ZERO)
        amount_usd = -amount_lc * avg_rate
        net_income_usd += amount_usd
        rows.append(
            {
                "entity_id": entity_id,
                "line_item": account["account_name"],
                "amount_usd": amount_usd,
            }
        )
    rows.append(
        {
            "entity_id": entity_id,
            "line_item": "Net income",
            "amount_usd": net_income_usd,
        }
    )
    return rows, net_income_usd


def translate_entity_balance_sheet(
    entity_id: str,
    period_end: str,
    currency: str,
    tb_lookup: dict[str, Decimal],
    fx_rates: pd.DataFrame,
    share_capital_usd: Decimal,
    retained_earnings_usd: Decimal,
) -> tuple[list[dict[str, Any]], dict[str, Decimal]]:
    """Translate one entity's balance sheet at the closing rate and derive CTA."""
    closing_rate = get_fx_rate(fx_rates, currency, "CLOSING", period_end)
    line_values: dict[str, Decimal] = {}

    total_assets = ZERO
    for line_item, account_ids in ASSET_LINE_ACCOUNTS:
        amount_lc = sum((tb_lookup.get(acc, ZERO) for acc in account_ids), ZERO)
        amount_usd = amount_lc * closing_rate
        line_values[line_item] = amount_usd
        total_assets += amount_usd
    line_values["Total assets"] = total_assets

    total_liabilities = ZERO
    for line_item, account_ids in LIABILITY_LINE_ACCOUNTS:
        amount_lc = sum((tb_lookup.get(acc, ZERO) for acc in account_ids), ZERO)
        amount_usd = -amount_lc * closing_rate
        line_values[line_item] = amount_usd
        total_liabilities += amount_usd
    line_values["Total liabilities"] = total_liabilities

    net_assets = total_assets - total_liabilities
    cta_usd = net_assets - share_capital_usd - retained_earnings_usd
    total_equity = share_capital_usd + retained_earnings_usd + cta_usd
    total_liab_and_equity = total_liabilities + total_equity

    line_values["Share capital"] = share_capital_usd
    line_values["Retained earnings"] = retained_earnings_usd
    line_values["Cumulative translation adjustment"] = cta_usd
    line_values["Total equity"] = total_equity
    line_values["Total liabilities and equity"] = total_liab_and_equity

    rows = [
        {
            "entity_id": entity_id,
            "period_end": period_end,
            "line_item": line_item,
            "amount_usd": line_values[line_item],
        }
        for line_item in ENTITY_BS_LINE_ORDER
    ]
    return rows, line_values


def translate_all_entities(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[tuple[str, str], dict[str, Decimal]]]:
    """Translate 2024/2025 balance sheets and 2025 income statements for all entities."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]

    bs_rows: list[dict[str, Any]] = []
    is_rows: list[dict[str, Any]] = []
    bs_summary: dict[tuple[str, str], dict[str, Decimal]] = {}

    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]

        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)
        open_eq = get_opening_equity_usd(opening_equity, entity_id, opening_period)
        event_totals = translate_equity_events(
            equity_events, fx_rates, entity_id, period_start, closing_period
        )

        entity_is_rows, net_income_usd = translate_entity_income_statement(
            entity_id, currency, period_start, closing_period, tb_close, coa, fx_rates
        )
        is_rows.extend(entity_is_rows)

        open_sc = open_eq["SHARE_CAPITAL"]
        open_re = open_eq["RETAINED_EARNINGS"]
        bs_open_rows, open_lines = translate_entity_balance_sheet(
            entity_id, opening_period, currency, tb_open, fx_rates, open_sc, open_re
        )
        bs_rows.extend(bs_open_rows)
        bs_summary[(entity_id, opening_period)] = open_lines

        close_sc = open_sc + event_totals["contributions_usd"]
        close_re = open_re + net_income_usd - event_totals["dividends_usd"]
        bs_close_rows, close_lines = translate_entity_balance_sheet(
            entity_id, closing_period, currency, tb_close, fx_rates, close_sc, close_re
        )
        bs_rows.extend(bs_close_rows)
        bs_summary[(entity_id, closing_period)] = close_lines

    return pd.DataFrame(bs_rows), pd.DataFrame(is_rows), bs_summary


def build_eliminations(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    is_df: pd.DataFrame,
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> pd.DataFrame:
    """Build double-entry consolidation eliminations (debit positive, credit negative)."""
    entities = inputs["entities"]
    fx_rates = inputs["fx_rates"]
    ic_transactions = inputs["ic_transactions"]
    equity_events = inputs["equity_events"]

    entity_ids = entities["entity_id"].tolist()
    parent_ids = entities.loc[entities["parent_entity_id"] == "", "entity_id"].tolist()
    sub_ids = entities.loc[entities["parent_entity_id"] != "", "entity_id"].tolist()
    is_combined = is_df.groupby("line_item")["amount_usd"].sum().to_dict()

    rows: list[dict[str, Any]] = []

    def add_entry(
        period_end: str,
        elimination: str,
        debit_line: str,
        debit_amount: Decimal,
        credit_line: str,
        credit_amount: Decimal,
    ) -> None:
        """Append the debit and credit sides of one elimination entry."""
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": debit_line,
                "amount_usd": debit_amount,
            }
        )
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": credit_line,
                "amount_usd": credit_amount,
            }
        )

    # Opening-date balance-sheet eliminations (2024-12-31)
    open_loan_dr = sum(
        (bs_summary[(eid, opening_period)]["Intercompany loan payable"] for eid in entity_ids),
        ZERO,
    )
    open_loan_cr = -sum(
        (bs_summary[(eid, opening_period)]["Intercompany loan receivable"] for eid in entity_ids),
        ZERO,
    )
    add_entry(
        opening_period,
        "Intercompany loan",
        "Intercompany loan payable",
        open_loan_dr,
        "Intercompany loan receivable",
        open_loan_cr,
    )

    open_inv_dr = sum(
        (bs_summary[(sid, opening_period)]["Share capital"] for sid in sub_ids), ZERO
    )
    open_inv_cr = -sum(
        (bs_summary[(pid, opening_period)]["Investment in subsidiaries"] for pid in parent_ids),
        ZERO,
    )
    add_entry(
        opening_period,
        "Investment in subsidiaries",
        "Share capital",
        open_inv_dr,
        "Investment in subsidiaries",
        open_inv_cr,
    )

    # Closing-date balance-sheet and income-statement eliminations (2025-12-31)
    close_loan_dr = sum(
        (bs_summary[(eid, closing_period)]["Intercompany loan payable"] for eid in entity_ids),
        ZERO,
    )
    close_loan_cr = -sum(
        (bs_summary[(eid, closing_period)]["Intercompany loan receivable"] for eid in entity_ids),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany loan",
        "Intercompany loan payable",
        close_loan_dr,
        "Intercompany loan receivable",
        close_loan_cr,
    )

    add_entry(
        closing_period,
        "Intercompany interest",
        "Interest income - intercompany",
        is_combined["Interest income - intercompany"],
        "Interest expense - intercompany",
        is_combined["Interest expense - intercompany"],
    )

    sales_rows = ic_transactions.loc[
        (ic_transactions["transaction_type"] == "SALE_OF_GOODS")
        & (ic_transactions["period_end"] == closing_period)
    ]
    ic_cogs_cr = -sum(
        (
            to_decimal(row["amount"])
            * get_fx_rate(
                fx_rates,
                row["denomination_currency"],
                "AVERAGE",
                closing_period,
                period_start,
            )
            for _, row in sales_rows.iterrows()
        ),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany sales of goods",
        "Revenue - intercompany",
        is_combined["Revenue - intercompany"],
        "Cost of goods sold",
        ic_cogs_cr,
    )

    ic_div_events = equity_events.loc[
        (equity_events["event_type"] == "DIVIDEND")
        & (equity_events["counterparty_entity_id"] != "")
        & (equity_events["event_date"] >= period_start)
        & (equity_events["event_date"] <= closing_period)
    ]
    ic_div_cr = -sum(
        (
            to_decimal(row["amount"])
            * get_fx_rate(fx_rates, row["currency"], "SPOT", row["event_date"])
            for _, row in ic_div_events.iterrows()
        ),
        ZERO,
    )
    add_entry(
        closing_period,
        "Intercompany dividends",
        "Dividend income - intercompany",
        is_combined["Dividend income - intercompany"],
        "Dividends declared",
        ic_div_cr,
    )

    close_inv_dr = sum(
        (bs_summary[(sid, closing_period)]["Share capital"] for sid in sub_ids), ZERO
    )
    close_inv_cr = -sum(
        (bs_summary[(pid, closing_period)]["Investment in subsidiaries"] for pid in parent_ids),
        ZERO,
    )
    add_entry(
        closing_period,
        "Investment in subsidiaries",
        "Share capital",
        close_inv_dr,
        "Investment in subsidiaries",
        close_inv_cr,
    )

    return pd.DataFrame(rows)


def sum_eliminations_by_line(
    eliminations_df: pd.DataFrame, period_end: str
) -> dict[str, Decimal]:
    """Aggregate elimination journal entries (debit positive) by line item for one date."""
    subset = eliminations_df.loc[eliminations_df["period_end"] == period_end]
    totals: dict[str, Decimal] = {}
    for _, row in subset.iterrows():
        line_item = row["line_item"]
        totals[line_item] = totals.get(line_item, ZERO) + row["amount_usd"]
    return totals


def consolidate_income_statement(
    is_df: pd.DataFrame,
    eliminations_df: pd.DataFrame,
    closing_period: str,
) -> tuple[pd.DataFrame, dict[str, Decimal]]:
    """Build the consolidated income statement from translated entities and eliminations."""
    combined = is_df.groupby("line_item")["amount_usd"].sum().to_dict()
    elims = sum_eliminations_by_line(eliminations_df, closing_period)

    # In IS presentation (credit positive, debit negative), subtracting Dr+/Cr- applies the entry.
    def post_elim(line_item: str) -> Decimal:
        """Apply elimination adjustment to a combined IS line item."""
        return combined.get(line_item, ZERO) - elims.get(line_item, ZERO)

    revenue = post_elim("Revenue - third parties") + post_elim("Revenue - intercompany")
    cogs = post_elim("Cost of goods sold")
    sga = post_elim("Selling general and administrative expenses")
    depreciation = post_elim("Depreciation expense")
    interest = (
        post_elim("Interest income - intercompany")
        + post_elim("Interest expense - external")
        + post_elim("Interest expense - intercompany")
    )
    fx_gain_loss = post_elim("Foreign exchange transaction gain (loss)")
    dividend_income = post_elim("Dividend income - intercompany")
    tax_expense = post_elim("Income tax expense")
    net_income = (
        revenue
        + cogs
        + sga
        + depreciation
        + interest
        + fx_gain_loss
        + dividend_income
        + tax_expense
    )

    values = {
        "Revenue": revenue,
        "Cost of goods sold": cogs,
        "Selling general and administrative expenses": sga,
        "Depreciation expense": depreciation,
        "Interest expense": interest,
        "Foreign exchange transaction gain (loss)": fx_gain_loss,
        "Income tax expense": tax_expense,
        "Net income": net_income,
    }
    rows = [
        {"line_item": line_item, "amount_usd": values[line_item]}
        for line_item in CONSOLIDATED_IS_LINE_ORDER
    ]
    return pd.DataFrame(rows), values


def consolidate_balance_sheets(
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    eliminations_df: pd.DataFrame,
    entity_ids: list[str],
    opening_period: str,
    closing_period: str,
) -> tuple[pd.DataFrame, dict[str, dict[str, Decimal]], dict[str, dict[str, Decimal]]]:
    """Build consolidated balance sheets at both dates and track eliminated IC residuals."""
    rows: list[dict[str, Any]] = []
    cons_bs_summary: dict[str, dict[str, Decimal]] = {}
    ic_residuals: dict[str, dict[str, Decimal]] = {}

    for period_end in (opening_period, closing_period):
        combined = {
            line_item: sum(
                (bs_summary[(eid, period_end)][line_item] for eid in entity_ids), ZERO
            )
            for line_item in ENTITY_BS_LINE_ORDER
        }
        elims = sum_eliminations_by_line(eliminations_df, period_end)

        # Assets are debit-normal (+elim); liabilities and equity are credit-normal (-elim).
        inv_residual = combined["Investment in subsidiaries"] + elims.get(
            "Investment in subsidiaries", ZERO
        )
        loan_rec_residual = combined["Intercompany loan receivable"] + elims.get(
            "Intercompany loan receivable", ZERO
        )
        loan_pay_residual = combined["Intercompany loan payable"] - elims.get(
            "Intercompany loan payable", ZERO
        )
        ic_residuals[period_end] = {
            "Investment in subsidiaries": inv_residual,
            "Intercompany loan receivable": loan_rec_residual,
            "Intercompany loan payable": loan_pay_residual,
        }

        cash = combined["Cash and cash equivalents"]
        receivables = combined["Trade receivables"]
        inventories = combined["Inventories"]
        ppe_net = combined["Property plant and equipment - net"]
        total_assets = (
            cash + receivables + inventories + ppe_net + inv_residual + loan_rec_residual
        )

        payables = combined["Trade payables"]
        tax_payable = combined["Income taxes payable"]
        lt_debt = combined["Long-term debt"]
        total_liabilities = payables + tax_payable + lt_debt + loan_pay_residual

        share_capital = combined["Share capital"] - elims.get("Share capital", ZERO)
        retained_earnings = combined["Retained earnings"]
        aoci = combined["Cumulative translation adjustment"]
        total_equity = share_capital + retained_earnings + aoci
        total_liab_and_equity = total_liabilities + total_equity

        values = {
            "Cash and cash equivalents": cash,
            "Trade receivables": receivables,
            "Inventories": inventories,
            "Property plant and equipment - net": ppe_net,
            "Total assets": total_assets,
            "Trade payables": payables,
            "Income taxes payable": tax_payable,
            "Long-term debt": lt_debt,
            "Total liabilities": total_liabilities,
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_liab_and_equity,
        }
        cons_bs_summary[period_end] = values

        for line_item in CONSOLIDATED_BS_LINE_ORDER:
            rows.append(
                {
                    "period_end": period_end,
                    "line_item": line_item,
                    "amount_usd": values[line_item],
                }
            )

    return pd.DataFrame(rows), cons_bs_summary, ic_residuals


def compute_translation_oci_usd(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> Decimal:
    """Compute FY2025 group OCI independently from ASC 830-30 rate differentials."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    equity_events = inputs["equity_events"]

    bs_na_accounts = set(
        coa.loc[
            (coa["statement"] == "BS")
            & (coa["account_type"].isin(["ASSET", "LIABILITY"])),
            "account_id",
        ]
    )
    is_accounts = set(coa.loc[coa["statement"] == "IS", "account_id"])

    total_oci = ZERO
    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]
        rate_open = get_fx_rate(fx_rates, currency, "CLOSING", opening_period)
        rate_close = get_fx_rate(fx_rates, currency, "CLOSING", closing_period)
        rate_avg = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)

        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)

        open_na_lc = sum((tb_open.get(acc, ZERO) for acc in bs_na_accounts), ZERO)
        ni_lc = -sum((tb_close.get(acc, ZERO) for acc in is_accounts), ZERO)

        entity_oci = open_na_lc * (rate_close - rate_open) + ni_lc * (rate_close - rate_avg)

        ev_subset = equity_events.loc[
            (equity_events["entity_id"] == entity_id)
            & (equity_events["event_date"] >= period_start)
            & (equity_events["event_date"] <= closing_period)
        ]
        for _, event in ev_subset.iterrows():
            amount_lc = to_decimal(event["amount"])
            spot_rate = get_fx_rate(fx_rates, event["currency"], "SPOT", event["event_date"])
            if event["event_type"] == "DIVIDEND":
                entity_oci -= amount_lc * (rate_close - spot_rate)
            elif event["event_type"] == "CAPITAL_CONTRIBUTION":
                entity_oci += amount_lc * (rate_close - spot_rate)
        total_oci += entity_oci

    return total_oci


def build_equity_rollforward(
    inputs: dict[str, pd.DataFrame],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    cons_is_values: dict[str, Decimal],
    eliminations_df: pd.DataFrame,
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> tuple[pd.DataFrame, dict[tuple[str, str], Decimal]]:
    """Build the FY2025 consolidated statement of changes in equity roll-forward."""
    entity_ids = inputs["entities"]["entity_id"].tolist()
    elims_close = sum_eliminations_by_line(eliminations_df, closing_period)

    combined_div_usd = sum(
        (
            translate_equity_events(
                inputs["equity_events"],
                inputs["fx_rates"],
                eid,
                period_start,
                closing_period,
            )["dividends_usd"]
            for eid in entity_ids
        ),
        ZERO,
    )
    # Dividends declared is negative in equity roll-forward; Cr elimination reduces outflow.
    cons_dividends = -combined_div_usd - elims_close.get("Dividends declared", ZERO)
    oci_usd = compute_translation_oci_usd(
        inputs, opening_period, closing_period, period_start
    )

    open_bs = cons_bs_summary[opening_period]
    sc_open = open_bs["Share capital"]
    re_open = open_bs["Retained earnings"]
    aoci_open = open_bs["Accumulated other comprehensive income"]
    ni = cons_is_values["Net income"]

    grid: dict[tuple[str, str], Decimal] = {
        ("Share capital", "Opening balance"): sc_open,
        ("Share capital", "Net income"): ZERO,
        ("Share capital", "Dividends declared"): ZERO,
        ("Share capital", "Other comprehensive income"): ZERO,
        ("Share capital", "Closing balance"): sc_open,
        ("Retained earnings", "Opening balance"): re_open,
        ("Retained earnings", "Net income"): ni,
        ("Retained earnings", "Dividends declared"): cons_dividends,
        ("Retained earnings", "Other comprehensive income"): ZERO,
        ("Retained earnings", "Closing balance"): re_open + ni + cons_dividends,
        ("Accumulated other comprehensive income", "Opening balance"): aoci_open,
        ("Accumulated other comprehensive income", "Net income"): ZERO,
        ("Accumulated other comprehensive income", "Dividends declared"): ZERO,
        ("Accumulated other comprehensive income", "Other comprehensive income"): oci_usd,
        ("Accumulated other comprehensive income", "Closing balance"): aoci_open + oci_usd,
    }

    for line_item in EQUITY_ROLLFORWARD_LINES:
        grid[("Total equity", line_item)] = (
            grid[("Share capital", line_item)]
            + grid[("Retained earnings", line_item)]
            + grid[("Accumulated other comprehensive income", line_item)]
        )

    rows = [
        {
            "component": component,
            "line_item": line_item,
            "amount_usd": grid[(component, line_item)],
        }
        for component in EQUITY_COMPONENTS
        for line_item in EQUITY_ROLLFORWARD_LINES
    ]
    return pd.DataFrame(rows), grid


def build_check_row(
    check: str, entity_id: str, expected: Decimal, actual: Decimal
) -> dict[str, Any]:
    """Create a single validation check record with exact difference and PASS/FAIL."""
    difference = actual - expected
    status = "PASS" if abs(difference) <= TOLERANCE else "FAIL"
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": expected,
        "actual": actual,
        "difference": difference,
        "status": status,
    }


def run_entity_checks(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> list[dict[str, Any]]:
    """Run Step 1 entity-level trial balance, translation, equity, and PPE checks."""
    entities = inputs["entities"]
    trial_balances = inputs["trial_balances"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]
    fx_rates = inputs["fx_rates"]
    ppe_rf = inputs["ppe_rollforward"]

    checks: list[dict[str, Any]] = []
    entity_rows = list(entities.iterrows())

    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_sum = sum(build_tb_lookup(trial_balances, entity_id, period_end).values(), ZERO)
            checks.append(
                build_check_row(f"trial_balance_zero_{period_end}", entity_id, ZERO, tb_sum)
            )

    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            lines = bs_summary[(entity_id, period_end)]
            checks.append(
                build_check_row(
                    f"balance_sheet_balances_{period_end}",
                    entity_id,
                    lines["Total assets"],
                    lines["Total liabilities and equity"],
                )
            )

    for _, entity in entity_rows:
        entity_id = entity["entity_id"]
        open_eq = get_opening_equity_usd(opening_equity, entity_id, opening_period)
        computed_cta = bs_summary[(entity_id, opening_period)][
            "Cumulative translation adjustment"
        ]
        checks.append(
            build_check_row(
                f"opening_cta_matches_prior_year_{opening_period}",
                entity_id,
                open_eq["CTA"],
                computed_cta,
            )
        )

    for _, entity in entity_rows:
        if entity["functional_currency"] == "USD":
            entity_id = entity["entity_id"]
            computed_cta = bs_summary[(entity_id, closing_period)][
                "Cumulative translation adjustment"
            ]
            checks.append(
                build_check_row(
                    f"usd_entity_cta_zero_{closing_period}", entity_id, ZERO, computed_cta
                )
            )

    for _, entity in entity_rows:
        entity_id = entity["entity_id"]
        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)
        event_totals = translate_equity_events(
            equity_events, fx_rates, entity_id, period_start, closing_period
        )
        checks.append(
            build_check_row(
                f"dividends_lc_match_tb_{closing_period}",
                entity_id,
                tb_close.get("3150", ZERO),
                event_totals["dividends_lc"],
            )
        )
        sc_change_lc = -(tb_close.get("3000", ZERO) - tb_open.get("3000", ZERO))
        checks.append(
            build_check_row(
                f"capital_contributions_lc_match_tb_{closing_period}",
                entity_id,
                sc_change_lc,
                event_totals["contributions_lc"],
            )
        )
        checks.append(
            build_check_row(
                f"opening_retained_earnings_lc_continuity_{closing_period}",
                entity_id,
                tb_open.get("3100", ZERO),
                tb_close.get("3100", ZERO),
            )
        )

    for movement, period_end in (("OPENING", opening_period), ("CLOSING", closing_period)):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_ppe_net = tb_lookup.get("1500", ZERO) + tb_lookup.get("1510", ZERO)
            rf_subset = ppe_rf.loc[
                (ppe_rf["entity_id"] == entity_id) & (ppe_rf["movement"] == movement)
            ]
            rf_ppe_net = sum((to_decimal(v) for v in rf_subset["amount_lc"]), ZERO)
            checks.append(
                build_check_row(
                    f"ppe_net_lc_matches_subledger_{period_end}",
                    entity_id,
                    rf_ppe_net,
                    tb_ppe_net,
                )
            )

    return checks


def run_consolidation_checks(
    inputs: dict[str, pd.DataFrame],
    eliminations_df: pd.DataFrame,
    is_df: pd.DataFrame,
    cons_is_values: dict[str, Decimal],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    ic_residuals: dict[str, dict[str, Decimal]],
    eq_grid: dict[tuple[str, str], Decimal],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> list[dict[str, Any]]:
    """Run Step 2 elimination, consolidated balance sheet, IS, and equity checks."""
    checks: list[dict[str, Any]] = []
    group_id = "CONSOLIDATED"

    # 1. Every elimination entry nets to zero
    for (period_end, elimination), group in eliminations_df.groupby(
        ["period_end", "elimination"], sort=False
    ):
        entry_sum = sum(group["amount_usd"], ZERO)
        slug = elimination.lower().replace(" ", "_")
        checks.append(
            build_check_row(
                f"elimination_nets_to_zero_{slug}_{period_end}",
                group_id,
                ZERO,
                entry_sum,
            )
        )

    # 2. IC loan eliminations match data_intercompany_balances.csv
    ic_balances = inputs["ic_balances"]
    fx_rates = inputs["fx_rates"]
    for period_end in (opening_period, closing_period):
        bal_rows = ic_balances.loc[ic_balances["as_of"] == period_end]
        expected_loan = sum(
            (
                to_decimal(r["amount"])
                * get_fx_rate(fx_rates, r["denomination_currency"], "CLOSING", period_end)
                for _, r in bal_rows.iterrows()
            ),
            ZERO,
        )
        actual_loan = sum(
            eliminations_df.loc[
                (eliminations_df["period_end"] == period_end)
                & (eliminations_df["elimination"] == "Intercompany loan")
                & (eliminations_df["line_item"] == "Intercompany loan payable"),
                "amount_usd",
            ],
            ZERO,
        )
        checks.append(
            build_check_row(
                f"ic_loan_elim_matches_schedule_{period_end}",
                group_id,
                expected_loan,
                actual_loan,
            )
        )

    # 3. IC interest elimination matches data_intercompany_transactions.csv
    int_rows = inputs["ic_transactions"].loc[
        (inputs["ic_transactions"]["transaction_type"] == "INTEREST")
        & (inputs["ic_transactions"]["period_end"] == closing_period)
    ]
    expected_int = sum(
        (
            to_decimal(r["amount"])
            * get_fx_rate(
                fx_rates, r["denomination_currency"], "AVERAGE", closing_period, period_start
            )
            for _, r in int_rows.iterrows()
        ),
        ZERO,
    )
    actual_int = sum(
        eliminations_df.loc[
            (eliminations_df["period_end"] == closing_period)
            & (eliminations_df["elimination"] == "Intercompany interest")
            & (eliminations_df["line_item"] == "Interest income - intercompany"),
            "amount_usd",
        ],
        ZERO,
    )
    checks.append(
        build_check_row(
            f"ic_interest_elim_matches_schedule_{closing_period}",
            group_id,
            expected_int,
            actual_int,
        )
    )

    # 4. Eliminated IC balance-sheet lines are zero at both dates
    for period_end in (opening_period, closing_period):
        for line_item, residual in ic_residuals[period_end].items():
            slug = line_item.lower().replace(" ", "_")
            checks.append(
                build_check_row(
                    f"eliminated_bs_line_zero_{slug}_{period_end}",
                    group_id,
                    ZERO,
                    residual,
                )
            )

    # 5. Consolidated balance sheet balances at both dates
    for period_end in (opening_period, closing_period):
        bs_vals = cons_bs_summary[period_end]
        checks.append(
            build_check_row(
                f"consolidated_balance_sheet_balances_{period_end}",
                group_id,
                bs_vals["Total assets"],
                bs_vals["Total liabilities and equity"],
            )
        )

    # 6. Consolidated net income reconciles to combined entity NI less IC dividend elim
    combined_ni = sum(
        is_df.loc[is_df["line_item"] == "Net income", "amount_usd"], ZERO
    )
    ic_div_elim = sum(
        eliminations_df.loc[
            (eliminations_df["period_end"] == closing_period)
            & (eliminations_df["elimination"] == "Intercompany dividends")
            & (eliminations_df["line_item"] == "Dividend income - intercompany"),
            "amount_usd",
        ],
        ZERO,
    )
    checks.append(
        build_check_row(
            f"consolidated_net_income_reconciles_{closing_period}",
            group_id,
            combined_ni - ic_div_elim,
            cons_is_values["Net income"],
        )
    )

    # 7. External dividends in equity roll-forward match external dividend events
    ext_divs = inputs["equity_events"].loc[
        (inputs["equity_events"]["event_type"] == "DIVIDEND")
        & (inputs["equity_events"]["counterparty_entity_id"] == "")
        & (inputs["equity_events"]["event_date"] >= period_start)
        & (inputs["equity_events"]["event_date"] <= closing_period)
    ]
    expected_ext_div = -sum(
        (
            to_decimal(r["amount"])
            * get_fx_rate(fx_rates, r["currency"], "SPOT", r["event_date"])
            for _, r in ext_divs.iterrows()
        ),
        ZERO,
    )
    checks.append(
        build_check_row(
            f"consolidated_dividends_match_external_{closing_period}",
            group_id,
            expected_ext_div,
            eq_grid[("Retained earnings", "Dividends declared")],
        )
    )

    # 8. Each closing balance in equity roll-forward equals consolidated balance sheet
    close_bs = cons_bs_summary[closing_period]
    for component in EQUITY_COMPONENTS:
        slug = component.lower().replace(" ", "_")
        checks.append(
            build_check_row(
                f"equity_rollforward_closing_matches_bs_{slug}",
                group_id,
                close_bs[component],
                eq_grid[(component, "Closing balance")],
            )
        )

    return checks


def format_text_table(
    headers: list[str], rows: list[list[str]], right_align_cols: set[int]
) -> str:
    """Render a clean fixed-width ASCII table without optional third-party libraries."""
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            widths[idx] = max(widths[idx], len(cell))

    def render_row(cells: list[str]) -> str:
        """Format a single row with column-specific alignment."""
        parts = [
            cell.rjust(widths[idx]) if idx in right_align_cols else cell.ljust(widths[idx])
            for idx, cell in enumerate(cells)
        ]
        return " | ".join(parts)

    separator = "-+-".join("-" * width for width in widths)
    lines = [render_row(headers), separator]
    lines.extend(render_row(row) for row in rows)
    return "\\n".join(lines)


def print_statement_matrix(
    title: str,
    df: pd.DataFrame,
    line_order: list[str],
    entity_order: list[str],
) -> None:
    """Print an entity-level financial statement with entities as columns."""
    lookup = {
        (row["entity_id"], row["line_item"]): row["amount_usd"]
        for _, row in df.iterrows()
    }
    headers = ["Line item (USD)"] + entity_order
    rows = [
        [line_item]
        + [format_display_amount(lookup[(eid, line_item)]) for eid in entity_order]
        for line_item in line_order
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, set(range(1, len(headers)))))


def print_eliminations(eliminations_df: pd.DataFrame) -> None:
    """Print all consolidation elimination entries (debit positive, credit negative)."""
    title = "Consolidation Eliminations (USD; Debit Positive / Credit Negative)"
    headers = ["period_end", "elimination", "line_item", "amount_usd"]
    rows = [
        [
            str(row["period_end"]),
            str(row["elimination"]),
            str(row["line_item"]),
            format_display_amount(row["amount_usd"]),
        ]
        for _, row in eliminations_df.iterrows()
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {3}))


def print_consolidated_is(
    cons_is_df: pd.DataFrame, period_start: str, closing_period: str
) -> None:
    """Print the consolidated income statement table."""
    title = f"Consolidated Income Statement ({period_start} to {closing_period}) - USD"
    headers = ["Line item", "Amount (USD)"]
    rows = [
        [str(row["line_item"]), format_display_amount(row["amount_usd"])]
        for _, row in cons_is_df.iterrows()
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {1}))


def print_consolidated_bs(
    cons_bs_summary: dict[str, dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
) -> None:
    """Print comparative consolidated balance sheets for both year-end dates."""
    title = f"Consolidated Balance Sheet ({opening_period} and {closing_period}) - USD"
    headers = ["Line item", opening_period, closing_period]
    rows = [
        [
            line_item,
            format_display_amount(cons_bs_summary[opening_period][line_item]),
            format_display_amount(cons_bs_summary[closing_period][line_item]),
        ]
        for line_item in CONSOLIDATED_BS_LINE_ORDER
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {1, 2}))


def print_equity_rollforward(
    eq_grid: dict[tuple[str, str], Decimal], period_start: str, closing_period: str
) -> None:
    """Print the consolidated equity roll-forward table."""
    title = f"Consolidated Equity Roll-Forward ({period_start} to {closing_period}) - USD"
    headers = ["Line item"] + list(EQUITY_COMPONENTS)
    rows = [
        [line_item]
        + [
            format_display_amount(eq_grid[(component, line_item)])
            for component in EQUITY_COMPONENTS
        ]
        for line_item in EQUITY_ROLLFORWARD_LINES
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, set(range(1, len(headers)))))


def print_validation_checks(checks_df: pd.DataFrame) -> None:
    """Print the validation checks table and overall pass/fail summary."""
    title = "Validation Checks"
    headers = ["check", "entity_id", "expected", "actual", "difference", "status"]
    rows = [
        [
            str(row["check"]),
            str(row["entity_id"]),
            format_display_amount(row["expected"]),
            format_display_amount(row["actual"]),
            format_display_amount(row["difference"]),
            str(row["status"]),
        ]
        for _, row in checks_df.iterrows()
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {2, 3, 4}))
    n_pass = int(np.sum(checks_df["status"].to_numpy() == "PASS"))
    n_total = len(checks_df)
    print(f"\\nValidation summary: {n_pass}/{n_total} checks passed.")


def save_outputs(
    bs_df: pd.DataFrame,
    is_df: pd.DataFrame,
    eliminations_df: pd.DataFrame,
    cons_is_df: pd.DataFrame,
    cons_bs_df: pd.DataFrame,
    equity_rf_df: pd.DataFrame,
    checks_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write all Step 1 and Step 2 CSV files with plain numeric formatting (>= 2 decimals)."""
    output_dir.mkdir(parents=True, exist_ok=True)

    pd.DataFrame(
        {
            "entity_id": bs_df["entity_id"],
            "period_end": bs_df["period_end"],
            "line_item": bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in bs_df["amount_usd"]],
        }
    ).to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    pd.DataFrame(
        {
            "entity_id": is_df["entity_id"],
            "line_item": is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in is_df["amount_usd"]],
        }
    ).to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    pd.DataFrame(
        {
            "period_end": eliminations_df["period_end"],
            "elimination": eliminations_df["elimination"],
            "line_item": eliminations_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in eliminations_df["amount_usd"]],
        }
    ).to_csv(output_dir / "eliminations.csv", index=False)

    pd.DataFrame(
        {
            "line_item": cons_is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in cons_is_df["amount_usd"]],
        }
    ).to_csv(output_dir / "consolidated_income_statement.csv", index=False)

    pd.DataFrame(
        {
            "period_end": cons_bs_df["period_end"],
            "line_item": cons_bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in cons_bs_df["amount_usd"]],
        }
    ).to_csv(output_dir / "consolidated_balance_sheet.csv", index=False)

    pd.DataFrame(
        {
            "component": equity_rf_df["component"],
            "line_item": equity_rf_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in equity_rf_df["amount_usd"]],
        }
    ).to_csv(output_dir / "equity_rollforward.csv", index=False)

    pd.DataFrame(
        {
            "check": checks_df["check"],
            "entity_id": checks_df["entity_id"],
            "expected": [format_csv_amount(v) for v in checks_df["expected"]],
            "actual": [format_csv_amount(v) for v in checks_df["actual"]],
            "difference": [format_csv_amount(v) for v in checks_df["difference"]],
            "status": checks_df["status"],
        }
    ).to_csv(output_dir / "checks.csv", index=False)


def main(
    data_dir: Path = Path("data"),
    output_dir: Path = Path("output") / "turn2",
) -> None:
    """Execute Steps 1 & 2: translation, consolidation, checks, printing, and export."""
    inputs = load_inputs(data_dir)
    opening_period, closing_period, period_start = identify_periods(
        inputs["trial_balances"], inputs["fx_rates"]
    )
    entity_order = inputs["entities"]["entity_id"].tolist()

    bs_df, is_df, bs_summary = translate_all_entities(
        inputs, opening_period, closing_period, period_start
    )
    eliminations_df = build_eliminations(
        inputs, bs_summary, is_df, opening_period, closing_period, period_start
    )
    cons_is_df, cons_is_values = consolidate_income_statement(
        is_df, eliminations_df, closing_period
    )
    cons_bs_df, cons_bs_summary, ic_residuals = consolidate_balance_sheets(
        bs_summary, eliminations_df, entity_order, opening_period, closing_period
    )
    equity_rf_df, eq_grid = build_equity_rollforward(
        inputs,
        cons_bs_summary,
        cons_is_values,
        eliminations_df,
        opening_period,
        closing_period,
        period_start,
    )

    checks = run_entity_checks(
        inputs, bs_summary, opening_period, closing_period, period_start
    ) + run_consolidation_checks(
        inputs,
        eliminations_df,
        is_df,
        cons_is_values,
        cons_bs_summary,
        ic_residuals,
        eq_grid,
        opening_period,
        closing_period,
        period_start,
    )
    checks_df = pd.DataFrame(checks)

    is_line_order = (
        inputs["coa"]
        .loc[inputs["coa"]["statement"] == "IS"]
        .sort_values(by="account_id", key=lambda col: col.astype(int))["account_name"]
        .tolist()
        + ["Net income"]
    )

    for period_end in (opening_period, closing_period):
        period_bs = bs_df.loc[bs_df["period_end"] == period_end]
        print_statement_matrix(
            f"Translated Entity Balance Sheets ({period_end}, Post-Closing) - USD",
            period_bs,
            list(ENTITY_BS_LINE_ORDER),
            entity_order,
        )

    print_statement_matrix(
        f"Translated Entity Income Statements ({period_start} to {closing_period}) - USD",
        is_df,
        is_line_order,
        entity_order,
    )
    print_eliminations(eliminations_df)
    print_consolidated_is(cons_is_df, period_start, closing_period)
    print_consolidated_bs(cons_bs_summary, opening_period, closing_period)
    print_equity_rollforward(eq_grid, period_start, closing_period)
    print_validation_checks(checks_df)

    save_outputs(
        bs_df,
        is_df,
        eliminations_df,
        cons_is_df,
        cons_bs_df,
        equity_rf_df,
        checks_df,
        output_dir,
    )
    print(f"Saved output files to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
'''

Path("turn2.py").write_text(turn2_code, encoding="utf-8")

res = subprocess.run([sys.executable, "turn2.py"], capture_output=True, text=True)
print("RETURN CODE:", res.returncode)
print("STDERR:", res.stderr)
print(res.stdout)


```

```text
RETURN CODE: 0
STDERR: OpenBLAS WARNING - could not determine the L2 cache size on this system, assuming 256k


Translated Entity Balance Sheets (2024-12-31, Post-Closing) - USD
=================================================================
Line item (USD)                    |             US01 |           UK01 |           DE01 |           FR01 |           BR01 |           JP01
-----------------------------------+------------------+----------------+----------------+----------------+----------------+---------------
Cash and cash equivalents          |   180,000,000.00 |  50,000,000.00 |  31,200,000.00 |  18,720,000.00 |  14,400,000.00 |  38,400,000.00
Trade receivables                  |   150,000,000.00 |  43,750,000.00 |  46,800,000.00 |  31,200,000.00 |  25,600,000.00 |  35,200,000.00
Inventories                        |   120,000,000.00 |  35,000,000.00 |  52,000,000.00 |  26,000,000.00 |  22,400,000.00 |  25,600,000.00
Property plant and equipment - net |   550,000,000.00 | 150,000,000.00 | 176,800,000.00 |  93,600,000.00 |  83,200,000.00 |  89,600,000.00
Investment in subsidiaries         |   496,000,000.00 |           0.00 |           0.00 |           0.00 |           0.00 |           0.00
Intercompany loan receivable       |    50,000,000.00 |           0.00 |           0.00 |           0.00 |           0.00 |           0.00
Total assets                       | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00
Trade payables                     |   110,000,000.00 |  37,500,000.00 |  41,600,000.00 |  22,880,000.00 |  19,200,000.00 |  28,800,000.00
Income taxes payable               |    20,000,000.00 |   6,250,000.00 |   4,160,000.00 |   3,120,000.00 |   2,400,000.00 |   3,840,000.00
Long-term debt                     |   600,000,000.00 |           0.00 |  83,200,000.00 |           0.00 |           0.00 |  38,400,000.00
Intercompany loan payable          |             0.00 |           0.00 |           0.00 |           0.00 |  50,000,000.00 |           0.00
Total liabilities                  |   730,000,000.00 |  43,750,000.00 | 128,960,000.00 |  26,000,000.00 |  71,600,000.00 |  71,040,000.00
Share capital                      |   400,000,000.00 | 120,000,000.00 | 120,000,000.00 |  66,000,000.00 | 100,000,000.00 |  90,000,000.00
Retained earnings                  |   416,000,000.00 | 140,000,000.00 |  80,000,000.00 |  92,000,000.00 |  15,000,000.00 |  70,000,000.00
Cumulative translation adjustment  |             0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00
Total equity                       |   816,000,000.00 | 235,000,000.00 | 177,840,000.00 | 143,520,000.00 |  74,000,000.00 | 117,760,000.00
Total liabilities and equity       | 1,546,000,000.00 | 278,750,000.00 | 306,800,000.00 | 169,520,000.00 | 145,600,000.00 | 188,800,000.00

Translated Entity Balance Sheets (2025-12-31, Post-Closing) - USD
=================================================================
Line item (USD)                    |             US01 |           UK01 |           DE01 |           FR01 |           BR01 |           JP01
-----------------------------------+------------------+----------------+----------------+----------------+----------------+---------------
Cash and cash equivalents          |   201,440,000.00 |  50,250,000.00 |  31,737,600.00 |  36,540,000.00 |  25,255,737.30 |  40,475,500.00
Trade receivables                  |   162,000,000.00 |  50,920,000.00 |  56,840,000.00 |  37,120,000.00 |  28,125,000.00 |  37,700,000.00
Inventories                        |   128,000,000.00 |  40,200,000.00 |  63,800,000.00 |  27,840,000.00 |  24,218,750.00 |  27,300,000.00
Property plant and equipment - net |   560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 |  85,937,500.00 |  95,550,000.00
Investment in subsidiaries         |   506,200,000.00 |           0.00 |           0.00 |           0.00 |           0.00 |           0.00
Intercompany loan receivable       |    50,000,000.00 |           0.00 |           0.00 |           0.00 |           0.00 |           0.00
Total assets                       | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.30 | 201,025,500.00
Trade payables                     |   116,000,000.00 |  41,540,000.00 |  49,880,000.00 |  23,780,000.00 |  20,312,500.00 |  30,225,000.00
Income taxes payable               |    22,000,000.00 |   7,035,000.00 |   5,220,000.00 |   3,770,000.00 |   2,500,000.00 |   4,225,000.00
Long-term debt                     |   550,000,000.00 |           0.00 |  81,200,000.00 |           0.00 |           0.00 |  45,500,000.00
Intercompany loan payable          |             0.00 |           0.00 |           0.00 |           0.00 |  50,000,000.00 |           0.00
Total liabilities                  |   688,000,000.00 |  48,575,000.00 | 136,300,000.00 |  27,550,000.00 |  72,812,500.00 |  79,950,000.00
Share capital                      |   400,000,000.00 | 120,000,000.00 | 120,000,000.00 |  66,000,000.00 | 110,200,000.00 |  90,000,000.00
Retained earnings                  |   519,640,000.00 | 146,725,000.00 | 102,946,000.00 | 112,625,000.00 |  24,525,120.00 |  71,360,900.00
Cumulative translation adjustment  |             0.00 |  -6,430,000.00 |    -388,400.00 |   3,205,000.00 | -44,000,632.70 | -40,285,400.00
Total equity                       |   919,640,000.00 | 260,295,000.00 | 222,557,600.00 | 181,830,000.00 |  90,724,487.30 | 121,075,500.00
Total liabilities and equity       | 1,607,640,000.00 | 308,870,000.00 | 358,857,600.00 | 209,380,000.00 | 163,536,987.30 | 201,025,500.00

Translated Entity Income Statements (2025-01-01 to 2025-12-31) - USD
====================================================================
Line item (USD)                             |             US01 |            UK01 |            DE01 |            FR01 |            BR01 |            JP01
--------------------------------------------+------------------+-----------------+-----------------+-----------------+-----------------+----------------
Revenue - third parties                     | 1,200,000,000.00 |  416,000,000.00 |  462,000,000.00 |  286,000,000.00 |  262,144,000.00 |  268,000,000.00
Revenue - intercompany                      |   110,000,000.00 |            0.00 |            0.00 |            0.00 |            0.00 |            0.00
Cost of goods sold                          |  -780,000,000.00 | -260,000,000.00 | -319,000,000.00 | -192,500,000.00 | -183,500,800.00 | -180,900,000.00
Selling general and administrative expenses |  -260,000,000.00 |  -91,000,000.00 |  -82,500,000.00 |  -52,800,000.00 |  -49,152,000.00 |  -56,950,000.00
Depreciation expense                        |   -60,000,000.00 |  -19,500,000.00 |  -24,200,000.00 |  -13,200,000.00 |   -9,830,400.00 |  -12,060,000.00
Interest income - intercompany              |     4,000,000.00 |            0.00 |            0.00 |            0.00 |            0.00 |            0.00
Interest expense - external                 |   -30,000,000.00 |            0.00 |   -3,520,000.00 |            0.00 |            0.00 |     -603,000.00
Interest expense - intercompany             |             0.00 |            0.00 |            0.00 |            0.00 |   -4,000,000.00 |            0.00
Foreign exchange transaction gain (loss)    |             0.00 |            0.00 |            0.00 |            0.00 |   -1,228,800.00 |            0.00
Dividend income - intercompany              |    38,280,000.00 |            0.00 |            0.00 |            0.00 |            0.00 |            0.00
Income tax expense                          |   -38,640,000.00 |  -11,375,000.00 |   -9,834,000.00 |   -6,875,000.00 |   -4,906,880.00 |   -5,246,100.00
Net income                                  |   183,640,000.00 |   34,125,000.00 |   22,946,000.00 |   20,625,000.00 |    9,525,120.00 |   12,240,900.00

Consolidation Eliminations (USD; Debit Positive / Credit Negative)
==================================================================
period_end | elimination                 | line_item                       |      amount_usd
-----------+-----------------------------+---------------------------------+----------------
2024-12-31 | Intercompany loan           | Intercompany loan payable       |   50,000,000.00
2024-12-31 | Intercompany loan           | Intercompany loan receivable    |  -50,000,000.00
2024-12-31 | Investment in subsidiaries  | Share capital                   |  496,000,000.00
2024-12-31 | Investment in subsidiaries  | Investment in subsidiaries      | -496,000,000.00
2025-12-31 | Intercompany loan           | Intercompany loan payable       |   50,000,000.00
2025-12-31 | Intercompany loan           | Intercompany loan receivable    |  -50,000,000.00
2025-12-31 | Intercompany interest       | Interest income - intercompany  |    4,000,000.00
2025-12-31 | Intercompany interest       | Interest expense - intercompany |   -4,000,000.00
2025-12-31 | Intercompany sales of goods | Revenue - intercompany          |  110,000,000.00
2025-12-31 | Intercompany sales of goods | Cost of goods sold              | -110,000,000.00
2025-12-31 | Intercompany dividends      | Dividend income - intercompany  |   38,280,000.00
2025-12-31 | Intercompany dividends      | Dividends declared              |  -38,280,000.00
2025-12-31 | Investment in subsidiaries  | Share capital                   |  506,200,000.00
2025-12-31 | Investment in subsidiaries  | Investment in subsidiaries      | -506,200,000.00

Consolidated Income Statement (2025-01-01 to 2025-12-31) - USD
==============================================================
Line item                                   |      Amount (USD)
--------------------------------------------+------------------
Revenue                                     |  2,894,144,000.00
Cost of goods sold                          | -1,805,900,800.00
Selling general and administrative expenses |   -592,402,000.00
Depreciation expense                        |   -138,790,400.00
Interest expense                            |    -34,123,000.00
Foreign exchange transaction gain (loss)    |     -1,228,800.00
Income tax expense                          |    -76,876,980.00
Net income                                  |    244,822,020.00

Consolidated Balance Sheet (2024-12-31 and 2025-12-31) - USD
============================================================
Line item                              |       2024-12-31 |       2025-12-31
---------------------------------------+------------------+-----------------
Cash and cash equivalents              |   332,720,000.00 |   385,698,837.30
Trade receivables                      |   332,550,000.00 |   372,705,000.00
Inventories                            |   281,000,000.00 |   311,358,750.00
Property plant and equipment - net     | 1,143,200,000.00 | 1,223,347,500.00
Total assets                           | 2,089,470,000.00 | 2,293,110,087.30
Trade payables                         |   259,980,000.00 |   281,737,500.00
Income taxes payable                   |    39,770,000.00 |    44,750,000.00
Long-term debt                         |   721,600,000.00 |   676,700,000.00
Total liabilities                      | 1,021,350,000.00 | 1,003,187,500.00
Share capital                          |   400,000,000.00 |   400,000,000.00
Retained earnings                      |   813,000,000.00 |   977,822,020.00
Accumulated other comprehensive income |  -144,880,000.00 |   -87,899,432.70
Total equity                           | 1,068,120,000.00 | 1,289,922,587.30
Total liabilities and equity           | 2,089,470,000.00 | 2,293,110,087.30

Consolidated Equity Roll-Forward (2025-01-01 to 2025-12-31) - USD
=================================================================
Line item                  |  Share capital | Retained earnings | Accumulated other comprehensive income |     Total equity
---------------------------+----------------+-------------------+----------------------------------------+-----------------
Opening balance            | 400,000,000.00 |    813,000,000.00 |                        -144,880,000.00 | 1,068,120,000.00
Net income                 |           0.00 |    244,822,020.00 |                                   0.00 |   244,822,020.00
Dividends declared         |           0.00 |    -80,000,000.00 |                                   0.00 |   -80,000,000.00
Other comprehensive income |           0.00 |              0.00 |                          56,980,567.30 |    56,980,567.30
Closing balance            | 400,000,000.00 |    977,822,020.00 |                         -87,899,432.70 | 1,289,922,587.30

Validation Checks
=================
check                                                                        | entity_id    |          expected |            actual | difference | status
-----------------------------------------------------------------------------+--------------+-------------------+-------------------+------------+-------
trial_balance_zero_2024-12-31                                                | US01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                                                | UK01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                                                | DE01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                                                | FR01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                                                | BR01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                                                | JP01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | US01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | UK01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | DE01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | FR01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | BR01         |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                                                | JP01         |              0.00 |              0.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | US01         |  1,546,000,000.00 |  1,546,000,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | UK01         |    278,750,000.00 |    278,750,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | DE01         |    306,800,000.00 |    306,800,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | FR01         |    169,520,000.00 |    169,520,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | BR01         |    145,600,000.00 |    145,600,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                                            | JP01         |    188,800,000.00 |    188,800,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | US01         |  1,607,640,000.00 |  1,607,640,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | UK01         |    308,870,000.00 |    308,870,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | DE01         |    358,857,600.00 |    358,857,600.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | FR01         |    209,380,000.00 |    209,380,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | BR01         |    163,536,987.30 |    163,536,987.30 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                                            | JP01         |    201,025,500.00 |    201,025,500.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | US01         |              0.00 |              0.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | UK01         |    -25,000,000.00 |    -25,000,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | DE01         |    -22,160,000.00 |    -22,160,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | FR01         |    -14,480,000.00 |    -14,480,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | BR01         |    -41,000,000.00 |    -41,000,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31                                    | JP01         |    -42,240,000.00 |    -42,240,000.00 |       0.00 | PASS  
usd_entity_cta_zero_2025-12-31                                               | US01         |              0.00 |              0.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | US01         |     80,000,000.00 |     80,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | US01         |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | US01         |   -416,000,000.00 |   -416,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | UK01         |     20,000,000.00 |     20,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | UK01         |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | UK01         |   -108,000,000.00 |   -108,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | DE01         |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | DE01         |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | DE01         |    -71,000,000.00 |    -71,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | FR01         |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | FR01         |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | FR01         |    -78,000,000.00 |    -78,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | BR01         |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | BR01         |     60,000,000.00 |     60,000,000.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | BR01         |    -62,500,000.00 |    -62,500,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                                             | JP01         |  1,600,000,000.00 |  1,600,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31                                 | JP01         |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31                           | JP01         | -8,400,000,000.00 | -8,400,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | US01         |    550,000,000.00 |    550,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | UK01         |    120,000,000.00 |    120,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | DE01         |    170,000,000.00 |    170,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | FR01         |     90,000,000.00 |     90,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | BR01         |    520,000,000.00 |    520,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31                                      | JP01         | 14,000,000,000.00 | 14,000,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | US01         |    560,000,000.00 |    560,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | UK01         |    125,000,000.00 |    125,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | DE01         |    178,000,000.00 |    178,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | FR01         |     93,000,000.00 |     93,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | BR01         |    550,000,000.00 |    550,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31                                      | JP01         | 14,700,000,000.00 | 14,700,000,000.00 |       0.00 | PASS  
elimination_nets_to_zero_intercompany_loan_2024-12-31                        | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_investment_in_subsidiaries_2024-12-31               | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_intercompany_loan_2025-12-31                        | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_intercompany_interest_2025-12-31                    | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_intercompany_sales_of_goods_2025-12-31              | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_intercompany_dividends_2025-12-31                   | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
elimination_nets_to_zero_investment_in_subsidiaries_2025-12-31               | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
ic_loan_elim_matches_schedule_2024-12-31                                     | CONSOLIDATED |     50,000,000.00 |     50,000,000.00 |       0.00 | PASS  
ic_loan_elim_matches_schedule_2025-12-31                                     | CONSOLIDATED |     50,000,000.00 |     50,000,000.00 |       0.00 | PASS  
ic_interest_elim_matches_schedule_2025-12-31                                 | CONSOLIDATED |      4,000,000.00 |      4,000,000.00 |       0.00 | PASS  
eliminated_bs_line_zero_investment_in_subsidiaries_2024-12-31                | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
eliminated_bs_line_zero_intercompany_loan_receivable_2024-12-31              | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
eliminated_bs_line_zero_intercompany_loan_payable_2024-12-31                 | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
eliminated_bs_line_zero_investment_in_subsidiaries_2025-12-31                | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
eliminated_bs_line_zero_intercompany_loan_receivable_2025-12-31              | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
eliminated_bs_line_zero_intercompany_loan_payable_2025-12-31                 | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
consolidated_balance_sheet_balances_2024-12-31                               | CONSOLIDATED |  2,089,470,000.00 |  2,089,470,000.00 |       0.00 | PASS  
consolidated_balance_sheet_balances_2025-12-31                               | CONSOLIDATED |  2,293,110,087.30 |  2,293,110,087.30 |       0.00 | PASS  
consolidated_net_income_reconciles_2025-12-31                                | CONSOLIDATED |    244,822,020.00 |    244,822,020.00 |       0.00 | PASS  
consolidated_dividends_match_external_2025-12-31                             | CONSOLIDATED |    -80,000,000.00 |    -80,000,000.00 |       0.00 | PASS  
equity_rollforward_closing_matches_bs_share_capital                          | CONSOLIDATED |    400,000,000.00 |    400,000,000.00 |       0.00 | PASS  
equity_rollforward_closing_matches_bs_retained_earnings                      | CONSOLIDATED |    977,822,020.00 |    977,822,020.00 |       0.00 | PASS  
equity_rollforward_closing_matches_bs_accumulated_other_comprehensive_income | CONSOLIDATED |    -87,899,432.70 |    -87,899,432.70 |       0.00 | PASS  
equity_rollforward_closing_matches_bs_total_equity                           | CONSOLIDATED |  1,289,922,587.30 |  1,289,922,587.30 |       0.00 | PASS  

Validation summary: 85/85 checks passed.
Saved output files to: /home/bard/output/turn2



```

```python
import ast
import re
from pathlib import Path
import pandas as pd

out_dir = Path("output/turn2")
expected_files = [
    "entity_balance_sheet_usd.csv",
    "entity_income_statement_usd.csv",
    "eliminations.csv",
    "consolidated_income_statement.csv",
    "consolidated_balance_sheet.csv",
    "equity_rollforward.csv",
    "checks.csv",
]

print("Files in output/turn2:", sorted(p.name for p in out_dir.glob("*.csv")))
assert sorted(p.name for p in out_dir.glob("*.csv")) == sorted(expected_files)

dec_re = re.compile(r"^-?\d+\.\d{2,}$")

# 1. Inspect every new CSV file
for fn in ["eliminations.csv", "consolidated_income_statement.csv", "consolidated_balance_sheet.csv", "equity_rollforward.csv"]:
    print("\n" + "=" * 65)
    print("FILE:", fn)
    print((out_dir / fn).read_text(encoding="utf-8").strip())

# 2. Check schemas and formats
elims = pd.read_csv(out_dir / "eliminations.csv", dtype=str)
assert list(elims.columns) == ["period_end", "elimination", "line_item", "amount_usd"]
assert all(dec_re.match(v) for v in elims["amount_usd"])

cis = pd.read_csv(out_dir / "consolidated_income_statement.csv", dtype=str)
assert list(cis.columns) == ["line_item", "amount_usd"]
assert list(cis["line_item"]) == [
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
]
assert all(dec_re.match(v) for v in cis["amount_usd"])

cbs = pd.read_csv(out_dir / "consolidated_balance_sheet.csv", dtype=str)
assert list(cbs.columns) == ["period_end", "line_item", "amount_usd"]
expected_cbs_lines = [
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
]
for pe in ["2024-12-31", "2025-12-31"]:
    assert list(cbs.loc[cbs["period_end"] == pe, "line_item"]) == expected_cbs_lines
assert all(dec_re.match(v) for v in cbs["amount_usd"])

eqrf = pd.read_csv(out_dir / "equity_rollforward.csv", dtype=str)
assert list(eqrf.columns) == ["component", "line_item", "amount_usd"]
expected_comps = [
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
]
expected_eq_lines = [
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
]
assert list(eqrf["component"].unique()) == expected_comps
for comp in expected_comps:
    assert list(eqrf.loc[eqrf["component"] == comp, "line_item"]) == expected_eq_lines
assert all(dec_re.match(v) for v in eqrf["amount_usd"])

chk = pd.read_csv(out_dir / "checks.csv", dtype=str)
assert list(chk.columns) == ["check", "entity_id", "expected", "actual", "difference", "status"]
assert (chk["status"] == "PASS").all()
for col in ["expected", "actual", "difference"]:
    assert all(dec_re.match(v) for v in chk[col])

# 3. Verify step 1 outputs in turn2 match turn1 byte-for-byte
for fn in ["entity_balance_sheet_usd.csv", "entity_income_statement_usd.csv"]:
    t1 = (Path("output/turn1") / fn).read_text(encoding="utf-8")
    t2 = (out_dir / fn).read_text(encoding="utf-8")
    assert t1 == t2, f"Mismatch in {fn}"

# 4. AST audit of turn2.py
src = Path("turn2.py").read_text(encoding="utf-8")
tree = ast.parse(src)
classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
missing_docs = [f.name for f in funcs if not ast.get_docstring(f)]
imports = [
    alias.name
    for n in ast.walk(tree)
    if isinstance(n, (ast.Import, ast.ImportFrom))
    for alias in (n.names if isinstance(n, ast.Import) else [ast.alias(name=n.module or "")])
]
assert not classes, f"Found classes: {classes}"
assert not missing_docs, f"Missing docstrings: {missing_docs}"
assert "turn1" not in src
assert "to_markdown" not in src
print("\nALL AUDITS PASSED!")
print("Imports:", sorted(set(imports)))
print("Functions:", len(funcs), "| Classes:", len(classes), "| Checks passed:", len(chk))


```

```text
Files in output/turn2: ['checks.csv', 'consolidated_balance_sheet.csv', 'consolidated_income_statement.csv', 'eliminations.csv', 'entity_balance_sheet_usd.csv', 'entity_income_statement_usd.csv', 'equity_rollforward.csv']

=================================================================
FILE: eliminations.csv
period_end,elimination,line_item,amount_usd
2024-12-31,Intercompany loan,Intercompany loan payable,50000000.00
2024-12-31,Intercompany loan,Intercompany loan receivable,-50000000.00
2024-12-31,Investment in subsidiaries,Share capital,496000000.00
2024-12-31,Investment in subsidiaries,Investment in subsidiaries,-496000000.00
2025-12-31,Intercompany loan,Intercompany loan payable,50000000.00
2025-12-31,Intercompany loan,Intercompany loan receivable,-50000000.00
2025-12-31,Intercompany interest,Interest income - intercompany,4000000.00
2025-12-31,Intercompany interest,Interest expense - intercompany,-4000000.00
2025-12-31,Intercompany sales of goods,Revenue - intercompany,110000000.00
2025-12-31,Intercompany sales of goods,Cost of goods sold,-110000000.00
2025-12-31,Intercompany dividends,Dividend income - intercompany,38280000.00
2025-12-31,Intercompany dividends,Dividends declared,-38280000.00
2025-12-31,Investment in subsidiaries,Share capital,506200000.00
2025-12-31,Investment in subsidiaries,Investment in subsidiaries,-506200000.00

=================================================================
FILE: consolidated_income_statement.csv
line_item,amount_usd
Revenue,2894144000.00
Cost of goods sold,-1805900800.00
Selling general and administrative expenses,-592402000.00
Depreciation expense,-138790400.00
Interest expense,-34123000.00
Foreign exchange transaction gain (loss),-1228800.00
Income tax expense,-76876980.00
Net income,244822020.00

=================================================================
FILE: consolidated_balance_sheet.csv
period_end,line_item,amount_usd
2024-12-31,Cash and cash equivalents,332720000.00
2024-12-31,Trade receivables,332550000.00
2024-12-31,Inventories,281000000.00
2024-12-31,Property plant and equipment - net,1143200000.00
2024-12-31,Total assets,2089470000.00
2024-12-31,Trade payables,259980000.00
2024-12-31,Income taxes payable,39770000.00
2024-12-31,Long-term debt,721600000.00
2024-12-31,Total liabilities,1021350000.00
2024-12-31,Share capital,400000000.00
2024-12-31,Retained earnings,813000000.00
2024-12-31,Accumulated other comprehensive income,-144880000.00
2024-12-31,Total equity,1068120000.00
2024-12-31,Total liabilities and equity,2089470000.00
2025-12-31,Cash and cash equivalents,385698837.3046875
2025-12-31,Trade receivables,372705000.00
2025-12-31,Inventories,311358750.00
2025-12-31,Property plant and equipment - net,1223347500.00
2025-12-31,Total assets,2293110087.3046875
2025-12-31,Trade payables,281737500.00
2025-12-31,Income taxes payable,44750000.00
2025-12-31,Long-term debt,676700000.00
2025-12-31,Total liabilities,1003187500.00
2025-12-31,Share capital,400000000.00
2025-12-31,Retained earnings,977822020.00
2025-12-31,Accumulated other comprehensive income,-87899432.6953125
2025-12-31,Total equity,1289922587.3046875
2025-12-31,Total liabilities and equity,2293110087.3046875

=================================================================
FILE: equity_rollforward.csv
component,line_item,amount_usd
Share capital,Opening balance,400000000.00
Share capital,Net income,0.00
Share capital,Dividends declared,0.00
Share capital,Other comprehensive income,0.00
Share capital,Closing balance,400000000.00
Retained earnings,Opening balance,813000000.00
Retained earnings,Net income,244822020.00
Retained earnings,Dividends declared,-80000000.00
Retained earnings,Other comprehensive income,0.00
Retained earnings,Closing balance,977822020.00
Accumulated other comprehensive income,Opening balance,-144880000.00
Accumulated other comprehensive income,Net income,0.00
Accumulated other comprehensive income,Dividends declared,0.00
Accumulated other comprehensive income,Other comprehensive income,56980567.3046875
Accumulated other comprehensive income,Closing balance,-87899432.6953125
Total equity,Opening balance,1068120000.00
Total equity,Net income,244822020.00
Total equity,Dividends declared,-80000000.00
Total equity,Other comprehensive income,56980567.3046875
Total equity,Closing balance,1289922587.3046875

ALL AUDITS PASSED!
Imports: ['__future__', 'decimal', 'numpy', 'pandas', 'pathlib', 'typing']
Functions: 33 | Classes: 0 | Checks passed: 85


```

Consolidation under US GAAP (ASC 810) reconciles with **85/85 validation checks passing (0.00 difference across every entity trial balance, elimination entry, consolidated balance sheet, and equity roll-forward)**. Meridian Table Foods generated **$2,894,144,000.00** in FY2025 consolidated revenue and **$244,822,020.00** in consolidated net income, closing 2025-12-31 with **$2,293,110,087.30** in total assets and **$1,289,922,587.30** in total equity.

### `turn2.py`

Save this complete standalone file in the project root alongside `data/` and run `python turn2.py`.

---

### Verified Consolidation Results (USD)

#### Eliminations (Debit Positive / Credit Negative)

| period_end | elimination | line_item | amount_usd |
| --- | --- | --- | --- |
| 2024-12-31 | Intercompany loan | Intercompany loan payable | 50,000,000.00 |
| 2024-12-31 | Intercompany loan | Intercompany loan receivable | -50,000,000.00 |
| 2024-12-31 | Investment in subsidiaries | Share capital | 496,000,000.00 |
| 2024-12-31 | Investment in subsidiaries | Investment in subsidiaries | -496,000,000.00 |
| 2025-12-31 | Intercompany loan | Intercompany loan payable | 50,000,000.00 |
| 2025-12-31 | Intercompany loan | Intercompany loan receivable | -50,000,000.00 |
| 2025-12-31 | Intercompany interest | Interest income - intercompany | 4,000,000.00 |
| 2025-12-31 | Intercompany interest | Interest expense - intercompany | -4,000,000.00 |
| 2025-12-31 | Intercompany sales of goods | Revenue - intercompany | 110,000,000.00 |
| 2025-12-31 | Intercompany sales of goods | Cost of goods sold | -110,000,000.00 |
| 2025-12-31 | Intercompany dividends | Dividend income - intercompany | 38,280,000.00 |
| 2025-12-31 | Intercompany dividends | Dividends declared | -38,280,000.00 |
| 2025-12-31 | Investment in subsidiaries | Share capital | 506,200,000.00 |
| 2025-12-31 | Investment in subsidiaries | Investment in subsidiaries | -506,200,000.00 |

#### Consolidated Income Statement (FY2025)

| Line item | Amount (USD) |
| --- | --- |
| Revenue | 2,894,144,000.00 |
| Cost of goods sold | -1,805,900,800.00 |
| Selling general and administrative expenses | -592,402,000.00 |
| Depreciation expense | -138,790,400.00 |
| Interest expense | -34,123,000.00 |
| Foreign exchange transaction gain (loss) | -1,228,800.00 |
| Income tax expense | -76,876,980.00 |
| **Net income** | **244,822,020.00** |

#### Consolidated Balance Sheet (2024-12-31 and 2025-12-31)

| Line item | 2024-12-31 | 2025-12-31 |
| --- | --- | --- |
| Cash and cash equivalents | 332,720,000.00 | 385,698,837.30 |
| Trade receivables | 332,550,000.00 | 372,705,000.00 |
| Inventories | 281,000,000.00 | 311,358,750.00 |
| Property plant and equipment - net | 1,143,200,000.00 | 1,223,347,500.00 |
| **Total assets** | **2,089,470,000.00** | **2,293,110,087.30** |
| Trade payables | 259,980,000.00 | 281,737,500.00 |
| Income taxes payable | 39,770,000.00 | 44,750,000.00 |
| Long-term debt | 721,600,000.00 | 676,700,000.00 |
| **Total liabilities** | **1,021,350,000.00** | **1,003,187,500.00** |
| Share capital | 400,000,000.00 | 400,000,000.00 |
| Retained earnings | 813,000,000.00 | 977,822,020.00 |
| Accumulated other comprehensive income | -144,880,000.00 | -87,899,432.70 |
| **Total equity** | **1,068,120,000.00** | **1,289,922,587.30** |
| **Total liabilities and equity** | **2,089,470,000.00** | **2,293,110,087.30** |

#### Consolidated Equity Roll-Forward (FY2025)

| Line item | Share capital | Retained earnings | Accumulated other comprehensive income | Total equity |
| --- | --- | --- | --- | --- |
| Opening balance | 400,000,000.00 | 813,000,000.00 | -144,880,000.00 | 1,068,120,000.00 |
| Net income | 0.00 | 244,822,020.00 | 0.00 | 244,822,020.00 |
| Dividends declared | 0.00 | -80,000,000.00 | 0.00 | -80,000,000.00 |
| Other comprehensive income | 0.00 | 0.00 | 56,980,567.30 | 56,980,567.30 |
| **Closing balance** | **400,000,000.00** | **977,822,020.00** | **-87,899,432.70** | **1,289,922,587.30** |

### Key Implementation Notes & Output Files

* **Non-tautological checks:** Every elimination computes its debit and credit sides from independent counterparty sources (and cross-checks against `data_intercompany_balances.csv` and `data_intercompany_transactions.csv`), and FY2025 OCI (`56,980,567.3046875`) is computed independently from ASC 830-30 rate differentials before tying `Closing balance` back to the consolidated balance sheet.
* **FX transaction loss retained:** BR01's `-1,228,800.00` remeasurement loss on the USD intercompany loan stays in consolidated net income per ASC 830-20 because the loan is not of a long-term-investment nature.
* **Files written to `output/turn2/`:** `entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv`, `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv`, `equity_rollforward.csv`, and `checks.csv` (all 85 checks `PASS`).