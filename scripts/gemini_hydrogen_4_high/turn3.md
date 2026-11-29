```python
import os
import pandas as pd

print("CWD:", os.getcwd())
print("Files in data/:", sorted(os.listdir("data")))

ppe_lc = pd.read_csv("data/data_ppe_rollforward_lc.csv")
print("\n=== data_ppe_rollforward_lc.csv ===")
print(ppe_lc.to_string())


```

```text
CWD: /home/bard
Files in data/: ['data_chart_of_accounts.csv', 'data_entities.csv', 'data_equity_events.csv', 'data_fx_rates.csv', 'data_intercompany_balances.csv', 'data_intercompany_transactions.csv', 'data_opening_translated_equity.csv', 'data_ppe_rollforward_lc.csv', 'data_trial_balances.csv']

=== data_ppe_rollforward_lc.csv ===
   entity_id period_start  period_end                 component      movement currency     amount_lc
0       US01   2025-01-01  2025-12-31                     GROSS       OPENING      USD  9.000000e+08
1       US01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      USD  7.000000e+07
2       US01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      USD  0.000000e+00
3       US01   2025-01-01  2025-12-31                     GROSS       CLOSING      USD  9.700000e+08
4       US01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      USD -3.500000e+08
5       US01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      USD -6.000000e+07
6       US01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      USD  0.000000e+00
7       US01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      USD -4.100000e+08
8       UK01   2025-01-01  2025-12-31                     GROSS       OPENING      GBP  1.800000e+08
9       UK01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      GBP  2.000000e+07
10      UK01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      GBP  0.000000e+00
11      UK01   2025-01-01  2025-12-31                     GROSS       CLOSING      GBP  2.000000e+08
12      UK01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      GBP -6.000000e+07
13      UK01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      GBP -1.500000e+07
14      UK01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      GBP  0.000000e+00
15      UK01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      GBP -7.500000e+07
16      DE01   2025-01-01  2025-12-31                     GROSS       OPENING      EUR  2.600000e+08
17      DE01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      EUR  3.000000e+07
18      DE01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      EUR  0.000000e+00
19      DE01   2025-01-01  2025-12-31                     GROSS       CLOSING      EUR  2.900000e+08
20      DE01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      EUR -9.000000e+07
21      DE01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      EUR -2.200000e+07
22      DE01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      EUR  0.000000e+00
23      DE01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      EUR -1.120000e+08
24      FR01   2025-01-01  2025-12-31                     GROSS       OPENING      EUR  1.400000e+08
25      FR01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      EUR  1.500000e+07
26      FR01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      EUR  0.000000e+00
27      FR01   2025-01-01  2025-12-31                     GROSS       CLOSING      EUR  1.550000e+08
28      FR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      EUR -5.000000e+07
29      FR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      EUR -1.200000e+07
30      FR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      EUR  0.000000e+00
31      FR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      EUR -6.200000e+07
32      BR01   2025-01-01  2025-12-31                     GROSS       OPENING      BRL  7.000000e+08
33      BR01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      BRL  9.000000e+07
34      BR01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      BRL  0.000000e+00
35      BR01   2025-01-01  2025-12-31                     GROSS       CLOSING      BRL  7.900000e+08
36      BR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      BRL -1.800000e+08
37      BR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      BRL -6.000000e+07
38      BR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      BRL  0.000000e+00
39      BR01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      BRL -2.400000e+08
40      JP01   2025-01-01  2025-12-31                     GROSS       OPENING      JPY  2.200000e+10
41      JP01   2025-01-01  2025-12-31                     GROSS     ADDITIONS      JPY  2.500000e+09
42      JP01   2025-01-01  2025-12-31                     GROSS     DISPOSALS      JPY  0.000000e+00
43      JP01   2025-01-01  2025-12-31                     GROSS       CLOSING      JPY  2.450000e+10
44      JP01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       OPENING      JPY -8.000000e+09
45      JP01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION  DEPRECIATION      JPY -1.800000e+09
46      JP01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION     DISPOSALS      JPY  0.000000e+00
47      JP01   2025-01-01  2025-12-31  ACCUMULATED_DEPRECIATION       CLOSING      JPY -9.800000e+09


```

```python
import pandas as pd
import numpy as np

tb = pd.read_csv("data/data_trial_balances.csv")
fx = pd.read_csv("data/data_fx_rates.csv")
oe = pd.read_csv("data/data_opening_translated_equity.csv")
coa = pd.read_csv("data/data_chart_of_accounts.csv")
ee = pd.read_csv("data/data_equity_events.csv")
ic_bal = pd.read_csv("data/data_intercompany_balances.csv")
ic_tx = pd.read_csv("data/data_intercompany_transactions.csv")
ppe_lc = pd.read_csv("data/data_ppe_rollforward_lc.csv")
entities = pd.read_csv("data/data_entities.csv")

closing_24 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2024-12-31")].set_index("currency")["usd_per_unit"]
closing_25 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
avg_25 = fx[(fx["rate_type"]=="AVERAGE") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"]=="SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

print("=== 1. PPE Roll-Forward in USD ===")
for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"]==eid, "functional_currency"].iloc[0]
    r24 = closing_24[curr]
    r25 = closing_25[curr]
    ravg = avg_25[curr]
    sub = ppe_lc[ppe_lc["entity_id"]==eid].set_index(["component", "movement"])["amount_lc"]
    
    g_open = sub[("GROSS", "OPENING")] * r24
    g_add = sub[("GROSS", "ADDITIONS")] * ravg
    g_close = sub[("GROSS", "CLOSING")] * r25
    g_fx = g_close - (g_open + g_add)
    
    ad_open = sub[("ACCUMULATED_DEPRECIATION", "OPENING")] * r24
    ad_dep = sub[("ACCUMULATED_DEPRECIATION", "DEPRECIATION")] * ravg
    ad_close = sub[("ACCUMULATED_DEPRECIATION", "CLOSING")] * r25
    ad_fx = ad_close - (ad_open + ad_dep)
    
    nbv_open = g_open + ad_open
    nbv_add = g_add
    nbv_dep = ad_dep
    nbv_fx = g_fx + ad_fx
    nbv_close = g_close + ad_close
    
    print(f"\nEntity {eid} ({curr}):")
    print(f"  Gross: Open={g_open:,.2f}, Add={g_add:,.2f}, FX={g_fx:,.2f}, Close={g_close:,.2f}")
    print(f"  AccDep: Open={ad_open:,.2f}, Dep={ad_dep:,.2f}, FX={ad_fx:,.2f}, Close={ad_close:,.2f}")
    print(f"  NBV: Open={nbv_open:,.2f}, Add={nbv_add:,.2f}, Dep={nbv_dep:,.2f}, FX={nbv_fx:,.2f}, Close={nbv_close:,.2f}")


```

```text
=== 1. PPE Roll-Forward in USD ===

Entity US01 (USD):
  Gross: Open=900,000,000.00, Add=70,000,000.00, FX=0.00, Close=970,000,000.00
  AccDep: Open=-350,000,000.00, Dep=-60,000,000.00, FX=0.00, Close=-410,000,000.00
  NBV: Open=550,000,000.00, Add=70,000,000.00, Dep=-60,000,000.00, FX=0.00, Close=560,000,000.00

Entity UK01 (GBP):
  Gross: Open=225,000,000.00, Add=26,000,000.00, FX=17,000,000.00, Close=268,000,000.00
  AccDep: Open=-75,000,000.00, Dep=-19,500,000.00, FX=-6,000,000.00, Close=-100,500,000.00
  NBV: Open=150,000,000.00, Add=26,000,000.00, Dep=-19,500,000.00, FX=11,000,000.00, Close=167,500,000.00

Entity DE01 (EUR):
  Gross: Open=270,400,000.00, Add=33,000,000.00, FX=33,000,000.00, Close=336,400,000.00
  AccDep: Open=-93,600,000.00, Dep=-24,200,000.00, FX=-12,120,000.00, Close=-129,920,000.00
  NBV: Open=176,800,000.00, Add=33,000,000.00, Dep=-24,200,000.00, FX=20,880,000.00, Close=206,480,000.00

Entity FR01 (EUR):
  Gross: Open=145,600,000.00, Add=16,500,000.00, FX=17,700,000.00, Close=179,800,000.00
  AccDep: Open=-52,000,000.00, Dep=-13,200,000.00, FX=-6,720,000.00, Close=-71,920,000.00
  NBV: Open=93,600,000.00, Add=16,500,000.00, Dep=-13,200,000.00, FX=10,980,000.00, Close=107,880,000.00

Entity BR01 (BRL):
  Gross: Open=112,000,000.00, Add=14,745,600.00, FX=-3,308,100.00, Close=123,437,500.00
  AccDep: Open=-28,800,000.00, Dep=-9,830,400.00, FX=1,130,400.00, Close=-37,500,000.00
  NBV: Open=83,200,000.00, Add=14,745,600.00, Dep=-9,830,400.00, FX=-2,177,700.00, Close=85,937,500.00

Entity JP01 (JPY):
  Gross: Open=140,800,000.00, Add=16,750,000.00, FX=1,700,000.00, Close=159,250,000.00
  AccDep: Open=-51,200,000.00, Dep=-12,060,000.00, FX=-440,000.00, Close=-63,700,000.00
  NBV: Open=89,600,000.00, Add=16,750,000.00, Dep=-12,060,000.00, FX=1,260,000.00, Close=95,550,000.00


```

```python
import pandas as pd

tb = pd.read_csv("data/data_trial_balances.csv")
fx = pd.read_csv("data/data_fx_rates.csv")
oe = pd.read_csv("data/data_opening_translated_equity.csv")
coa = pd.read_csv("data/data_chart_of_accounts.csv")
ee = pd.read_csv("data/data_equity_events.csv")
ic_bal = pd.read_csv("data/data_intercompany_balances.csv")
ic_tx = pd.read_csv("data/data_intercompany_transactions.csv")
ppe_lc = pd.read_csv("data/data_ppe_rollforward_lc.csv")
entities = pd.read_csv("data/data_entities.csv")

closing_24 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2024-12-31")].set_index("currency")["usd_per_unit"]
closing_25 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
avg_25 = fx[(fx["rate_type"]=="AVERAGE") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"]=="SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

# Let's check each entity's local currency cash flow and USD cash flow!
for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"]==eid, "functional_currency"].iloc[0]
    r24 = closing_24[curr]
    r25 = closing_25[curr]
    ravg = avg_25[curr]
    
    tb24 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2024-12-31")].set_index("account_id")["amount_lc"]
    tb25 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2025-12-31")].set_index("account_id")["amount_lc"]
    
    def get24(aid): return float(tb24.get(aid, 0.0))
    def get25(aid): return float(tb25.get(aid, 0.0))
    
    # Net income in LC: sum of IS accounts (credits negative -> negate for positive NI)
    is_ids = coa[coa["statement"]=="IS"]["account_id"].tolist()
    ni_lc = -sum(get25(aid) for aid in is_ids)
    dep_lc = get25(6100) # positive expense
    fx_loss_lc = get25(7200) # positive expense/loss
    
    # Working capital changes in LC (Assets: increase is cash outflow -, Liabilities: increase is cash inflow +)
    d_ar_lc = -(get25(1100) - get24(1100))
    d_inv_lc = -(get25(1200) - get24(1200))
    d_ap_lc = -get25(2000) - (-get24(2000)) # liabilities are negative credits
    d_tax_lc = -get25(2100) - (-get24(2100))
    
    # Investing in LC
    capex_lc = -(get25(1500) - get24(1500))
    inv_sub_lc = -(get25(1600) - get24(1600))
    
    # Financing in LC
    d_debt_lc = (-get25(2500)) - (-get24(2500))
    d_ic_loan_lc = (-get25(2700)) - (-get24(2700)) # note: for BR01, 2700 changed from -312.5M to -320M because of FX remeasurement of 7.5M!
    d_sc_lc = (-get25(3000)) - (-get24(3000))
    div_lc = -get25(3150) # 3150 is debit + in TB -> cash outflow -
    
    cfo_lc = ni_lc + dep_lc + fx_loss_lc + d_ar_lc + d_inv_lc + d_ap_lc + d_tax_lc
    cfi_lc = capex_lc + inv_sub_lc
    # Note: for BR01, d_ic_loan_lc (7.5M) was non-cash FX remeasurement (already added back in fx_loss_lc), so cash change in IC loan is 0!
    cff_lc = d_debt_lc + d_sc_lc + div_lc
    net_cash_lc = cfo_lc + cfi_lc + cff_lc
    actual_d_cash_lc = get25(1000) - get24(1000)
    
    print(f"\n=== {eid} ({curr}) ===")
    print(f"  LC: NI={ni_lc:,.2f}, Dep={dep_lc:,.2f}, FX_loss={fx_loss_lc:,.2f}, dAR={d_ar_lc:,.2f}, dInv={d_inv_lc:,.2f}, dAP={d_ap_lc:,.2f}, dTax={d_tax_lc:,.2f} => CFO={cfo_lc:,.2f}")
    print(f"  LC: Capex={capex_lc:,.2f}, InvSub={inv_sub_lc:,.2f} => CFI={cfi_lc:,.2f}")
    print(f"  LC: dDebt={d_debt_lc:,.2f}, dSC={d_sc_lc:,.2f}, Div={div_lc:,.2f} => CFF={cff_lc:,.2f}")
    print(f"  LC: Net cash change={net_cash_lc:,.2f} vs Actual dCash={actual_d_cash_lc:,.2f}")


```

```text

=== US01 (USD) ===
  LC: NI=183,640,000.00, Dep=60,000,000.00, FX_loss=0.00, dAR=-12,000,000.00, dInv=-8,000,000.00, dAP=6,000,000.00, dTax=2,000,000.00 => CFO=231,640,000.00
  LC: Capex=-70,000,000.00, InvSub=-10,200,000.00 => CFI=-80,200,000.00
  LC: dDebt=-50,000,000.00, dSC=0.00, Div=-80,000,000.00 => CFF=-130,000,000.00
  LC: Net cash change=21,440,000.00 vs Actual dCash=21,440,000.00

=== UK01 (GBP) ===
  LC: NI=26,250,000.00, Dep=15,000,000.00, FX_loss=0.00, dAR=-3,000,000.00, dInv=-2,000,000.00, dAP=1,000,000.00, dTax=250,000.00 => CFO=37,500,000.00
  LC: Capex=-20,000,000.00, InvSub=-0.00 => CFI=-20,000,000.00
  LC: dDebt=0.00, dSC=0.00, Div=-20,000,000.00 => CFF=-20,000,000.00
  LC: Net cash change=-2,500,000.00 vs Actual dCash=-2,500,000.00

=== DE01 (EUR) ===
  LC: NI=20,860,000.00, Dep=22,000,000.00, FX_loss=0.00, dAR=-4,000,000.00, dInv=-5,000,000.00, dAP=3,000,000.00, dTax=500,000.00 => CFO=37,360,000.00
  LC: Capex=-30,000,000.00, InvSub=-0.00 => CFI=-30,000,000.00
  LC: dDebt=-10,000,000.00, dSC=0.00, Div=-0.00 => CFF=-10,000,000.00
  LC: Net cash change=-2,640,000.00 vs Actual dCash=-2,640,000.00

=== FR01 (EUR) ===
  LC: NI=18,750,000.00, Dep=12,000,000.00, FX_loss=0.00, dAR=-2,000,000.00, dInv=1,000,000.00, dAP=-1,500,000.00, dTax=250,000.00 => CFO=28,500,000.00
  LC: Capex=-15,000,000.00, InvSub=-0.00 => CFI=-15,000,000.00
  LC: dDebt=0.00, dSC=0.00, Div=-0.00 => CFF=0.00
  LC: Net cash change=13,500,000.00 vs Actual dCash=13,500,000.00

=== BR01 (BRL) ===
  LC: NI=58,136,718.75, Dep=60,000,000.00, FX_loss=7,500,000.00, dAR=-20,000,000.00, dInv=-15,000,000.00, dAP=10,000,000.00, dTax=1,000,000.00 => CFO=101,636,718.75
  LC: Capex=-90,000,000.00, InvSub=-0.00 => CFI=-90,000,000.00
  LC: dDebt=0.00, dSC=60,000,000.00, Div=-0.00 => CFF=60,000,000.00
  LC: Net cash change=71,636,718.75 vs Actual dCash=71,636,718.75

=== JP01 (JPY) ===
  LC: NI=1,827,000,000.00, Dep=1,800,000,000.00, FX_loss=0.00, dAR=-300,000,000.00, dInv=-200,000,000.00, dAP=150,000,000.00, dTax=50,000,000.00 => CFO=3,327,000,000.00
  LC: Capex=-2,500,000,000.00, InvSub=-0.00 => CFI=-2,500,000,000.00
  LC: dDebt=1,000,000,000.00, dSC=0.00, Div=-1,600,000,000.00 => CFF=-600,000,000.00
  LC: Net cash change=227,000,000.00 vs Actual dCash=227,000,000.00


```

```python
import pandas as pd

tb = pd.read_csv("data/data_trial_balances.csv")
fx = pd.read_csv("data/data_fx_rates.csv")
oe = pd.read_csv("data/data_opening_translated_equity.csv")
coa = pd.read_csv("data/data_chart_of_accounts.csv")
ee = pd.read_csv("data/data_equity_events.csv")
ic_bal = pd.read_csv("data/data_intercompany_balances.csv")
ic_tx = pd.read_csv("data/data_intercompany_transactions.csv")
ppe_lc = pd.read_csv("data/data_ppe_rollforward_lc.csv")
entities = pd.read_csv("data/data_entities.csv")

closing_24 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2024-12-31")].set_index("currency")["usd_per_unit"]
closing_25 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
avg_25 = fx[(fx["rate_type"]=="AVERAGE") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"]=="SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

# Compute consolidated cash flows by translating each entity's cash flows at the rate in effect at the time of cash flows
tot_entity_ni_usd = 0.0
tot_dep_usd = 0.0
tot_fx_remeas_usd = 0.0
tot_d_ar_usd = 0.0
tot_d_inv_usd = 0.0
tot_d_ap_usd = 0.0
tot_d_tax_usd = 0.0

tot_capex_usd = 0.0
tot_inv_sub_usd = 0.0

tot_debt_borrowings_usd = 0.0
tot_debt_repayments_usd = 0.0
tot_debt_net_usd = 0.0
tot_sc_contrib_usd = 0.0
tot_div_paid_usd = 0.0

cash_open_usd = 0.0
cash_close_usd = 0.0
fx_effect_on_cash = 0.0

for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"]==eid, "functional_currency"].iloc[0]
    r24 = closing_24[curr]
    r25 = closing_25[curr]
    ravg = avg_25[curr]
    
    tb24 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2024-12-31")].set_index("account_id")["amount_lc"]
    tb25 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2025-12-31")].set_index("account_id")["amount_lc"]
    
    def get24(aid): return float(tb24.get(aid, 0.0))
    def get25(aid): return float(tb25.get(aid, 0.0))
    
    is_ids = coa[coa["statement"]=="IS"]["account_id"].tolist()
    ni_lc = -sum(get25(aid) for aid in is_ids)
    dep_lc = get25(6100)
    fx_loss_lc = get25(7200)
    
    d_ar_lc = -(get25(1100) - get24(1100))
    d_inv_lc = -(get25(1200) - get24(1200))
    d_ap_lc = (-get25(2000)) - (-get24(2000))
    d_tax_lc = (-get25(2100)) - (-get24(2100))
    
    capex_lc = -(get25(1500) - get24(1500))
    inv_sub_lc = -(get25(1600) - get24(1600))
    
    d_debt_lc = (-get25(2500)) - (-get24(2500))
    
    # Equity events for this entity
    ev_e = ee[ee["entity_id"]==eid]
    sc_contrib_usd_e = 0.0
    div_paid_usd_e = 0.0
    sc_contrib_lc_e = 0.0
    div_paid_lc_e = 0.0
    for _, ev in ev_e.iterrows():
        sr = spot_rates[(ev["currency"], ev["event_date"])]
        if ev["event_type"] == "CAPITAL_CONTRIBUTION":
            sc_contrib_lc_e += ev["amount"]
            sc_contrib_usd_e += ev["amount"] * sr
        elif ev["event_type"] == "DIVIDEND":
            div_paid_lc_e -= ev["amount"]
            div_paid_usd_e -= ev["amount"] * sr
            
    tot_entity_ni_usd += ni_lc * ravg
    tot_dep_usd += dep_lc * ravg
    tot_fx_remeas_usd += fx_loss_lc * ravg
    tot_d_ar_usd += d_ar_lc * ravg
    tot_d_inv_usd += d_inv_lc * ravg
    tot_d_ap_usd += d_ap_lc * ravg
    tot_d_tax_usd += d_tax_lc * ravg
    
    tot_capex_usd += capex_lc * ravg
    tot_inv_sub_usd += inv_sub_lc * ravg # for US01, curr is USD, ravg=1.0 -> -10,200,000.00
    
    if d_debt_lc > 0:
        tot_debt_borrowings_usd += d_debt_lc * ravg
    elif d_debt_lc < 0:
        tot_debt_repayments_usd += d_debt_lc * ravg
    tot_debt_net_usd += d_debt_lc * ravg
    
    tot_sc_contrib_usd += sc_contrib_usd_e
    tot_div_paid_usd += div_paid_usd_e
    
    c24_lc = get24(1000)
    c25_lc = get25(1000)
    cash_open_usd += c24_lc * r24
    cash_close_usd += c25_lc * r25
    
    # Entity FX effect on cash = Opening cash * (r25 - r24) + Operating & Investing & Debt CF_lc * (r25 - ravg) + Equity events_lc * (r25 - rspot)
    cfo_lc_e = ni_lc + dep_lc + fx_loss_lc + d_ar_lc + d_inv_lc + d_ap_lc + d_tax_lc
    cfi_lc_e = capex_lc + inv_sub_lc
    debt_lc_e = d_debt_lc
    fx_e = c24_lc * (r25 - r24) + (cfo_lc_e + cfi_lc_e + debt_lc_e) * (r25 - ravg)
    for _, ev in ev_e.iterrows():
        sr = spot_rates[(ev["currency"], ev["event_date"])]
        cf_sign = 1.0 if ev["event_type"] == "CAPITAL_CONTRIBUTION" else -1.0
        fx_e += (cf_sign * ev["amount"]) * (r25 - sr)
    fx_effect_on_cash += fx_e
    print(f"{eid}: FX effect on cash = {fx_e:,.2f}")

# Eliminations for Consolidated Cash Flow:
# 1. US01 received 38,280,000.00 USD intercompany dividend income (included in tot_entity_ni_usd)
#    and UK01/JP01 paid -38,280,000.00 USD intercompany dividends (included in tot_div_paid_usd).
#    Removing IC dividends reduces NI by -38,280,000.00 (giving consolidated NI = 244,822,020.00)
#    and removes -38,280,000.00 from Dividends paid (leaving -80,000,000.00 external dividends paid).
# 2. US01 paid -10,200,000.00 USD capital contribution to BR01 (tot_inv_sub_usd)
#    and BR01 received +10,200,000.00 USD capital contribution from US01 (tot_sc_contrib_usd).
#    Eliminating intercompany capital contribution sets both to 0!

cons_ni = tot_entity_ni_usd - 38_280_000.00
cfo = cons_ni + tot_dep_usd + tot_fx_remeas_usd + tot_d_ar_usd + tot_d_inv_usd + tot_d_ap_usd + tot_d_tax_usd
cfi = tot_capex_usd # after eliminating US01's 10.2M investment in BR01
cff = tot_debt_borrowings_usd + tot_debt_repayments_usd + (-80_000_000.00) # after eliminating BR01's 10.2M contribution from US01 & IC dividends

net_change_cash = cfo + cfi + cff + fx_effect_on_cash
print("\n=== Consolidated Cash Flow Summary ===")
print(f"Net income: {cons_ni:,.2f}")
print(f"Depreciation expense: {tot_dep_usd:,.2f}")
print(f"Unrealized foreign exchange loss: {tot_fx_remeas_usd:,.2f}")
print(f"Increase in trade receivables: {tot_d_ar_usd:,.2f}")
print(f"Increase in inventories: {tot_d_inv_usd:,.2f}")
print(f"Increase in trade payables: {tot_d_ap_usd:,.2f}")
print(f"Increase in income taxes payable: {tot_d_tax_usd:,.2f}")
print(f"Net cash from operating activities: {cfo:,.2f}")
print(f"Capital expenditures: {cfi:,.2f}")
print(f"Net cash used in investing activities: {cfi:,.2f}")
print(f"Proceeds from long-term debt: {tot_debt_borrowings_usd:,.2f}")
print(f"Repayments of long-term debt: {tot_debt_repayments_usd:,.2f}")
print(f"Dividends paid to shareholders: {-80_000_000.00:,.2f}")
print(f"Net cash from financing activities: {cff:,.2f}")
print(f"Effect of exchange rate changes on cash and cash equivalents: {fx_effect_on_cash:,.2f}")
print(f"Net change in cash and cash equivalents: {net_change_cash:,.2f}")
print(f"Cash and cash equivalents at beginning of year: {cash_open_usd:,.2f}")
print(f"Cash and cash equivalents at end of year: {cash_open_usd + net_change_cash:,.2f}")
print(f"BS Cash at end of year: {cash_close_usd:,.2f}")
print(f"Diff: {(cash_open_usd + net_change_cash) - cash_close_usd:.10f}")


```

```text
US01: FX effect on cash = 0.00
UK01: FX effect on cash = 4,900,000.00
DE01: FX effect on cash = 3,441,600.00
FR01: FX effect on cash = 2,970,000.00
BR01: FX effect on cash = -1,250,822.70
JP01: FX effect on cash = 714,600.00

=== Consolidated Cash Flow Summary ===
Net income: 244,822,020.00
Depreciation expense: 138,790,400.00
Unrealized foreign exchange loss: 1,228,800.00
Increase in trade receivables: -27,786,800.00
Increase in inventories: -18,797,600.00
Increase in trade payables: 11,593,400.00
Increase in income taxes payable: 3,648,840.00
Net cash from operating activities: 353,499,060.00
Capital expenditures: -176,995,600.00
Net cash used in investing activities: -176,995,600.00
Proceeds from long-term debt: 6,700,000.00
Repayments of long-term debt: -61,000,000.00
Dividends paid to shareholders: -80,000,000.00
Net cash from financing activities: -134,300,000.00
Effect of exchange rate changes on cash and cash equivalents: 10,775,377.30
Net change in cash and cash equivalents: 52,978,837.30
Cash and cash equivalents at beginning of year: 332,720,000.00
Cash and cash equivalents at end of year: 385,698,837.30
BS Cash at end of year: 385,698,837.30
Diff: 0.0000000000


```

```python
import pandas as pd

tb = pd.read_csv("data/data_trial_balances.csv")
fx = pd.read_csv("data/data_fx_rates.csv")
entities = pd.read_csv("data/data_entities.csv")
ee = pd.read_csv("data/data_equity_events.csv")
coa = pd.read_csv("data/data_chart_of_accounts.csv")

closing_24 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2024-12-31")].set_index("currency")["usd_per_unit"]
closing_25 = fx[(fx["rate_type"]=="CLOSING") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
avg_25 = fx[(fx["rate_type"]=="AVERAGE") & (fx["rate_date"]=="2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"]=="SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

# Total CTA change (OCI) = sum over entities of:
# Opening Net Assets_lc * (r25 - r24) + (Net Income_lc) * (r25 - ravg) + sum(Equity events_lc * (r25 - rspot))
total_oci = 0.0
for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"]==eid, "functional_currency"].iloc[0]
    r24 = closing_24[curr]
    r25 = closing_25[curr]
    ravg = avg_25[curr]
    
    tb24 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2024-12-31")].merge(coa, on="account_id")
    tb25 = tb[(tb["entity_id"]==eid) & (tb["period_end"]=="2025-12-31")].merge(coa, on="account_id")
    
    open_na_lc = tb24[tb24["account_type"].isin(["ASSET", "LIABILITY"])]["amount_lc"].sum()
    ni_lc = -tb25[tb25["statement"]=="IS"]["amount_lc"].sum()
    
    oci_e = open_na_lc * (r25 - r24) + ni_lc * (r25 - ravg)
    for _, ev in ee[ee["entity_id"]==eid].iterrows():
        sr = spot_rates[(ev["currency"], ev["event_date"])]
        sign = 1.0 if ev["event_type"] == "CAPITAL_CONTRIBUTION" else -1.0
        oci_e += (sign * ev["amount"]) * (r25 - sr)
    total_oci += oci_e
    print(f"{eid}: OCI_2025 = {oci_e:,.2f}")

print(f"Total Group OCI_2025 = {total_oci:,.2f}")


```

```text
US01: OCI_2025 = 0.00
UK01: OCI_2025 = 18,570,000.00
DE01: OCI_2025 = 21,771,600.00
FR01: OCI_2025 = 17,685,000.00
BR01: OCI_2025 = -3,000,632.70
JP01: OCI_2025 = 1,954,600.00
Total Group OCI_2025 = 56,980,567.30


```

```python
code = r'''"""FY2025 Year-End Close and Consolidation - Complete Three-Statement Model (Steps 1, 2 & 3)."""

from pathlib import Path
import numpy as np
import pandas as pd

BALANCE_SHEET_LINE_ITEMS: tuple[str, ...] = (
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

EQUITY_ROLLFORWARD_COMPONENTS: tuple[str, ...] = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_ROLLFORWARD_LINE_ITEMS: tuple[str, ...] = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
)

PPE_ROLLFORWARD_COMPONENTS: tuple[str, ...] = (
    "Gross cost",
    "Accumulated depreciation",
    "Net book value",
)

PPE_ROLLFORWARD_LINE_ITEMS: tuple[str, ...] = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
)

ACCOUNT_TO_BS_LINE: tuple[tuple[int, str], ...] = (
    (1000, "Cash and cash equivalents"),
    (1100, "Trade receivables"),
    (1200, "Inventories"),
    (1500, "Property plant and equipment - net"),
    (1510, "Property plant and equipment - net"),
    (1600, "Investment in subsidiaries"),
    (1700, "Intercompany loan receivable"),
    (2000, "Trade payables"),
    (2100, "Income taxes payable"),
    (2500, "Long-term debt"),
    (2700, "Intercompany loan payable"),
)


def clean_zero(value: float, decimals: int = 2) -> float:
    """Round a numeric value and normalize negative zero to positive zero."""
    rounded = round(float(value), decimals)
    return 0.0 if rounded == 0.0 else rounded


def load_source_tables(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load all required original CSV files from the input data directory."""
    file_names = (
        "data_entities.csv",
        "data_chart_of_accounts.csv",
        "data_trial_balances.csv",
        "data_fx_rates.csv",
        "data_opening_translated_equity.csv",
        "data_equity_events.csv",
        "data_intercompany_balances.csv",
        "data_intercompany_transactions.csv",
        "data_ppe_rollforward_lc.csv",
    )
    return {name.removesuffix(".csv"): pd.read_csv(data_dir / name) for name in file_names}


def get_closing_rate(fx_rates: pd.DataFrame, currency: str, period_end: str) -> float:
    """Return the closing USD per unit FX rate for a currency and balance-sheet date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "CLOSING")
        & (fx_rates["rate_date"] == period_end)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(f"Missing CLOSING rate for {currency} on {period_end}")
    return float(matches.iloc[0])


def get_average_rate(
    fx_rates: pd.DataFrame, currency: str, period_start: str, period_end: str
) -> float:
    """Return the average USD per unit FX rate for a currency over a reporting period."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "AVERAGE")
        & (fx_rates["period_start"] == period_start)
        & (fx_rates["rate_date"] == period_end)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(
            f"Missing AVERAGE rate for {currency} ({period_start} to {period_end})"
        )
    return float(matches.iloc[0])


def get_spot_rate(fx_rates: pd.DataFrame, currency: str, event_date: str) -> float:
    """Return the spot USD per unit FX rate for a currency on a specific event date."""
    mask = (
        (fx_rates["currency"] == currency)
        & (fx_rates["rate_type"] == "SPOT")
        & (fx_rates["rate_date"] == event_date)
    )
    matches = fx_rates.loc[mask, "usd_per_unit"]
    if matches.empty:
        raise ValueError(f"Missing SPOT rate for {currency} on {event_date}")
    return float(matches.iloc[0])


def translate_entity_income_statement(
    entity_id: str,
    currency: str,
    trial_balances: pd.DataFrame,
    chart_of_accounts: pd.DataFrame,
    fx_rates: pd.DataFrame,
    period_start: str = "2025-01-01",
    period_end: str = "2025-12-31",
) -> pd.DataFrame:
    """Translate a single entity's 2025 income statement into USD at the average rate."""
    avg_rate = get_average_rate(fx_rates, currency, period_start, period_end)
    is_accounts = chart_of_accounts.loc[
        chart_of_accounts["statement"] == "IS"
    ].sort_values("account_id")

    entity_tb = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ].set_index("account_id")["amount_lc"]

    rows: list[dict[str, object]] = []
    net_income_usd = 0.0

    for _, acct in is_accounts.iterrows():
        account_id = int(acct["account_id"])
        line_item = str(acct["account_name"])
        amount_lc = float(entity_tb.get(account_id, 0.0))
        amount_usd = clean_zero(-amount_lc * avg_rate)
        net_income_usd = clean_zero(net_income_usd + amount_usd)
        rows.append(
            {
                "entity_id": entity_id,
                "line_item": line_item,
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
    return pd.DataFrame(rows)


def build_all_income_statements(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Translate 2025 income statements into USD for all group entities."""
    entities = tables["data_entities"]
    frames = [
        translate_entity_income_statement(
            entity_id=str(row["entity_id"]),
            currency=str(row["functional_currency"]),
            trial_balances=tables["data_trial_balances"],
            chart_of_accounts=tables["data_chart_of_accounts"],
            fx_rates=tables["data_fx_rates"],
        )
        for _, row in entities.iterrows()
    ]
    return pd.concat(frames, ignore_index=True)


def translate_bs_assets_and_liabilities(
    entity_id: str,
    currency: str,
    period_end: str,
    trial_balances: pd.DataFrame,
    chart_of_accounts: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> dict[str, float]:
    """Translate an entity's assets and liabilities at period_end using the closing rate."""
    closing_rate = get_closing_rate(fx_rates, currency, period_end)
    account_types = chart_of_accounts.set_index("account_id")["account_type"].to_dict()
    entity_tb = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ].set_index("account_id")["amount_lc"]

    values: dict[str, float] = {item: 0.0 for item in BALANCE_SHEET_LINE_ITEMS}
    for account_id, line_item in ACCOUNT_TO_BS_LINE:
        amount_lc = float(entity_tb.get(account_id, 0.0))
        translated = amount_lc * closing_rate
        if account_types[account_id] == "LIABILITY":
            translated = -translated
        values[line_item] = clean_zero(values[line_item] + translated)

    values["Total assets"] = clean_zero(
        values["Cash and cash equivalents"]
        + values["Trade receivables"]
        + values["Inventories"]
        + values["Property plant and equipment - net"]
        + values["Investment in subsidiaries"]
        + values["Intercompany loan receivable"]
    )
    values["Total liabilities"] = clean_zero(
        values["Trade payables"]
        + values["Income taxes payable"]
        + values["Long-term debt"]
        + values["Intercompany loan payable"]
    )
    return values


def compute_equity_events_usd(
    entity_id: str,
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[float, float]:
    """Return 2025 (capital_contributions_usd, dividends_usd) translated at event spot rates."""
    entity_events = equity_events.loc[equity_events["entity_id"] == entity_id]
    contributions_usd = 0.0
    dividends_usd = 0.0

    for _, event in entity_events.iterrows():
        spot_rate = get_spot_rate(
            fx_rates, str(event["currency"]), str(event["event_date"])
        )
        usd_amount = clean_zero(float(event["amount"]) * spot_rate)
        event_type = str(event["event_type"])
        if event_type == "CAPITAL_CONTRIBUTION":
            contributions_usd = clean_zero(contributions_usd + usd_amount)
        elif event_type == "DIVIDEND":
            dividends_usd = clean_zero(dividends_usd + usd_amount)

    return contributions_usd, dividends_usd


def translate_entity_balance_sheet(
    entity_id: str,
    currency: str,
    period_end: str,
    tables: dict[str, pd.DataFrame],
    net_income_2025_usd: float,
) -> pd.DataFrame:
    """Build the post-closing translated USD balance sheet for one entity and date."""
    values = translate_bs_assets_and_liabilities(
        entity_id=entity_id,
        currency=currency,
        period_end=period_end,
        trial_balances=tables["data_trial_balances"],
        chart_of_accounts=tables["data_chart_of_accounts"],
        fx_rates=tables["data_fx_rates"],
    )

    opening_eq = tables["data_opening_translated_equity"]
    entity_open = opening_eq.loc[
        (opening_eq["entity_id"] == entity_id) & (opening_eq["as_of"] == "2024-12-31")
    ].set_index("component")["amount_usd"]

    open_share_capital = clean_zero(-float(entity_open["SHARE_CAPITAL"]))
    open_retained_earnings = clean_zero(-float(entity_open["RETAINED_EARNINGS"]))

    if period_end == "2024-12-31":
        share_capital = open_share_capital
        retained_earnings = open_retained_earnings
    elif period_end == "2025-12-31":
        contributions_usd, dividends_usd = compute_equity_events_usd(
            entity_id=entity_id,
            equity_events=tables["data_equity_events"],
            fx_rates=tables["data_fx_rates"],
        )
        share_capital = clean_zero(open_share_capital + contributions_usd)
        retained_earnings = clean_zero(
            open_retained_earnings + net_income_2025_usd - dividends_usd
        )
    else:
        raise ValueError(f"Unsupported period_end: {period_end}")

    net_assets = clean_zero(values["Total assets"] - values["Total liabilities"])
    cta = clean_zero(net_assets - (share_capital + retained_earnings))
    total_equity = clean_zero(share_capital + retained_earnings + cta)
    total_liabilities_and_equity = clean_zero(
        values["Total liabilities"] + total_equity
    )

    values["Share capital"] = share_capital
    values["Retained earnings"] = retained_earnings
    values["Cumulative translation adjustment"] = cta
    values["Total equity"] = total_equity
    values["Total liabilities and equity"] = total_liabilities_and_equity

    rows = [
        {
            "entity_id": entity_id,
            "period_end": period_end,
            "line_item": item,
            "amount_usd": values[item],
        }
        for item in BALANCE_SHEET_LINE_ITEMS
    ]
    return pd.DataFrame(rows)


def build_all_balance_sheets(
    tables: dict[str, pd.DataFrame], income_statements: pd.DataFrame
) -> pd.DataFrame:
    """Translate 2024-12-31 and 2025-12-31 balance sheets into USD for all entities."""
    entities = tables["data_entities"]
    net_income_map = (
        income_statements.loc[income_statements["line_item"] == "Net income"]
        .set_index("entity_id")["amount_usd"]
        .to_dict()
    )

    frames: list[pd.DataFrame] = []
    for period_end in ("2024-12-31", "2025-12-31"):
        for _, row in entities.iterrows():
            entity_id = str(row["entity_id"])
            frames.append(
                translate_entity_balance_sheet(
                    entity_id=entity_id,
                    currency=str(row["functional_currency"]),
                    period_end=period_end,
                    tables=tables,
                    net_income_2025_usd=float(net_income_map[entity_id]),
                )
            )
    return pd.concat(frames, ignore_index=True)


def build_eliminations(
    tables: dict[str, pd.DataFrame], entity_balance_sheets: pd.DataFrame
) -> pd.DataFrame:
    """Construct all consolidation elimination entries (debit positive, credit negative)."""
    fx_rates = tables["data_fx_rates"]
    ic_balances = tables["data_intercompany_balances"]
    ic_transactions = tables["data_intercompany_transactions"]
    equity_events = tables["data_equity_events"]
    entities = tables["data_entities"]

    subsidiary_ids = (
        entities.loc[entities["parent_entity_id"].notna(), "entity_id"]
        .astype(str)
        .tolist()
    )

    rows: list[dict[str, object]] = []

    def add_entry(
        period_end: str,
        elimination: str,
        debit_line_item: str,
        credit_line_item: str,
        amount_usd: float,
    ) -> None:
        """Append debit (+) and credit (-) rows for a double-entry elimination."""
        amt = clean_zero(amount_usd)
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": debit_line_item,
                "amount_usd": amt,
            }
        )
        rows.append(
            {
                "period_end": period_end,
                "elimination": elimination,
                "line_item": credit_line_item,
                "amount_usd": clean_zero(-amt),
            }
        )

    for period_end in ("2024-12-31", "2025-12-31"):
        # 1. Intercompany loan elimination at each balance-sheet date
        loans = ic_balances.loc[
            (ic_balances["as_of"] == period_end) & (ic_balances["instrument"] == "LOAN")
        ]
        loan_usd = 0.0
        for _, loan in loans.iterrows():
            rate = get_closing_rate(
                fx_rates, str(loan["denomination_currency"]), period_end
            )
            loan_usd = clean_zero(loan_usd + float(loan["amount"]) * rate)
        add_entry(
            period_end=period_end,
            elimination="Intercompany loan",
            debit_line_item="Intercompany loan payable",
            credit_line_item="Intercompany loan receivable",
            amount_usd=loan_usd,
        )

        if period_end == "2025-12-31":
            # 2. Intercompany interest elimination
            interest_tx = ic_transactions.loc[
                (ic_transactions["period_end"] == period_end)
                & (ic_transactions["transaction_type"] == "INTEREST")
            ]
            interest_usd = 0.0
            for _, tx in interest_tx.iterrows():
                rate = get_average_rate(
                    fx_rates,
                    str(tx["denomination_currency"]),
                    str(tx["period_start"]),
                    str(tx["period_end"]),
                )
                interest_usd = clean_zero(interest_usd + float(tx["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany interest",
                debit_line_item="Interest income - intercompany",
                credit_line_item="Interest expense - intercompany",
                amount_usd=interest_usd,
            )

            # 3. Intercompany sales of goods elimination
            sales_tx = ic_transactions.loc[
                (ic_transactions["period_end"] == period_end)
                & (ic_transactions["transaction_type"] == "SALE_OF_GOODS")
            ]
            sales_usd = 0.0
            for _, tx in sales_tx.iterrows():
                rate = get_average_rate(
                    fx_rates,
                    str(tx["denomination_currency"]),
                    str(tx["period_start"]),
                    str(tx["period_end"]),
                )
                sales_usd = clean_zero(sales_usd + float(tx["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany sales of goods",
                debit_line_item="Revenue - intercompany",
                credit_line_item="Cost of goods sold",
                amount_usd=sales_usd,
            )

            # 4. Intercompany dividends elimination
            ic_divs = equity_events.loc[
                (equity_events["event_type"] == "DIVIDEND")
                & (equity_events["counterparty_entity_id"].notna())
            ]
            ic_div_usd = 0.0
            for _, ev in ic_divs.iterrows():
                rate = get_spot_rate(
                    fx_rates, str(ev["currency"]), str(ev["event_date"])
                )
                ic_div_usd = clean_zero(ic_div_usd + float(ev["amount"]) * rate)
            add_entry(
                period_end=period_end,
                elimination="Intercompany dividends",
                debit_line_item="Dividend income - intercompany",
                credit_line_item="Dividends declared",
                amount_usd=ic_div_usd,
            )

        # 5. Investment in subsidiaries vs subsidiaries' historical USD share capital
        sub_share_capital = float(
            entity_balance_sheets.loc[
                (entity_balance_sheets["period_end"] == period_end)
                & (entity_balance_sheets["entity_id"].isin(subsidiary_ids))
                & (entity_balance_sheets["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        add_entry(
            period_end=period_end,
            elimination="Investment in subsidiaries",
            debit_line_item="Share capital",
            credit_line_item="Investment in subsidiaries",
            amount_usd=sub_share_capital,
        )

    return pd.DataFrame(rows)


def build_consolidated_income_statement(
    entity_income_statements: pd.DataFrame, eliminations: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate entity income statements and apply 2025 consolidation eliminations."""
    summed = entity_income_statements.groupby("line_item", sort=False)[
        "amount_usd"
    ].sum()
    elims_2025 = (
        eliminations.loc[eliminations["period_end"] == "2025-12-31"]
        .groupby("line_item")["amount_usd"]
        .sum()
    )

    def net_is_item(line_item: str) -> float:
        """Apply debit/credit elimination to an income statement presentation line."""
        base = float(summed.get(line_item, 0.0))
        elim_drcr = float(elims_2025.get(line_item, 0.0))
        return clean_zero(base - elim_drcr)

    revenue = clean_zero(
        net_is_item("Revenue - third parties") + net_is_item("Revenue - intercompany")
    )
    cogs = net_is_item("Cost of goods sold")
    sga = net_is_item("Selling general and administrative expenses")
    depreciation = net_is_item("Depreciation expense")
    interest_expense = clean_zero(
        net_is_item("Interest income - intercompany")
        + net_is_item("Interest expense - external")
        + net_is_item("Interest expense - intercompany")
    )
    fx_gain_loss = net_is_item("Foreign exchange transaction gain (loss)")
    income_tax = net_is_item("Income tax expense")
    dividend_income = net_is_item("Dividend income - intercompany")

    net_income = clean_zero(
        revenue
        + cogs
        + sga
        + depreciation
        + interest_expense
        + fx_gain_loss
        + dividend_income
        + income_tax
    )

    values = {
        "Revenue": revenue,
        "Cost of goods sold": cogs,
        "Selling general and administrative expenses": sga,
        "Depreciation expense": depreciation,
        "Interest expense": interest_expense,
        "Foreign exchange transaction gain (loss)": fx_gain_loss,
        "Income tax expense": income_tax,
        "Net income": net_income,
    }
    return pd.DataFrame(
        [{"line_item": item, "amount_usd": values[item]} for item in CONSOLIDATED_IS_LINE_ITEMS]
    )


def build_consolidated_balance_sheet(
    entity_balance_sheets: pd.DataFrame, eliminations: pd.DataFrame
) -> pd.DataFrame:
    """Aggregate entity balance sheets and apply consolidation eliminations at both dates."""
    frames: list[pd.DataFrame] = []

    for period_end in ("2024-12-31", "2025-12-31"):
        summed = (
            entity_balance_sheets.loc[
                entity_balance_sheets["period_end"] == period_end
            ]
            .groupby("line_item", sort=False)["amount_usd"]
            .sum()
        )
        elims = (
            eliminations.loc[eliminations["period_end"] == period_end]
            .groupby("line_item")["amount_usd"]
            .sum()
        )

        def net_asset(line_item: str) -> float:
            """Apply debit/credit elimination to a positive-presented asset line."""
            return clean_zero(
                float(summed.get(line_item, 0.0)) + float(elims.get(line_item, 0.0))
            )

        def net_credit_item(line_item: str) -> float:
            """Apply debit/credit elimination to a positive-presented liability/equity line."""
            return clean_zero(
                float(summed.get(line_item, 0.0)) - float(elims.get(line_item, 0.0))
            )

        cash = net_asset("Cash and cash equivalents")
        receivables = net_asset("Trade receivables")
        inventories = net_asset("Inventories")
        ppe_net = net_asset("Property plant and equipment - net")
        inv_subs = net_asset("Investment in subsidiaries")
        ic_loan_rec = net_asset("Intercompany loan receivable")
        total_assets = clean_zero(
            cash + receivables + inventories + ppe_net + inv_subs + ic_loan_rec
        )

        payables = net_credit_item("Trade payables")
        taxes_payable = net_credit_item("Income taxes payable")
        lt_debt = net_credit_item("Long-term debt")
        ic_loan_pay = net_credit_item("Intercompany loan payable")
        total_liabilities = clean_zero(
            payables + taxes_payable + lt_debt + ic_loan_pay
        )

        share_capital = net_credit_item("Share capital")
        retained_earnings = net_credit_item("Retained earnings")
        aoci = net_credit_item("Cumulative translation adjustment")
        total_equity = clean_zero(share_capital + retained_earnings + aoci)
        total_liabilities_and_equity = clean_zero(total_liabilities + total_equity)

        values = {
            "Cash and cash equivalents": cash,
            "Trade receivables": receivables,
            "Inventories": inventories,
            "Property plant and equipment - net": ppe_net,
            "Total assets": total_assets,
            "Trade payables": payables,
            "Income taxes payable": taxes_payable,
            "Long-term debt": lt_debt,
            "Total liabilities": total_liabilities,
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": aoci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_liabilities_and_equity,
        }
        frames.append(
            pd.DataFrame(
                [
                    {
                        "period_end": period_end,
                        "line_item": item,
                        "amount_usd": values[item],
                    }
                    for item in CONSOLIDATED_BS_LINE_ITEMS
                ]
            )
        )

    return pd.concat(frames, ignore_index=True)


def build_equity_rollforward(
    tables: dict[str, pd.DataFrame],
    consolidated_bs: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    eliminations: pd.DataFrame,
) -> pd.DataFrame:
    """Build the 2025 consolidated statement of changes in equity roll-forward."""
    bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    is_idx = consolidated_is.set_index("line_item")["amount_usd"]

    open_sc = float(bs_idx.loc[("2024-12-31", "Share capital")])
    open_re = float(bs_idx.loc[("2024-12-31", "Retained earnings")])
    open_aoci = float(
        bs_idx.loc[("2024-12-31", "Accumulated other comprehensive income")]
    )

    close_aoci_bs = float(
        bs_idx.loc[("2025-12-31", "Accumulated other comprehensive income")]
    )
    oci_2025 = clean_zero(close_aoci_bs - open_aoci)
    net_income_2025 = float(is_idx.loc["Net income"])

    total_entity_divs_usd = 0.0
    for _, ev in tables["data_equity_events"].iterrows():
        if str(ev["event_type"]) == "DIVIDEND":
            spot_rate = get_spot_rate(
                tables["data_fx_rates"], str(ev["currency"]), str(ev["event_date"])
            )
            total_entity_divs_usd = clean_zero(
                total_entity_divs_usd + float(ev["amount"]) * spot_rate
            )

    div_elim_cr = float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["line_item"] == "Dividends declared"),
            "amount_usd",
        ].sum()
    )
    consolidated_dividends = clean_zero(-total_entity_divs_usd - div_elim_cr)

    component_movements: dict[str, dict[str, float]] = {
        "Share capital": {
            "Opening balance": clean_zero(open_sc),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": 0.0,
        },
        "Retained earnings": {
            "Opening balance": clean_zero(open_re),
            "Net income": clean_zero(net_income_2025),
            "Dividends declared": consolidated_dividends,
            "Other comprehensive income": 0.0,
        },
        "Accumulated other comprehensive income": {
            "Opening balance": clean_zero(open_aoci),
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": oci_2025,
        },
    }

    for comp in (
        "Share capital",
        "Retained earnings",
        "Accumulated other comprehensive income",
    ):
        moves = component_movements[comp]
        moves["Closing balance"] = clean_zero(
            moves["Opening balance"]
            + moves["Net income"]
            + moves["Dividends declared"]
            + moves["Other comprehensive income"]
        )

    component_movements["Total equity"] = {
        line: clean_zero(
            component_movements["Share capital"][line]
            + component_movements["Retained earnings"][line]
            + component_movements["Accumulated other comprehensive income"][line]
        )
        for line in EQUITY_ROLLFORWARD_LINE_ITEMS
    }

    rows: list[dict[str, object]] = []
    for comp in EQUITY_ROLLFORWARD_COMPONENTS:
        for line in EQUITY_ROLLFORWARD_LINE_ITEMS:
            rows.append(
                {
                    "component": comp,
                    "line_item": line,
                    "amount_usd": component_movements[comp][line],
                }
            )
    return pd.DataFrame(rows)


def build_entity_ppe_rollforward_usd(
    entity_id: str,
    currency: str,
    ppe_lc: pd.DataFrame,
    fx_rates: pd.DataFrame,
    period_start: str = "2025-01-01",
    period_end: str = "2025-12-31",
) -> pd.DataFrame:
    """Translate a single entity's 2025 PP&E roll-forward into USD with FX differences."""
    r_open = get_closing_rate(fx_rates, currency, "2024-12-31")
    r_close = get_closing_rate(fx_rates, currency, period_end)
    r_avg = get_average_rate(fx_rates, currency, period_start, period_end)

    ent_ppe = ppe_lc.loc[
        (ppe_lc["entity_id"] == entity_id) & (ppe_lc["period_end"] == period_end)
    ].set_index(["component", "movement"])["amount_lc"]

    gross_open = clean_zero(float(ent_ppe.loc[("GROSS", "OPENING")]) * r_open)
    gross_add = clean_zero(float(ent_ppe.loc[("GROSS", "ADDITIONS")]) * r_avg)
    gross_close = clean_zero(float(ent_ppe.loc[("GROSS", "CLOSING")]) * r_close)
    gross_fx = clean_zero(gross_close - (gross_open + gross_add))

    acc_open = clean_zero(
        float(ent_ppe.loc[("ACCUMULATED_DEPRECIATION", "OPENING")]) * r_open
    )
    acc_dep = clean_zero(
        float(ent_ppe.loc[("ACCUMULATED_DEPRECIATION", "DEPRECIATION")]) * r_avg
    )
    acc_close = clean_zero(
        float(ent_ppe.loc[("ACCUMULATED_DEPRECIATION", "CLOSING")]) * r_close
    )
    acc_fx = clean_zero(acc_close - (acc_open + acc_dep))

    comp_values: dict[str, dict[str, float]] = {
        "Gross cost": {
            "Opening balance": gross_open,
            "Additions": gross_add,
            "Depreciation": 0.0,
            "Foreign exchange translation difference": gross_fx,
            "Closing balance": gross_close,
        },
        "Accumulated depreciation": {
            "Opening balance": acc_open,
            "Additions": 0.0,
            "Depreciation": acc_dep,
            "Foreign exchange translation difference": acc_fx,
            "Closing balance": acc_close,
        },
    }
    comp_values["Net book value"] = {
        line: clean_zero(
            comp_values["Gross cost"][line]
            + comp_values["Accumulated depreciation"][line]
        )
        for line in PPE_ROLLFORWARD_LINE_ITEMS
    }

    rows: list[dict[str, object]] = []
    for comp in PPE_ROLLFORWARD_COMPONENTS:
        for line in PPE_ROLLFORWARD_LINE_ITEMS:
            rows.append(
                {
                    "entity_id": entity_id,
                    "component": comp,
                    "line_item": line,
                    "amount_usd": comp_values[comp][line],
                }
            )
    return pd.DataFrame(rows)


def build_ppe_rollforward_usd(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Build the 2025 USD PP&E roll-forward for each entity and for GROUP."""
    entities = tables["data_entities"]
    entity_frames = [
        build_entity_ppe_rollforward_usd(
            entity_id=str(row["entity_id"]),
            currency=str(row["functional_currency"]),
            ppe_lc=tables["data_ppe_rollforward_lc"],
            fx_rates=tables["data_fx_rates"],
        )
        for _, row in entities.iterrows()
    ]
    all_entities_df = pd.concat(entity_frames, ignore_index=True)

    group_rows: list[dict[str, object]] = []
    grouped = all_entities_df.groupby(["component", "line_item"], sort=False)[
        "amount_usd"
    ].sum()
    for comp in PPE_ROLLFORWARD_COMPONENTS:
        for line in PPE_ROLLFORWARD_LINE_ITEMS:
            group_rows.append(
                {
                    "entity_id": "GROUP",
                    "component": comp,
                    "line_item": line,
                    "amount_usd": clean_zero(float(grouped.loc[(comp, line)])),
                }
            )

    return pd.concat([all_entities_df, pd.DataFrame(group_rows)], ignore_index=True)


def compute_entity_cash_flow_components(
    entity_id: str,
    currency: str,
    tables: dict[str, pd.DataFrame],
    period_start: str = "2025-01-01",
    period_end: str = "2025-12-31",
) -> dict[str, float]:
    """Compute 2025 cash flow components and FX effect on cash for a single entity in USD."""
    fx_rates = tables["data_fx_rates"]
    trial_balances = tables["data_trial_balances"]
    equity_events = tables["data_equity_events"]
    ppe_lc = tables["data_ppe_rollforward_lc"]

    r_open = get_closing_rate(fx_rates, currency, "2024-12-31")
    r_close = get_closing_rate(fx_rates, currency, period_end)
    r_avg = get_average_rate(fx_rates, currency, period_start, period_end)

    tb24 = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == "2024-12-31")
    ].set_index("account_id")["amount_lc"]
    tb25 = trial_balances.loc[
        (trial_balances["entity_id"] == entity_id)
        & (trial_balances["period_end"] == period_end)
    ].set_index("account_id")["amount_lc"]

    # Non-cash income statement adjustments (debits positive in TB)
    depreciation_lc = float(tb25.get(6100, 0.0))
    fx_remeasurement_loss_lc = float(tb25.get(7200, 0.0))

    # Working capital changes in LC (asset increase = outflow -, liability increase = inflow +)
    d_ar_lc = -(float(tb25.get(1100, 0.0)) - float(tb24.get(1100, 0.0)))
    d_inv_lc = -(float(tb25.get(1200, 0.0)) - float(tb24.get(1200, 0.0)))
    d_ap_lc = (-float(tb25.get(2000, 0.0))) - (-float(tb24.get(2000, 0.0)))
    d_tax_lc = (-float(tb25.get(2100, 0.0))) - (-float(tb24.get(2100, 0.0)))

    # Capital expenditures from PP&E sub-ledger additions (cash outflow -)
    ent_ppe = ppe_lc.loc[
        (ppe_lc["entity_id"] == entity_id) & (ppe_lc["period_end"] == period_end)
    ].set_index(["component", "movement"])["amount_lc"]
    capex_lc = -float(ent_ppe.loc[("GROSS", "ADDITIONS")])

    # External long-term debt cash movement (account 2500; credit negative in TB)
    d_lt_debt_lc = (-float(tb25.get(2500, 0.0))) - (-float(tb24.get(2500, 0.0)))
    debt_proceeds_lc = max(d_lt_debt_lc, 0.0)
    debt_repayments_lc = min(d_lt_debt_lc, 0.0)

    # Local-currency net income for FX reconciliation
    chart_of_accounts = tables["data_chart_of_accounts"]
    is_ids = chart_of_accounts.loc[
        chart_of_accounts["statement"] == "IS", "account_id"
    ].tolist()
    ni_lc = -sum(float(tb25.get(int(aid), 0.0)) for aid in is_ids)

    cfo_lc = (
        ni_lc
        + depreciation_lc
        + fx_remeasurement_loss_lc
        + d_ar_lc
        + d_inv_lc
        + d_ap_lc
        + d_tax_lc
    )
    inv_sub_lc = -(float(tb25.get(1600, 0.0)) - float(tb24.get(1600, 0.0)))
    cfi_lc = capex_lc + inv_sub_lc

    cash_open_lc = float(tb24.get(1000, 0.0))
    fx_on_cash = (
        cash_open_lc * (r_close - r_open)
        + (cfo_lc + cfi_lc + d_lt_debt_lc) * (r_close - r_avg)
    )

    ent_events = equity_events.loc[equity_events["entity_id"] == entity_id]
    for _, ev in ent_events.iterrows():
        spot_rate = get_spot_rate(
            fx_rates, str(ev["currency"]), str(ev["event_date"])
        )
        sign = 1.0 if str(ev["event_type"]) == "CAPITAL_CONTRIBUTION" else -1.0
        fx_on_cash += (sign * float(ev["amount"])) * (r_close - spot_rate)

    return {
        "depreciation_usd": clean_zero(depreciation_lc * r_avg),
        "fx_loss_usd": clean_zero(fx_remeasurement_loss_lc * r_avg),
        "d_ar_usd": clean_zero(d_ar_lc * r_avg),
        "d_inv_usd": clean_zero(d_inv_lc * r_avg),
        "d_ap_usd": clean_zero(d_ap_lc * r_avg),
        "d_tax_usd": clean_zero(d_tax_lc * r_avg),
        "capex_usd": clean_zero(capex_lc * r_avg),
        "debt_proceeds_usd": clean_zero(debt_proceeds_lc * r_avg),
        "debt_repayments_usd": clean_zero(debt_repayments_lc * r_avg),
        "fx_on_cash_usd": clean_zero(fx_on_cash),
    }


def build_consolidated_cash_flow(
    tables: dict[str, pd.DataFrame],
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
) -> pd.DataFrame:
    """Build the 2025 US GAAP consolidated statement of cash flows (indirect method)."""
    entities = tables["data_entities"]
    per_entity = [
        compute_entity_cash_flow_components(
            entity_id=str(row["entity_id"]),
            currency=str(row["functional_currency"]),
            tables=tables,
        )
        for _, row in entities.iterrows()
    ]

    def sum_field(field: str) -> float:
        """Sum a translated cash flow component across all group entities."""
        return clean_zero(sum(item[field] for item in per_entity))

    is_idx = consolidated_is.set_index("line_item")["amount_usd"]
    bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    rf_idx = equity_rollforward.set_index(["component", "line_item"])["amount_usd"]

    net_income = clean_zero(float(is_idx.loc["Net income"]))
    depreciation = sum_field("depreciation_usd")
    fx_remeas_loss = sum_field("fx_loss_usd")
    d_ar = sum_field("d_ar_usd")
    d_inv = sum_field("d_inv_usd")
    d_ap = sum_field("d_ap_usd")
    d_tax = sum_field("d_tax_usd")

    cfo = clean_zero(
        net_income + depreciation + fx_remeas_loss + d_ar + d_inv + d_ap + d_tax
    )

    capex = sum_field("capex_usd")
    cfi = capex

    debt_proceeds = sum_field("debt_proceeds_usd")
    debt_repayments = sum_field("debt_repayments_usd")
    dividends_paid = clean_zero(
        float(rf_idx.loc[("Retained earnings", "Dividends declared")])
    )
    cff = clean_zero(debt_proceeds + debt_repayments + dividends_paid)

    fx_effect = sum_field("fx_on_cash_usd")
    net_change_cash = clean_zero(cfo + cfi + cff + fx_effect)
    cash_begin = clean_zero(
        float(bs_idx.loc[("2024-12-31", "Cash and cash equivalents")])
    )
    cash_end = clean_zero(cash_begin + net_change_cash)

    ar_label = (
        "Increase in trade receivables" if d_ar <= 0 else "Decrease in trade receivables"
    )
    inv_label = "Increase in inventories" if d_inv <= 0 else "Decrease in inventories"
    ap_label = (
        "Increase in trade payables" if d_ap >= 0 else "Decrease in trade payables"
    )
    tax_label = (
        "Increase in income taxes payable"
        if d_tax >= 0
        else "Decrease in income taxes payable"
    )

    rows: list[dict[str, object]] = [
        {"section": "Operating", "line_item": "Net income", "amount_usd": net_income},
        {
            "section": "Operating",
            "line_item": "Depreciation expense",
            "amount_usd": depreciation,
        },
        {
            "section": "Operating",
            "line_item": "Unrealized foreign exchange loss",
            "amount_usd": fx_remeas_loss,
        },
        {"section": "Operating", "line_item": ar_label, "amount_usd": d_ar},
        {"section": "Operating", "line_item": inv_label, "amount_usd": d_inv},
        {"section": "Operating", "line_item": ap_label, "amount_usd": d_ap},
        {"section": "Operating", "line_item": tax_label, "amount_usd": d_tax},
        {
            "section": "Operating",
            "line_item": "Net cash from operating activities",
            "amount_usd": cfo,
        },
        {
            "section": "Investing",
            "line_item": "Capital expenditures",
            "amount_usd": capex,
        },
        {
            "section": "Investing",
            "line_item": "Net cash used in investing activities",
            "amount_usd": cfi,
        },
        {
            "section": "Financing",
            "line_item": "Proceeds from long-term debt",
            "amount_usd": debt_proceeds,
        },
        {
            "section": "Financing",
            "line_item": "Repayments of long-term debt",
            "amount_usd": debt_repayments,
        },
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
            "amount_usd": net_change_cash,
        },
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at beginning of year",
            "amount_usd": cash_begin,
        },
        {
            "section": "Reconciliation",
            "line_item": "Cash and cash equivalents at end of year",
            "amount_usd": cash_end,
        },
    ]
    return pd.DataFrame(rows)


def make_check_row(
    check: str,
    entity_id: str,
    expected: float,
    actual: float,
    tolerance: float = 1e-2,
) -> dict[str, object]:
    """Create a standardized validation check dictionary with PASS/FAIL status."""
    exp_clean = clean_zero(expected)
    act_clean = clean_zero(actual)
    diff = clean_zero(act_clean - exp_clean)
    status = (
        "PASS"
        if bool(np.isclose(act_clean, exp_clean, atol=tolerance, rtol=0.0))
        else "FAIL"
    )
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": exp_clean,
        "actual": act_clean,
        "difference": diff,
        "status": status,
    }


def run_validation_checks(
    tables: dict[str, pd.DataFrame],
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    consolidated_cf: pd.DataFrame,
    ppe_rollforward_usd: pd.DataFrame,
) -> pd.DataFrame:
    """Run all validation checks across Steps 1, 2, and 3."""
    entities = tables["data_entities"]
    entity_ids = entities["entity_id"].astype(str).tolist()
    subsidiary_ids = (
        entities.loc[entities["parent_entity_id"].notna(), "entity_id"]
        .astype(str)
        .tolist()
    )
    trial_balances = tables["data_trial_balances"]
    opening_equity = tables["data_opening_translated_equity"]
    equity_events = tables["data_equity_events"]
    ppe_lc = tables["data_ppe_rollforward_lc"]
    check_rows: list[dict[str, object]] = []

    # 1. Every trial balance sums to zero
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entity_ids:
            tb_sum = float(
                trial_balances.loc[
                    (trial_balances["entity_id"] == entity_id)
                    & (trial_balances["period_end"] == period_end),
                    "amount_lc",
                ].sum()
            )
            check_rows.append(
                make_check_row(
                    check=f"Trial balance sums to zero ({period_end})",
                    entity_id=entity_id,
                    expected=0.0,
                    actual=tb_sum,
                    tolerance=1e-6,
                )
            )

    # 2. Every entity translated balance sheet balances at both dates
    bs_idx = entity_balance_sheets.set_index(["entity_id", "period_end", "line_item"])[
        "amount_usd"
    ]
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entity_ids:
            total_assets = float(bs_idx.loc[(entity_id, period_end, "Total assets")])
            total_l_and_e = float(
                bs_idx.loc[(entity_id, period_end, "Total liabilities and equity")]
            )
            check_rows.append(
                make_check_row(
                    check=f"Translated balance sheet balances ({period_end})",
                    entity_id=entity_id,
                    expected=total_assets,
                    actual=total_l_and_e,
                )
            )

    # 3. Computed 2024-12-31 CTA matches opening translated equity CTA
    open_cta_map = (
        opening_equity.loc[
            (opening_equity["as_of"] == "2024-12-31")
            & (opening_equity["component"] == "CTA")
        ]
        .set_index("entity_id")["amount_usd"]
        .to_dict()
    )
    for entity_id in entity_ids:
        expected_cta = -float(open_cta_map[entity_id])
        actual_cta = float(
            bs_idx.loc[(entity_id, "2024-12-31", "Cumulative translation adjustment")]
        )
        check_rows.append(
            make_check_row(
                check="2024-12-31 CTA matches opening translated equity",
                entity_id=entity_id,
                expected=expected_cta,
                actual=actual_cta,
            )
        )

    # 4. 2025 dividends declared in TB match equity events (LC)
    for entity_id in entity_ids:
        tb_div = trial_balances.loc[
            (trial_balances["entity_id"] == entity_id)
            & (trial_balances["period_end"] == "2025-12-31")
            & (trial_balances["account_id"] == 3150),
            "amount_lc",
        ]
        actual_div_lc = float(tb_div.iloc[0]) if not tb_div.empty else 0.0
        expected_div_lc = float(
            equity_events.loc[
                (equity_events["entity_id"] == entity_id)
                & (equity_events["event_type"] == "DIVIDEND"),
                "amount",
            ].sum()
        )
        check_rows.append(
            make_check_row(
                check="2025 dividends in TB match equity events (LC)",
                entity_id=entity_id,
                expected=expected_div_lc,
                actual=actual_div_lc,
                tolerance=1e-6,
            )
        )

    # 5. Every elimination entry nets to zero
    for (period_end, elim_name), grp in eliminations.groupby(
        ["period_end", "elimination"], sort=False
    ):
        check_rows.append(
            make_check_row(
                check=f"Elimination nets to zero: {elim_name} ({period_end})",
                entity_id="GROUP",
                expected=0.0,
                actual=float(grp["amount_usd"].sum()),
            )
        )

    # 6. Intercompany reciprocal accounts reconcile before elimination
    is_idx = entity_income_statements.set_index(["entity_id", "line_item"])["amount_usd"]
    for period_end in ("2024-12-31", "2025-12-31"):
        us_loan = float(bs_idx.loc[("US01", period_end, "Intercompany loan receivable")])
        br_loan = float(bs_idx.loc[("BR01", period_end, "Intercompany loan payable")])
        check_rows.append(
            make_check_row(
                check=f"IC loan receivable equals payable ({period_end})",
                entity_id="GROUP",
                expected=us_loan,
                actual=br_loan,
            )
        )

        us_inv = float(bs_idx.loc[("US01", period_end, "Investment in subsidiaries")])
        subs_sc = float(
            entity_balance_sheets.loc[
                (entity_balance_sheets["period_end"] == period_end)
                & (entity_balance_sheets["entity_id"].isin(subsidiary_ids))
                & (entity_balance_sheets["line_item"] == "Share capital"),
                "amount_usd",
            ].sum()
        )
        check_rows.append(
            make_check_row(
                check=f"Investment in subsidiaries equals sub share capital ({period_end})",
                entity_id="GROUP",
                expected=us_inv,
                actual=subs_sc,
            )
        )

    us_ic_int = float(is_idx.loc[("US01", "Interest income - intercompany")])
    br_ic_int = -float(is_idx.loc[("BR01", "Interest expense - intercompany")])
    check_rows.append(
        make_check_row(
            check="IC interest income equals IC interest expense (2025)",
            entity_id="GROUP",
            expected=us_ic_int,
            actual=br_ic_int,
        )
    )

    us_ic_rev = float(is_idx.loc[("US01", "Revenue - intercompany")])
    sales_elim_cr = -float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["elimination"] == "Intercompany sales of goods")
            & (eliminations["line_item"] == "Cost of goods sold"),
            "amount_usd",
        ].sum()
    )
    check_rows.append(
        make_check_row(
            check="IC revenue equals IC purchases in COGS (2025)",
            entity_id="GROUP",
            expected=us_ic_rev,
            actual=sales_elim_cr,
        )
    )

    us_ic_div = float(is_idx.loc[("US01", "Dividend income - intercompany")])
    div_elim_cr = -float(
        eliminations.loc[
            (eliminations["period_end"] == "2025-12-31")
            & (eliminations["elimination"] == "Intercompany dividends")
            & (eliminations["line_item"] == "Dividends declared"),
            "amount_usd",
        ].sum()
    )
    check_rows.append(
        make_check_row(
            check="IC dividend income equals sub dividends to parent (2025)",
            entity_id="GROUP",
            expected=us_ic_div,
            actual=div_elim_cr,
        )
    )

    # 7. Consolidated balance sheet balances at both dates
    cons_bs_idx = consolidated_bs.set_index(["period_end", "line_item"])["amount_usd"]
    for period_end in ("2024-12-31", "2025-12-31"):
        cons_assets = float(cons_bs_idx.loc[(period_end, "Total assets")])
        cons_l_and_e = float(
            cons_bs_idx.loc[(period_end, "Total liabilities and equity")]
        )
        check_rows.append(
            make_check_row(
                check=f"Consolidated balance sheet balances ({period_end})",
                entity_id="GROUP",
                expected=cons_assets,
                actual=cons_l_and_e,
            )
        )

    # 8. Each closing balance in equity roll-forward equals 2025-12-31 consolidated balance sheet
    rf_closing = (
        equity_rollforward.loc[equity_rollforward["line_item"] == "Closing balance"]
        .set_index("component")["amount_usd"]
        .to_dict()
    )
    for comp in EQUITY_ROLLFORWARD_COMPONENTS:
        bs_val = float(cons_bs_idx.loc[("2025-12-31", comp)])
        rf_val = float(rf_closing[comp])
        check_rows.append(
            make_check_row(
                check=f"Equity roll-forward closing matches BS: {comp}",
                entity_id="GROUP",
                expected=bs_val,
                actual=rf_val,
            )
        )

    # 9. Cash flow statement checks
    cf_idx = consolidated_cf.set_index("line_item")["amount_usd"]
    cfo = float(cf_idx.loc["Net cash from operating activities"])
    cfi = float(cf_idx.loc["Net cash used in investing activities"])
    cff = float(cf_idx.loc["Net cash from financing activities"])
    fx_cash = float(
        cf_idx.loc["Effect of exchange rate changes on cash and cash equivalents"]
    )
    net_change = float(cf_idx.loc["Net change in cash and cash equivalents"])
    cash_beg = float(cf_idx.loc["Cash and cash equivalents at beginning of year"])
    cash_end = float(cf_idx.loc["Cash and cash equivalents at end of year"])

    check_rows.append(
        make_check_row(
            check="Cash flow: Operating + Investing + Financing + FX = Net change",
            entity_id="GROUP",
            expected=net_change,
            actual=cfo + cfi + cff + fx_cash,
        )
    )
    check_rows.append(
        make_check_row(
            check="Cash flow: Beginning cash + Net change = Ending cash",
            entity_id="GROUP",
            expected=cash_end,
            actual=cash_beg + net_change,
        )
    )
    check_rows.append(
        make_check_row(
            check="Cash flow: Beginning cash equals 2024-12-31 consolidated BS cash",
            entity_id="GROUP",
            expected=float(cons_bs_idx.loc[("2024-12-31", "Cash and cash equivalents")]),
            actual=cash_beg,
        )
    )
    check_rows.append(
        make_check_row(
            check="Cash flow: Ending cash equals 2025-12-31 consolidated BS cash",
            entity_id="GROUP",
            expected=float(cons_bs_idx.loc[("2025-12-31", "Cash and cash equivalents")]),
            actual=cash_end,
        )
    )

    # 10. PP&E roll-forward checks (local currency and USD)
    ppe_lc_idx = ppe_lc.set_index(["entity_id", "component", "movement"])["amount_lc"]
    for entity_id in entity_ids:
        gross_lc_sum = (
            float(ppe_lc_idx.loc[(entity_id, "GROSS", "OPENING")])
            + float(ppe_lc_idx.loc[(entity_id, "GROSS", "ADDITIONS")])
            + float(ppe_lc_idx.loc[(entity_id, "GROSS", "DISPOSALS")])
        )
        check_rows.append(
            make_check_row(
                check="PP&E LC gross roll-forward reconciles",
                entity_id=entity_id,
                expected=float(ppe_lc_idx.loc[(entity_id, "GROSS", "CLOSING")]),
                actual=gross_lc_sum,
                tolerance=1e-6,
            )
        )
        acc_lc_sum = (
            float(ppe_lc_idx.loc[(entity_id, "ACCUMULATED_DEPRECIATION", "OPENING")])
            + float(
                ppe_lc_idx.loc[(entity_id, "ACCUMULATED_DEPRECIATION", "DEPRECIATION")]
            )
            + float(ppe_lc_idx.loc[(entity_id, "ACCUMULATED_DEPRECIATION", "DISPOSALS")])
        )
        check_rows.append(
            make_check_row(
                check="PP&E LC accumulated depreciation roll-forward reconciles",
                entity_id=entity_id,
                expected=float(
                    ppe_lc_idx.loc[(entity_id, "ACCUMULATED_DEPRECIATION", "CLOSING")]
                ),
                actual=acc_lc_sum,
                tolerance=1e-6,
            )
        )

    ppe_usd_idx = ppe_rollforward_usd.set_index(["entity_id", "component", "line_item"])[
        "amount_usd"
    ]
    for entity_id in [*entity_ids, "GROUP"]:
        for comp in PPE_ROLLFORWARD_COMPONENTS:
            rf_sum = (
                float(ppe_usd_idx.loc[(entity_id, comp, "Opening balance")])
                + float(ppe_usd_idx.loc[(entity_id, comp, "Additions")])
                + float(ppe_usd_idx.loc[(entity_id, comp, "Depreciation")])
                + float(
                    ppe_usd_idx.loc[
                        (entity_id, comp, "Foreign exchange translation difference")
                    ]
                )
            )
            rf_close = float(ppe_usd_idx.loc[(entity_id, comp, "Closing balance")])
            check_rows.append(
                make_check_row(
                    check=f"PP&E USD roll-forward reconciles: {comp}",
                    entity_id=entity_id,
                    expected=rf_close,
                    actual=rf_sum,
                )
            )

        nbv_close = float(
            ppe_usd_idx.loc[(entity_id, "Net book value", "Closing balance")]
        )
        if entity_id == "GROUP":
            bs_ppe = float(
                cons_bs_idx.loc[("2025-12-31", "Property plant and equipment - net")]
            )
        else:
            bs_ppe = float(
                bs_idx.loc[(entity_id, "2025-12-31", "Property plant and equipment - net")]
            )
        check_rows.append(
            make_check_row(
                check="PP&E closing NBV matches 2025-12-31 balance sheet",
                entity_id=entity_id,
                expected=bs_ppe,
                actual=nbv_close,
            )
        )

    cons_is_idx = consolidated_is.set_index("line_item")["amount_usd"]
    check_rows.append(
        make_check_row(
            check="GROUP PP&E additions match negative CapEx on cash flow statement",
            entity_id="GROUP",
            expected=-float(cf_idx.loc["Capital expenditures"]),
            actual=float(ppe_usd_idx.loc[("GROUP", "Net book value", "Additions")]),
        )
    )
    check_rows.append(
        make_check_row(
            check="GROUP PP&E depreciation matches consolidated income statement",
            entity_id="GROUP",
            expected=float(cons_is_idx.loc["Depreciation expense"]),
            actual=float(ppe_usd_idx.loc[("GROUP", "Net book value", "Depreciation")]),
        )
    )

    return pd.DataFrame(check_rows)


def format_numeric_column(series: pd.Series) -> pd.Series:
    """Format numeric series with two decimal places and no thousands separators."""
    return series.map(lambda x: f"{clean_zero(float(x)):.2f}")


def render_plain_table(df: pd.DataFrame, right_align_cols: set[str]) -> str:
    """Render a DataFrame as an aligned plain-text table without external dependencies."""
    formatted = df.copy()
    for col in formatted.columns:
        if pd.api.types.is_numeric_dtype(formatted[col]):
            formatted[col] = format_numeric_column(formatted[col])
        else:
            formatted[col] = formatted[col].astype(str)

    widths = {
        col: max(len(str(col)), int(formatted[col].map(len).max()))
        for col in formatted.columns
    }

    def format_row(values: list[str]) -> str:
        """Format a single table row with per-column alignment."""
        cells = []
        for col, val in zip(formatted.columns, values):
            if col in right_align_cols:
                cells.append(val.rjust(widths[col]))
            else:
                cells.append(val.ljust(widths[col]))
        return " | ".join(cells)

    header = format_row([str(c) for c in formatted.columns])
    separator = "-+-".join("-" * widths[c] for c in formatted.columns)
    body = [format_row(list(row)) for row in formatted.itertuples(index=False, name=None)]
    return "\n".join([header, separator, *body])


def print_results(
    entities: pd.DataFrame,
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    consolidated_cf: pd.DataFrame,
    ppe_rollforward_usd: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled entity tables, consolidated statements, schedules, and checks."""
    entity_order = entities["entity_id"].astype(str).tolist()

    for period_end in ("2024-12-31", "2025-12-31"):
        sub = entity_balance_sheets.loc[
            entity_balance_sheets["period_end"] == period_end
        ]
        pivoted = (
            sub.pivot(index="line_item", columns="entity_id", values="amount_usd")
            .reindex(index=list(BALANCE_SHEET_LINE_ITEMS), columns=entity_order)
            .reset_index()
        )
        print(f"=== Entity Translated Balance Sheet at {period_end} (USD) ===")
        print(render_plain_table(pivoted, set(entity_order)))
        print()

    is_line_order = entity_income_statements["line_item"].drop_duplicates().tolist()
    pivoted_is = (
        entity_income_statements.pivot(
            index="line_item", columns="entity_id", values="amount_usd"
        )
        .reindex(index=is_line_order, columns=entity_order)
        .reset_index()
    )
    print("=== Entity Translated 2025 Income Statement (USD) ===")
    print(render_plain_table(pivoted_is, set(entity_order)))
    print()

    print("=== Consolidation Eliminations (USD; Debit +, Credit -) ===")
    print(render_plain_table(eliminations, {"amount_usd"}))
    print()

    print("=== Consolidated 2025 Income Statement (USD) ===")
    print(render_plain_table(consolidated_is, {"amount_usd"}))
    print()

    pivoted_cons_bs = (
        consolidated_bs.pivot(
            index="line_item", columns="period_end", values="amount_usd"
        )
        .reindex(
            index=list(CONSOLIDATED_BS_LINE_ITEMS),
            columns=["2024-12-31", "2025-12-31"],
        )
        .reset_index()
    )
    print("=== Consolidated Balance Sheet (USD) ===")
    print(render_plain_table(pivoted_cons_bs, {"2024-12-31", "2025-12-31"}))
    print()

    pivoted_rf = (
        equity_rollforward.pivot(
            index="line_item", columns="component", values="amount_usd"
        )
        .reindex(
            index=list(EQUITY_ROLLFORWARD_LINE_ITEMS),
            columns=list(EQUITY_ROLLFORWARD_COMPONENTS),
        )
        .reset_index()
    )
    print("=== Consolidated 2025 Equity Roll-Forward (USD) ===")
    print(render_plain_table(pivoted_rf, set(EQUITY_ROLLFORWARD_COMPONENTS)))
    print()

    print("=== Consolidated 2025 Statement of Cash Flows (USD) ===")
    print(render_plain_table(consolidated_cf, {"amount_usd"}))
    print()

    ppe_cols = [*entity_order, "GROUP"]
    pivoted_ppe = (
        ppe_rollforward_usd.pivot(
            index=["component", "line_item"], columns="entity_id", values="amount_usd"
        )
        .reindex(
            index=pd.MultiIndex.from_product(
                [PPE_ROLLFORWARD_COMPONENTS, PPE_ROLLFORWARD_LINE_ITEMS],
                names=["component", "line_item"],
            ),
            columns=ppe_cols,
        )
        .reset_index()
    )
    print("=== 2025 Property, Plant and Equipment Roll-Forward (USD) ===")
    print(render_plain_table(pivoted_ppe, set(ppe_cols)))
    print()

    print("=== Validation Checks ===")
    print(render_plain_table(checks, {"expected", "actual", "difference"}))
    print()


def save_outputs(
    output_dir: Path,
    entity_balance_sheets: pd.DataFrame,
    entity_income_statements: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_is: pd.DataFrame,
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    consolidated_cf: pd.DataFrame,
    ppe_rollforward_usd: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Save all Step 1, Step 2, and Step 3 output tables to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    single_amount_tables: tuple[tuple[str, pd.DataFrame], ...] = (
        ("entity_balance_sheet_usd.csv", entity_balance_sheets),
        ("entity_income_statement_usd.csv", entity_income_statements),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", equity_rollforward),
        ("consolidated_cash_flow.csv", consolidated_cf),
        ("ppe_rollforward_usd.csv", ppe_rollforward_usd),
    )

    for file_name, df in single_amount_tables:
        out_df = df.copy()
        out_df["amount_usd"] = format_numeric_column(out_df["amount_usd"])
        out_df.to_csv(output_dir / file_name, index=False)

    checks_out = checks.copy()
    for col in ("expected", "actual", "difference"):
        checks_out[col] = format_numeric_column(checks_out[col])
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def main() -> None:
    """Execute the complete three-statement translation and consolidation model."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn3"

    tables = load_source_tables(data_dir)
    entity_income_statements = build_all_income_statements(tables)
    entity_balance_sheets = build_all_balance_sheets(tables, entity_income_statements)

    eliminations = build_eliminations(tables, entity_balance_sheets)
    consolidated_is = build_consolidated_income_statement(
        entity_income_statements, eliminations
    )
    consolidated_bs = build_consolidated_balance_sheet(
        entity_balance_sheets, eliminations
    )
    equity_rollforward = build_equity_rollforward(
        tables, consolidated_bs, consolidated_is, eliminations
    )

    consolidated_cf = build_consolidated_cash_flow(
        tables, consolidated_is, consolidated_bs, equity_rollforward
    )
    ppe_rollforward_usd = build_ppe_rollforward_usd(tables)

    checks = run_validation_checks(
        tables=tables,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_bs=consolidated_bs,
        consolidated_is=consolidated_is,
        equity_rollforward=equity_rollforward,
        consolidated_cf=consolidated_cf,
        ppe_rollforward_usd=ppe_rollforward_usd,
    )

    print_results(
        entities=tables["data_entities"],
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
        consolidated_cf=consolidated_cf,
        ppe_rollforward_usd=ppe_rollforward_usd,
        checks=checks,
    )
    save_outputs(
        output_dir=output_dir,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
        consolidated_cf=consolidated_cf,
        ppe_rollforward_usd=ppe_rollforward_usd,
        checks=checks,
    )


if __name__ == "__main__":
    main()
'''

with open("turn3.py", "w", encoding="utf-8") as f:
    f.write(code)

import ast, subprocess
tree = ast.parse(code)
classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
missing_doc = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and ast.get_docstring(n) is None]
print("Classes:", classes)
print("Functions missing docstring:", missing_doc)

res = subprocess.run(["python", "turn3.py"], capture_output=True, text=True)
print("Return code:", res.returncode)
print("STDOUT:\n", res.stdout)
if res.stderr:
    print("STDERR:\n", res.stderr)


```

```text
Classes: []
Functions missing docstring: []
Return code: 0
STDOUT:
 === Entity Translated Balance Sheet at 2024-12-31 (USD) ===
line_item                          |          US01 |         UK01 |         DE01 |         FR01 |         BR01 |         JP01
-----------------------------------+---------------+--------------+--------------+--------------+--------------+-------------
Cash and cash equivalents          |  180000000.00 |  50000000.00 |  31200000.00 |  18720000.00 |  14400000.00 |  38400000.00
Trade receivables                  |  150000000.00 |  43750000.00 |  46800000.00 |  31200000.00 |  25600000.00 |  35200000.00
Inventories                        |  120000000.00 |  35000000.00 |  52000000.00 |  26000000.00 |  22400000.00 |  25600000.00
Property plant and equipment - net |  550000000.00 | 150000000.00 | 176800000.00 |  93600000.00 |  83200000.00 |  89600000.00
Investment in subsidiaries         |  496000000.00 |         0.00 |         0.00 |         0.00 |         0.00 |         0.00
Intercompany loan receivable       |   50000000.00 |         0.00 |         0.00 |         0.00 |         0.00 |         0.00
Total assets                       | 1546000000.00 | 278750000.00 | 306800000.00 | 169520000.00 | 145600000.00 | 188800000.00
Trade payables                     |  110000000.00 |  37500000.00 |  41600000.00 |  22880000.00 |  19200000.00 |  28800000.00
Income taxes payable               |   20000000.00 |   6250000.00 |   4160000.00 |   3120000.00 |   2400000.00 |   3840000.00
Long-term debt                     |  600000000.00 |         0.00 |  83200000.00 |         0.00 |         0.00 |  38400000.00
Intercompany loan payable          |          0.00 |         0.00 |         0.00 |         0.00 |  50000000.00 |         0.00
Total liabilities                  |  730000000.00 |  43750000.00 | 128960000.00 |  26000000.00 |  71600000.00 |  71040000.00
Share capital                      |  400000000.00 | 120000000.00 | 120000000.00 |  66000000.00 | 100000000.00 |  90000000.00
Retained earnings                  |  416000000.00 | 140000000.00 |  80000000.00 |  92000000.00 |  15000000.00 |  70000000.00
Cumulative translation adjustment  |          0.00 | -25000000.00 | -22160000.00 | -14480000.00 | -41000000.00 | -42240000.00
Total equity                       |  816000000.00 | 235000000.00 | 177840000.00 | 143520000.00 |  74000000.00 | 117760000.00
Total liabilities and equity       | 1546000000.00 | 278750000.00 | 306800000.00 | 169520000.00 | 145600000.00 | 188800000.00

=== Entity Translated Balance Sheet at 2025-12-31 (USD) ===
line_item                          |          US01 |         UK01 |         DE01 |         FR01 |         BR01 |         JP01
-----------------------------------+---------------+--------------+--------------+--------------+--------------+-------------
Cash and cash equivalents          |  201440000.00 |  50250000.00 |  31737600.00 |  36540000.00 |  25255737.30 |  40475500.00
Trade receivables                  |  162000000.00 |  50920000.00 |  56840000.00 |  37120000.00 |  28125000.00 |  37700000.00
Inventories                        |  128000000.00 |  40200000.00 |  63800000.00 |  27840000.00 |  24218750.00 |  27300000.00
Property plant and equipment - net |  560000000.00 | 167500000.00 | 206480000.00 | 107880000.00 |  85937500.00 |  95550000.00
Investment in subsidiaries         |  506200000.00 |         0.00 |         0.00 |         0.00 |         0.00 |         0.00
Intercompany loan receivable       |   50000000.00 |         0.00 |         0.00 |         0.00 |         0.00 |         0.00
Total assets                       | 1607640000.00 | 308870000.00 | 358857600.00 | 209380000.00 | 163536987.30 | 201025500.00
Trade payables                     |  116000000.00 |  41540000.00 |  49880000.00 |  23780000.00 |  20312500.00 |  30225000.00
Income taxes payable               |   22000000.00 |   7035000.00 |   5220000.00 |   3770000.00 |   2500000.00 |   4225000.00
Long-term debt                     |  550000000.00 |         0.00 |  81200000.00 |         0.00 |         0.00 |  45500000.00
Intercompany loan payable          |          0.00 |         0.00 |         0.00 |         0.00 |  50000000.00 |         0.00
Total liabilities                  |  688000000.00 |  48575000.00 | 136300000.00 |  27550000.00 |  72812500.00 |  79950000.00
Share capital                      |  400000000.00 | 120000000.00 | 120000000.00 |  66000000.00 | 110200000.00 |  90000000.00
Retained earnings                  |  519640000.00 | 146725000.00 | 102946000.00 | 112625000.00 |  24525120.00 |  71360900.00
Cumulative translation adjustment  |          0.00 |  -6430000.00 |   -388400.00 |   3205000.00 | -44000632.70 | -40285400.00
Total equity                       |  919640000.00 | 260295000.00 | 222557600.00 | 181830000.00 |  90724487.30 | 121075500.00
Total liabilities and equity       | 1607640000.00 | 308870000.00 | 358857600.00 | 209380000.00 | 163536987.30 | 201025500.00

=== Entity Translated 2025 Income Statement (USD) ===
line_item                                   |          US01 |          UK01 |          DE01 |          FR01 |          BR01 |          JP01
--------------------------------------------+---------------+---------------+---------------+---------------+---------------+--------------
Revenue - third parties                     | 1200000000.00 |  416000000.00 |  462000000.00 |  286000000.00 |  262144000.00 |  268000000.00
Revenue - intercompany                      |  110000000.00 |          0.00 |          0.00 |          0.00 |          0.00 |          0.00
Cost of goods sold                          | -780000000.00 | -260000000.00 | -319000000.00 | -192500000.00 | -183500800.00 | -180900000.00
Selling general and administrative expenses | -260000000.00 |  -91000000.00 |  -82500000.00 |  -52800000.00 |  -49152000.00 |  -56950000.00
Depreciation expense                        |  -60000000.00 |  -19500000.00 |  -24200000.00 |  -13200000.00 |   -9830400.00 |  -12060000.00
Interest income - intercompany              |    4000000.00 |          0.00 |          0.00 |          0.00 |          0.00 |          0.00
Interest expense - external                 |  -30000000.00 |          0.00 |   -3520000.00 |          0.00 |          0.00 |    -603000.00
Interest expense - intercompany             |          0.00 |          0.00 |          0.00 |          0.00 |   -4000000.00 |          0.00
Foreign exchange transaction gain (loss)    |          0.00 |          0.00 |          0.00 |          0.00 |   -1228800.00 |          0.00
Dividend income - intercompany              |   38280000.00 |          0.00 |          0.00 |          0.00 |          0.00 |          0.00
Income tax expense                          |  -38640000.00 |  -11375000.00 |   -9834000.00 |   -6875000.00 |   -4906880.00 |   -5246100.00
Net income                                  |  183640000.00 |   34125000.00 |   22946000.00 |   20625000.00 |    9525120.00 |   12240900.00

=== Consolidation Eliminations (USD; Debit +, Credit -) ===
period_end | elimination                 | line_item                       |    amount_usd
-----------+-----------------------------+---------------------------------+--------------
2024-12-31 | Intercompany loan           | Intercompany loan payable       |   50000000.00
2024-12-31 | Intercompany loan           | Intercompany loan receivable    |  -50000000.00
2024-12-31 | Investment in subsidiaries  | Share capital                   |  496000000.00
2024-12-31 | Investment in subsidiaries  | Investment in subsidiaries      | -496000000.00
2025-12-31 | Intercompany loan           | Intercompany loan payable       |   50000000.00
2025-12-31 | Intercompany loan           | Intercompany loan receivable    |  -50000000.00
2025-12-31 | Intercompany interest       | Interest income - intercompany  |    4000000.00
2025-12-31 | Intercompany interest       | Interest expense - intercompany |   -4000000.00
2025-12-31 | Intercompany sales of goods | Revenue - intercompany          |  110000000.00
2025-12-31 | Intercompany sales of goods | Cost of goods sold              | -110000000.00
2025-12-31 | Intercompany dividends      | Dividend income - intercompany  |   38280000.00
2025-12-31 | Intercompany dividends      | Dividends declared              |  -38280000.00
2025-12-31 | Investment in subsidiaries  | Share capital                   |  506200000.00
2025-12-31 | Investment in subsidiaries  | Investment in subsidiaries      | -506200000.00

=== Consolidated 2025 Income Statement (USD) ===
line_item                                   |     amount_usd
--------------------------------------------+---------------
Revenue                                     |  2894144000.00
Cost of goods sold                          | -1805900800.00
Selling general and administrative expenses |  -592402000.00
Depreciation expense                        |  -138790400.00
Interest expense                            |   -34123000.00
Foreign exchange transaction gain (loss)    |    -1228800.00
Income tax expense                          |   -76876980.00
Net income                                  |   244822020.00

=== Consolidated Balance Sheet (USD) ===
line_item                              |    2024-12-31 |    2025-12-31
---------------------------------------+---------------+--------------
Cash and cash equivalents              |  332720000.00 |  385698837.30
Trade receivables                      |  332550000.00 |  372705000.00
Inventories                            |  281000000.00 |  311358750.00
Property plant and equipment - net     | 1143200000.00 | 1223347500.00
Total assets                           | 2089470000.00 | 2293110087.30
Trade payables                         |  259980000.00 |  281737500.00
Income taxes payable                   |   39770000.00 |   44750000.00
Long-term debt                         |  721600000.00 |  676700000.00
Total liabilities                      | 1021350000.00 | 1003187500.00
Share capital                          |  400000000.00 |  400000000.00
Retained earnings                      |  813000000.00 |  977822020.00
Accumulated other comprehensive income | -144880000.00 |  -87899432.70
Total equity                           | 1068120000.00 | 1289922587.30
Total liabilities and equity           | 2089470000.00 | 2293110087.30

=== Consolidated 2025 Equity Roll-Forward (USD) ===
line_item                  | Share capital | Retained earnings | Accumulated other comprehensive income |  Total equity
---------------------------+---------------+-------------------+----------------------------------------+--------------
Opening balance            |  400000000.00 |      813000000.00 |                          -144880000.00 | 1068120000.00
Net income                 |          0.00 |      244822020.00 |                                   0.00 |  244822020.00
Dividends declared         |          0.00 |      -80000000.00 |                                   0.00 |  -80000000.00
Other comprehensive income |          0.00 |              0.00 |                            56980567.30 |   56980567.30
Closing balance            |  400000000.00 |      977822020.00 |                           -87899432.70 | 1289922587.30

=== Consolidated 2025 Statement of Cash Flows (USD) ===
section        | line_item                                                    |    amount_usd
---------------+--------------------------------------------------------------+--------------
Operating      | Net income                                                   |  244822020.00
Operating      | Depreciation expense                                         |  138790400.00
Operating      | Unrealized foreign exchange loss                             |    1228800.00
Operating      | Increase in trade receivables                                |  -27786800.00
Operating      | Increase in inventories                                      |  -18797600.00
Operating      | Increase in trade payables                                   |   11593400.00
Operating      | Increase in income taxes payable                             |    3648840.00
Operating      | Net cash from operating activities                           |  353499060.00
Investing      | Capital expenditures                                         | -176995600.00
Investing      | Net cash used in investing activities                        | -176995600.00
Financing      | Proceeds from long-term debt                                 |    6700000.00
Financing      | Repayments of long-term debt                                 |  -61000000.00
Financing      | Dividends paid to shareholders                               |  -80000000.00
Financing      | Net cash from financing activities                           | -134300000.00
Reconciliation | Effect of exchange rate changes on cash and cash equivalents |   10775377.30
Reconciliation | Net change in cash and cash equivalents                      |   52978837.30
Reconciliation | Cash and cash equivalents at beginning of year               |  332720000.00
Reconciliation | Cash and cash equivalents at end of year                     |  385698837.30

=== 2025 Property, Plant and Equipment Roll-Forward (USD) ===
component                | line_item                               |          US01 |          UK01 |          DE01 |         FR01 |         BR01 |         JP01 |         GROUP
-------------------------+-----------------------------------------+---------------+---------------+---------------+--------------+--------------+--------------+--------------
Gross cost               | Opening balance                         |  900000000.00 |  225000000.00 |  270400000.00 | 145600000.00 | 112000000.00 | 140800000.00 | 1793800000.00
Gross cost               | Additions                               |   70000000.00 |   26000000.00 |   33000000.00 |  16500000.00 |  14745600.00 |  16750000.00 |  176995600.00
Gross cost               | Depreciation                            |          0.00 |          0.00 |          0.00 |         0.00 |         0.00 |         0.00 |          0.00
Gross cost               | Foreign exchange translation difference |          0.00 |   17000000.00 |   33000000.00 |  17700000.00 |  -3308100.00 |   1700000.00 |   66091900.00
Gross cost               | Closing balance                         |  970000000.00 |  268000000.00 |  336400000.00 | 179800000.00 | 123437500.00 | 159250000.00 | 2036887500.00
Accumulated depreciation | Opening balance                         | -350000000.00 |  -75000000.00 |  -93600000.00 | -52000000.00 | -28800000.00 | -51200000.00 | -650600000.00
Accumulated depreciation | Additions                               |          0.00 |          0.00 |          0.00 |         0.00 |         0.00 |         0.00 |          0.00
Accumulated depreciation | Depreciation                            |  -60000000.00 |  -19500000.00 |  -24200000.00 | -13200000.00 |  -9830400.00 | -12060000.00 | -138790400.00
Accumulated depreciation | Foreign exchange translation difference |          0.00 |   -6000000.00 |  -12120000.00 |  -6720000.00 |   1130400.00 |   -440000.00 |  -24149600.00
Accumulated depreciation | Closing balance                         | -410000000.00 | -100500000.00 | -129920000.00 | -71920000.00 | -37500000.00 | -63700000.00 | -813540000.00
Net book value           | Opening balance                         |  550000000.00 |  150000000.00 |  176800000.00 |  93600000.00 |  83200000.00 |  89600000.00 | 1143200000.00
Net book value           | Additions                               |   70000000.00 |   26000000.00 |   33000000.00 |  16500000.00 |  14745600.00 |  16750000.00 |  176995600.00
Net book value           | Depreciation                            |  -60000000.00 |  -19500000.00 |  -24200000.00 | -13200000.00 |  -9830400.00 | -12060000.00 | -138790400.00
Net book value           | Foreign exchange translation difference |          0.00 |   11000000.00 |   20880000.00 |  10980000.00 |  -2177700.00 |   1260000.00 |   41942300.00
Net book value           | Closing balance                         |  560000000.00 |  167500000.00 |  206480000.00 | 107880000.00 |  85937500.00 |  95550000.00 | 1223347500.00

=== Validation Checks ===
check                                                                          | entity_id |       expected |         actual | difference | status
-------------------------------------------------------------------------------+-----------+----------------+----------------+------------+-------
Trial balance sums to zero (2024-12-31)                                        | US01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | UK01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | DE01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | FR01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | BR01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | JP01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | US01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | UK01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | DE01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | FR01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | BR01      |           0.00 |           0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | JP01      |           0.00 |           0.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | US01      |  1546000000.00 |  1546000000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | UK01      |   278750000.00 |   278750000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | DE01      |   306800000.00 |   306800000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | FR01      |   169520000.00 |   169520000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | BR01      |   145600000.00 |   145600000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | JP01      |   188800000.00 |   188800000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | US01      |  1607640000.00 |  1607640000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | UK01      |   308870000.00 |   308870000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | DE01      |   358857600.00 |   358857600.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | FR01      |   209380000.00 |   209380000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | BR01      |   163536987.30 |   163536987.30 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | JP01      |   201025500.00 |   201025500.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | US01      |           0.00 |           0.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | UK01      |   -25000000.00 |   -25000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | DE01      |   -22160000.00 |   -22160000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | FR01      |   -14480000.00 |   -14480000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | BR01      |   -41000000.00 |   -41000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | JP01      |   -42240000.00 |   -42240000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | US01      |    80000000.00 |    80000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | UK01      |    20000000.00 |    20000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | DE01      |           0.00 |           0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | FR01      |           0.00 |           0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | BR01      |           0.00 |           0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | JP01      |  1600000000.00 |  1600000000.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany loan (2024-12-31)                       | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Investment in subsidiaries (2024-12-31)              | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany loan (2025-12-31)                       | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany interest (2025-12-31)                   | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany sales of goods (2025-12-31)             | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany dividends (2025-12-31)                  | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
Elimination nets to zero: Investment in subsidiaries (2025-12-31)              | GROUP     |           0.00 |           0.00 |       0.00 | PASS  
IC loan receivable equals payable (2024-12-31)                                 | GROUP     |    50000000.00 |    50000000.00 |       0.00 | PASS  
Investment in subsidiaries equals sub share capital (2024-12-31)               | GROUP     |   496000000.00 |   496000000.00 |       0.00 | PASS  
IC loan receivable equals payable (2025-12-31)                                 | GROUP     |    50000000.00 |    50000000.00 |       0.00 | PASS  
Investment in subsidiaries equals sub share capital (2025-12-31)               | GROUP     |   506200000.00 |   506200000.00 |       0.00 | PASS  
IC interest income equals IC interest expense (2025)                           | GROUP     |     4000000.00 |     4000000.00 |       0.00 | PASS  
IC revenue equals IC purchases in COGS (2025)                                  | GROUP     |   110000000.00 |   110000000.00 |       0.00 | PASS  
IC dividend income equals sub dividends to parent (2025)                       | GROUP     |    38280000.00 |    38280000.00 |       0.00 | PASS  
Consolidated balance sheet balances (2024-12-31)                               | GROUP     |  2089470000.00 |  2089470000.00 |       0.00 | PASS  
Consolidated balance sheet balances (2025-12-31)                               | GROUP     |  2293110087.30 |  2293110087.30 |       0.00 | PASS  
Equity roll-forward closing matches BS: Share capital                          | GROUP     |   400000000.00 |   400000000.00 |       0.00 | PASS  
Equity roll-forward closing matches BS: Retained earnings                      | GROUP     |   977822020.00 |   977822020.00 |       0.00 | PASS  
Equity roll-forward closing matches BS: Accumulated other comprehensive income | GROUP     |   -87899432.70 |   -87899432.70 |       0.00 | PASS  
Equity roll-forward closing matches BS: Total equity                           | GROUP     |  1289922587.30 |  1289922587.30 |       0.00 | PASS  
Cash flow: Operating + Investing + Financing + FX = Net change                 | GROUP     |    52978837.30 |    52978837.30 |       0.00 | PASS  
Cash flow: Beginning cash + Net change = Ending cash                           | GROUP     |   385698837.30 |   385698837.30 |       0.00 | PASS  
Cash flow: Beginning cash equals 2024-12-31 consolidated BS cash               | GROUP     |   332720000.00 |   332720000.00 |       0.00 | PASS  
Cash flow: Ending cash equals 2025-12-31 consolidated BS cash                  | GROUP     |   385698837.30 |   385698837.30 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | US01      |   970000000.00 |   970000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | US01      |  -410000000.00 |  -410000000.00 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | UK01      |   200000000.00 |   200000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | UK01      |   -75000000.00 |   -75000000.00 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | DE01      |   290000000.00 |   290000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | DE01      |  -112000000.00 |  -112000000.00 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | FR01      |   155000000.00 |   155000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | FR01      |   -62000000.00 |   -62000000.00 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | BR01      |   790000000.00 |   790000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | BR01      |  -240000000.00 |  -240000000.00 |       0.00 | PASS  
PP&E LC gross roll-forward reconciles                                          | JP01      | 24500000000.00 | 24500000000.00 |       0.00 | PASS  
PP&E LC accumulated depreciation roll-forward reconciles                       | JP01      | -9800000000.00 | -9800000000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | US01      |   970000000.00 |   970000000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | US01      |  -410000000.00 |  -410000000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | US01      |   560000000.00 |   560000000.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | US01      |   560000000.00 |   560000000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | UK01      |   268000000.00 |   268000000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | UK01      |  -100500000.00 |  -100500000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | UK01      |   167500000.00 |   167500000.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | UK01      |   167500000.00 |   167500000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | DE01      |   336400000.00 |   336400000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | DE01      |  -129920000.00 |  -129920000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | DE01      |   206480000.00 |   206480000.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | DE01      |   206480000.00 |   206480000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | FR01      |   179800000.00 |   179800000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | FR01      |   -71920000.00 |   -71920000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | FR01      |   107880000.00 |   107880000.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | FR01      |   107880000.00 |   107880000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | BR01      |   123437500.00 |   123437500.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | BR01      |   -37500000.00 |   -37500000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | BR01      |    85937500.00 |    85937500.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | BR01      |    85937500.00 |    85937500.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | JP01      |   159250000.00 |   159250000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | JP01      |   -63700000.00 |   -63700000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | JP01      |    95550000.00 |    95550000.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | JP01      |    95550000.00 |    95550000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Gross cost                                   | GROUP     |  2036887500.00 |  2036887500.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Accumulated depreciation                     | GROUP     |  -813540000.00 |  -813540000.00 |       0.00 | PASS  
PP&E USD roll-forward reconciles: Net book value                               | GROUP     |  1223347500.00 |  1223347500.00 |       0.00 | PASS  
PP&E closing NBV matches 2025-12-31 balance sheet                              | GROUP     |  1223347500.00 |  1223347500.00 |       0.00 | PASS  
GROUP PP&E additions match negative CapEx on cash flow statement               | GROUP     |   176995600.00 |   176995600.00 |       0.00 | PASS  
GROUP PP&E depreciation matches consolidated income statement                  | GROUP     |  -138790400.00 |  -138790400.00 |       0.00 | PASS  


STDERR:
 OpenBLAS WARNING - could not determine the L2 cache size on this system, assuming 256k



```

```python
import os

out_dir = "output/turn3"
print("Generated files in output/turn3:", sorted(os.listdir(out_dir)))
for fn in ["consolidated_cash_flow.csv", "ppe_rollforward_usd.csv", "checks.csv"]:
    print(f"\n=== {out_dir}/{fn} ===")
    with open(os.path.join(out_dir, fn)) as f:
        print(f.read())


```

```text
Generated files in output/turn3: ['checks.csv', 'consolidated_balance_sheet.csv', 'consolidated_cash_flow.csv', 'consolidated_income_statement.csv', 'eliminations.csv', 'entity_balance_sheet_usd.csv', 'entity_income_statement_usd.csv', 'equity_rollforward.csv', 'ppe_rollforward_usd.csv']

=== output/turn3/consolidated_cash_flow.csv ===
section,line_item,amount_usd
Operating,Net income,244822020.00
Operating,Depreciation expense,138790400.00
Operating,Unrealized foreign exchange loss,1228800.00
Operating,Increase in trade receivables,-27786800.00
Operating,Increase in inventories,-18797600.00
Operating,Increase in trade payables,11593400.00
Operating,Increase in income taxes payable,3648840.00
Operating,Net cash from operating activities,353499060.00
Investing,Capital expenditures,-176995600.00
Investing,Net cash used in investing activities,-176995600.00
Financing,Proceeds from long-term debt,6700000.00
Financing,Repayments of long-term debt,-61000000.00
Financing,Dividends paid to shareholders,-80000000.00
Financing,Net cash from financing activities,-134300000.00
Reconciliation,Effect of exchange rate changes on cash and cash equivalents,10775377.30
Reconciliation,Net change in cash and cash equivalents,52978837.30
Reconciliation,Cash and cash equivalents at beginning of year,332720000.00
Reconciliation,Cash and cash equivalents at end of year,385698837.30


=== output/turn3/ppe_rollforward_usd.csv ===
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
UK01,Gross cost,Closing balance,268000000.00
UK01,Accumulated depreciation,Opening balance,-75000000.00
UK01,Accumulated depreciation,Additions,0.00
UK01,Accumulated depreciation,Depreciation,-19500000.00
UK01,Accumulated depreciation,Foreign exchange translation difference,-6000000.00
UK01,Accumulated depreciation,Closing balance,-100500000.00
UK01,Net book value,Opening balance,150000000.00
UK01,Net book value,Additions,26000000.00
UK01,Net book value,Depreciation,-19500000.00
UK01,Net book value,Foreign exchange translation difference,11000000.00
UK01,Net book value,Closing balance,167500000.00
DE01,Gross cost,Opening balance,270400000.00
DE01,Gross cost,Additions,33000000.00
DE01,Gross cost,Depreciation,0.00
DE01,Gross cost,Foreign exchange translation difference,33000000.00
DE01,Gross cost,Closing balance,336400000.00
DE01,Accumulated depreciation,Opening balance,-93600000.00
DE01,Accumulated depreciation,Additions,0.00
DE01,Accumulated depreciation,Depreciation,-24200000.00
DE01,Accumulated depreciation,Foreign exchange translation difference,-12120000.00
DE01,Accumulated depreciation,Closing balance,-129920000.00
DE01,Net book value,Opening balance,176800000.00
DE01,Net book value,Additions,33000000.00
DE01,Net book value,Depreciation,-24200000.00
DE01,Net book value,Foreign exchange translation difference,20880000.00
DE01,Net book value,Closing balance,206480000.00
FR01,Gross cost,Opening balance,145600000.00
FR01,Gross cost,Additions,16500000.00
FR01,Gross cost,Depreciation,0.00
FR01,Gross cost,Foreign exchange translation difference,17700000.00
FR01,Gross cost,Closing balance,179800000.00
FR01,Accumulated depreciation,Opening balance,-52000000.00
FR01,Accumulated depreciation,Additions,0.00
FR01,Accumulated depreciation,Depreciation,-13200000.00
FR01,Accumulated depreciation,Foreign exchange translation difference,-6720000.00
FR01,Accumulated depreciation,Closing balance,-71920000.00
FR01,Net book value,Opening balance,93600000.00
FR01,Net book value,Additions,16500000.00
FR01,Net book value,Depreciation,-13200000.00
FR01,Net book value,Foreign exchange translation difference,10980000.00
FR01,Net book value,Closing balance,107880000.00
BR01,Gross cost,Opening balance,112000000.00
BR01,Gross cost,Additions,14745600.00
BR01,Gross cost,Depreciation,0.00
BR01,Gross cost,Foreign exchange translation difference,-3308100.00
BR01,Gross cost,Closing balance,123437500.00
BR01,Accumulated depreciation,Opening balance,-28800000.00
BR01,Accumulated depreciation,Additions,0.00
BR01,Accumulated depreciation,Depreciation,-9830400.00
BR01,Accumulated depreciation,Foreign exchange translation difference,1130400.00
BR01,Accumulated depreciation,Closing balance,-37500000.00
BR01,Net book value,Opening balance,83200000.00
BR01,Net book value,Additions,14745600.00
BR01,Net book value,Depreciation,-9830400.00
BR01,Net book value,Foreign exchange translation difference,-2177700.00
BR01,Net book value,Closing balance,85937500.00
JP01,Gross cost,Opening balance,140800000.00
JP01,Gross cost,Additions,16750000.00
JP01,Gross cost,Depreciation,0.00
JP01,Gross cost,Foreign exchange translation difference,1700000.00
JP01,Gross cost,Closing balance,159250000.00
JP01,Accumulated depreciation,Opening balance,-51200000.00
JP01,Accumulated depreciation,Additions,0.00
JP01,Accumulated depreciation,Depreciation,-12060000.00
JP01,Accumulated depreciation,Foreign exchange translation difference,-440000.00
JP01,Accumulated depreciation,Closing balance,-63700000.00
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


=== output/turn3/checks.csv ===
check,entity_id,expected,actual,difference,status
Trial balance sums to zero (2024-12-31),US01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2024-12-31),UK01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2024-12-31),DE01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2024-12-31),FR01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2024-12-31),BR01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2024-12-31),JP01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),US01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),UK01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),DE01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),FR01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),BR01,0.00,0.00,0.00,PASS
Trial balance sums to zero (2025-12-31),JP01,0.00,0.00,0.00,PASS
Translated balance sheet balances (2024-12-31),US01,1546000000.00,1546000000.00,0.00,PASS
Translated balance sheet balances (2024-12-31),UK01,278750000.00,278750000.00,0.00,PASS
Translated balance sheet balances (2024-12-31),DE01,306800000.00,306800000.00,0.00,PASS
Translated balance sheet balances (2024-12-31),FR01,169520000.00,169520000.00,0.00,PASS
Translated balance sheet balances (2024-12-31),BR01,145600000.00,145600000.00,0.00,PASS
Translated balance sheet balances (2024-12-31),JP01,188800000.00,188800000.00,0.00,PASS
Translated balance sheet balances (2025-12-31),US01,1607640000.00,1607640000.00,0.00,PASS
Translated balance sheet balances (2025-12-31),UK01,308870000.00,308870000.00,0.00,PASS
Translated balance sheet balances (2025-12-31),DE01,358857600.00,358857600.00,0.00,PASS
Translated balance sheet balances (2025-12-31),FR01,209380000.00,209380000.00,0.00,PASS
Translated balance sheet balances (2025-12-31),BR01,163536987.30,163536987.30,0.00,PASS
Translated balance sheet balances (2025-12-31),JP01,201025500.00,201025500.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,US01,0.00,0.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,UK01,-25000000.00,-25000000.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,DE01,-22160000.00,-22160000.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,FR01,-14480000.00,-14480000.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,BR01,-41000000.00,-41000000.00,0.00,PASS
2024-12-31 CTA matches opening translated equity,JP01,-42240000.00,-42240000.00,0.00,PASS
2025 dividends in TB match equity events (LC),US01,80000000.00,80000000.00,0.00,PASS
2025 dividends in TB match equity events (LC),UK01,20000000.00,20000000.00,0.00,PASS
2025 dividends in TB match equity events (LC),DE01,0.00,0.00,0.00,PASS
2025 dividends in TB match equity events (LC),FR01,0.00,0.00,0.00,PASS
2025 dividends in TB match equity events (LC),BR01,0.00,0.00,0.00,PASS
2025 dividends in TB match equity events (LC),JP01,1600000000.00,1600000000.00,0.00,PASS
Elimination nets to zero: Intercompany loan (2024-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Investment in subsidiaries (2024-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Intercompany loan (2025-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Intercompany interest (2025-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Intercompany sales of goods (2025-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Intercompany dividends (2025-12-31),GROUP,0.00,0.00,0.00,PASS
Elimination nets to zero: Investment in subsidiaries (2025-12-31),GROUP,0.00,0.00,0.00,PASS
IC loan receivable equals payable (2024-12-31),GROUP,50000000.00,50000000.00,0.00,PASS
Investment in subsidiaries equals sub share capital (2024-12-31),GROUP,496000000.00,496000000.00,0.00,PASS
IC loan receivable equals payable (2025-12-31),GROUP,50000000.00,50000000.00,0.00,PASS
Investment in subsidiaries equals sub share capital (2025-12-31),GROUP,506200000.00,506200000.00,0.00,PASS
IC interest income equals IC interest expense (2025),GROUP,4000000.00,4000000.00,0.00,PASS
IC revenue equals IC purchases in COGS (2025),GROUP,110000000.00,110000000.00,0.00,PASS
IC dividend income equals sub dividends to parent (2025),GROUP,38280000.00,38280000.00,0.00,PASS
Consolidated balance sheet balances (2024-12-31),GROUP,2089470000.00,2089470000.00,0.00,PASS
Consolidated balance sheet balances (2025-12-31),GROUP,2293110087.30,2293110087.30,0.00,PASS
Equity roll-forward closing matches BS: Share capital,GROUP,400000000.00,400000000.00,0.00,PASS
Equity roll-forward closing matches BS: Retained earnings,GROUP,977822020.00,977822020.00,0.00,PASS
Equity roll-forward closing matches BS: Accumulated other comprehensive income,GROUP,-87899432.70,-87899432.70,0.00,PASS
Equity roll-forward closing matches BS: Total equity,GROUP,1289922587.30,1289922587.30,0.00,PASS
Cash flow: Operating + Investing + Financing + FX = Net change,GROUP,52978837.30,52978837.30,0.00,PASS
Cash flow: Beginning cash + Net change = Ending cash,GROUP,385698837.30,385698837.30,0.00,PASS
Cash flow: Beginning cash equals 2024-12-31 consolidated BS cash,GROUP,332720000.00,332720000.00,0.00,PASS
Cash flow: Ending cash equals 2025-12-31 consolidated BS cash,GROUP,385698837.30,385698837.30,0.00,PASS
PP&E LC gross roll-forward reconciles,US01,970000000.00,970000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,US01,-410000000.00,-410000000.00,0.00,PASS
PP&E LC gross roll-forward reconciles,UK01,200000000.00,200000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,UK01,-75000000.00,-75000000.00,0.00,PASS
PP&E LC gross roll-forward reconciles,DE01,290000000.00,290000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,DE01,-112000000.00,-112000000.00,0.00,PASS
PP&E LC gross roll-forward reconciles,FR01,155000000.00,155000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,FR01,-62000000.00,-62000000.00,0.00,PASS
PP&E LC gross roll-forward reconciles,BR01,790000000.00,790000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,BR01,-240000000.00,-240000000.00,0.00,PASS
PP&E LC gross roll-forward reconciles,JP01,24500000000.00,24500000000.00,0.00,PASS
PP&E LC accumulated depreciation roll-forward reconciles,JP01,-9800000000.00,-9800000000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,US01,970000000.00,970000000.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,US01,-410000000.00,-410000000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,US01,560000000.00,560000000.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,US01,560000000.00,560000000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,UK01,268000000.00,268000000.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,UK01,-100500000.00,-100500000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,UK01,167500000.00,167500000.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,UK01,167500000.00,167500000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,DE01,336400000.00,336400000.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,DE01,-129920000.00,-129920000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,DE01,206480000.00,206480000.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,DE01,206480000.00,206480000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,FR01,179800000.00,179800000.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,FR01,-71920000.00,-71920000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,FR01,107880000.00,107880000.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,FR01,107880000.00,107880000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,BR01,123437500.00,123437500.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,BR01,-37500000.00,-37500000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,BR01,85937500.00,85937500.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,BR01,85937500.00,85937500.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,JP01,159250000.00,159250000.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,JP01,-63700000.00,-63700000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,JP01,95550000.00,95550000.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,JP01,95550000.00,95550000.00,0.00,PASS
PP&E USD roll-forward reconciles: Gross cost,GROUP,2036887500.00,2036887500.00,0.00,PASS
PP&E USD roll-forward reconciles: Accumulated depreciation,GROUP,-813540000.00,-813540000.00,0.00,PASS
PP&E USD roll-forward reconciles: Net book value,GROUP,1223347500.00,1223347500.00,0.00,PASS
PP&E closing NBV matches 2025-12-31 balance sheet,GROUP,1223347500.00,1223347500.00,0.00,PASS
GROUP PP&E additions match negative CapEx on cash flow statement,GROUP,176995600.00,176995600.00,0.00,PASS
GROUP PP&E depreciation matches consolidated income statement,GROUP,-138790400.00,-138790400.00,0.00,PASS



```

Your Python file `turn3.py` is ready




### Summary of Step 3 Three-Statement Completion & Tie-Outs (`output/turn3/`)

* **Consolidated Statement of Cash Flows (`consolidated_cash_flow.csv`, ASC 230 & ASC 830-230 indirect method):**
* **Operating (`353499060.00` USD):** Starts from consolidated `Net income` (`244822020.00` USD), adds back `Depreciation expense` (`138790400.00` USD) and BR01's non-cash `Unrealized foreign exchange loss` (`1228800.00` USD on the USD intercompany loan), and reflects working capital movements translated at 2025 average rates (`-27786800.00` USD trade receivables, `-18797600.00` USD inventories, `11593400.00` USD trade payables, `3648840.00` USD income taxes payable).
* **Investing (`-176995600.00` USD):** `Capital expenditures` translated at 2025 average rates (`-176995600.00` USD), with US01's intra-group capital contribution to BR01 (`10200000.00` USD) eliminated in consolidation.
* **Financing (`-134300000.00` USD):** `Proceeds from long-term debt` (`6700000.00` USD at JP01), `Repayments of long-term debt` (`-61000000.00` USD across US01 and DE01), and external `Dividends paid to shareholders` (`-80000000.00` USD).
* **Reconciliation:** `Effect of exchange rate changes on cash and cash equivalents` (`10775377.30` USD) plus net cash flows yields `Net change in cash and cash equivalents` (`52978837.30` USD), reconciling `332720000.00` USD opening cash to `385698837.30` USD closing cash on the consolidated balance sheet.


* **PP&E Roll-Forward in USD (`ppe_rollforward_usd.csv`):**
* Translates opening balances at 2024 closing rates, additions and depreciation at 2025 average rates, and closing balances at 2025 closing rates for each of the six entities and `GROUP`, isolating `Foreign exchange translation difference` (`66091900.00` USD gross cost, `-24149600.00` USD accumulated depreciation, `41942300.00` USD net book value) and tying closing `Net book value` (`1223347500.00` USD) directly to the consolidated balance sheet.


* **Validation (`checks.csv`):** All 100 checks across Steps 1, 2, and 3 pass with `0.00` variance.
















