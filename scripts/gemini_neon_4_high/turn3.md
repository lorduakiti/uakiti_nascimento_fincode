```python
from decimal import Decimal
from pathlib import Path
import pandas as pd
import turn2

data_dir = Path("data")
inputs = turn2.load_inputs(data_dir)
opening_period, closing_period, period_start = turn2.identify_periods(
    inputs["trial_balances"], inputs["fx_rates"]
)
entity_order = inputs["entities"]["entity_id"].tolist()

bs_df, is_df, bs_summary = turn2.translate_all_entities(
    inputs, opening_period, closing_period, period_start
)
eliminations_df = turn2.build_eliminations(
    inputs, bs_summary, is_df, opening_period, closing_period, period_start
)
cons_is_df, cons_is_values = turn2.consolidate_income_statement(
    is_df, eliminations_df, closing_period
)
cons_bs_df, cons_bs_summary, ic_residuals = turn2.consolidate_balance_sheets(
    bs_summary, eliminations_df, entity_order, opening_period, closing_period
)

# Let's check each entity's LC cash flow statement!
# Remember conventions:
# In TB: debits positive, credits negative.
# So for an asset (1000, 1100, 1200, 1500, 1600, 1700): ending - opening > 0 is an increase in asset (cash outflow = -(end - open)).
# For a liability (2000, 2100, 2500, 2700): ending - opening < 0 is an increase in liability (credit balance gets more negative), so -(end - open) > 0 is cash inflow!
# Wait: for ANY balance sheet account in debit+/credit- convention:
# Cash flow impact of change in a BS account (other than cash) is -(ending_lc - opening_lc) = opening_lc - ending_lc!
# Let's double check:
# Asset increases from +100 to +120: -(120 - 100) = -20 (cash outflow). Correct!
# Liability increases from -100 to -120: -(-120 - (-100)) = +20 (cash inflow). Correct!
# Accum dep increases (credit) from -60 to -75: -(-75 - (-60)) = +15 (depreciation add-back). Correct!

tb = inputs["trial_balances"]
fx = inputs["fx_rates"]
events = inputs["equity_events"]
ppe_rf = inputs["ppe_rollforward"]
coa = inputs["coa"]

is_accs = set(coa.loc[coa["statement"] == "IS", "account_id"])

print("=== ENTITY-BY-ENTITY LOCAL CURRENCY CASH FLOW VERIFICATION ===")
entity_cf_usd = []

for _, ent in inputs["entities"].iterrows():
    eid = ent["entity_id"]
    curr = ent["functional_currency"]
    r24 = turn2.get_fx_rate(fx, curr, "CLOSING", opening_period)
    r25 = turn2.get_fx_rate(fx, curr, "CLOSING", closing_period)
    ravg = turn2.get_fx_rate(fx, curr, "AVERAGE", closing_period, period_start)

    tb24 = turn2.build_tb_lookup(tb, eid, opening_period)
    tb25 = turn2.build_tb_lookup(tb, eid, closing_period)

    ni_lc = -sum((tb25.get(a, Decimal("0")) for a in is_accs), Decimal("0"))
    dep_lc = tb25.get("6100", Decimal("0")) # debit positive = expense
    fx_loss_lc = tb25.get("7200", Decimal("0")) # debit positive = FX loss on USD IC loan!
    # WAIT A SECOND! Look at BR01's account 7200 (FX loss on USD intercompany loan)!
    # Let's check account 2700 change in BR01!
    d_ar_lc = -(tb25.get("1100", Decimal("0")) - tb24.get("1100", Decimal("0")))
    d_inv_lc = -(tb25.get("1200", Decimal("0")) - tb24.get("1200", Decimal("0")))
    d_ap_lc = -(tb25.get("2000", Decimal("0")) - tb24.get("2000", Decimal("0")))
    d_tax_lc = -(tb25.get("2100", Decimal("0")) - tb24.get("2100", Decimal("0")))
    d_ic_loan_pay_lc = -(tb25.get("2700", Decimal("0")) - tb24.get("2700", Decimal("0")))
    # Notice: for BR01, 2700 went from -312,500,000 BRL to -320,000,000 BRL -> change is -7,500,000 BRL (credit),
    # which is 100% the unrealized FX remeasurement loss (account 7200 = +7,500,000 BRL debit)!
    # It was NOT cash borrowing! It is a non-cash unrealized FX transaction loss!

    # Capex from PPE rollforward:
    capex_lc = -sum(
        (turn2.to_decimal(v) for v in ppe_rf.loc[(ppe_rf["entity_id"] == eid) & (ppe_rf["movement"] == "ADDITIONS"), "amount_lc"]),
        Decimal("0")
    )
    # Investment in subsidiaries (US01):
    d_inv_subs_lc = -(tb25.get("1600", Decimal("0")) - tb24.get("1600", Decimal("0")))
    # IC loan receivable (US01):
    d_ic_loan_rec_lc = -(tb25.get("1700", Decimal("0")) - tb24.get("1700", Decimal("0")))
    # Long-term debt (external):
    d_ltd_lc = -(tb25.get("2500", Decimal("0")) - tb24.get("2500", Decimal("0")))
    # Equity events:
    ev_tot = turn2.translate_equity_events(events, fx, eid, period_start, closing_period)
    div_lc = -ev_tot["dividends_lc"]
    cap_contrib_lc = ev_tot["contributions_lc"]

    cfo_lc = ni_lc + dep_lc + fx_loss_lc + d_ar_lc + d_inv_lc + d_ap_lc + d_tax_lc
    cfi_lc = capex_lc + d_inv_subs_lc + d_ic_loan_rec_lc
    cff_lc = d_ltd_lc + div_lc + cap_contrib_lc
    # Check if d_ic_loan_pay_lc == fx_loss_lc
    assert d_ic_loan_pay_lc == fx_loss_lc, f"{eid}: d_ic_loan_pay_lc={d_ic_loan_pay_lc} != fx_loss_lc={fx_loss_lc}"

    cash_change_lc = tb25.get("1000", Decimal("0")) - tb24.get("1000", Decimal("0"))
    net_cf_lc = cfo_lc + cfi_lc + cff_lc
    print(f"{eid} ({curr}):")
    print(f"  NI={ni_lc:,.2f}, Dep={dep_lc:,.2f}, NonCashFX={fx_loss_lc:,.2f}, WC={d_ar_lc+d_inv_lc+d_ap_lc+d_tax_lc:,.2f} -> CFO={cfo_lc:,.2f}")
    print(f"  CapEx={capex_lc:,.2f}, InvSubs={d_inv_subs_lc:,.2f} -> CFI={cfi_lc:,.2f}")
    print(f"  LTD={d_ltd_lc:,.2f}, Div={div_lc:,.2f}, CapContrib={cap_contrib_lc:,.2f} -> CFF={cff_lc:,.2f}")
    print(f"  Sum CF={net_cf_lc:,.2f}, Actual Cash Change={cash_change_lc:,.2f}, Diff={net_cf_lc - cash_change_lc}")


```

```text
=== ENTITY-BY-ENTITY LOCAL CURRENCY CASH FLOW VERIFICATION ===
US01 (USD):
  NI=183,640,000.00, Dep=60,000,000.00, NonCashFX=0.00, WC=-12,000,000.00 -> CFO=231,640,000.00
  CapEx=-70,000,000.00, InvSubs=-10,200,000.00 -> CFI=-80,200,000.00
  LTD=-50,000,000.00, Div=-80,000,000.00, CapContrib=0.00 -> CFF=-130,000,000.00
  Sum CF=21,440,000.00, Actual Cash Change=21,440,000.00, Diff=0.0
UK01 (GBP):
  NI=26,250,000.00, Dep=15,000,000.00, NonCashFX=0.00, WC=-3,750,000.00 -> CFO=37,500,000.00
  CapEx=-20,000,000.00, InvSubs=0.00 -> CFI=-20,000,000.00
  LTD=0.00, Div=-20,000,000.00, CapContrib=0.00 -> CFF=-20,000,000.00
  Sum CF=-2,500,000.00, Actual Cash Change=-2,500,000.00, Diff=0.0
DE01 (EUR):
  NI=20,860,000.00, Dep=22,000,000.00, NonCashFX=0.00, WC=-5,500,000.00 -> CFO=37,360,000.00
  CapEx=-30,000,000.00, InvSubs=0.00 -> CFI=-30,000,000.00
  LTD=-10,000,000.00, Div=0.00, CapContrib=0.00 -> CFF=-10,000,000.00
  Sum CF=-2,640,000.00, Actual Cash Change=-2,640,000.00, Diff=0.0
FR01 (EUR):
  NI=18,750,000.00, Dep=12,000,000.00, NonCashFX=0.00, WC=-2,250,000.00 -> CFO=28,500,000.00
  CapEx=-15,000,000.00, InvSubs=0.00 -> CFI=-15,000,000.00
  LTD=0.00, Div=0.00, CapContrib=0.00 -> CFF=0.00
  Sum CF=13,500,000.00, Actual Cash Change=13,500,000.00, Diff=0.0
BR01 (BRL):
  NI=58,136,718.75, Dep=60,000,000.00, NonCashFX=7,500,000.00, WC=-24,000,000.00 -> CFO=101,636,718.75
  CapEx=-90,000,000.00, InvSubs=0.00 -> CFI=-90,000,000.00
  LTD=0.00, Div=0.00, CapContrib=60,000,000.00 -> CFF=60,000,000.00
  Sum CF=71,636,718.75, Actual Cash Change=71,636,718.75, Diff=0.00
JP01 (JPY):
  NI=1,827,000,000.00, Dep=1,800,000,000.00, NonCashFX=0.00, WC=-300,000,000.00 -> CFO=3,327,000,000.00
  CapEx=-2,500,000,000.00, InvSubs=0.00 -> CFI=-2,500,000,000.00
  LTD=1,000,000,000.00, Div=-1,600,000,000.00, CapContrib=0.00 -> CFF=-600,000,000.00
  Sum CF=227,000,000.00, Actual Cash Change=227,000,000.00, Diff=0.0


```

```python
from decimal import Decimal
from pathlib import Path
import pandas as pd
import turn2

data_dir = Path("data")
inputs = turn2.load_inputs(data_dir)
opening_period, closing_period, period_start = turn2.identify_periods(
    inputs["trial_balances"], inputs["fx_rates"]
)
entity_order = inputs["entities"]["entity_id"].tolist()

bs_df, is_df, bs_summary = turn2.translate_all_entities(
    inputs, opening_period, closing_period, period_start
)
eliminations_df = turn2.build_eliminations(
    inputs, bs_summary, is_df, opening_period, closing_period, period_start
)
cons_is_df, cons_is_values = turn2.consolidate_income_statement(
    is_df, eliminations_df, closing_period
)
cons_bs_df, cons_bs_summary, ic_residuals = turn2.consolidate_balance_sheets(
    bs_summary, eliminations_df, entity_order, opening_period, closing_period
)

tb = inputs["trial_balances"]
fx = inputs["fx_rates"]
events = inputs["equity_events"]
ppe_rf = inputs["ppe_rollforward"]
coa = inputs["coa"]
is_accs = set(coa.loc[coa["statement"] == "IS", "account_id"])

# Compute every cash flow item in USD per entity using ASC 830-230 rates:
# - Operating cash flows, CapEx, Debt borrowings/repayments -> 2025 AVERAGE rate
#   (prompt turn 1: "Revenue, expenses and all cash flows other than dividends and capital contributions occur evenly through 2025, so the 2025 average rate is the appropriate weighted-average rate for them.")
# - Dividends and capital contributions -> SPOT rate on event date

totals = {
    "ni_entity_usd": Decimal("0"),
    "dep_usd": Decimal("0"),
    "fx_loss_usd": Decimal("0"),
    "d_ar_usd": Decimal("0"),
    "d_inv_usd": Decimal("0"),
    "d_ap_usd": Decimal("0"),
    "d_tax_usd": Decimal("0"),
    "capex_usd": Decimal("0"),
    "inv_subs_usd": Decimal("0"),
    "debt_borrowings_usd": Decimal("0"),
    "debt_repayments_usd": Decimal("0"),
    "debt_net_usd": Decimal("0"),
    "div_ext_usd": Decimal("0"),
    "div_ic_usd": Decimal("0"),
    "cap_contrib_ic_usd": Decimal("0"),
    "fx_effect_cash_usd": Decimal("0"),
}

print("=== PER-ENTITY USD CASH FLOW & FX EFFECT ON CASH ===")
for _, ent in inputs["entities"].iterrows():
    eid = ent["entity_id"]
    curr = ent["functional_currency"]
    r24 = turn2.get_fx_rate(fx, curr, "CLOSING", opening_period)
    r25 = turn2.get_fx_rate(fx, curr, "CLOSING", closing_period)
    ravg = turn2.get_fx_rate(fx, curr, "AVERAGE", closing_period, period_start)

    tb24 = turn2.build_tb_lookup(tb, eid, opening_period)
    tb25 = turn2.build_tb_lookup(tb, eid, closing_period)

    cash24_lc = tb24.get("1000", Decimal("0"))
    cash25_lc = tb25.get("1000", Decimal("0"))
    cash24_usd = cash24_lc * r24
    cash25_usd = cash25_lc * r25

    ni_lc = -sum((tb25.get(a, Decimal("0")) for a in is_accs), Decimal("0"))
    dep_lc = tb25.get("6100", Decimal("0"))
    fx_loss_lc = tb25.get("7200", Decimal("0"))
    d_ar_lc = -(tb25.get("1100", Decimal("0")) - tb24.get("1100", Decimal("0")))
    d_inv_lc = -(tb25.get("1200", Decimal("0")) - tb24.get("1200", Decimal("0")))
    d_ap_lc = -(tb25.get("2000", Decimal("0")) - tb24.get("2000", Decimal("0")))
    d_tax_lc = -(tb25.get("2100", Decimal("0")) - tb24.get("2100", Decimal("0")))

    capex_lc = -sum(
        (turn2.to_decimal(v) for v in ppe_rf.loc[(ppe_rf["entity_id"] == eid) & (ppe_rf["movement"] == "ADDITIONS"), "amount_lc"]),
        Decimal("0")
    )
    inv_subs_lc = -(tb25.get("1600", Decimal("0")) - tb24.get("1600", Decimal("0")))
    d_ltd_lc = -(tb25.get("2500", Decimal("0")) - tb24.get("2500", Decimal("0")))

    # Events: separate external vs IC and track exact spot rates
    ev_sub = events.loc[
        (events["entity_id"] == eid)
        & (events["event_date"] >= period_start)
        & (events["event_date"] <= closing_period)
    ]
    div_ext_usd = Decimal("0")
    div_ic_usd = Decimal("0")
    cap_ic_usd = Decimal("0")
    fx_ev_cash = Decimal("0")
    spot_cf_lc = Decimal("0")

    for _, ev in ev_sub.iterrows():
        amt_lc = turn2.to_decimal(ev["amount"])
        rspot = turn2.get_fx_rate(fx, ev["currency"], "SPOT", ev["event_date"])
        amt_usd = amt_lc * rspot
        is_ic = ev["counterparty_entity_id"] != ""
        if ev["event_type"] == "DIVIDEND":
            # Cash outflow in LC = -amt_lc
            spot_cf_lc -= amt_lc
            fx_ev_cash += (-amt_lc) * (r25 - rspot)
            if is_ic:
                div_ic_usd -= amt_usd
            else:
                div_ext_usd -= amt_usd
        elif ev["event_type"] == "CAPITAL_CONTRIBUTION":
            # Cash inflow in LC = +amt_lc
            spot_cf_lc += amt_lc
            fx_ev_cash += amt_lc * (r25 - rspot)
            if is_ic:
                cap_ic_usd += amt_usd

    # Average-rate cash flows in LC
    cfo_lc = ni_lc + dep_lc + fx_loss_lc + d_ar_lc + d_inv_lc + d_ap_lc + d_tax_lc
    avg_cf_lc = cfo_lc + capex_lc + inv_subs_lc + d_ltd_lc

    # Check total LC cash change
    assert (avg_cf_lc + spot_cf_lc) == (cash25_lc - cash24_lc)

    # Entity FX effect on cash under ASC 830-230:
    # Opening cash * (r25 - r24) + avg-rate CFs * (r25 - ravg) + spot-rate CFs * (r25 - rspot)
    fx_open = cash24_lc * (r25 - r24)
    fx_avg = avg_cf_lc * (r25 - ravg)
    fx_entity = fx_open + fx_avg + fx_ev_cash

    # Check entity USD cash reconciliation:
    entity_net_cf_usd = avg_cf_lc * ravg + div_ext_usd + div_ic_usd + cap_ic_usd
    assert (cash24_usd + entity_net_cf_usd + fx_entity) == cash25_usd, (
        f"{eid}: {cash24_usd + entity_net_cf_usd + fx_entity} != {cash25_usd}"
    )

    print(f"{eid} ({curr}): OpenCash={cash24_usd:,.2f}, NetCF_USD={entity_net_cf_usd:,.2f}, FX_on_Cash={fx_entity:,.2f} (open={fx_open:,.2f}, avg={fx_avg:,.2f}, spot={fx_ev_cash:,.2f}), CloseCash={cash25_usd:,.2f}")
    if d_ltd_lc != 0:
        print(f"    LTD change LC={d_ltd_lc:,.2f}, USD at avg={d_ltd_lc * ravg:,.2f}")

    totals["ni_entity_usd"] += ni_lc * ravg
    totals["dep_usd"] += dep_lc * ravg
    totals["fx_loss_usd"] += fx_loss_lc * ravg
    totals["d_ar_usd"] += d_ar_lc * ravg
    totals["d_inv_usd"] += d_inv_lc * ravg
    totals["d_ap_usd"] += d_ap_lc * ravg
    totals["d_tax_usd"] += d_tax_lc * ravg
    totals["capex_usd"] += capex_lc * ravg
    totals["inv_subs_usd"] += inv_subs_lc * ravg
    totals["debt_net_usd"] += d_ltd_lc * ravg
    if d_ltd_lc > 0:
        totals["debt_borrowings_usd"] += d_ltd_lc * ravg
    elif d_ltd_lc < 0:
        totals["debt_repayments_usd"] += d_ltd_lc * ravg
    totals["div_ext_usd"] += div_ext_usd
    totals["div_ic_usd"] += div_ic_usd
    totals["cap_contrib_ic_usd"] += cap_ic_usd
    totals["fx_effect_cash_usd"] += fx_entity

print("\n=== CONSOLIDATED CASH FLOW SUMMARY ===")
# Check IC eliminations in CF:
# 1. US01 NI includes +38,280,000 IC div income; UK01+JP01 CFF has -38,280,000 IC div paid -> eliminate both!
# 2. US01 CFI has -10,200,000 investment in BR01; BR01 CFF has +10,200,000 cap contrib -> eliminate both!
print("Verify IC div income elim == -IC div paid:", totals["ni_entity_usd"] - cons_is_values["Net income"], "vs", -totals["div_ic_usd"])
print("Verify IC inv in subs == -IC cap contrib:", totals["inv_subs_usd"], "vs", -totals["cap_contrib_ic_usd"])

cfo_cons = (
    cons_is_values["Net income"]
    + totals["dep_usd"]
    + totals["fx_loss_usd"]
    + totals["d_ar_usd"]
    + totals["d_inv_usd"]
    + totals["d_ap_usd"]
    + totals["d_tax_usd"]
)
cfi_cons = totals["capex_usd"]
cff_cons = totals["debt_borrowings_usd"] + totals["debt_repayments_usd"] + totals["div_ext_usd"]
fx_cash = totals["fx_effect_cash_usd"]
net_change = cfo_cons + cfi_cons + cff_cons + fx_cash
open_cash = cons_bs_summary[opening_period]["Cash and cash equivalents"]
close_cash = cons_bs_summary[closing_period]["Cash and cash equivalents"]

print(f"\nOperating:")
print(f"  Net income:                          {cons_is_values['Net income']:>16,.2f}")
print(f"  Depreciation expense:                {totals['dep_usd']:>16,.2f}")
print(f"  Foreign exchange transaction loss:   {totals['fx_loss_usd']:>16,.2f}")
print(f"  Change in trade receivables:         {totals['d_ar_usd']:>16,.2f}")
print(f"  Change in inventories:               {totals['d_inv_usd']:>16,.2f}")
print(f"  Change in trade payables:            {totals['d_ap_usd']:>16,.2f}")
print(f"  Change in income taxes payable:      {totals['d_tax_usd']:>16,.2f}")
print(f"  Net cash from operating activities:  {cfo_cons:>16,.2f}")

print(f"\nInvesting:")
print(f"  Capital expenditures:                {totals['capex_usd']:>16,.2f}")
print(f"  Net cash used in investing activities:{cfi_cons:>15,.2f}")

print(f"\nFinancing:")
print(f"  Proceeds from long-term debt:        {totals['debt_borrowings_usd']:>16,.2f}")
print(f"  Repayments of long-term debt:        {totals['debt_repayments_usd']:>16,.2f}")
print(f"  Dividends paid to shareholders:      {totals['div_ext_usd']:>16,.2f}")
print(f"  Net cash from financing activities:  {cff_cons:>16,.2f}")

print(f"\nReconciliation:")
print(f"  Effect of FX on cash:                {fx_cash:>16,.2f} (exact: {fx_cash})")
print(f"  Net change in cash:                  {net_change:>16,.2f} (exact: {net_change})")
print(f"  Cash at beginning of year:           {open_cash:>16,.2f}")
print(f"  Cash at end of year (computed):      {open_cash + net_change:>16,.2f} (exact: {open_cash + net_change})")
print(f"  Cash at end of year (BS):            {close_cash:>16,.2f} (exact: {close_cash})")
print(f"  DIFFERENCE:                          {(open_cash + net_change) - close_cash}")


```

```text
=== PER-ENTITY USD CASH FLOW & FX EFFECT ON CASH ===
US01 (USD): OpenCash=180,000,000.00, NetCF_USD=21,440,000.00, FX_on_Cash=0.00 (open=0.00, avg=0.00, spot=0.00), CloseCash=201,440,000.00
    LTD change LC=-50,000,000.00, USD at avg=-50,000,000.00
UK01 (GBP): OpenCash=50,000,000.00, NetCF_USD=-4,650,000.00, FX_on_Cash=4,900,000.00 (open=3,600,000.00, avg=700,000.00, spot=600,000.00), CloseCash=50,250,000.00
DE01 (EUR): OpenCash=31,200,000.00, NetCF_USD=-2,904,000.00, FX_on_Cash=3,441,600.00 (open=3,600,000.00, avg=-158,400.00, spot=0.00), CloseCash=31,737,600.00
    LTD change LC=-10,000,000.00, USD at avg=-11,000,000.00
FR01 (EUR): OpenCash=18,720,000.00, NetCF_USD=14,850,000.00, FX_on_Cash=2,970,000.00 (open=2,160,000.00, avg=810,000.00, spot=0.00), CloseCash=36,540,000.00
BR01 (BRL): OpenCash=14,400,000.00, NetCF_USD=12,106,560.00, FX_on_Cash=-1,250,822.70 (open=-337,500.00, avg=-88,322.70, spot=-825,000.00), CloseCash=25,255,737.30
JP01 (JPY): OpenCash=38,400,000.00, NetCF_USD=1,360,900.00, FX_on_Cash=714,600.00 (open=600,000.00, avg=-365,400.00, spot=480,000.00), CloseCash=40,475,500.00
    LTD change LC=1,000,000,000.00, USD at avg=6,700,000.00

=== CONSOLIDATED CASH FLOW SUMMARY ===
Verify IC div income elim == -IC div paid: 38280000.0000000 vs 38280000.00000
Verify IC inv in subs == -IC cap contrib: -10200000.00000 vs -10200000.000

Operating:
  Net income:                            244,822,020.00
  Depreciation expense:                  138,790,400.00
  Foreign exchange transaction loss:       1,228,800.00
  Change in trade receivables:           -27,786,800.00
  Change in inventories:                 -18,797,600.00
  Change in trade payables:               11,593,400.00
  Change in income taxes payable:          3,648,840.00
  Net cash from operating activities:    353,499,060.00

Investing:
  Capital expenditures:                 -176,995,600.00
  Net cash used in investing activities:-176,995,600.00

Financing:
  Proceeds from long-term debt:            6,700,000.00
  Repayments of long-term debt:          -61,000,000.00
  Dividends paid to shareholders:        -80,000,000.00
  Net cash from financing activities:   -134,300,000.00

Reconciliation:
  Effect of FX on cash:                   10,775,377.30 (exact: 10775377.3046875)
  Net change in cash:                     52,978,837.30 (exact: 52978837.3046875)
  Cash at beginning of year:             332,720,000.00
  Cash at end of year (computed):        385,698,837.30 (exact: 385698837.3046875)
  Cash at end of year (BS):              385,698,837.30 (exact: 385698837.3046875)
  DIFFERENCE:                          0E-7


```

```python
from decimal import Decimal
from pathlib import Path
import pandas as pd
import turn2

data_dir = Path("data")
inputs = turn2.load_inputs(data_dir)
opening_period, closing_period, period_start = turn2.identify_periods(
    inputs["trial_balances"], inputs["fx_rates"]
)
entity_order = inputs["entities"]["entity_id"].tolist()

bs_df, is_df, bs_summary = turn2.translate_all_entities(
    inputs, opening_period, closing_period, period_start
)
eliminations_df = turn2.build_eliminations(
    inputs, bs_summary, is_df, opening_period, closing_period, period_start
)
cons_bs_df, cons_bs_summary, _ = turn2.consolidate_balance_sheets(
    bs_summary, eliminations_df, entity_order, opening_period, closing_period
)

ppe_rf = inputs["ppe_rollforward"]
fx = inputs["fx_rates"]

# For each entity:
# Gross cost:
#   Opening balance = GROSS OPENING * r_open
#   Additions = GROSS ADDITIONS * r_avg
#   Depreciation = 0
#   Closing balance = GROSS CLOSING * r_close
#   FX translation difference = Opening_LC*(r_close - r_open) + Additions_LC*(r_close - r_avg) + Disposals_LC*(r_close - r_avg)
#   Verify: Opening + Additions + Depreciation + FX == Closing!
#
# Accumulated depreciation (negative balances & negative depreciation):
#   Opening balance = ACCUM OPENING * r_open (negative)
#   Additions = 0
#   Depreciation = ACCUM DEPRECIATION * r_avg (negative)
#   Closing balance = ACCUM CLOSING * r_close (negative)
#   FX translation difference = Opening_LC*(r_close - r_open) + Dep_LC*(r_close - r_avg) + Disposals_LC*(r_close - r_avg)
#   Verify: Opening + Additions + Depreciation + FX == Closing!
#
# Net book value = Gross cost + Accumulated depreciation (for every line item!)

group_grid = {
    (comp, line): Decimal("0")
    for comp in ("Gross cost", "Accumulated depreciation", "Net book value")
    for line in ("Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance")
}

for _, ent in inputs["entities"].iterrows():
    eid = ent["entity_id"]
    curr = ent["functional_currency"]
    r_open = turn2.get_fx_rate(fx, curr, "CLOSING", opening_period)
    r_close = turn2.get_fx_rate(fx, curr, "CLOSING", closing_period)
    r_avg = turn2.get_fx_rate(fx, curr, "AVERAGE", closing_period, period_start)

    sub = ppe_rf.loc[ppe_rf["entity_id"] == eid]
    def get_lc(comp, mov):
        vals = sub.loc[(sub["component"] == comp) & (sub["movement"] == mov), "amount_lc"]
        return sum((turn2.to_decimal(v) for v in vals), Decimal("0"))

    g_open_lc = get_lc("GROSS", "OPENING")
    g_add_lc = get_lc("GROSS", "ADDITIONS")
    g_disp_lc = get_lc("GROSS", "DISPOSALS")
    g_close_lc = get_lc("GROSS", "CLOSING")
    assert g_open_lc + g_add_lc + g_disp_lc == g_close_lc

    a_open_lc = get_lc("ACCUMULATED_DEPRECIATION", "OPENING")
    a_dep_lc = get_lc("ACCUMULATED_DEPRECIATION", "DEPRECIATION")
    a_disp_lc = get_lc("ACCUMULATED_DEPRECIATION", "DISPOSALS")
    a_close_lc = get_lc("ACCUMULATED_DEPRECIATION", "CLOSING")
    assert a_open_lc + a_dep_lc + a_disp_lc == a_close_lc

    g_open = g_open_lc * r_open
    g_add = g_add_lc * r_avg
    g_dep = Decimal("0")
    g_fx = g_open_lc * (r_close - r_open) + (g_add_lc + g_disp_lc) * (r_close - r_avg)
    g_close = g_close_lc * r_close
    assert g_open + g_add + g_dep + g_fx == g_close

    a_open = a_open_lc * r_open
    a_add = Decimal("0")
    a_dep = a_dep_lc * r_avg
    a_fx = a_open_lc * (r_close - r_open) + (a_dep_lc + a_disp_lc) * (r_close - r_avg)
    a_close = a_close_lc * r_close
    assert a_open + a_add + a_dep + a_fx == a_close

    n_open = g_open + a_open
    n_add = g_add + a_add
    n_dep = g_dep + a_dep
    n_fx = g_fx + a_fx
    n_close = g_close + a_close
    assert n_open + n_add + n_dep + n_fx == n_close

    # Check against BS PPE net!
    bs_open_ppe = bs_summary[(eid, opening_period)]["Property plant and equipment - net"]
    bs_close_ppe = bs_summary[(eid, closing_period)]["Property plant and equipment - net"]
    assert n_open == bs_open_ppe
    assert n_close == bs_close_ppe

    print(f"\n=== {eid} ({curr}) ===")
    print(f"  Gross: Open={g_open:,.2f}, Add={g_add:,.2f}, Dep={g_dep:,.2f}, FX={g_fx:,.2f}, Close={g_close:,.2f}")
    print(f"  Accum: Open={a_open:,.2f}, Add={a_add:,.2f}, Dep={a_dep:,.2f}, FX={a_fx:,.2f}, Close={a_close:,.2f}")
    print(f"  NBV:   Open={n_open:,.2f}, Add={n_add:,.2f}, Dep={n_dep:,.2f}, FX={n_fx:,.2f}, Close={n_close:,.2f}")

    for comp, vals in [
        ("Gross cost", (g_open, g_add, g_dep, g_fx, g_close)),
        ("Accumulated depreciation", (a_open, a_add, a_dep, a_fx, a_close)),
        ("Net book value", (n_open, n_add, n_dep, n_fx, n_close)),
    ]:
        for line, val in zip(
            ("Opening balance", "Additions", "Depreciation", "Foreign exchange translation difference", "Closing balance"),
            vals,
        ):
            group_grid[(comp, line)] += val

print("\n=== GROUP ===")
for comp in ("Gross cost", "Accumulated depreciation", "Net book value"):
    o = group_grid[(comp, "Opening balance")]
    a = group_grid[(comp, "Additions")]
    d = group_grid[(comp, "Depreciation")]
    f = group_grid[(comp, "Foreign exchange translation difference")]
    c = group_grid[(comp, "Closing balance")]
    assert o + a + d + f == c
    print(f"  {comp:25s}: Open={o:>16,.2f}, Add={a:>14,.2f}, Dep={d:>15,.2f}, FX={f:>14,.2f}, Close={c:>16,.2f}")

assert group_grid[("Net book value", "Opening balance")] == cons_bs_summary[opening_period]["Property plant and equipment - net"]
assert group_grid[("Net book value", "Closing balance")] == cons_bs_summary[closing_period]["Property plant and equipment - net"]
print("\nGROUP NBV ties to Consolidated BS at both 2024-12-31 and 2025-12-31 with 0.00 difference!")


```

```text

=== US01 (USD) ===
  Gross: Open=900,000,000.00, Add=70,000,000.00, Dep=0.00, FX=0.00, Close=970,000,000.00
  Accum: Open=-350,000,000.00, Add=0.00, Dep=-60,000,000.00, FX=-0.00, Close=-410,000,000.00
  NBV:   Open=550,000,000.00, Add=70,000,000.00, Dep=-60,000,000.00, FX=0.00, Close=560,000,000.00

=== UK01 (GBP) ===
  Gross: Open=225,000,000.00, Add=26,000,000.00, Dep=0.00, FX=17,000,000.00, Close=268,000,000.00
  Accum: Open=-75,000,000.00, Add=0.00, Dep=-19,500,000.00, FX=-6,000,000.00, Close=-100,500,000.00
  NBV:   Open=150,000,000.00, Add=26,000,000.00, Dep=-19,500,000.00, FX=11,000,000.00, Close=167,500,000.00

=== DE01 (EUR) ===
  Gross: Open=270,400,000.00, Add=33,000,000.00, Dep=0.00, FX=33,000,000.00, Close=336,400,000.00
  Accum: Open=-93,600,000.00, Add=0.00, Dep=-24,200,000.00, FX=-12,120,000.00, Close=-129,920,000.00
  NBV:   Open=176,800,000.00, Add=33,000,000.00, Dep=-24,200,000.00, FX=20,880,000.00, Close=206,480,000.00

=== FR01 (EUR) ===
  Gross: Open=145,600,000.00, Add=16,500,000.00, Dep=0.00, FX=17,700,000.00, Close=179,800,000.00
  Accum: Open=-52,000,000.00, Add=0.00, Dep=-13,200,000.00, FX=-6,720,000.00, Close=-71,920,000.00
  NBV:   Open=93,600,000.00, Add=16,500,000.00, Dep=-13,200,000.00, FX=10,980,000.00, Close=107,880,000.00

=== BR01 (BRL) ===
  Gross: Open=112,000,000.00, Add=14,745,600.00, Dep=0.00, FX=-3,308,100.00, Close=123,437,500.00
  Accum: Open=-28,800,000.00, Add=0.00, Dep=-9,830,400.00, FX=1,130,400.00, Close=-37,500,000.00
  NBV:   Open=83,200,000.00, Add=14,745,600.00, Dep=-9,830,400.00, FX=-2,177,700.00, Close=85,937,500.00

=== JP01 (JPY) ===
  Gross: Open=140,800,000.00, Add=16,750,000.00, Dep=0.00, FX=1,700,000.00, Close=159,250,000.00
  Accum: Open=-51,200,000.00, Add=0.00, Dep=-12,060,000.00, FX=-440,000.00, Close=-63,700,000.00
  NBV:   Open=89,600,000.00, Add=16,750,000.00, Dep=-12,060,000.00, FX=1,260,000.00, Close=95,550,000.00

=== GROUP ===
  Gross cost               : Open=1,793,800,000.00, Add=176,995,600.00, Dep=           0.00, FX= 66,091,900.00, Close=2,036,887,500.00
  Accumulated depreciation : Open= -650,600,000.00, Add=          0.00, Dep=-138,790,400.00, FX=-24,149,600.00, Close= -813,540,000.00
  Net book value           : Open=1,143,200,000.00, Add=176,995,600.00, Dep=-138,790,400.00, FX= 41,942,300.00, Close=1,223,347,500.00

GROUP NBV ties to Consolidated BS at both 2024-12-31 and 2025-12-31 with 0.00 difference!


```

```python
from pathlib import Path
import subprocess
import sys

turn3_code = '''"""FY2025 Year-End Close & Consolidation - Steps 1, 2 & 3: Complete 3-Statement Model.

Step 1: Translates each Meridian Table Foods group entity's 2024-12-31 and
2025-12-31 trial balances into USD under ASC 830-30 (current-rate method).
Step 2: Consolidates the six translated entities under ASC 810, records all
intercompany eliminations, and builds consolidated financial statements and
the consolidated equity roll-forward.
Step 3: Builds the consolidated FY2025 statement of cash flows (indirect method,
ASC 230 and ASC 830-230) and the entity and group PPE roll-forward in USD.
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

PPE_COMPONENTS: tuple[str, ...] = (
    "Gross cost",
    "Accumulated depreciation",
    "Net book value",
)

PPE_ROLLFORWARD_LINES: tuple[str, ...] = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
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


def build_ppe_rollforward_usd(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> tuple[pd.DataFrame, dict[tuple[str, str, str], Decimal]]:
    """Build the FY2025 PPE roll-forward in USD for each entity and GROUP."""
    entities = inputs["entities"]
    ppe_rf = inputs["ppe_rollforward"]
    fx_rates = inputs["fx_rates"]

    grid: dict[tuple[str, str, str], Decimal] = {}
    group_totals: dict[tuple[str, str], Decimal] = {
        (comp, line): ZERO
        for comp in PPE_COMPONENTS
        for line in PPE_ROLLFORWARD_LINES
    }

    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]
        r_open = get_fx_rate(fx_rates, currency, "CLOSING", opening_period)
        r_close = get_fx_rate(fx_rates, currency, "CLOSING", closing_period)
        r_avg = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)

        sub = ppe_rf.loc[
            (ppe_rf["entity_id"] == entity_id)
            & (ppe_rf["period_start"] == period_start)
            & (ppe_rf["period_end"] == closing_period)
        ]

        def get_lc(component: str, movement: str) -> Decimal:
            """Extract one local-currency PPE roll-forward movement."""
            vals = sub.loc[
                (sub["component"] == component) & (sub["movement"] == movement),
                "amount_lc",
            ]
            return sum((to_decimal(v) for v in vals), ZERO)

        g_open_lc = get_lc("GROSS", "OPENING")
        g_add_lc = get_lc("GROSS", "ADDITIONS")
        g_disp_lc = get_lc("GROSS", "DISPOSALS")
        g_close_lc = get_lc("GROSS", "CLOSING")

        a_open_lc = get_lc("ACCUMULATED_DEPRECIATION", "OPENING")
        a_dep_lc = get_lc("ACCUMULATED_DEPRECIATION", "DEPRECIATION")
        a_disp_lc = get_lc("ACCUMULATED_DEPRECIATION", "DISPOSALS")
        a_close_lc = get_lc("ACCUMULATED_DEPRECIATION", "CLOSING")

        gross_vals = {
            "Opening balance": g_open_lc * r_open,
            "Additions": g_add_lc * r_avg,
            "Depreciation": ZERO,
            "Foreign exchange translation difference": (
                g_open_lc * (r_close - r_open) + (g_add_lc + g_disp_lc) * (r_close - r_avg)
            ),
            "Closing balance": g_close_lc * r_close,
        }
        accum_vals = {
            "Opening balance": a_open_lc * r_open,
            "Additions": ZERO,
            "Depreciation": a_dep_lc * r_avg,
            "Foreign exchange translation difference": (
                a_open_lc * (r_close - r_open) + (a_dep_lc + a_disp_lc) * (r_close - r_avg)
            ),
            "Closing balance": a_close_lc * r_close,
        }
        nbv_vals = {
            line: gross_vals[line] + accum_vals[line]
            for line in PPE_ROLLFORWARD_LINES
        }

        for comp, values in (
            ("Gross cost", gross_vals),
            ("Accumulated depreciation", accum_vals),
            ("Net book value", nbv_vals),
        ):
            for line in PPE_ROLLFORWARD_LINES:
                grid[(entity_id, comp, line)] = values[line]
                group_totals[(comp, line)] += values[line]

    for comp in PPE_COMPONENTS:
        for line in PPE_ROLLFORWARD_LINES:
            grid[("GROUP", comp, line)] = group_totals[(comp, line)]

    entity_ids_with_group = entities["entity_id"].tolist() + ["GROUP"]
    rows = [
        {
            "entity_id": eid,
            "component": comp,
            "line_item": line,
            "amount_usd": grid[(eid, comp, line)],
        }
        for eid in entity_ids_with_group
        for comp in PPE_COMPONENTS
        for line in PPE_ROLLFORWARD_LINES
    ]
    return pd.DataFrame(rows), grid


def compute_entity_cash_flows(
    inputs: dict[str, pd.DataFrame],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> list[dict[str, Any]]:
    """Compute per-entity local-currency and ASC 830-230 USD cash flows and FX effects."""
    entities = inputs["entities"]
    coa = inputs["coa"]
    trial_balances = inputs["trial_balances"]
    fx_rates = inputs["fx_rates"]
    equity_events = inputs["equity_events"]
    ppe_rf = inputs["ppe_rollforward"]
    is_accounts = set(coa.loc[coa["statement"] == "IS", "account_id"])

    entity_cfs: list[dict[str, Any]] = []
    for _, entity in entities.iterrows():
        entity_id = entity["entity_id"]
        currency = entity["functional_currency"]
        r_open = get_fx_rate(fx_rates, currency, "CLOSING", opening_period)
        r_close = get_fx_rate(fx_rates, currency, "CLOSING", closing_period)
        r_avg = get_fx_rate(fx_rates, currency, "AVERAGE", closing_period, period_start)

        tb_open = build_tb_lookup(trial_balances, entity_id, opening_period)
        tb_close = build_tb_lookup(trial_balances, entity_id, closing_period)

        cash_open_lc = tb_open.get("1000", ZERO)
        cash_close_lc = tb_close.get("1000", ZERO)

        ni_lc = -sum((tb_close.get(acc, ZERO) for acc in is_accounts), ZERO)
        dep_lc = tb_close.get("6100", ZERO)
        fx_loss_lc = tb_close.get("7200", ZERO)

        # In debit+/credit- convention, cash impact of a non-cash BS change is -(end - open).
        d_ar_lc = -(tb_close.get("1100", ZERO) - tb_open.get("1100", ZERO))
        d_inv_lc = -(tb_close.get("1200", ZERO) - tb_open.get("1200", ZERO))
        d_ap_lc = -(tb_close.get("2000", ZERO) - tb_open.get("2000", ZERO))
        d_tax_lc = -(tb_close.get("2100", ZERO) - tb_open.get("2100", ZERO))
        d_ic_loan_pay_lc = -(tb_close.get("2700", ZERO) - tb_open.get("2700", ZERO))

        capex_lc = -sum(
            (
                to_decimal(v)
                for v in ppe_rf.loc[
                    (ppe_rf["entity_id"] == entity_id)
                    & (ppe_rf["component"] == "GROSS")
                    & (ppe_rf["movement"] == "ADDITIONS"),
                    "amount_lc",
                ]
            ),
            ZERO,
        )
        d_inv_subs_lc = -(tb_close.get("1600", ZERO) - tb_open.get("1600", ZERO))
        d_ic_loan_rec_lc = -(tb_close.get("1700", ZERO) - tb_open.get("1700", ZERO))
        d_ltd_lc = -(tb_close.get("2500", ZERO) - tb_open.get("2500", ZERO))

        ev_subset = equity_events.loc[
            (equity_events["entity_id"] == entity_id)
            & (equity_events["event_date"] >= period_start)
            & (equity_events["event_date"] <= closing_period)
        ]
        div_ext_usd = ZERO
        div_ic_usd = ZERO
        cap_ext_usd = ZERO
        cap_ic_usd = ZERO
        spot_cf_lc = ZERO
        fx_spot_cash_usd = ZERO

        for _, event in ev_subset.iterrows():
            amount_lc = to_decimal(event["amount"])
            spot_rate = get_fx_rate(fx_rates, event["currency"], "SPOT", event["event_date"])
            amount_usd = amount_lc * spot_rate
            is_ic = event["counterparty_entity_id"] != ""
            if event["event_type"] == "DIVIDEND":
                spot_cf_lc -= amount_lc
                fx_spot_cash_usd += (-amount_lc) * (r_close - spot_rate)
                if is_ic:
                    div_ic_usd -= amount_usd
                else:
                    div_ext_usd -= amount_usd
            elif event["event_type"] == "CAPITAL_CONTRIBUTION":
                spot_cf_lc += amount_lc
                fx_spot_cash_usd += amount_lc * (r_close - spot_rate)
                if is_ic:
                    cap_ic_usd += amount_usd
                else:
                    cap_ext_usd += amount_usd

        cfo_lc = ni_lc + dep_lc + fx_loss_lc + d_ar_lc + d_inv_lc + d_ap_lc + d_tax_lc
        cfi_lc = capex_lc + d_inv_subs_lc + d_ic_loan_rec_lc
        avg_cf_lc = cfo_lc + cfi_lc + d_ltd_lc
        net_cf_lc = avg_cf_lc + spot_cf_lc

        fx_effect_cash_usd = (
            cash_open_lc * (r_close - r_open)
            + avg_cf_lc * (r_close - r_avg)
            + fx_spot_cash_usd
        )

        entity_cfs.append(
            {
                "entity_id": entity_id,
                "cash_open_lc": cash_open_lc,
                "cash_close_lc": cash_close_lc,
                "net_cf_lc": net_cf_lc,
                "unexplained_ic_loan_pay_lc": d_ic_loan_pay_lc - fx_loss_lc,
                "dep_usd": dep_lc * r_avg,
                "fx_loss_usd": fx_loss_lc * r_avg,
                "d_ar_usd": d_ar_lc * r_avg,
                "d_inv_usd": d_inv_lc * r_avg,
                "d_ap_usd": d_ap_lc * r_avg,
                "d_tax_usd": d_tax_lc * r_avg,
                "capex_usd": capex_lc * r_avg,
                "inv_subs_usd": d_inv_subs_lc * r_avg,
                "ic_loan_rec_usd": d_ic_loan_rec_lc * r_avg,
                "debt_borrowings_usd": d_ltd_lc * r_avg if d_ltd_lc > ZERO else ZERO,
                "debt_repayments_usd": d_ltd_lc * r_avg if d_ltd_lc < ZERO else ZERO,
                "div_ext_usd": div_ext_usd,
                "div_ic_usd": div_ic_usd,
                "cap_ext_usd": cap_ext_usd,
                "cap_ic_usd": cap_ic_usd,
                "fx_effect_cash_usd": fx_effect_cash_usd,
            }
        )

    return entity_cfs


def build_consolidated_cash_flow(
    entity_cfs: list[dict[str, Any]],
    cons_is_values: dict[str, Decimal],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
) -> tuple[pd.DataFrame, dict[str, Decimal]]:
    """Assemble the consolidated indirect-method cash flow statement under ASC 230."""
    def sum_field(field: str) -> Decimal:
        """Sum a translated cash-flow field across all entities."""
        return sum((row[field] for row in entity_cfs), ZERO)

    net_income = cons_is_values["Net income"]
    dep_addback = sum_field("dep_usd")
    fx_noncash_addback = sum_field("fx_loss_usd")
    d_ar = sum_field("d_ar_usd")
    d_inv = sum_field("d_inv_usd")
    d_ap = sum_field("d_ap_usd")
    d_tax = sum_field("d_tax_usd")
    cfo = (
        net_income
        + dep_addback
        + fx_noncash_addback
        + d_ar
        + d_inv
        + d_ap
        + d_tax
    )

    capex = sum_field("capex_usd")
    cfi = capex

    debt_borrowings = sum_field("debt_borrowings_usd")
    debt_repayments = sum_field("debt_repayments_usd")
    dividends_paid = sum_field("div_ext_usd")
    ext_contributions = sum_field("cap_ext_usd")
    cff = debt_borrowings + debt_repayments + dividends_paid + ext_contributions

    fx_effect = sum_field("fx_effect_cash_usd")
    net_change = cfo + cfi + cff + fx_effect
    cash_open = cons_bs_summary[opening_period]["Cash and cash equivalents"]
    cash_close = cash_open + net_change

    rows: list[dict[str, Any]] = [
        {"section": "Operating", "line_item": "Net income", "amount_usd": net_income},
        {
            "section": "Operating",
            "line_item": "Depreciation expense",
            "amount_usd": dep_addback,
        },
        {
            "section": "Operating",
            "line_item": "Non-cash foreign exchange transaction (gain) loss",
            "amount_usd": fx_noncash_addback,
        },
        {
            "section": "Operating",
            "line_item": "Change in trade receivables",
            "amount_usd": d_ar,
        },
        {
            "section": "Operating",
            "line_item": "Change in inventories",
            "amount_usd": d_inv,
        },
        {
            "section": "Operating",
            "line_item": "Change in trade payables",
            "amount_usd": d_ap,
        },
        {
            "section": "Operating",
            "line_item": "Change in income taxes payable",
            "amount_usd": d_tax,
        },
        {
            "section": "Operating",
            "line_item": "Net cash from operating activities",
            "amount_usd": cfo,
        },
        {"section": "Investing", "line_item": "Capital expenditures", "amount_usd": capex},
        {
            "section": "Investing",
            "line_item": "Net cash used in investing activities",
            "amount_usd": cfi,
        },
        {
            "section": "Financing",
            "line_item": "Proceeds from long-term debt",
            "amount_usd": debt_borrowings,
        },
        {
            "section": "Financing",
            "line_item": "Repayments of long-term debt",
            "amount_usd": debt_repayments,
        },
    ]
    if ext_contributions != ZERO:
        rows.append(
            {
                "section": "Financing",
                "line_item": "Proceeds from share issuance",
                "amount_usd": ext_contributions,
            }
        )
    rows.extend(
        [
            {
                "section": "Financing",
                "line_item": "Dividends paid to shareholders",
                "amount_usd": dividends_paid,
            },
            {
                "section": "Financing",
                "line_item": "Net cash from financing activities",
                "amount_usd": cff,
            },
            {
                "section": "Reconciliation",
                "line_item": "Effect of exchange rate changes on cash and cash equivalents",
                "amount_usd": fx_effect,
            },
            {
                "section": "Reconciliation",
                "line_item": "Net change in cash and cash equivalents",
                "amount_usd": net_change,
            },
            {
                "section": "Reconciliation",
                "line_item": "Cash and cash equivalents at beginning of year",
                "amount_usd": cash_open,
            },
            {
                "section": "Reconciliation",
                "line_item": "Cash and cash equivalents at end of year",
                "amount_usd": cash_close,
            },
        ]
    )

    summary = {
        "cfo": cfo,
        "cfi": cfi,
        "cff": cff,
        "fx_effect": fx_effect,
        "net_change": net_change,
        "cash_open": cash_open,
        "cash_close": cash_close,
        "capex": capex,
        "dep_addback": dep_addback,
    }
    return pd.DataFrame(rows), summary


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


def run_step3_checks(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    cons_is_values: dict[str, Decimal],
    cons_bs_summary: dict[str, dict[str, Decimal]],
    entity_cfs: list[dict[str, Any]],
    cf_summary: dict[str, Decimal],
    ppe_grid: dict[tuple[str, str, str], Decimal],
    opening_period: str,
    closing_period: str,
) -> list[dict[str, Any]]:
    """Run Step 3 cash-flow and PPE roll-forward reconciliation checks."""
    checks: list[dict[str, Any]] = []
    group_id = "CONSOLIDATED"
    entity_ids = inputs["entities"]["entity_id"].tolist()

    # 1. Per-entity LC cash flow reconciles to LC cash balance change and IC loan movement
    for row in entity_cfs:
        eid = row["entity_id"]
        actual_cash_change_lc = row["cash_close_lc"] - row["cash_open_lc"]
        checks.append(
            build_check_row(
                f"entity_lc_cash_flow_reconciles_{closing_period}",
                eid,
                actual_cash_change_lc,
                row["net_cf_lc"],
            )
        )
        checks.append(
            build_check_row(
                f"entity_ic_loan_noncash_fx_only_{closing_period}",
                eid,
                ZERO,
                row["unexplained_ic_loan_pay_lc"],
            )
        )

    # 2. Intercompany investing vs financing capital contribution nets to zero
    ic_inv_cash = sum((row["inv_subs_usd"] for row in entity_cfs), ZERO)
    ic_cap_cash = sum((row["cap_ic_usd"] for row in entity_cfs), ZERO)
    checks.append(
        build_check_row(
            f"ic_capital_contribution_cash_nets_zero_{closing_period}",
            group_id,
            ZERO,
            ic_inv_cash + ic_cap_cash,
        )
    )

    # 3. Operating + Investing + Financing + FX effect = Net change in cash
    components_sum = (
        cf_summary["cfo"]
        + cf_summary["cfi"]
        + cf_summary["cff"]
        + cf_summary["fx_effect"]
    )
    checks.append(
        build_check_row(
            f"cash_flow_sections_plus_fx_equal_net_change_{closing_period}",
            group_id,
            cf_summary["net_change"],
            components_sum,
        )
    )

    # 4. Beginning cash + net change = ending cash = consolidated BS cash
    bs_open_cash = cons_bs_summary[opening_period]["Cash and cash equivalents"]
    bs_close_cash = cons_bs_summary[closing_period]["Cash and cash equivalents"]
    checks.append(
        build_check_row(
            f"cash_flow_opening_equals_bs_cash_{opening_period}",
            group_id,
            bs_open_cash,
            cf_summary["cash_open"],
        )
    )
    checks.append(
        build_check_row(
            f"cash_flow_open_plus_change_equals_close_{closing_period}",
            group_id,
            cf_summary["cash_close"],
            cf_summary["cash_open"] + cf_summary["net_change"],
        )
    )
    checks.append(
        build_check_row(
            f"cash_flow_ending_equals_bs_cash_{closing_period}",
            group_id,
            bs_close_cash,
            cf_summary["cash_close"],
        )
    )

    # 5. Cross-statement ties: CapEx and Depreciation match PPE roll-forward and IS
    checks.append(
        build_check_row(
            f"cash_flow_capex_matches_ppe_additions_{closing_period}",
            group_id,
            -ppe_grid[("GROUP", "Gross cost", "Additions")],
            cf_summary["capex"],
        )
    )
    checks.append(
        build_check_row(
            f"cash_flow_depreciation_matches_ppe_rollforward_{closing_period}",
            group_id,
            -ppe_grid[("GROUP", "Accumulated depreciation", "Depreciation")],
            cf_summary["dep_addback"],
        )
    )
    checks.append(
        build_check_row(
            f"cash_flow_depreciation_matches_consolidated_is_{closing_period}",
            group_id,
            -cons_is_values["Depreciation expense"],
            cf_summary["dep_addback"],
        )
    )

    # 6. PPE sub-ledger disposals are zero
    ppe_rf = inputs["ppe_rollforward"]
    for eid in entity_ids:
        disp_sum = sum(
            (
                to_decimal(v)
                for v in ppe_rf.loc[
                    (ppe_rf["entity_id"] == eid) & (ppe_rf["movement"] == "DISPOSALS"),
                    "amount_lc",
                ]
            ),
            ZERO,
        )
        checks.append(
            build_check_row(f"ppe_disposals_zero_{closing_period}", eid, ZERO, disp_sum)
        )

    # 7. PPE roll-forward continuity and BS net PPE tie-outs for every entity and GROUP
    for eid in entity_ids + ["GROUP"]:
        for comp in PPE_COMPONENTS:
            slug = comp.lower().replace(" ", "_")
            rolled_close = (
                ppe_grid[(eid, comp, "Opening balance")]
                + ppe_grid[(eid, comp, "Additions")]
                + ppe_grid[(eid, comp, "Depreciation")]
                + ppe_grid[(eid, comp, "Foreign exchange translation difference")]
            )
            checks.append(
                build_check_row(
                    f"ppe_rollforward_continuity_{slug}",
                    eid,
                    ppe_grid[(eid, comp, "Closing balance")],
                    rolled_close,
                )
            )

        if eid == "GROUP":
            bs_open_ppe = cons_bs_summary[opening_period][
                "Property plant and equipment - net"
            ]
            bs_close_ppe = cons_bs_summary[closing_period][
                "Property plant and equipment - net"
            ]
        else:
            bs_open_ppe = bs_summary[(eid, opening_period)][
                "Property plant and equipment - net"
            ]
            bs_close_ppe = bs_summary[(eid, closing_period)][
                "Property plant and equipment - net"
            ]

        checks.append(
            build_check_row(
                f"ppe_opening_nbv_matches_bs_{opening_period}",
                eid,
                bs_open_ppe,
                ppe_grid[(eid, "Net book value", "Opening balance")],
            )
        )
        checks.append(
            build_check_row(
                f"ppe_closing_nbv_matches_bs_{closing_period}",
                eid,
                bs_close_ppe,
                ppe_grid[(eid, "Net book value", "Closing balance")],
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


def print_consolidated_cash_flow(
    cf_df: pd.DataFrame, period_start: str, closing_period: str
) -> None:
    """Print the consolidated statement of cash flows table."""
    title = f"Consolidated Statement of Cash Flows ({period_start} to {closing_period}) - USD"
    headers = ["Section", "Line item", "Amount (USD)"]
    rows = [
        [
            str(row["section"]),
            str(row["line_item"]),
            format_display_amount(row["amount_usd"]),
        ]
        for _, row in cf_df.iterrows()
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, {2}))


def print_ppe_rollforward_usd(
    ppe_grid: dict[tuple[str, str, str], Decimal],
    entity_order: list[str],
    period_start: str,
    closing_period: str,
) -> None:
    """Print the USD PPE roll-forward for every entity and GROUP."""
    title = f"Property, Plant and Equipment Roll-Forward ({period_start} to {closing_period}) - USD"
    headers = ["Entity", "Component"] + list(PPE_ROLLFORWARD_LINES)
    rows = [
        [eid, comp]
        + [
            format_display_amount(ppe_grid[(eid, comp, line)])
            for line in PPE_ROLLFORWARD_LINES
        ]
        for eid in entity_order + ["GROUP"]
        for comp in PPE_COMPONENTS
    ]
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, set(range(2, len(headers)))))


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
    cf_df: pd.DataFrame,
    ppe_usd_df: pd.DataFrame,
    checks_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write all Step 1, 2, and 3 CSV files with plain numeric formatting (>= 2 decimals)."""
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
            "section": cf_df["section"],
            "line_item": cf_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in cf_df["amount_usd"]],
        }
    ).to_csv(output_dir / "consolidated_cash_flow.csv", index=False)

    pd.DataFrame(
        {
            "entity_id": ppe_usd_df["entity_id"],
            "component": ppe_usd_df["component"],
            "line_item": ppe_usd_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in ppe_usd_df["amount_usd"]],
        }
    ).to_csv(output_dir / "ppe_rollforward_usd.csv", index=False)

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
    output_dir: Path = Path("output") / "turn3",
) -> None:
    """Execute Steps 1, 2 & 3: translation, consolidation, cash flow, PPE, and checks."""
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
    ppe_usd_df, ppe_grid = build_ppe_rollforward_usd(
        inputs, opening_period, closing_period, period_start
    )
    entity_cfs = compute_entity_cash_flows(
        inputs, opening_period, closing_period, period_start
    )
    cf_df, cf_summary = build_consolidated_cash_flow(
        entity_cfs, cons_is_values, cons_bs_summary, opening_period, closing_period
    )

    checks = (
        run_entity_checks(inputs, bs_summary, opening_period, closing_period, period_start)
        + run_consolidation_checks(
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
        + run_step3_checks(
            inputs,
            bs_summary,
            cons_is_values,
            cons_bs_summary,
            entity_cfs,
            cf_summary,
            ppe_grid,
            opening_period,
            closing_period,
        )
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
    print_consolidated_cash_flow(cf_df, period_start, closing_period)
    print_ppe_rollforward_usd(ppe_grid, entity_order, period_start, closing_period)
    print_validation_checks(checks_df)

    save_outputs(
        bs_df,
        is_df,
        eliminations_df,
        cons_is_df,
        cons_bs_df,
        equity_rf_df,
        cf_df,
        ppe_usd_df,
        checks_df,
        output_dir,
    )
    print(f"Saved output files to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
'''

Path("turn3.py").write_text(turn3_code, encoding="utf-8")

res = subprocess.run([sys.executable, "turn3.py"], capture_output=True, text=True)
print("RETURN CODE:", res.returncode)
print("STDERR:", res.stderr)
# Print the new tables and validation summary (last 200 lines)
out_lines = res.stdout.splitlines()
idx = next(i for i, l in enumerate(out_lines) if l.startswith("Consolidated Statement of Cash Flows"))
print("\n".join(out_lines[idx:]))


```

```text
RETURN CODE: 0
STDERR: OpenBLAS WARNING - could not determine the L2 cache size on this system, assuming 256k

Consolidated Statement of Cash Flows (2025-01-01 to 2025-12-31) - USD
=====================================================================
Section        | Line item                                                    |    Amount (USD)
---------------+--------------------------------------------------------------+----------------
Operating      | Net income                                                   |  244,822,020.00
Operating      | Depreciation expense                                         |  138,790,400.00
Operating      | Non-cash foreign exchange transaction (gain) loss            |    1,228,800.00
Operating      | Change in trade receivables                                  |  -27,786,800.00
Operating      | Change in inventories                                        |  -18,797,600.00
Operating      | Change in trade payables                                     |   11,593,400.00
Operating      | Change in income taxes payable                               |    3,648,840.00
Operating      | Net cash from operating activities                           |  353,499,060.00
Investing      | Capital expenditures                                         | -176,995,600.00
Investing      | Net cash used in investing activities                        | -176,995,600.00
Financing      | Proceeds from long-term debt                                 |    6,700,000.00
Financing      | Repayments of long-term debt                                 |  -61,000,000.00
Financing      | Dividends paid to shareholders                               |  -80,000,000.00
Financing      | Net cash from financing activities                           | -134,300,000.00
Reconciliation | Effect of exchange rate changes on cash and cash equivalents |   10,775,377.30
Reconciliation | Net change in cash and cash equivalents                      |   52,978,837.30
Reconciliation | Cash and cash equivalents at beginning of year               |  332,720,000.00
Reconciliation | Cash and cash equivalents at end of year                     |  385,698,837.30

Property, Plant and Equipment Roll-Forward (2025-01-01 to 2025-12-31) - USD
===========================================================================
Entity | Component                |  Opening balance |      Additions |    Depreciation | Foreign exchange translation difference |  Closing balance
-------+--------------------------+------------------+----------------+-----------------+-----------------------------------------+-----------------
US01   | Gross cost               |   900,000,000.00 |  70,000,000.00 |            0.00 |                                    0.00 |   970,000,000.00
US01   | Accumulated depreciation |  -350,000,000.00 |           0.00 |  -60,000,000.00 |                                    0.00 |  -410,000,000.00
US01   | Net book value           |   550,000,000.00 |  70,000,000.00 |  -60,000,000.00 |                                    0.00 |   560,000,000.00
UK01   | Gross cost               |   225,000,000.00 |  26,000,000.00 |            0.00 |                           17,000,000.00 |   268,000,000.00
UK01   | Accumulated depreciation |   -75,000,000.00 |           0.00 |  -19,500,000.00 |                           -6,000,000.00 |  -100,500,000.00
UK01   | Net book value           |   150,000,000.00 |  26,000,000.00 |  -19,500,000.00 |                           11,000,000.00 |   167,500,000.00
DE01   | Gross cost               |   270,400,000.00 |  33,000,000.00 |            0.00 |                           33,000,000.00 |   336,400,000.00
DE01   | Accumulated depreciation |   -93,600,000.00 |           0.00 |  -24,200,000.00 |                          -12,120,000.00 |  -129,920,000.00
DE01   | Net book value           |   176,800,000.00 |  33,000,000.00 |  -24,200,000.00 |                           20,880,000.00 |   206,480,000.00
FR01   | Gross cost               |   145,600,000.00 |  16,500,000.00 |            0.00 |                           17,700,000.00 |   179,800,000.00
FR01   | Accumulated depreciation |   -52,000,000.00 |           0.00 |  -13,200,000.00 |                           -6,720,000.00 |   -71,920,000.00
FR01   | Net book value           |    93,600,000.00 |  16,500,000.00 |  -13,200,000.00 |                           10,980,000.00 |   107,880,000.00
BR01   | Gross cost               |   112,000,000.00 |  14,745,600.00 |            0.00 |                           -3,308,100.00 |   123,437,500.00
BR01   | Accumulated depreciation |   -28,800,000.00 |           0.00 |   -9,830,400.00 |                            1,130,400.00 |   -37,500,000.00
BR01   | Net book value           |    83,200,000.00 |  14,745,600.00 |   -9,830,400.00 |                           -2,177,700.00 |    85,937,500.00
JP01   | Gross cost               |   140,800,000.00 |  16,750,000.00 |            0.00 |                            1,700,000.00 |   159,250,000.00
JP01   | Accumulated depreciation |   -51,200,000.00 |           0.00 |  -12,060,000.00 |                             -440,000.00 |   -63,700,000.00
JP01   | Net book value           |    89,600,000.00 |  16,750,000.00 |  -12,060,000.00 |                            1,260,000.00 |    95,550,000.00
GROUP  | Gross cost               | 1,793,800,000.00 | 176,995,600.00 |            0.00 |                           66,091,900.00 | 2,036,887,500.00
GROUP  | Accumulated depreciation |  -650,600,000.00 |           0.00 | -138,790,400.00 |                          -24,149,600.00 |  -813,540,000.00
GROUP  | Net book value           | 1,143,200,000.00 | 176,995,600.00 | -138,790,400.00 |                           41,942,300.00 | 1,223,347,500.00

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
entity_lc_cash_flow_reconciles_2025-12-31                                    | US01         |     21,440,000.00 |     21,440,000.00 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | US01         |              0.00 |              0.00 |       0.00 | PASS  
entity_lc_cash_flow_reconciles_2025-12-31                                    | UK01         |     -2,500,000.00 |     -2,500,000.00 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | UK01         |              0.00 |              0.00 |       0.00 | PASS  
entity_lc_cash_flow_reconciles_2025-12-31                                    | DE01         |     -2,640,000.00 |     -2,640,000.00 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | DE01         |              0.00 |              0.00 |       0.00 | PASS  
entity_lc_cash_flow_reconciles_2025-12-31                                    | FR01         |     13,500,000.00 |     13,500,000.00 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | FR01         |              0.00 |              0.00 |       0.00 | PASS  
entity_lc_cash_flow_reconciles_2025-12-31                                    | BR01         |     71,636,718.75 |     71,636,718.75 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | BR01         |              0.00 |              0.00 |       0.00 | PASS  
entity_lc_cash_flow_reconciles_2025-12-31                                    | JP01         |    227,000,000.00 |    227,000,000.00 |       0.00 | PASS  
entity_ic_loan_noncash_fx_only_2025-12-31                                    | JP01         |              0.00 |              0.00 |       0.00 | PASS  
ic_capital_contribution_cash_nets_zero_2025-12-31                            | CONSOLIDATED |              0.00 |              0.00 |       0.00 | PASS  
cash_flow_sections_plus_fx_equal_net_change_2025-12-31                       | CONSOLIDATED |     52,978,837.30 |     52,978,837.30 |       0.00 | PASS  
cash_flow_opening_equals_bs_cash_2024-12-31                                  | CONSOLIDATED |    332,720,000.00 |    332,720,000.00 |       0.00 | PASS  
cash_flow_open_plus_change_equals_close_2025-12-31                           | CONSOLIDATED |    385,698,837.30 |    385,698,837.30 |       0.00 | PASS  
cash_flow_ending_equals_bs_cash_2025-12-31                                   | CONSOLIDATED |    385,698,837.30 |    385,698,837.30 |       0.00 | PASS  
cash_flow_capex_matches_ppe_additions_2025-12-31                             | CONSOLIDATED |   -176,995,600.00 |   -176,995,600.00 |       0.00 | PASS  
cash_flow_depreciation_matches_ppe_rollforward_2025-12-31                    | CONSOLIDATED |    138,790,400.00 |    138,790,400.00 |       0.00 | PASS  
cash_flow_depreciation_matches_consolidated_is_2025-12-31                    | CONSOLIDATED |    138,790,400.00 |    138,790,400.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | US01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | UK01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | DE01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | FR01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | BR01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_disposals_zero_2025-12-31                                                | JP01         |              0.00 |              0.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | US01         |    970,000,000.00 |    970,000,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | US01         |   -410,000,000.00 |   -410,000,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | US01         |    560,000,000.00 |    560,000,000.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | US01         |    550,000,000.00 |    550,000,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | US01         |    560,000,000.00 |    560,000,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | UK01         |    268,000,000.00 |    268,000,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | UK01         |   -100,500,000.00 |   -100,500,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | UK01         |    167,500,000.00 |    167,500,000.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | UK01         |    150,000,000.00 |    150,000,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | UK01         |    167,500,000.00 |    167,500,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | DE01         |    336,400,000.00 |    336,400,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | DE01         |   -129,920,000.00 |   -129,920,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | DE01         |    206,480,000.00 |    206,480,000.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | DE01         |    176,800,000.00 |    176,800,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | DE01         |    206,480,000.00 |    206,480,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | FR01         |    179,800,000.00 |    179,800,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | FR01         |    -71,920,000.00 |    -71,920,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | FR01         |    107,880,000.00 |    107,880,000.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | FR01         |     93,600,000.00 |     93,600,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | FR01         |    107,880,000.00 |    107,880,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | BR01         |    123,437,500.00 |    123,437,500.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | BR01         |    -37,500,000.00 |    -37,500,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | BR01         |     85,937,500.00 |     85,937,500.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | BR01         |     83,200,000.00 |     83,200,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | BR01         |     85,937,500.00 |     85,937,500.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | JP01         |    159,250,000.00 |    159,250,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | JP01         |    -63,700,000.00 |    -63,700,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | JP01         |     95,550,000.00 |     95,550,000.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | JP01         |     89,600,000.00 |     89,600,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | JP01         |     95,550,000.00 |     95,550,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_gross_cost                                        | GROUP        |  2,036,887,500.00 |  2,036,887,500.00 |       0.00 | PASS  
ppe_rollforward_continuity_accumulated_depreciation                          | GROUP        |   -813,540,000.00 |   -813,540,000.00 |       0.00 | PASS  
ppe_rollforward_continuity_net_book_value                                    | GROUP        |  1,223,347,500.00 |  1,223,347,500.00 |       0.00 | PASS  
ppe_opening_nbv_matches_bs_2024-12-31                                        | GROUP        |  1,143,200,000.00 |  1,143,200,000.00 |       0.00 | PASS  
ppe_closing_nbv_matches_bs_2025-12-31                                        | GROUP        |  1,223,347,500.00 |  1,223,347,500.00 |       0.00 | PASS  

Validation summary: 146/146 checks passed.
Saved output files to: /home/bard/output/turn3


```

```python
import ast
import re
from pathlib import Path
import pandas as pd

out_dir = Path("output/turn3")
expected_files = [
    "entity_balance_sheet_usd.csv",
    "entity_income_statement_usd.csv",
    "eliminations.csv",
    "consolidated_income_statement.csv",
    "consolidated_balance_sheet.csv",
    "equity_rollforward.csv",
    "consolidated_cash_flow.csv",
    "ppe_rollforward_usd.csv",
    "checks.csv",
]
actual_files = sorted(p.name for p in out_dir.glob("*.csv"))
print("Output files:", actual_files)
assert actual_files == sorted(expected_files)

dec_re = re.compile(r"^-?\d+\.\d{2,}$")

# 1. Inspect new CSV files
for fn in ["consolidated_cash_flow.csv", "ppe_rollforward_usd.csv"]:
    print("\n" + "=" * 65)
    print("FILE:", fn)
    text = (out_dir / fn).read_text(encoding="utf-8").strip()
    lines = text.splitlines()
    print(f"Total lines (incl header): {len(lines)}")
    if len(lines) <= 40:
        print(text)
    else:
        print("\n".join(lines[:20]))
        print("...")
        print("\n".join(lines[-20:]))

# 2. Validate consolidated_cash_flow.csv
cf = pd.read_csv(out_dir / "consolidated_cash_flow.csv", dtype=str)
assert list(cf.columns) == ["section", "line_item", "amount_usd"]
assert set(cf["section"]).issubset({"Operating", "Investing", "Financing", "Reconciliation"})
assert all(dec_re.match(v) for v in cf["amount_usd"])

required_cf = [
    ("Operating", "Net income"),
    ("Operating", "Net cash from operating activities"),
    ("Investing", "Capital expenditures"),
    ("Investing", "Net cash used in investing activities"),
    ("Financing", "Dividends paid to shareholders"),
    ("Financing", "Net cash from financing activities"),
    ("Reconciliation", "Effect of exchange rate changes on cash and cash equivalents"),
    ("Reconciliation", "Net change in cash and cash equivalents"),
    ("Reconciliation", "Cash and cash equivalents at beginning of year"),
    ("Reconciliation", "Cash and cash equivalents at end of year"),
]
actual_pairs = set(zip(cf["section"], cf["line_item"]))
for pair in required_cf:
    assert pair in actual_pairs, f"Missing required CF row: {pair}"

# 3. Validate ppe_rollforward_usd.csv
ppe = pd.read_csv(out_dir / "ppe_rollforward_usd.csv", dtype=str)
assert list(ppe.columns) == ["entity_id", "component", "line_item", "amount_usd"]
assert all(dec_re.match(v) for v in ppe["amount_usd"])
expected_eids = ["US01", "UK01", "DE01", "FR01", "BR01", "JP01", "GROUP"]
expected_comps = ["Gross cost", "Accumulated depreciation", "Net book value"]
expected_lines = [
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
]
assert len(ppe) == len(expected_eids) * len(expected_comps) * len(expected_lines)
idx = 0
for eid in expected_eids:
    for comp in expected_comps:
        for line in expected_lines:
            row = ppe.iloc[idx]
            assert (row["entity_id"], row["component"], row["line_item"]) == (eid, comp, line)
            idx += 1

# 4. Validate checks.csv
chk = pd.read_csv(out_dir / "checks.csv", dtype=str)
assert list(chk.columns) == ["check", "entity_id", "expected", "actual", "difference", "status"]
assert (chk["status"] == "PASS").all()
for col in ["expected", "actual", "difference"]:
    assert all(dec_re.match(v) for v in chk[col])

# 5. Byte-for-byte continuity with Turn 2 outputs
for fn in [
    "entity_balance_sheet_usd.csv",
    "entity_income_statement_usd.csv",
    "eliminations.csv",
    "consolidated_income_statement.csv",
    "consolidated_balance_sheet.csv",
    "equity_rollforward.csv",
]:
    t2 = (Path("output/turn2") / fn).read_text(encoding="utf-8")
    t3 = (out_dir / fn).read_text(encoding="utf-8")
    assert t2 == t3, f"Mismatch in {fn}"

# 6. AST audit of turn3.py
src = Path("turn3.py").read_text(encoding="utf-8")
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
assert "turn1" not in src and "turn2" not in src
assert "to_markdown" not in src
print("\nALL AUDITS PASSED!")
print("Imports:", sorted(set(imports)))
print("Functions:", len(funcs), "| Classes:", len(classes), "| Checks passed:", len(chk))


```

```text
Output files: ['checks.csv', 'consolidated_balance_sheet.csv', 'consolidated_cash_flow.csv', 'consolidated_income_statement.csv', 'eliminations.csv', 'entity_balance_sheet_usd.csv', 'entity_income_statement_usd.csv', 'equity_rollforward.csv', 'ppe_rollforward_usd.csv']

=================================================================
FILE: consolidated_cash_flow.csv
Total lines (incl header): 19
section,line_item,amount_usd
Operating,Net income,244822020.00
Operating,Depreciation expense,138790400.00
Operating,Non-cash foreign exchange transaction (gain) loss,1228800.00
Operating,Change in trade receivables,-27786800.00
Operating,Change in inventories,-18797600.00
Operating,Change in trade payables,11593400.00
Operating,Change in income taxes payable,3648840.00
Operating,Net cash from operating activities,353499060.00
Investing,Capital expenditures,-176995600.00
Investing,Net cash used in investing activities,-176995600.00
Financing,Proceeds from long-term debt,6700000.00
Financing,Repayments of long-term debt,-61000000.00
Financing,Dividends paid to shareholders,-80000000.00
Financing,Net cash from financing activities,-134300000.00
Reconciliation,Effect of exchange rate changes on cash and cash equivalents,10775377.3046875
Reconciliation,Net change in cash and cash equivalents,52978837.3046875
Reconciliation,Cash and cash equivalents at beginning of year,332720000.00
Reconciliation,Cash and cash equivalents at end of year,385698837.3046875

=================================================================
FILE: ppe_rollforward_usd.csv
Total lines (incl header): 106
entity_id,component,line_item,amount_usd
US01,Gross cost,Opening balance,900000000.00
US01,Gross cost,Additions,70000000.00
US01,Gross cost,Depreciation,0.00
US01,Gross cost,Foreign exchange translation difference,0.00
US01,Gross cost,Closing balance,970000000.00
US01,Accumulated depreciation,Opening balance,-350000000.00
US01,Accumulated depreciation,Additions,0.00
US01,Accumulated depreciation,Depreciation,-60000000.00
US01,Accumulated depreciation,Foreign exchange translation difference,0.00
US01,Accumulated depreciation,Closing balance,-410000000.00
US01,Net book value,Opening balance,550000000.00
US01,Net book value,Additions,70000000.00
US01,Net book value,Depreciation,-60000000.00
US01,Net book value,Foreign exchange translation difference,0.00
US01,Net book value,Closing balance,560000000.00
UK01,Gross cost,Opening balance,225000000.00
UK01,Gross cost,Additions,26000000.00
UK01,Gross cost,Depreciation,0.00
UK01,Gross cost,Foreign exchange translation difference,17000000.00
...
JP01,Net book value,Opening balance,89600000.00
JP01,Net book value,Additions,16750000.00
JP01,Net book value,Depreciation,-12060000.00
JP01,Net book value,Foreign exchange translation difference,1260000.00
JP01,Net book value,Closing balance,95550000.00
GROUP,Gross cost,Opening balance,1793800000.00
GROUP,Gross cost,Additions,176995600.00
GROUP,Gross cost,Depreciation,0.00
GROUP,Gross cost,Foreign exchange translation difference,66091900.00
GROUP,Gross cost,Closing balance,2036887500.00
GROUP,Accumulated depreciation,Opening balance,-650600000.00
GROUP,Accumulated depreciation,Additions,0.00
GROUP,Accumulated depreciation,Depreciation,-138790400.00
GROUP,Accumulated depreciation,Foreign exchange translation difference,-24149600.00
GROUP,Accumulated depreciation,Closing balance,-813540000.00
GROUP,Net book value,Opening balance,1143200000.00
GROUP,Net book value,Additions,176995600.00
GROUP,Net book value,Depreciation,-138790400.00
GROUP,Net book value,Foreign exchange translation difference,41942300.00
GROUP,Net book value,Closing balance,1223347500.00

ALL AUDITS PASSED!
Imports: ['__future__', 'decimal', 'numpy', 'pandas', 'pathlib', 'typing']
Functions: 41 | Classes: 0 | Checks passed: 146


```

The complete FY2025 three-statement consolidation model reconciles with **146/146 validation checks passing (0.00 difference across all entity translations, eliminations, consolidated statements, equity roll-forward, statement of cash flows, and PPE roll-forward)**. Consolidated operating cash flow is **$353,499,060.00**, investing cash flow is **-$176,995,600.00**, financing cash flow is **-$134,300,000.00**, and the independently computed ASC 830-230 exchange-rate effect on cash is **$10,775,377.30**, reconciling beginning cash ($332,720,000.00) to ending consolidated balance-sheet cash (**$385,698,837.30**).

### `turn3.py`

Save this complete standalone file in the project root alongside `data/` and run `python turn3.py`.


---

### Verified Step 3 Results (USD)

#### Consolidated Statement of Cash Flows (FY2025, Indirect Method)

| Section | Line item | Amount (USD) |
| --- | --- | --- |
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Non-cash foreign exchange transaction (gain) loss | 1,228,800.00 |
| Operating | Change in trade receivables | -27,786,800.00 |
| Operating | Change in inventories | -18,797,600.00 |
| Operating | Change in trade payables | 11,593,400.00 |
| Operating | Change in income taxes payable | 3,648,840.00 |
| Operating | **Net cash from operating activities** | **353,499,060.00** |
| Investing | Capital expenditures | -176,995,600.00 |
| Investing | **Net cash used in investing activities** | **-176,995,600.00** |
| Financing | Proceeds from long-term debt | 6,700,000.00 |
| Financing | Repayments of long-term debt | -61,000,000.00 |
| Financing | Dividends paid to shareholders | -80,000,000.00 |
| Financing | **Net cash from financing activities** | **-134,300,000.00** |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 10,775,377.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | **Cash and cash equivalents at end of year** | **385,698,837.30** |

#### Property, Plant and Equipment Roll-Forward (FY2025, USD)

| Entity | Component | Opening balance | Additions | Depreciation | Foreign exchange translation difference | Closing balance |
| --- | --- | --- | --- | --- | --- | --- |
| US01 | Gross cost | 900,000,000.00 | 70,000,000.00 | 0.00 | 0.00 | 970,000,000.00 |
| US01 | Accumulated depreciation | -350,000,000.00 | 0.00 | -60,000,000.00 | 0.00 | -410,000,000.00 |
| US01 | Net book value | 550,000,000.00 | 70,000,000.00 | -60,000,000.00 | 0.00 | 560,000,000.00 |
| UK01 | Gross cost | 225,000,000.00 | 26,000,000.00 | 0.00 | 17,000,000.00 | 268,000,000.00 |
| UK01 | Accumulated depreciation | -75,000,000.00 | 0.00 | -19,500,000.00 | -6,000,000.00 | -100,500,000.00 |
| UK01 | Net book value | 150,000,000.00 | 26,000,000.00 | -19,500,000.00 | 11,000,000.00 | 167,500,000.00 |
| DE01 | Gross cost | 270,400,000.00 | 33,000,000.00 | 0.00 | 33,000,000.00 | 336,400,000.00 |
| DE01 | Accumulated depreciation | -93,600,000.00 | 0.00 | -24,200,000.00 | -12,120,000.00 | -129,920,000.00 |
| DE01 | Net book value | 176,800,000.00 | 33,000,000.00 | -24,200,000.00 | 20,880,000.00 | 206,480,000.00 |
| FR01 | Gross cost | 145,600,000.00 | 16,500,000.00 | 0.00 | 17,700,000.00 | 179,800,000.00 |
| FR01 | Accumulated depreciation | -52,000,000.00 | 0.00 | -13,200,000.00 | -6,720,000.00 | -71,920,000.00 |
| FR01 | Net book value | 93,600,000.00 | 16,500,000.00 | -13,200,000.00 | 10,980,000.00 | 107,880,000.00 |
| BR01 | Gross cost | 112,000,000.00 | 14,745,600.00 | 0.00 | -3,308,100.00 | 123,437,500.00 |
| BR01 | Accumulated depreciation | -28,800,000.00 | 0.00 | -9,830,400.00 | 1,130,400.00 | -37,500,000.00 |
| BR01 | Net book value | 83,200,000.00 | 14,745,600.00 | -9,830,400.00 | -2,177,700.00 | 85,937,500.00 |
| JP01 | Gross cost | 140,800,000.00 | 16,750,000.00 | 0.00 | 1,700,000.00 | 159,250,000.00 |
| JP01 | Accumulated depreciation | -51,200,000.00 | 0.00 | -12,060,000.00 | -440,000.00 | -63,700,000.00 |
| JP01 | Net book value | 89,600,000.00 | 16,750,000.00 | -12,060,000.00 | 1,260,000.00 | 95,550,000.00 |
| **GROUP** | **Gross cost** | **1,793,800,000.00** | **176,995,600.00** | **0.00** | **66,091,900.00** | **2,036,887,500.00** |
| **GROUP** | **Accumulated depreciation** | **-650,600,000.00** | **0.00** | **-138,790,400.00** | **-24,149,600.00** | **-813,540,000.00** |
| **GROUP** | **Net book value** | **1,143,200,000.00** | **176,995,600.00** | **-138,790,400.00** | **41,942,300.00** | **1,223,347,500.00** |

### Key US GAAP Mechanics & Output Audit

* **Non-cash FX add-back (ASC 230):** BR01's `7,500,000.00 BRL` (`1,228,800.00 USD` at average rate `0.16384`) remeasurement loss on the USD intercompany loan is added back in operating cash flows because it reduced net income with zero cash outflow.
* **Gross debt presentation (ASC 230-10-45-7):** External borrowings (`JP01`: `+$6,700,000.00`) and repayments (`US01` `-$50,000,000.00` + `DE01` `-$11,000,000.00` = `-$61,000,000.00`) are presented gross in financing activities; intercompany dividends (`$38,280,000.00`) and US01's capital contribution to BR01 (`$10,200,000.00`) are fully eliminated.
* **Independent FX effect on cash (ASC 830-230):** Computed directly across all entities from opening-cash retranslation (`+$9,622,500.00`), average-rate cash flow retranslation (`+$897,877.3046875`), and spot-dated equity-event cash flow retranslation (`+$255,000.00`), totaling `10,775,377.3046875` USD with exact `0.00` variance to ending consolidated cash.
* **Files written to `output/turn3/`:** All 9 CSV files (`entity_balance_sheet_usd.csv`, `entity_income_statement_usd.csv`, `eliminations.csv`, `consolidated_income_statement.csv`, `consolidated_balance_sheet.csv`, `equity_rollforward.csv`, `consolidated_cash_flow.csv`, `ppe_rollforward_usd.csv`, and `checks.csv` with 146/146 `PASS`).