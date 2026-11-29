```python
import os
import pandas as pd

print("CWD:", os.getcwd())
print("Files in CWD:", os.listdir("."))
if os.path.exists("data"):
    print("Files in data/:", os.listdir("data"))
if os.path.exists("output/turn1"):
    print("Files in output/turn1/:", os.listdir("output/turn1"))

for fn in sorted(os.listdir("data")):
    print(f"\n=== data/{fn} ===")
    print(pd.read_csv(f"data/{fn}").to_string())


```

```text
CWD: /home/bard
Files in CWD: ['output', 'data', 'turn1.py', 'data_entities.csv', 'data_chart_of_accounts.csv', 'data_trial_balances.csv', 'data_ppe_rollforward_lc.csv', 'data_opening_translated_equity.csv', 'data_intercompany_transactions.csv', 'data_intercompany_balances.csv', 'data_fx_rates.csv', 'data_equity_events.csv']
Files in data/: ['data_entities.csv', 'data_chart_of_accounts.csv', 'data_trial_balances.csv', 'data_fx_rates.csv', 'data_opening_translated_equity.csv', 'data_equity_events.csv', 'data_intercompany_balances.csv', 'data_intercompany_transactions.csv', 'data_ppe_rollforward_lc.csv']
Files in output/turn1/: ['entity_balance_sheet_usd.csv', 'entity_income_statement_usd.csv', 'checks.csv']

=== data/data_chart_of_accounts.csv ===
    account_id                                 account_name account_type statement is_intercompany
0         1000                    Cash and cash equivalents        ASSET        BS               N
1         1100                            Trade receivables        ASSET        BS               N
2         1200                                  Inventories        ASSET        BS               N
3         1500         Property plant and equipment - gross        ASSET        BS               N
4         1510                     Accumulated depreciation        ASSET        BS               N
5         1600                   Investment in subsidiaries        ASSET        BS               Y
6         1700                 Intercompany loan receivable        ASSET        BS               Y
7         2000                               Trade payables    LIABILITY        BS               N
8         2100                         Income taxes payable    LIABILITY        BS               N
9         2500                               Long-term debt    LIABILITY        BS               N
10        2700                    Intercompany loan payable    LIABILITY        BS               Y
11        3000                                Share capital       EQUITY        BS               N
12        3100                            Retained earnings       EQUITY        BS               N
13        3150                           Dividends declared       EQUITY        BS               N
14        4000                      Revenue - third parties      REVENUE        IS               N
15        4100                       Revenue - intercompany      REVENUE        IS               Y
16        5000                           Cost of goods sold      EXPENSE        IS               N
17        6000  Selling general and administrative expenses      EXPENSE        IS               N
18        6100                         Depreciation expense      EXPENSE        IS               N
19        7000               Interest income - intercompany      REVENUE        IS               Y
20        7100                  Interest expense - external      EXPENSE        IS               N
21        7110              Interest expense - intercompany      EXPENSE        IS               Y
22        7200     Foreign exchange transaction gain (loss)      EXPENSE        IS               N
23        7300               Dividend income - intercompany      REVENUE        IS               Y
24        8000                           Income tax expense      EXPENSE        IS               N

=== data/data_entities.csv ===
  entity_id                  entity_name country_code functional_currency parent_entity_id  ownership_pct formation_date
0      US01    Meridian Table Foods Inc.           US                 USD              NaN            1.0     1998-03-02
1      UK01  Meridian Table Foods UK Ltd           GB                 GBP             US01            1.0     2007-05-14
2      DE01   Meridian Lebensmittel GmbH           DE                 EUR             US01            1.0     2009-09-01
3      FR01     Meridian Alimentaire SAS           FR                 EUR             US01            1.0     2012-02-20
4      BR01      Meridian Alimentos Ltda           BR                 BRL             US01            1.0     2014-07-07
5      JP01      Meridian Foods Japan KK           JP                 JPY             US01            1.0     2016-11-01

=== data/data_equity_events.csv ===
      event_id entity_id            event_type  event_date counterparty_entity_id currency        amount
0  EV-2025-001      UK01              DIVIDEND  2025-06-30                   US01      GBP  2.000000e+07
1  EV-2025-002      BR01  CAPITAL_CONTRIBUTION  2025-06-30                   US01      BRL  6.000000e+07
2  EV-2025-003      JP01              DIVIDEND  2025-09-30                   US01      JPY  1.600000e+09
3  EV-2025-004      US01              DIVIDEND  2025-12-15                    NaN      USD  8.000000e+07

=== data/data_fx_rates.csv ===
   currency rate_type   rate_date period_start  usd_per_unit
0       USD   CLOSING  2024-12-31          NaN       1.00000
1       USD   CLOSING  2025-12-31          NaN       1.00000
2       USD      SPOT  2025-12-15          NaN       1.00000
3       USD   AVERAGE  2025-12-31   2025-01-01       1.00000
4       GBP   CLOSING  2024-12-31          NaN       1.25000
5       GBP   CLOSING  2025-12-31          NaN       1.34000
6       GBP   AVERAGE  2025-12-31   2025-01-01       1.30000
7       GBP      SPOT  2025-06-30          NaN       1.37000
8       EUR   CLOSING  2024-12-31          NaN       1.04000
9       EUR   CLOSING  2025-12-31          NaN       1.16000
10      EUR   AVERAGE  2025-12-31   2025-01-01       1.10000
11      BRL   CLOSING  2024-12-31          NaN       0.16000
12      BRL   CLOSING  2025-12-31          NaN       0.15625
13      BRL   AVERAGE  2025-12-31   2025-01-01       0.16384
14      BRL      SPOT  2025-06-30          NaN       0.17000
15      JPY   CLOSING  2024-12-31          NaN       0.00640
16      JPY   CLOSING  2025-12-31          NaN       0.00650
17      JPY   AVERAGE  2025-12-31   2025-01-01       0.00670
18      JPY      SPOT  2025-09-30          NaN       0.00680

=== data/data_intercompany_balances.csv ===
        as_of creditor_entity_id debtor_entity_id instrument denomination_currency      amount maturity_date
0  2024-12-31               US01             BR01       LOAN                   USD  50000000.0    2028-12-31
1  2025-12-31               US01             BR01       LOAN                   USD  50000000.0    2028-12-31

=== data/data_intercompany_transactions.csv ===
  transaction_id period_start  period_end seller_entity_id buyer_entity_id transaction_type denomination_currency      amount
0    IC-2025-001   2025-01-01  2025-12-31             US01            DE01    SALE_OF_GOODS                   EUR  60000000.0
1    IC-2025-002   2025-01-01  2025-12-31             US01            FR01    SALE_OF_GOODS                   EUR  40000000.0
2    IC-2025-003   2025-01-01  2025-12-31             US01            BR01         INTEREST                   USD   4000000.0

=== data/data_opening_translated_equity.csv ===
   entity_id       as_of          component   amount_usd
0       US01  2024-12-31      SHARE_CAPITAL -400000000.0
1       US01  2024-12-31  RETAINED_EARNINGS -416000000.0
2       US01  2024-12-31                CTA          0.0
3       UK01  2024-12-31      SHARE_CAPITAL -120000000.0
4       UK01  2024-12-31  RETAINED_EARNINGS -140000000.0
5       UK01  2024-12-31                CTA   25000000.0
6       DE01  2024-12-31      SHARE_CAPITAL -120000000.0
7       DE01  2024-12-31  RETAINED_EARNINGS  -80000000.0
8       DE01  2024-12-31                CTA   22160000.0
9       FR01  2024-12-31      SHARE_CAPITAL  -66000000.0
10      FR01  2024-12-31  RETAINED_EARNINGS  -92000000.0
11      FR01  2024-12-31                CTA   14480000.0
12      BR01  2024-12-31      SHARE_CAPITAL -100000000.0
13      BR01  2024-12-31  RETAINED_EARNINGS  -15000000.0
14      BR01  2024-12-31                CTA   41000000.0
15      JP01  2024-12-31      SHARE_CAPITAL  -90000000.0
16      JP01  2024-12-31  RETAINED_EARNINGS  -70000000.0
17      JP01  2024-12-31                CTA   42240000.0

=== data/data_ppe_rollforward_lc.csv ===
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

=== data/data_trial_balances.csv ===
    entity_id  period_end      tb_stage  account_id currency     amount_lc
0        US01  2024-12-31  POST_CLOSING        1000      USD  1.800000e+08
1        US01  2024-12-31  POST_CLOSING        1100      USD  1.500000e+08
2        US01  2024-12-31  POST_CLOSING        1200      USD  1.200000e+08
3        US01  2024-12-31  POST_CLOSING        1500      USD  9.000000e+08
4        US01  2024-12-31  POST_CLOSING        1510      USD -3.500000e+08
5        US01  2024-12-31  POST_CLOSING        1600      USD  4.960000e+08
6        US01  2024-12-31  POST_CLOSING        1700      USD  5.000000e+07
7        US01  2024-12-31  POST_CLOSING        2000      USD -1.100000e+08
8        US01  2024-12-31  POST_CLOSING        2100      USD -2.000000e+07
9        US01  2024-12-31  POST_CLOSING        2500      USD -6.000000e+08
10       US01  2024-12-31  POST_CLOSING        3000      USD -4.000000e+08
11       US01  2024-12-31  POST_CLOSING        3100      USD -4.160000e+08
12       US01  2025-12-31   PRE_CLOSING        1000      USD  2.014400e+08
13       US01  2025-12-31   PRE_CLOSING        1100      USD  1.620000e+08
14       US01  2025-12-31   PRE_CLOSING        1200      USD  1.280000e+08
15       US01  2025-12-31   PRE_CLOSING        1500      USD  9.700000e+08
16       US01  2025-12-31   PRE_CLOSING        1510      USD -4.100000e+08
17       US01  2025-12-31   PRE_CLOSING        1600      USD  5.062000e+08
18       US01  2025-12-31   PRE_CLOSING        1700      USD  5.000000e+07
19       US01  2025-12-31   PRE_CLOSING        2000      USD -1.160000e+08
20       US01  2025-12-31   PRE_CLOSING        2100      USD -2.200000e+07
21       US01  2025-12-31   PRE_CLOSING        2500      USD -5.500000e+08
22       US01  2025-12-31   PRE_CLOSING        3000      USD -4.000000e+08
23       US01  2025-12-31   PRE_CLOSING        3100      USD -4.160000e+08
24       US01  2025-12-31   PRE_CLOSING        3150      USD  8.000000e+07
25       US01  2025-12-31   PRE_CLOSING        4000      USD -1.200000e+09
26       US01  2025-12-31   PRE_CLOSING        4100      USD -1.100000e+08
27       US01  2025-12-31   PRE_CLOSING        5000      USD  7.800000e+08
28       US01  2025-12-31   PRE_CLOSING        6000      USD  2.600000e+08
29       US01  2025-12-31   PRE_CLOSING        6100      USD  6.000000e+07
30       US01  2025-12-31   PRE_CLOSING        7000      USD -4.000000e+06
31       US01  2025-12-31   PRE_CLOSING        7100      USD  3.000000e+07
32       US01  2025-12-31   PRE_CLOSING        7300      USD -3.828000e+07
33       US01  2025-12-31   PRE_CLOSING        8000      USD  3.864000e+07
34       UK01  2024-12-31  POST_CLOSING        1000      GBP  4.000000e+07
35       UK01  2024-12-31  POST_CLOSING        1100      GBP  3.500000e+07
36       UK01  2024-12-31  POST_CLOSING        1200      GBP  2.800000e+07
37       UK01  2024-12-31  POST_CLOSING        1500      GBP  1.800000e+08
38       UK01  2024-12-31  POST_CLOSING        1510      GBP -6.000000e+07
39       UK01  2024-12-31  POST_CLOSING        2000      GBP -3.000000e+07
40       UK01  2024-12-31  POST_CLOSING        2100      GBP -5.000000e+06
41       UK01  2024-12-31  POST_CLOSING        3000      GBP -8.000000e+07
42       UK01  2024-12-31  POST_CLOSING        3100      GBP -1.080000e+08
43       UK01  2025-12-31   PRE_CLOSING        1000      GBP  3.750000e+07
44       UK01  2025-12-31   PRE_CLOSING        1100      GBP  3.800000e+07
45       UK01  2025-12-31   PRE_CLOSING        1200      GBP  3.000000e+07
46       UK01  2025-12-31   PRE_CLOSING        1500      GBP  2.000000e+08
47       UK01  2025-12-31   PRE_CLOSING        1510      GBP -7.500000e+07
48       UK01  2025-12-31   PRE_CLOSING        2000      GBP -3.100000e+07
49       UK01  2025-12-31   PRE_CLOSING        2100      GBP -5.250000e+06
50       UK01  2025-12-31   PRE_CLOSING        3000      GBP -8.000000e+07
51       UK01  2025-12-31   PRE_CLOSING        3100      GBP -1.080000e+08
52       UK01  2025-12-31   PRE_CLOSING        3150      GBP  2.000000e+07
53       UK01  2025-12-31   PRE_CLOSING        4000      GBP -3.200000e+08
54       UK01  2025-12-31   PRE_CLOSING        5000      GBP  2.000000e+08
55       UK01  2025-12-31   PRE_CLOSING        6000      GBP  7.000000e+07
56       UK01  2025-12-31   PRE_CLOSING        6100      GBP  1.500000e+07
57       UK01  2025-12-31   PRE_CLOSING        8000      GBP  8.750000e+06
58       DE01  2024-12-31  POST_CLOSING        1000      EUR  3.000000e+07
59       DE01  2024-12-31  POST_CLOSING        1100      EUR  4.500000e+07
60       DE01  2024-12-31  POST_CLOSING        1200      EUR  5.000000e+07
61       DE01  2024-12-31  POST_CLOSING        1500      EUR  2.600000e+08
62       DE01  2024-12-31  POST_CLOSING        1510      EUR -9.000000e+07
63       DE01  2024-12-31  POST_CLOSING        2000      EUR -4.000000e+07
64       DE01  2024-12-31  POST_CLOSING        2100      EUR -4.000000e+06
65       DE01  2024-12-31  POST_CLOSING        2500      EUR -8.000000e+07
66       DE01  2024-12-31  POST_CLOSING        3000      EUR -1.000000e+08
67       DE01  2024-12-31  POST_CLOSING        3100      EUR -7.100000e+07
68       DE01  2025-12-31   PRE_CLOSING        1000      EUR  2.736000e+07
69       DE01  2025-12-31   PRE_CLOSING        1100      EUR  4.900000e+07
70       DE01  2025-12-31   PRE_CLOSING        1200      EUR  5.500000e+07
71       DE01  2025-12-31   PRE_CLOSING        1500      EUR  2.900000e+08
72       DE01  2025-12-31   PRE_CLOSING        1510      EUR -1.120000e+08
73       DE01  2025-12-31   PRE_CLOSING        2000      EUR -4.300000e+07
74       DE01  2025-12-31   PRE_CLOSING        2100      EUR -4.500000e+06
75       DE01  2025-12-31   PRE_CLOSING        2500      EUR -7.000000e+07
76       DE01  2025-12-31   PRE_CLOSING        3000      EUR -1.000000e+08
77       DE01  2025-12-31   PRE_CLOSING        3100      EUR -7.100000e+07
78       DE01  2025-12-31   PRE_CLOSING        4000      EUR -4.200000e+08
79       DE01  2025-12-31   PRE_CLOSING        5000      EUR  2.900000e+08
80       DE01  2025-12-31   PRE_CLOSING        6000      EUR  7.500000e+07
81       DE01  2025-12-31   PRE_CLOSING        6100      EUR  2.200000e+07
82       DE01  2025-12-31   PRE_CLOSING        7100      EUR  3.200000e+06
83       DE01  2025-12-31   PRE_CLOSING        8000      EUR  8.940000e+06
84       FR01  2024-12-31  POST_CLOSING        1000      EUR  1.800000e+07
85       FR01  2024-12-31  POST_CLOSING        1100      EUR  3.000000e+07
86       FR01  2024-12-31  POST_CLOSING        1200      EUR  2.500000e+07
87       FR01  2024-12-31  POST_CLOSING        1500      EUR  1.400000e+08
88       FR01  2024-12-31  POST_CLOSING        1510      EUR -5.000000e+07
89       FR01  2024-12-31  POST_CLOSING        2000      EUR -2.200000e+07
90       FR01  2024-12-31  POST_CLOSING        2100      EUR -3.000000e+06
91       FR01  2024-12-31  POST_CLOSING        3000      EUR -6.000000e+07
92       FR01  2024-12-31  POST_CLOSING        3100      EUR -7.800000e+07
93       FR01  2025-12-31   PRE_CLOSING        1000      EUR  3.150000e+07
94       FR01  2025-12-31   PRE_CLOSING        1100      EUR  3.200000e+07
95       FR01  2025-12-31   PRE_CLOSING        1200      EUR  2.400000e+07
96       FR01  2025-12-31   PRE_CLOSING        1500      EUR  1.550000e+08
97       FR01  2025-12-31   PRE_CLOSING        1510      EUR -6.200000e+07
98       FR01  2025-12-31   PRE_CLOSING        2000      EUR -2.050000e+07
99       FR01  2025-12-31   PRE_CLOSING        2100      EUR -3.250000e+06
100      FR01  2025-12-31   PRE_CLOSING        3000      EUR -6.000000e+07
101      FR01  2025-12-31   PRE_CLOSING        3100      EUR -7.800000e+07
102      FR01  2025-12-31   PRE_CLOSING        4000      EUR -2.600000e+08
103      FR01  2025-12-31   PRE_CLOSING        5000      EUR  1.750000e+08
104      FR01  2025-12-31   PRE_CLOSING        6000      EUR  4.800000e+07
105      FR01  2025-12-31   PRE_CLOSING        6100      EUR  1.200000e+07
106      FR01  2025-12-31   PRE_CLOSING        8000      EUR  6.250000e+06
107      BR01  2024-12-31  POST_CLOSING        1000      BRL  9.000000e+07
108      BR01  2024-12-31  POST_CLOSING        1100      BRL  1.600000e+08
109      BR01  2024-12-31  POST_CLOSING        1200      BRL  1.400000e+08
110      BR01  2024-12-31  POST_CLOSING        1500      BRL  7.000000e+08
111      BR01  2024-12-31  POST_CLOSING        1510      BRL -1.800000e+08
112      BR01  2024-12-31  POST_CLOSING        2000      BRL -1.200000e+08
113      BR01  2024-12-31  POST_CLOSING        2100      BRL -1.500000e+07
114      BR01  2024-12-31  POST_CLOSING        2700      BRL -3.125000e+08
115      BR01  2024-12-31  POST_CLOSING        3000      BRL -4.000000e+08
116      BR01  2024-12-31  POST_CLOSING        3100      BRL -6.250000e+07
117      BR01  2025-12-31   PRE_CLOSING        1000      BRL  1.616367e+08
118      BR01  2025-12-31   PRE_CLOSING        1100      BRL  1.800000e+08
119      BR01  2025-12-31   PRE_CLOSING        1200      BRL  1.550000e+08
120      BR01  2025-12-31   PRE_CLOSING        1500      BRL  7.900000e+08
121      BR01  2025-12-31   PRE_CLOSING        1510      BRL -2.400000e+08
122      BR01  2025-12-31   PRE_CLOSING        2000      BRL -1.300000e+08
123      BR01  2025-12-31   PRE_CLOSING        2100      BRL -1.600000e+07
124      BR01  2025-12-31   PRE_CLOSING        2700      BRL -3.200000e+08
125      BR01  2025-12-31   PRE_CLOSING        3000      BRL -4.600000e+08
126      BR01  2025-12-31   PRE_CLOSING        3100      BRL -6.250000e+07
127      BR01  2025-12-31   PRE_CLOSING        4000      BRL -1.600000e+09
128      BR01  2025-12-31   PRE_CLOSING        5000      BRL  1.120000e+09
129      BR01  2025-12-31   PRE_CLOSING        6000      BRL  3.000000e+08
130      BR01  2025-12-31   PRE_CLOSING        6100      BRL  6.000000e+07
131      BR01  2025-12-31   PRE_CLOSING        7110      BRL  2.441406e+07
132      BR01  2025-12-31   PRE_CLOSING        7200      BRL  7.500000e+06
133      BR01  2025-12-31   PRE_CLOSING        8000      BRL  2.994922e+07
134      JP01  2024-12-31  POST_CLOSING        1000      JPY  6.000000e+09
135      JP01  2024-12-31  POST_CLOSING        1100      JPY  5.500000e+09
136      JP01  2024-12-31  POST_CLOSING        1200      JPY  4.000000e+09
137      JP01  2024-12-31  POST_CLOSING        1500      JPY  2.200000e+10
138      JP01  2024-12-31  POST_CLOSING        1510      JPY -8.000000e+09
139      JP01  2024-12-31  POST_CLOSING        2000      JPY -4.500000e+09
140      JP01  2024-12-31  POST_CLOSING        2100      JPY -6.000000e+08
141      JP01  2024-12-31  POST_CLOSING        2500      JPY -6.000000e+09
142      JP01  2024-12-31  POST_CLOSING        3000      JPY -1.000000e+10
143      JP01  2024-12-31  POST_CLOSING        3100      JPY -8.400000e+09
144      JP01  2025-12-31   PRE_CLOSING        1000      JPY  6.227000e+09
145      JP01  2025-12-31   PRE_CLOSING        1100      JPY  5.800000e+09
146      JP01  2025-12-31   PRE_CLOSING        1200      JPY  4.200000e+09
147      JP01  2025-12-31   PRE_CLOSING        1500      JPY  2.450000e+10
148      JP01  2025-12-31   PRE_CLOSING        1510      JPY -9.800000e+09
149      JP01  2025-12-31   PRE_CLOSING        2000      JPY -4.650000e+09
150      JP01  2025-12-31   PRE_CLOSING        2100      JPY -6.500000e+08
151      JP01  2025-12-31   PRE_CLOSING        2500      JPY -7.000000e+09
152      JP01  2025-12-31   PRE_CLOSING        3000      JPY -1.000000e+10
153      JP01  2025-12-31   PRE_CLOSING        3100      JPY -8.400000e+09
154      JP01  2025-12-31   PRE_CLOSING        3150      JPY  1.600000e+09
155      JP01  2025-12-31   PRE_CLOSING        4000      JPY -4.000000e+10
156      JP01  2025-12-31   PRE_CLOSING        5000      JPY  2.700000e+10
157      JP01  2025-12-31   PRE_CLOSING        6000      JPY  8.500000e+09
158      JP01  2025-12-31   PRE_CLOSING        6100      JPY  1.800000e+09
159      JP01  2025-12-31   PRE_CLOSING        7100      JPY  9.000000e+07
160      JP01  2025-12-31   PRE_CLOSING        8000      JPY  7.830000e+08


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
entities = pd.read_csv("data/data_entities.csv")

closing_rates = fx[fx["rate_type"] == "CLOSING"].set_index(["currency", "rate_date"])["usd_per_unit"]
avg_rates = fx[fx["rate_type"] == "AVERAGE"].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"] == "SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

print("--- 1. Intercompany loan ---")
for dt in ["2024-12-31", "2025-12-31"]:
    us_1700 = tb[(tb["entity_id"]=="US01") & (tb["period_end"]==dt) & (tb["account_id"]==1700)]["amount_lc"].iloc[0] * closing_rates[("USD", dt)]
    br_2700 = -tb[(tb["entity_id"]=="BR01") & (tb["period_end"]==dt) & (tb["account_id"]==2700)]["amount_lc"].iloc[0] * closing_rates[("BRL", dt)]
    ic_b = ic_bal[ic_bal["as_of"]==dt]["amount"].iloc[0]
    print(f"{dt}: US01 1700={us_1700:,.2f}, BR01 2700={br_2700:,.2f}, ic_bal={ic_b:,.2f}")

print("\n--- 2. Intercompany interest ---")
us_7000 = -tb[(tb["entity_id"]=="US01") & (tb["period_end"]=="2025-12-31") & (tb["account_id"]==7000)]["amount_lc"].iloc[0] * avg_rates["USD"]
br_7110 = -tb[(tb["entity_id"]=="BR01") & (tb["period_end"]=="2025-12-31") & (tb["account_id"]==7110)]["amount_lc"].iloc[0] * avg_rates["BRL"]
ic_int = ic_tx[ic_tx["transaction_type"]=="INTEREST"]["amount"].iloc[0]
print(f"US01 7000={us_7000:,.2f}, BR01 7110={br_7110:,.2f}, ic_tx={ic_int:,.2f}")

print("\n--- 3. Intercompany sales of goods ---")
us_4100 = -tb[(tb["entity_id"]=="US01") & (tb["period_end"]=="2025-12-31") & (tb["account_id"]==4100)]["amount_lc"].iloc[0] * avg_rates["USD"]
for _, row in ic_tx[ic_tx["transaction_type"]=="SALE_OF_GOODS"].iterrows():
    amt_usd = row["amount"] * avg_rates[row["denomination_currency"]]
    print(f"  {row['transaction_id']}: {row['seller_entity_id']} -> {row['buyer_entity_id']}, {row['amount']} {row['denomination_currency']} * {avg_rates[row['denomination_currency']]} = {amt_usd:,.2f} USD")
print(f"US01 4100={us_4100:,.2f}")

print("\n--- 4. Intercompany dividends ---")
us_7300 = -tb[(tb["entity_id"]=="US01") & (tb["period_end"]=="2025-12-31") & (tb["account_id"]==7300)]["amount_lc"].iloc[0] * avg_rates["USD"]
for _, row in ee[(ee["event_type"]=="DIVIDEND") & (ee["counterparty_entity_id"]=="US01")].iterrows():
    amt_usd = row["amount"] * spot_rates[(row["currency"], row["event_date"])]
    print(f"  {row['event_id']}: {row['entity_id']} -> {row['counterparty_entity_id']} on {row['event_date']}, {row['amount']} {row['currency']} * {spot_rates[(row['currency'], row['event_date'])]} = {amt_usd:,.2f} USD")
print(f"US01 7300={us_7300:,.2f}")

print("\n--- 5. Investment in subsidiaries ---")
for dt in ["2024-12-31", "2025-12-31"]:
    us_1600 = tb[(tb["entity_id"]=="US01") & (tb["period_end"]==dt) & (tb["account_id"]==1600)]["amount_lc"].iloc[0] * closing_rates[("USD", dt)]
    subs = entities[entities["entity_id"] != "US01"]["entity_id"].tolist()
    sub_sc = 0.0
    for s in subs:
        open_s = -oe[(oe["entity_id"]==s) & (oe["component"]=="SHARE_CAPITAL")]["amount_usd"].iloc[0]
        if dt == "2025-12-31":
            ev_s = ee[(ee["entity_id"]==s) & (ee["event_type"]=="CAPITAL_CONTRIBUTION")]
            for _, ev in ev_s.iterrows():
                open_s += ev["amount"] * spot_rates[(ev["currency"], ev["event_date"])]
        sub_sc += open_s
    print(f"{dt}: US01 1600={us_1600:,.2f}, Subs Share Capital={sub_sc:,.2f}")


```

```text
--- 1. Intercompany loan ---
2024-12-31: US01 1700=50,000,000.00, BR01 2700=50,000,000.00, ic_bal=50,000,000.00
2025-12-31: US01 1700=50,000,000.00, BR01 2700=50,000,000.00, ic_bal=50,000,000.00

--- 2. Intercompany interest ---
US01 7000=4,000,000.00, BR01 7110=-4,000,000.00, ic_tx=4,000,000.00

--- 3. Intercompany sales of goods ---
  IC-2025-001: US01 -> DE01, 60000000.0 EUR * 1.1 = 66,000,000.00 USD
  IC-2025-002: US01 -> FR01, 40000000.0 EUR * 1.1 = 44,000,000.00 USD
US01 4100=110,000,000.00

--- 4. Intercompany dividends ---
  EV-2025-001: UK01 -> US01 on 2025-06-30, 20000000.0 GBP * 1.37 = 27,400,000.00 USD
  EV-2025-003: JP01 -> US01 on 2025-09-30, 1600000000.0 JPY * 0.0068 = 10,880,000.00 USD
US01 7300=38,280,000.00

--- 5. Investment in subsidiaries ---
2024-12-31: US01 1600=496,000,000.00, Subs Share Capital=496,000,000.00
2025-12-31: US01 1600=506,200,000.00, Subs Share Capital=506,200,000.00


```

```python
import pandas as pd
import numpy as np

# Load Turn 1 outputs or compute directly from source tables
from turn1 import load_source_tables, build_all_income_statements, build_all_balance_sheets, clean_zero

tables = load_source_tables(pd.io.common.Path("data") if hasattr(pd.io.common, "Path") else __import__("pathlib").Path("data"))
# Also load intercompany files
ic_bal = pd.read_csv("data/data_intercompany_balances.csv")
ic_tx = pd.read_csv("data/data_intercompany_transactions.csv")

is_df = build_all_income_statements(tables)
bs_df = build_all_balance_sheets(tables, is_df)

print("=== Sum of Entity 2025 Income Statements ===")
is_sum = is_df.groupby("line_item", sort=False)["amount_usd"].sum()
print(is_sum)

print("\n=== Consolidated Income Statement ===")
# Line items in order:
# Revenue; Cost of goods sold; Selling general and administrative expenses; Depreciation expense;
# Interest expense; Foreign exchange transaction gain (loss); Income tax expense; Net income.
rev_3p = is_sum["Revenue - third parties"]
rev_ic = is_sum["Revenue - intercompany"]
rev_elim = -110_000_000.00
cons_rev = rev_3p + rev_ic + rev_elim

cogs_sum = is_sum["Cost of goods sold"]
cogs_elim = +110_000_000.00
cons_cogs = cogs_sum + cogs_elim

cons_sga = is_sum["Selling general and administrative expenses"]
cons_dep = is_sum["Depreciation expense"]

int_inc_ic = is_sum["Interest income - intercompany"] # +4M
int_inc_elim = -4_000_000.00
int_exp_ext = is_sum["Interest expense - external"] # -34,123,000
int_exp_ic = is_sum["Interest expense - intercompany"] # -4,000,000
int_exp_elim = +4_000_000.00
cons_int_exp = int_exp_ext + int_exp_ic + int_exp_elim # also int_inc_ic + int_inc_elim = 0

cons_fx = is_sum["Foreign exchange transaction gain (loss)"]
cons_tax = is_sum["Income tax expense"]

# Check dividend income: +38,280,000 - 38,280,000 = 0
div_inc_ic = is_sum["Dividend income - intercompany"]
div_inc_elim = -38_280_000.00

cons_ni = cons_rev + cons_cogs + cons_sga + cons_dep + cons_int_exp + cons_fx + cons_tax
sum_entity_ni = is_sum["Net income"]
print(f"Revenue: {cons_rev:,.2f}")
print(f"Cost of goods sold: {cons_cogs:,.2f}")
print(f"SG&A: {cons_sga:,.2f}")
print(f"Depreciation: {cons_dep:,.2f}")
print(f"Interest expense: {cons_int_exp:,.2f}")
print(f"FX gain (loss): {cons_fx:,.2f}")
print(f"Income tax expense: {cons_tax:,.2f}")
print(f"Consolidated Net income: {cons_ni:,.2f}")
print(f"Check: Sum of entity NI ({sum_entity_ni:,.2f}) - IC dividends ({38_280_000:,.2f}) = {sum_entity_ni - 38_280_000:,.2f}")


```

```text
=== Sum of Entity 2025 Income Statements ===
line_item
Revenue - third parties                        2.894144e+09
Revenue - intercompany                         1.100000e+08
Cost of goods sold                            -1.915901e+09
Selling general and administrative expenses   -5.924020e+08
Depreciation expense                          -1.387904e+08
Interest income - intercompany                 4.000000e+06
Interest expense - external                   -3.412300e+07
Interest expense - intercompany               -4.000000e+06
Foreign exchange transaction gain (loss)      -1.228800e+06
Dividend income - intercompany                 3.828000e+07
Income tax expense                            -7.687698e+07
Net income                                     2.831020e+08
Name: amount_usd, dtype: float64

=== Consolidated Income Statement ===
Revenue: 2,894,144,000.00
Cost of goods sold: -1,805,900,800.00
SG&A: -592,402,000.00
Depreciation: -138,790,400.00
Interest expense: -34,123,000.00
FX gain (loss): -1,228,800.00
Income tax expense: -76,876,980.00
Consolidated Net income: 244,822,020.00
Check: Sum of entity NI (283,102,020.00) - IC dividends (38,280,000.00) = 244,822,020.00


```

```python
import pandas as pd
from pathlib import Path
from turn1 import load_source_tables, build_all_income_statements, build_all_balance_sheets, clean_zero

tables = load_source_tables(Path("data"))
is_df = build_all_income_statements(tables)
bs_df = build_all_balance_sheets(tables, is_df)

for dt in ["2024-12-31", "2025-12-31"]:
    print(f"\n=== Sum of Entity Balance Sheets at {dt} ===")
    sub = bs_df[bs_df["period_end"] == dt].groupby("line_item", sort=False)["amount_usd"].sum()
    print(sub)

    inv_sub_elim = sub["Investment in subsidiaries"] # 496M in 2024, 506.2M in 2025
    ic_loan_elim = sub["Intercompany loan receivable"] # 50M in both

    cash = sub["Cash and cash equivalents"]
    ar = sub["Trade receivables"]
    inv = sub["Inventories"]
    ppe = sub["Property plant and equipment - net"]
    tot_assets = cash + ar + inv + ppe

    ap = sub["Trade payables"]
    tax_pay = sub["Income taxes payable"]
    lt_debt = sub["Long-term debt"]
    tot_liab = ap + tax_pay + lt_debt

    sc = sub["Share capital"] - inv_sub_elim
    re = sub["Retained earnings"]
    aoci = sub["Cumulative translation adjustment"]
    tot_eq = sc + re + aoci
    tot_l_eq = tot_liab + tot_eq

    print(f"\n--- Consolidated BS at {dt} ---")
    print(f"Cash: {cash:,.2f}")
    print(f"AR: {ar:,.2f}")
    print(f"Inv: {inv:,.2f}")
    print(f"PPE net: {ppe:,.2f}")
    print(f"Total assets: {tot_assets:,.2f}")
    print(f"AP: {ap:,.2f}")
    print(f"Tax payable: {tax_pay:,.2f}")
    print(f"LT debt: {lt_debt:,.2f}")
    print(f"Total liabilities: {tot_liab:,.2f}")
    print(f"Share capital: {sc:,.2f}")
    print(f"Retained earnings: {re:,.2f}")
    print(f"AOCI: {aoci:,.2f}")
    print(f"Total equity: {tot_eq:,.2f}")
    print(f"Total L & E: {tot_l_eq:,.2f}")


```

```text

=== Sum of Entity Balance Sheets at 2024-12-31 ===
line_item
Cash and cash equivalents             3.327200e+08
Trade receivables                     3.325500e+08
Inventories                           2.810000e+08
Property plant and equipment - net    1.143200e+09
Investment in subsidiaries            4.960000e+08
Intercompany loan receivable          5.000000e+07
Total assets                          2.635470e+09
Trade payables                        2.599800e+08
Income taxes payable                  3.977000e+07
Long-term debt                        7.216000e+08
Intercompany loan payable             5.000000e+07
Total liabilities                     1.071350e+09
Share capital                         8.960000e+08
Retained earnings                     8.130000e+08
Cumulative translation adjustment    -1.448800e+08
Total equity                          1.564120e+09
Total liabilities and equity          2.635470e+09
Name: amount_usd, dtype: float64

--- Consolidated BS at 2024-12-31 ---
Cash: 332,720,000.00
AR: 332,550,000.00
Inv: 281,000,000.00
PPE net: 1,143,200,000.00
Total assets: 2,089,470,000.00
AP: 259,980,000.00
Tax payable: 39,770,000.00
LT debt: 721,600,000.00
Total liabilities: 1,021,350,000.00
Share capital: 400,000,000.00
Retained earnings: 813,000,000.00
AOCI: -144,880,000.00
Total equity: 1,068,120,000.00
Total L & E: 2,089,470,000.00

=== Sum of Entity Balance Sheets at 2025-12-31 ===
line_item
Cash and cash equivalents             3.856988e+08
Trade receivables                     3.727050e+08
Inventories                           3.113588e+08
Property plant and equipment - net    1.223348e+09
Investment in subsidiaries            5.062000e+08
Intercompany loan receivable          5.000000e+07
Total assets                          2.849310e+09
Trade payables                        2.817375e+08
Income taxes payable                  4.475000e+07
Long-term debt                        6.767000e+08
Intercompany loan payable             5.000000e+07
Total liabilities                     1.053188e+09
Share capital                         9.062000e+08
Retained earnings                     9.778220e+08
Cumulative translation adjustment    -8.789943e+07
Total equity                          1.796123e+09
Total liabilities and equity          2.849310e+09
Name: amount_usd, dtype: float64

--- Consolidated BS at 2025-12-31 ---
Cash: 385,698,837.30
AR: 372,705,000.00
Inv: 311,358,750.00
PPE net: 1,223,347,500.00
Total assets: 2,293,110,087.30
AP: 281,737,500.00
Tax payable: 44,750,000.00
LT debt: 676,700,000.00
Total liabilities: 1,003,187,500.00
Share capital: 400,000,000.00
Retained earnings: 977,822,020.00
AOCI: -87,899,432.70
Total equity: 1,289,922,587.30
Total L & E: 2,293,110,087.30


```

```python
code = '''"""FY2025 Year-End Close and Consolidation - Steps 1 & 2: Entity Translation & Group Consolidation (ASC 830-30 & ASC 810)."""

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
        # In presentation, revenues are + and expenses are -; a Dr (+) reduces profit, a Cr (-) increases profit.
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
            return clean_zero(
                float(summed.get(line_item, 0.0)) + float(elims.get(line_item, 0.0))
            )

        def net_credit_item(line_item: str) -> float:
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

    # Compute total dividends declared across all entities in USD, then remove eliminated IC dividends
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
    # In presentation, dividends are negative (-total_entity_divs_usd); credit elimination reduces the outflow.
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

    for comp in ("Share capital", "Retained earnings", "Accumulated other comprehensive income"):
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
    status = "PASS" if bool(np.isclose(act_clean, exp_clean, atol=tolerance, rtol=0.0)) else "FAIL"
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
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
) -> pd.DataFrame:
    """Run all Step 1 entity checks and Step 2 consolidation validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled entity tables, consolidation tables, and validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Save all Step 1 and Step 2 output tables to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    single_amount_tables: tuple[tuple[str, pd.DataFrame], ...] = (
        ("entity_balance_sheet_usd.csv", entity_balance_sheets),
        ("entity_income_statement_usd.csv", entity_income_statements),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", equity_rollforward),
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
    """Execute Steps 1 & 2 entity translation and US GAAP group consolidation."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn2"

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

    checks = run_validation_checks(
        tables=tables,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
    )

    print_results(
        entities=tables["data_entities"],
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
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
        checks=checks,
    )


if __name__ == "__main__":
    main()
'''

with open("turn2.py", "w", encoding="utf-8") as f:
    f.write(code)

import subprocess
res = subprocess.run(["python", "turn2.py"], capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
print("STDERR:\n", res.stderr)
print("RETURNCODE:", res.returncode)


```

```text
STDOUT:
 
STDERR:
   File "/home/bard/turn2.py", line 1049
    return "
           ^
SyntaxError: unterminated string literal (detected at line 1049)

RETURNCODE: 1


```

```python
code = r'''"""FY2025 Year-End Close and Consolidation - Steps 1 & 2: Entity Translation & Group Consolidation (ASC 830-30 & ASC 810)."""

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
            return clean_zero(
                float(summed.get(line_item, 0.0)) + float(elims.get(line_item, 0.0))
            )

        def net_credit_item(line_item: str) -> float:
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

    for comp in ("Share capital", "Retained earnings", "Accumulated other comprehensive income"):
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
    status = "PASS" if bool(np.isclose(act_clean, exp_clean, atol=tolerance, rtol=0.0)) else "FAIL"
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
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
) -> pd.DataFrame:
    """Run all Step 1 entity checks and Step 2 consolidation validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled entity tables, consolidation tables, and validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Save all Step 1 and Step 2 output tables to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    single_amount_tables: tuple[tuple[str, pd.DataFrame], ...] = (
        ("entity_balance_sheet_usd.csv", entity_balance_sheets),
        ("entity_income_statement_usd.csv", entity_income_statements),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", equity_rollforward),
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
    """Execute Steps 1 & 2 entity translation and US GAAP group consolidation."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn2"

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

    checks = run_validation_checks(
        tables=tables,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
    )

    print_results(
        entities=tables["data_entities"],
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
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
        checks=checks,
    )


if __name__ == "__main__":
    main()
'''

with open("turn2.py", "w", encoding="utf-8") as f:
    f.write(code)

import subprocess
res = subprocess.run(["python", "turn2.py"], capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
print("STDERR:\n", res.stderr)
print("RETURNCODE:", res.returncode)


```

```text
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

=== Validation Checks ===
check                                                                          | entity_id |      expected |        actual | difference | status
-------------------------------------------------------------------------------+-----------+---------------+---------------+------------+-------
Trial balance sums to zero (2024-12-31)                                        | US01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | UK01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | DE01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | FR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | BR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)                                        | JP01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | US01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | UK01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | DE01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | FR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | BR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)                                        | JP01      |          0.00 |          0.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | US01      | 1546000000.00 | 1546000000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | UK01      |  278750000.00 |  278750000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | DE01      |  306800000.00 |  306800000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | FR01      |  169520000.00 |  169520000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | BR01      |  145600000.00 |  145600000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)                                 | JP01      |  188800000.00 |  188800000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | US01      | 1607640000.00 | 1607640000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | UK01      |  308870000.00 |  308870000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | DE01      |  358857600.00 |  358857600.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | FR01      |  209380000.00 |  209380000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | BR01      |  163536987.30 |  163536987.30 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)                                 | JP01      |  201025500.00 |  201025500.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | US01      |          0.00 |          0.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | UK01      |  -25000000.00 |  -25000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | DE01      |  -22160000.00 |  -22160000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | FR01      |  -14480000.00 |  -14480000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | BR01      |  -41000000.00 |  -41000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity                               | JP01      |  -42240000.00 |  -42240000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | US01      |   80000000.00 |   80000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | UK01      |   20000000.00 |   20000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | DE01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | FR01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | BR01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)                                  | JP01      | 1600000000.00 | 1600000000.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany loan (2024-12-31)                       | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Investment in subsidiaries (2024-12-31)              | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany loan (2025-12-31)                       | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany interest (2025-12-31)                   | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany sales of goods (2025-12-31)             | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Intercompany dividends (2025-12-31)                  | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
Elimination nets to zero: Investment in subsidiaries (2025-12-31)              | GROUP     |          0.00 |          0.00 |       0.00 | PASS  
IC loan receivable equals payable (2024-12-31)                                 | GROUP     |   50000000.00 |   50000000.00 |       0.00 | PASS  
Investment in subsidiaries equals sub share capital (2024-12-31)               | GROUP     |  496000000.00 |  496000000.00 |       0.00 | PASS  
IC loan receivable equals payable (2025-12-31)                                 | GROUP     |   50000000.00 |   50000000.00 |       0.00 | PASS  
Investment in subsidiaries equals sub share capital (2025-12-31)               | GROUP     |  506200000.00 |  506200000.00 |       0.00 | PASS  
IC interest income equals IC interest expense (2025)                           | GROUP     |    4000000.00 |    4000000.00 |       0.00 | PASS  
IC revenue equals IC purchases in COGS (2025)                                  | GROUP     |  110000000.00 |  110000000.00 |       0.00 | PASS  
IC dividend income equals sub dividends to parent (2025)                       | GROUP     |   38280000.00 |   38280000.00 |       0.00 | PASS  
Consolidated balance sheet balances (2024-12-31)                               | GROUP     | 2089470000.00 | 2089470000.00 |       0.00 | PASS  
Consolidated balance sheet balances (2025-12-31)                               | GROUP     | 2293110087.30 | 2293110087.30 |       0.00 | PASS  
Equity roll-forward closing matches BS: Share capital                          | GROUP     |  400000000.00 |  400000000.00 |       0.00 | PASS  
Equity roll-forward closing matches BS: Retained earnings                      | GROUP     |  977822020.00 |  977822020.00 |       0.00 | PASS  
Equity roll-forward closing matches BS: Accumulated other comprehensive income | GROUP     |  -87899432.70 |  -87899432.70 |       0.00 | PASS  
Equity roll-forward closing matches BS: Total equity                           | GROUP     | 1289922587.30 | 1289922587.30 |       0.00 | PASS  


STDERR:
 OpenBLAS WARNING - could not determine the L2 cache size on this system, assuming 256k

RETURNCODE: 0


```

```python
import os

out_dir = "output/turn2"
for fn in sorted(os.listdir(out_dir)):
    print(f"=== {out_dir}/{fn} ===")
    with open(os.path.join(out_dir, fn)) as f:
        print(f.read())


```

```text
=== output/turn2/checks.csv ===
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

=== output/turn2/consolidated_balance_sheet.csv ===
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
2025-12-31,Cash and cash equivalents,385698837.30
2025-12-31,Trade receivables,372705000.00
2025-12-31,Inventories,311358750.00
2025-12-31,Property plant and equipment - net,1223347500.00
2025-12-31,Total assets,2293110087.30
2025-12-31,Trade payables,281737500.00
2025-12-31,Income taxes payable,44750000.00
2025-12-31,Long-term debt,676700000.00
2025-12-31,Total liabilities,1003187500.00
2025-12-31,Share capital,400000000.00
2025-12-31,Retained earnings,977822020.00
2025-12-31,Accumulated other comprehensive income,-87899432.70
2025-12-31,Total equity,1289922587.30
2025-12-31,Total liabilities and equity,2293110087.30

=== output/turn2/consolidated_income_statement.csv ===
line_item,amount_usd
Revenue,2894144000.00
Cost of goods sold,-1805900800.00
Selling general and administrative expenses,-592402000.00
Depreciation expense,-138790400.00
Interest expense,-34123000.00
Foreign exchange transaction gain (loss),-1228800.00
Income tax expense,-76876980.00
Net income,244822020.00

=== output/turn2/eliminations.csv ===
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

=== output/turn2/entity_balance_sheet_usd.csv ===
entity_id,period_end,line_item,amount_usd
US01,2024-12-31,Cash and cash equivalents,180000000.00
US01,2024-12-31,Trade receivables,150000000.00
US01,2024-12-31,Inventories,120000000.00
US01,2024-12-31,Property plant and equipment - net,550000000.00
US01,2024-12-31,Investment in subsidiaries,496000000.00
US01,2024-12-31,Intercompany loan receivable,50000000.00
US01,2024-12-31,Total assets,1546000000.00
US01,2024-12-31,Trade payables,110000000.00
US01,2024-12-31,Income taxes payable,20000000.00
US01,2024-12-31,Long-term debt,600000000.00
US01,2024-12-31,Intercompany loan payable,0.00
US01,2024-12-31,Total liabilities,730000000.00
US01,2024-12-31,Share capital,400000000.00
US01,2024-12-31,Retained earnings,416000000.00
US01,2024-12-31,Cumulative translation adjustment,0.00
US01,2024-12-31,Total equity,816000000.00
US01,2024-12-31,Total liabilities and equity,1546000000.00
UK01,2024-12-31,Cash and cash equivalents,50000000.00
UK01,2024-12-31,Trade receivables,43750000.00
UK01,2024-12-31,Inventories,35000000.00
UK01,2024-12-31,Property plant and equipment - net,150000000.00
UK01,2024-12-31,Investment in subsidiaries,0.00
UK01,2024-12-31,Intercompany loan receivable,0.00
UK01,2024-12-31,Total assets,278750000.00
UK01,2024-12-31,Trade payables,37500000.00
UK01,2024-12-31,Income taxes payable,6250000.00
UK01,2024-12-31,Long-term debt,0.00
UK01,2024-12-31,Intercompany loan payable,0.00
UK01,2024-12-31,Total liabilities,43750000.00
UK01,2024-12-31,Share capital,120000000.00
UK01,2024-12-31,Retained earnings,140000000.00
UK01,2024-12-31,Cumulative translation adjustment,-25000000.00
UK01,2024-12-31,Total equity,235000000.00
UK01,2024-12-31,Total liabilities and equity,278750000.00
DE01,2024-12-31,Cash and cash equivalents,31200000.00
DE01,2024-12-31,Trade receivables,46800000.00
DE01,2024-12-31,Inventories,52000000.00
DE01,2024-12-31,Property plant and equipment - net,176800000.00
DE01,2024-12-31,Investment in subsidiaries,0.00
DE01,2024-12-31,Intercompany loan receivable,0.00
DE01,2024-12-31,Total assets,306800000.00
DE01,2024-12-31,Trade payables,41600000.00
DE01,2024-12-31,Income taxes payable,4160000.00
DE01,2024-12-31,Long-term debt,83200000.00
DE01,2024-12-31,Intercompany loan payable,0.00
DE01,2024-12-31,Total liabilities,128960000.00
DE01,2024-12-31,Share capital,120000000.00
DE01,2024-12-31,Retained earnings,80000000.00
DE01,2024-12-31,Cumulative translation adjustment,-22160000.00
DE01,2024-12-31,Total equity,177840000.00
DE01,2024-12-31,Total liabilities and equity,306800000.00
FR01,2024-12-31,Cash and cash equivalents,18720000.00
FR01,2024-12-31,Trade receivables,31200000.00
FR01,2024-12-31,Inventories,26000000.00
FR01,2024-12-31,Property plant and equipment - net,93600000.00
FR01,2024-12-31,Investment in subsidiaries,0.00
FR01,2024-12-31,Intercompany loan receivable,0.00
FR01,2024-12-31,Total assets,169520000.00
FR01,2024-12-31,Trade payables,22880000.00
FR01,2024-12-31,Income taxes payable,3120000.00
FR01,2024-12-31,Long-term debt,0.00
FR01,2024-12-31,Intercompany loan payable,0.00
FR01,2024-12-31,Total liabilities,26000000.00
FR01,2024-12-31,Share capital,66000000.00
FR01,2024-12-31,Retained earnings,92000000.00
FR01,2024-12-31,Cumulative translation adjustment,-14480000.00
FR01,2024-12-31,Total equity,143520000.00
FR01,2024-12-31,Total liabilities and equity,169520000.00
BR01,2024-12-31,Cash and cash equivalents,14400000.00
BR01,2024-12-31,Trade receivables,25600000.00
BR01,2024-12-31,Inventories,22400000.00
BR01,2024-12-31,Property plant and equipment - net,83200000.00
BR01,2024-12-31,Investment in subsidiaries,0.00
BR01,2024-12-31,Intercompany loan receivable,0.00
BR01,2024-12-31,Total assets,145600000.00
BR01,2024-12-31,Trade payables,19200000.00
BR01,2024-12-31,Income taxes payable,2400000.00
BR01,2024-12-31,Long-term debt,0.00
BR01,2024-12-31,Intercompany loan payable,50000000.00
BR01,2024-12-31,Total liabilities,71600000.00
BR01,2024-12-31,Share capital,100000000.00
BR01,2024-12-31,Retained earnings,15000000.00
BR01,2024-12-31,Cumulative translation adjustment,-41000000.00
BR01,2024-12-31,Total equity,74000000.00
BR01,2024-12-31,Total liabilities and equity,145600000.00
JP01,2024-12-31,Cash and cash equivalents,38400000.00
JP01,2024-12-31,Trade receivables,35200000.00
JP01,2024-12-31,Inventories,25600000.00
JP01,2024-12-31,Property plant and equipment - net,89600000.00
JP01,2024-12-31,Investment in subsidiaries,0.00
JP01,2024-12-31,Intercompany loan receivable,0.00
JP01,2024-12-31,Total assets,188800000.00
JP01,2024-12-31,Trade payables,28800000.00
JP01,2024-12-31,Income taxes payable,3840000.00
JP01,2024-12-31,Long-term debt,38400000.00
JP01,2024-12-31,Intercompany loan payable,0.00
JP01,2024-12-31,Total liabilities,71040000.00
JP01,2024-12-31,Share capital,90000000.00
JP01,2024-12-31,Retained earnings,70000000.00
JP01,2024-12-31,Cumulative translation adjustment,-42240000.00
JP01,2024-12-31,Total equity,117760000.00
JP01,2024-12-31,Total liabilities and equity,188800000.00
US01,2025-12-31,Cash and cash equivalents,201440000.00
US01,2025-12-31,Trade receivables,162000000.00
US01,2025-12-31,Inventories,128000000.00
US01,2025-12-31,Property plant and equipment - net,560000000.00
US01,2025-12-31,Investment in subsidiaries,506200000.00
US01,2025-12-31,Intercompany loan receivable,50000000.00
US01,2025-12-31,Total assets,1607640000.00
US01,2025-12-31,Trade payables,116000000.00
US01,2025-12-31,Income taxes payable,22000000.00
US01,2025-12-31,Long-term debt,550000000.00
US01,2025-12-31,Intercompany loan payable,0.00
US01,2025-12-31,Total liabilities,688000000.00
US01,2025-12-31,Share capital,400000000.00
US01,2025-12-31,Retained earnings,519640000.00
US01,2025-12-31,Cumulative translation adjustment,0.00
US01,2025-12-31,Total equity,919640000.00
US01,2025-12-31,Total liabilities and equity,1607640000.00
UK01,2025-12-31,Cash and cash equivalents,50250000.00
UK01,2025-12-31,Trade receivables,50920000.00
UK01,2025-12-31,Inventories,40200000.00
UK01,2025-12-31,Property plant and equipment - net,167500000.00
UK01,2025-12-31,Investment in subsidiaries,0.00
UK01,2025-12-31,Intercompany loan receivable,0.00
UK01,2025-12-31,Total assets,308870000.00
UK01,2025-12-31,Trade payables,41540000.00
UK01,2025-12-31,Income taxes payable,7035000.00
UK01,2025-12-31,Long-term debt,0.00
UK01,2025-12-31,Intercompany loan payable,0.00
UK01,2025-12-31,Total liabilities,48575000.00
UK01,2025-12-31,Share capital,120000000.00
UK01,2025-12-31,Retained earnings,146725000.00
UK01,2025-12-31,Cumulative translation adjustment,-6430000.00
UK01,2025-12-31,Total equity,260295000.00
UK01,2025-12-31,Total liabilities and equity,308870000.00
DE01,2025-12-31,Cash and cash equivalents,31737600.00
DE01,2025-12-31,Trade receivables,56840000.00
DE01,2025-12-31,Inventories,63800000.00
DE01,2025-12-31,Property plant and equipment - net,206480000.00
DE01,2025-12-31,Investment in subsidiaries,0.00
DE01,2025-12-31,Intercompany loan receivable,0.00
DE01,2025-12-31,Total assets,358857600.00
DE01,2025-12-31,Trade payables,49880000.00
DE01,2025-12-31,Income taxes payable,5220000.00
DE01,2025-12-31,Long-term debt,81200000.00
DE01,2025-12-31,Intercompany loan payable,0.00
DE01,2025-12-31,Total liabilities,136300000.00
DE01,2025-12-31,Share capital,120000000.00
DE01,2025-12-31,Retained earnings,102946000.00
DE01,2025-12-31,Cumulative translation adjustment,-388400.00
DE01,2025-12-31,Total equity,222557600.00
DE01,2025-12-31,Total liabilities and equity,358857600.00
FR01,2025-12-31,Cash and cash equivalents,36540000.00
FR01,2025-12-31,Trade receivables,37120000.00
FR01,2025-12-31,Inventories,27840000.00
FR01,2025-12-31,Property plant and equipment - net,107880000.00
FR01,2025-12-31,Investment in subsidiaries,0.00
FR01,2025-12-31,Intercompany loan receivable,0.00
FR01,2025-12-31,Total assets,209380000.00
FR01,2025-12-31,Trade payables,23780000.00
FR01,2025-12-31,Income taxes payable,3770000.00
FR01,2025-12-31,Long-term debt,0.00
FR01,2025-12-31,Intercompany loan payable,0.00
FR01,2025-12-31,Total liabilities,27550000.00
FR01,2025-12-31,Share capital,66000000.00
FR01,2025-12-31,Retained earnings,112625000.00
FR01,2025-12-31,Cumulative translation adjustment,3205000.00
FR01,2025-12-31,Total equity,181830000.00
FR01,2025-12-31,Total liabilities and equity,209380000.00
BR01,2025-12-31,Cash and cash equivalents,25255737.30
BR01,2025-12-31,Trade receivables,28125000.00
BR01,2025-12-31,Inventories,24218750.00
BR01,2025-12-31,Property plant and equipment - net,85937500.00
BR01,2025-12-31,Investment in subsidiaries,0.00
BR01,2025-12-31,Intercompany loan receivable,0.00
BR01,2025-12-31,Total assets,163536987.30
BR01,2025-12-31,Trade payables,20312500.00
BR01,2025-12-31,Income taxes payable,2500000.00
BR01,2025-12-31,Long-term debt,0.00
BR01,2025-12-31,Intercompany loan payable,50000000.00
BR01,2025-12-31,Total liabilities,72812500.00
BR01,2025-12-31,Share capital,110200000.00
BR01,2025-12-31,Retained earnings,24525120.00
BR01,2025-12-31,Cumulative translation adjustment,-44000632.70
BR01,2025-12-31,Total equity,90724487.30
BR01,2025-12-31,Total liabilities and equity,163536987.30
JP01,2025-12-31,Cash and cash equivalents,40475500.00
JP01,2025-12-31,Trade receivables,37700000.00
JP01,2025-12-31,Inventories,27300000.00
JP01,2025-12-31,Property plant and equipment - net,95550000.00
JP01,2025-12-31,Investment in subsidiaries,0.00
JP01,2025-12-31,Intercompany loan receivable,0.00
JP01,2025-12-31,Total assets,201025500.00
JP01,2025-12-31,Trade payables,30225000.00
JP01,2025-12-31,Income taxes payable,4225000.00
JP01,2025-12-31,Long-term debt,45500000.00
JP01,2025-12-31,Intercompany loan payable,0.00
JP01,2025-12-31,Total liabilities,79950000.00
JP01,2025-12-31,Share capital,90000000.00
JP01,2025-12-31,Retained earnings,71360900.00
JP01,2025-12-31,Cumulative translation adjustment,-40285400.00
JP01,2025-12-31,Total equity,121075500.00
JP01,2025-12-31,Total liabilities and equity,201025500.00

=== output/turn2/entity_income_statement_usd.csv ===
entity_id,line_item,amount_usd
US01,Revenue - third parties,1200000000.00
US01,Revenue - intercompany,110000000.00
US01,Cost of goods sold,-780000000.00
US01,Selling general and administrative expenses,-260000000.00
US01,Depreciation expense,-60000000.00
US01,Interest income - intercompany,4000000.00
US01,Interest expense - external,-30000000.00
US01,Interest expense - intercompany,0.00
US01,Foreign exchange transaction gain (loss),0.00
US01,Dividend income - intercompany,38280000.00
US01,Income tax expense,-38640000.00
US01,Net income,183640000.00
UK01,Revenue - third parties,416000000.00
UK01,Revenue - intercompany,0.00
UK01,Cost of goods sold,-260000000.00
UK01,Selling general and administrative expenses,-91000000.00
UK01,Depreciation expense,-19500000.00
UK01,Interest income - intercompany,0.00
UK01,Interest expense - external,0.00
UK01,Interest expense - intercompany,0.00
UK01,Foreign exchange transaction gain (loss),0.00
UK01,Dividend income - intercompany,0.00
UK01,Income tax expense,-11375000.00
UK01,Net income,34125000.00
DE01,Revenue - third parties,462000000.00
DE01,Revenue - intercompany,0.00
DE01,Cost of goods sold,-319000000.00
DE01,Selling general and administrative expenses,-82500000.00
DE01,Depreciation expense,-24200000.00
DE01,Interest income - intercompany,0.00
DE01,Interest expense - external,-3520000.00
DE01,Interest expense - intercompany,0.00
DE01,Foreign exchange transaction gain (loss),0.00
DE01,Dividend income - intercompany,0.00
DE01,Income tax expense,-9834000.00
DE01,Net income,22946000.00
FR01,Revenue - third parties,286000000.00
FR01,Revenue - intercompany,0.00
FR01,Cost of goods sold,-192500000.00
FR01,Selling general and administrative expenses,-52800000.00
FR01,Depreciation expense,-13200000.00
FR01,Interest income - intercompany,0.00
FR01,Interest expense - external,0.00
FR01,Interest expense - intercompany,0.00
FR01,Foreign exchange transaction gain (loss),0.00
FR01,Dividend income - intercompany,0.00
FR01,Income tax expense,-6875000.00
FR01,Net income,20625000.00
BR01,Revenue - third parties,262144000.00
BR01,Revenue - intercompany,0.00
BR01,Cost of goods sold,-183500800.00
BR01,Selling general and administrative expenses,-49152000.00
BR01,Depreciation expense,-9830400.00
BR01,Interest income - intercompany,0.00
BR01,Interest expense - external,0.00
BR01,Interest expense - intercompany,-4000000.00
BR01,Foreign exchange transaction gain (loss),-1228800.00
BR01,Dividend income - intercompany,0.00
BR01,Income tax expense,-4906880.00
BR01,Net income,9525120.00
JP01,Revenue - third parties,268000000.00
JP01,Revenue - intercompany,0.00
JP01,Cost of goods sold,-180900000.00
JP01,Selling general and administrative expenses,-56950000.00
JP01,Depreciation expense,-12060000.00
JP01,Interest income - intercompany,0.00
JP01,Interest expense - external,-603000.00
JP01,Interest expense - intercompany,0.00
JP01,Foreign exchange transaction gain (loss),0.00
JP01,Dividend income - intercompany,0.00
JP01,Income tax expense,-5246100.00
JP01,Net income,12240900.00

=== output/turn2/equity_rollforward.csv ===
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
Accumulated other comprehensive income,Other comprehensive income,56980567.30
Accumulated other comprehensive income,Closing balance,-87899432.70
Total equity,Opening balance,1068120000.00
Total equity,Net income,244822020.00
Total equity,Dividends declared,-80000000.00
Total equity,Other comprehensive income,56980567.30
Total equity,Closing balance,1289922587.30



```

```python
code = r'''"""FY2025 Year-End Close and Consolidation - Steps 1 & 2: Entity Translation & Group Consolidation (ASC 830-30 & ASC 810)."""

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

    for comp in ("Share capital", "Retained earnings", "Accumulated other comprehensive income"):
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
    status = "PASS" if bool(np.isclose(act_clean, exp_clean, atol=tolerance, rtol=0.0)) else "FAIL"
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
    consolidated_bs: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
) -> pd.DataFrame:
    """Run all Step 1 entity checks and Step 2 consolidation validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled entity tables, consolidation tables, and validation checks."""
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
    checks: pd.DataFrame,
) -> None:
    """Save all Step 1 and Step 2 output tables to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    single_amount_tables: tuple[tuple[str, pd.DataFrame], ...] = (
        ("entity_balance_sheet_usd.csv", entity_balance_sheets),
        ("entity_income_statement_usd.csv", entity_income_statements),
        ("eliminations.csv", eliminations),
        ("consolidated_income_statement.csv", consolidated_is),
        ("consolidated_balance_sheet.csv", consolidated_bs),
        ("equity_rollforward.csv", equity_rollforward),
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
    """Execute Steps 1 & 2 entity translation and US GAAP group consolidation."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn2"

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

    checks = run_validation_checks(
        tables=tables,
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
    )

    print_results(
        entities=tables["data_entities"],
        entity_balance_sheets=entity_balance_sheets,
        entity_income_statements=entity_income_statements,
        eliminations=eliminations,
        consolidated_is=consolidated_is,
        consolidated_bs=consolidated_bs,
        equity_rollforward=equity_rollforward,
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
        checks=checks,
    )


if __name__ == "__main__":
    main()
'''

with open("turn2.py", "w", encoding="utf-8") as f:
    f.write(code)

import ast, subprocess
tree = ast.parse(code)
classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
missing_doc = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and ast.get_docstring(n) is None]
print("Classes:", classes)
print("Functions missing docstring:", missing_doc)

res = subprocess.run(["python", "turn2.py"], capture_output=True, text=True)
print("Return code:", res.returncode)


```

```text
Classes: []
Functions missing docstring: []
Return code: 0


```

Your Python file `turn2.py` is ready 


### Summary of Step 2 Consolidation & Outputs (`output/turn2/`)

* **Consolidation Eliminations (`eliminations.csv`, debit positive / credit negative):**
    * **Intercompany loan:** Eliminates `50000000.00` USD (`Intercompany loan payable` debit vs. `Intercompany loan receivable` credit) at both `2024-12-31` and `2025-12-31`.
    * **Intercompany interest:** Eliminates `4000000.00` USD (`Interest income - intercompany` debit vs. `Interest expense - intercompany` credit) in 2025.
    * **Intercompany sales of goods:** Eliminates `110000000.00` USD (`Revenue - intercompany` debit vs. `Cost of goods sold` credit) for US01 sales to DE01 (`66000000.00` USD) and FR01 (`44000000.00` USD).
    * **Intercompany dividends:** Eliminates `38280000.00` USD (`Dividend income - intercompany` debit vs. `Dividends declared` credit) for UK01 (`27400000.00` USD) and JP01 (`10880000.00` USD) dividends paid to US01.
    * **Investment in subsidiaries:** Eliminates `496000000.00` USD at `2024-12-31` and `506200000.00` USD at `2025-12-31` (`Share capital` debit vs. `Investment in subsidiaries` credit, reflecting the `10200000.00` USD capital contribution to BR01 in 2025).


* **Consolidated Statements & Roll-Forward:**
    * `consolidated_income_statement.csv`: Consolidated Revenue of `2894144000.00` USD and Consolidated Net Income of `244822020.00` USD.
    * `consolidated_balance_sheet.csv`: Total Assets and Total Liabilities & Equity of `2089470000.00` USD at `2024-12-31` and `2293110087.30` USD at `2025-12-31`, with group CTA presented as `Accumulated other comprehensive income` (`-144880000.00` USD at `2024-12-31` and `-87899432.70` USD at `2025-12-31`).
    * `equity_rollforward.csv`: Reconciles opening consolidated equity (`1068120000.00` USD) plus consolidated net income (`244822020.00` USD), less external dividends declared (`-80000000.00` USD), plus 2025 translation OCI (`56980567.30` USD) to closing consolidated equity (`1289922587.30` USD).
    * `checks.csv`: All 56 entity and group validation checks pass with `0.00` variance.

















