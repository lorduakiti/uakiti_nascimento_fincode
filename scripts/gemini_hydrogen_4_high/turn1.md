```python
import os
import glob
import pandas as pd

print("CWD:", os.getcwd())
print("Files in CWD:", os.listdir("."))
for f in sorted(glob.glob("*.csv")):
    print(f"\n=== {f} ===")
    df = pd.read_csv(f)
    print(df.to_string())


```

```text
CWD: /home/bard
Files in CWD: ['data_entities.csv', 'data_chart_of_accounts.csv', 'data_trial_balances.csv', 'data_ppe_rollforward_lc.csv', 'data_opening_translated_equity.csv', 'data_intercompany_transactions.csv', 'data_intercompany_balances.csv', 'data_fx_rates.csv', 'data_equity_events.csv']

=== data_chart_of_accounts.csv ===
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

=== data_entities.csv ===
  entity_id                  entity_name country_code functional_currency parent_entity_id  ownership_pct formation_date
0      US01    Meridian Table Foods Inc.           US                 USD              NaN            1.0     1998-03-02
1      UK01  Meridian Table Foods UK Ltd           GB                 GBP             US01            1.0     2007-05-14
2      DE01   Meridian Lebensmittel GmbH           DE                 EUR             US01            1.0     2009-09-01
3      FR01     Meridian Alimentaire SAS           FR                 EUR             US01            1.0     2012-02-20
4      BR01      Meridian Alimentos Ltda           BR                 BRL             US01            1.0     2014-07-07
5      JP01      Meridian Foods Japan KK           JP                 JPY             US01            1.0     2016-11-01

=== data_equity_events.csv ===
      event_id entity_id            event_type  event_date counterparty_entity_id currency        amount
0  EV-2025-001      UK01              DIVIDEND  2025-06-30                   US01      GBP  2.000000e+07
1  EV-2025-002      BR01  CAPITAL_CONTRIBUTION  2025-06-30                   US01      BRL  6.000000e+07
2  EV-2025-003      JP01              DIVIDEND  2025-09-30                   US01      JPY  1.600000e+09
3  EV-2025-004      US01              DIVIDEND  2025-12-15                    NaN      USD  8.000000e+07

=== data_fx_rates.csv ===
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

=== data_intercompany_balances.csv ===
        as_of creditor_entity_id debtor_entity_id instrument denomination_currency      amount maturity_date
0  2024-12-31               US01             BR01       LOAN                   USD  50000000.0    2028-12-31
1  2025-12-31               US01             BR01       LOAN                   USD  50000000.0    2028-12-31

=== data_intercompany_transactions.csv ===
  transaction_id period_start  period_end seller_entity_id buyer_entity_id transaction_type denomination_currency      amount
0    IC-2025-001   2025-01-01  2025-12-31             US01            DE01    SALE_OF_GOODS                   EUR  60000000.0
1    IC-2025-002   2025-01-01  2025-12-31             US01            FR01    SALE_OF_GOODS                   EUR  40000000.0
2    IC-2025-003   2025-01-01  2025-12-31             US01            BR01         INTEREST                   USD   4000000.0

=== data_opening_translated_equity.csv ===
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

=== data_trial_balances.csv ===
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

tb = pd.read_csv("data_trial_balances.csv")
fx = pd.read_csv("data_fx_rates.csv")
oe = pd.read_csv("data_opening_translated_equity.csv")
coa = pd.read_csv("data_chart_of_accounts.csv")
ee = pd.read_csv("data_equity_events.csv")

closing_2024 = fx[(fx["rate_type"] == "CLOSING") & (fx["rate_date"] == "2024-12-31")].set_index("currency")["usd_per_unit"]
closing_2025 = fx[(fx["rate_type"] == "CLOSING") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]
avg_2025 = fx[(fx["rate_type"] == "AVERAGE") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]

tb24 = tb[tb["period_end"] == "2024-12-31"].merge(coa, on="account_id")
tb24["rate"] = tb24["currency"].map(closing_2024)
tb24["usd_dr_cr"] = tb24["amount_lc"] * tb24["rate"]

for eid, grp in tb24.groupby("entity_id", sort=False):
    assets_drcr = grp[grp["account_type"] == "ASSET"]["usd_dr_cr"].sum()
    liab_drcr = grp[grp["account_type"] == "LIABILITY"]["usd_dr_cr"].sum()
    net_assets_drcr = assets_drcr + liab_drcr # positive = net debit = positive net assets
    oe_e = oe[oe["entity_id"] == eid].set_index("component")["amount_usd"]
    sc_drcr = oe_e["SHARE_CAPITAL"]
    re_drcr = oe_e["RETAINED_EARNINGS"]
    cta_file_drcr = oe_e["CTA"]
    # In Dr/Cr, Assets + Liab + Equity = 0 => net_assets_drcr + sc_drcr + re_drcr + cta_drcr = 0
    cta_calc_drcr = -(net_assets_drcr + sc_drcr + re_drcr)
    print(f"{eid}: Assets={assets_drcr:,.2f}, Liab={liab_drcr:,.2f}, NetAssets={net_assets_drcr:,.2f}, SC={sc_drcr:,.2f}, RE={re_drcr:,.2f}, CTA_file={cta_file_drcr:,.2f}, CTA_calc={cta_calc_drcr:,.2f}")


```

```text
US01: Assets=1,546,000,000.00, Liab=-730,000,000.00, NetAssets=816,000,000.00, SC=-400,000,000.00, RE=-416,000,000.00, CTA_file=0.00, CTA_calc=-0.00
UK01: Assets=278,750,000.00, Liab=-43,750,000.00, NetAssets=235,000,000.00, SC=-120,000,000.00, RE=-140,000,000.00, CTA_file=25,000,000.00, CTA_calc=25,000,000.00
DE01: Assets=306,800,000.00, Liab=-128,960,000.00, NetAssets=177,840,000.00, SC=-120,000,000.00, RE=-80,000,000.00, CTA_file=22,160,000.00, CTA_calc=22,160,000.00
FR01: Assets=169,520,000.00, Liab=-26,000,000.00, NetAssets=143,520,000.00, SC=-66,000,000.00, RE=-92,000,000.00, CTA_file=14,480,000.00, CTA_calc=14,480,000.00
BR01: Assets=145,600,000.00, Liab=-71,600,000.00, NetAssets=74,000,000.00, SC=-100,000,000.00, RE=-15,000,000.00, CTA_file=41,000,000.00, CTA_calc=41,000,000.00
JP01: Assets=188,800,000.00, Liab=-71,040,000.00, NetAssets=117,760,000.00, SC=-90,000,000.00, RE=-70,000,000.00, CTA_file=42,240,000.00, CTA_calc=42,240,000.00


```

```python
import pandas as pd

tb = pd.read_csv("data_trial_balances.csv")
fx = pd.read_csv("data_fx_rates.csv")
oe = pd.read_csv("data_opening_translated_equity.csv")
coa = pd.read_csv("data_chart_of_accounts.csv")
ee = pd.read_csv("data_equity_events.csv")
entities = pd.read_csv("data_entities.csv")

closing_2025 = fx[(fx["rate_type"] == "CLOSING") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]
avg_2025 = fx[(fx["rate_type"] == "AVERAGE") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"] == "SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

tb25 = tb[tb["period_end"] == "2025-12-31"].merge(coa, on="account_id")

# Check TB sum to zero
for (eid, pend), grp in tb.groupby(["entity_id", "period_end"], sort=False):
    s = grp["amount_lc"].sum()
    print(f"TB check {eid} {pend}: sum={s:.6f}")

print("\n--- 2025 Income Statements (USD, revenue/gain +, expense/loss -) ---")
is_accounts = coa[coa["statement"] == "IS"].sort_values("account_id")
for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"] == eid, "functional_currency"].iloc[0]
    rate = avg_2025[curr]
    ent_is = tb25[(tb25["entity_id"] == eid) & (tb25["statement"] == "IS")].set_index("account_id")
    print(f"\nEntity {eid} ({curr}, avg rate={rate}):")
    total_ni = 0.0
    for _, acc in is_accounts.iterrows():
        aid = acc["account_id"]
        aname = acc["account_name"]
        amt_lc = ent_is.loc[aid, "amount_lc"] if aid in ent_is.index else 0.0
        # In TB, credits (revenues/gains) are negative, debits (expenses/losses) are positive.
        # Presentation: revenues and gains are positive; expenses and losses are negative.
        amt_usd = -amt_lc * rate
        total_ni += amt_usd
        if amt_lc != 0.0:
            print(f"  {aid} {aname}: {amt_usd:,.2f}")
    print(f"  Net income: {total_ni:,.2f}")


```

```text
TB check US01 2024-12-31: sum=0.000000
TB check US01 2025-12-31: sum=0.000000
TB check UK01 2024-12-31: sum=0.000000
TB check UK01 2025-12-31: sum=0.000000
TB check DE01 2024-12-31: sum=0.000000
TB check DE01 2025-12-31: sum=0.000000
TB check FR01 2024-12-31: sum=0.000000
TB check FR01 2025-12-31: sum=0.000000
TB check BR01 2024-12-31: sum=0.000000
TB check BR01 2025-12-31: sum=0.000000
TB check JP01 2024-12-31: sum=0.000000
TB check JP01 2025-12-31: sum=0.000000

--- 2025 Income Statements (USD, revenue/gain +, expense/loss -) ---

Entity US01 (USD, avg rate=1.0):
  4000 Revenue - third parties: 1,200,000,000.00
  4100 Revenue - intercompany: 110,000,000.00
  5000 Cost of goods sold: -780,000,000.00
  6000 Selling general and administrative expenses: -260,000,000.00
  6100 Depreciation expense: -60,000,000.00
  7000 Interest income - intercompany: 4,000,000.00
  7100 Interest expense - external: -30,000,000.00
  7300 Dividend income - intercompany: 38,280,000.00
  8000 Income tax expense: -38,640,000.00
  Net income: 183,640,000.00

Entity UK01 (GBP, avg rate=1.3):
  4000 Revenue - third parties: 416,000,000.00
  5000 Cost of goods sold: -260,000,000.00
  6000 Selling general and administrative expenses: -91,000,000.00
  6100 Depreciation expense: -19,500,000.00
  8000 Income tax expense: -11,375,000.00
  Net income: 34,125,000.00

Entity DE01 (EUR, avg rate=1.1):
  4000 Revenue - third parties: 462,000,000.00
  5000 Cost of goods sold: -319,000,000.00
  6000 Selling general and administrative expenses: -82,500,000.00
  6100 Depreciation expense: -24,200,000.00
  7100 Interest expense - external: -3,520,000.00
  8000 Income tax expense: -9,834,000.00
  Net income: 22,946,000.00

Entity FR01 (EUR, avg rate=1.1):
  4000 Revenue - third parties: 286,000,000.00
  5000 Cost of goods sold: -192,500,000.00
  6000 Selling general and administrative expenses: -52,800,000.00
  6100 Depreciation expense: -13,200,000.00
  8000 Income tax expense: -6,875,000.00
  Net income: 20,625,000.00

Entity BR01 (BRL, avg rate=0.16384):
  4000 Revenue - third parties: 262,144,000.00
  5000 Cost of goods sold: -183,500,800.00
  6000 Selling general and administrative expenses: -49,152,000.00
  6100 Depreciation expense: -9,830,400.00
  7110 Interest expense - intercompany: -4,000,000.00
  7200 Foreign exchange transaction gain (loss): -1,228,800.00
  8000 Income tax expense: -4,906,880.00
  Net income: 9,525,120.00

Entity JP01 (JPY, avg rate=0.0067):
  4000 Revenue - third parties: 268,000,000.00
  5000 Cost of goods sold: -180,900,000.00
  6000 Selling general and administrative expenses: -56,950,000.00
  6100 Depreciation expense: -12,060,000.00
  7100 Interest expense - external: -603,000.00
  8000 Income tax expense: -5,246,100.00
  Net income: 12,240,900.00


```

```python
import pandas as pd

tb = pd.read_csv("data_trial_balances.csv")
fx = pd.read_csv("data_fx_rates.csv")
oe = pd.read_csv("data_opening_translated_equity.csv")
coa = pd.read_csv("data_chart_of_accounts.csv")
ee = pd.read_csv("data_equity_events.csv")
entities = pd.read_csv("data_entities.csv")

closing_2025 = fx[(fx["rate_type"] == "CLOSING") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]
avg_2025 = fx[(fx["rate_type"] == "AVERAGE") & (fx["rate_date"] == "2025-12-31")].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"] == "SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

tb25 = tb[tb["period_end"] == "2025-12-31"].merge(coa, on="account_id")

for eid in entities["entity_id"]:
    curr = entities.loc[entities["entity_id"] == eid, "functional_currency"].iloc[0]
    c_rate = closing_2025[curr]
    a_rate = avg_2025[curr]
    ent_tb = tb25[tb25["entity_id"] == eid].set_index("account_id")
    
    def get_bs_usd(aid):
        val = ent_tb.loc[aid, "amount_lc"] if aid in ent_tb.index else 0.0
        return val * c_rate

    cash = get_bs_usd(1000)
    ar = get_bs_usd(1100)
    inv = get_bs_usd(1200)
    ppe_net = get_bs_usd(1500) + get_bs_usd(1510)
    inv_sub = get_bs_usd(1600)
    ic_loan_rec = get_bs_usd(1700)
    tot_assets = cash + ar + inv + ppe_net + inv_sub + ic_loan_rec

    # Liabilities in TB are negative credits -> negate for positive BS presentation
    ap = -get_bs_usd(2000)
    tax_pay = -get_bs_usd(2100)
    lt_debt = -get_bs_usd(2500)
    ic_loan_pay = -get_bs_usd(2700)
    tot_liab = ap + tax_pay + lt_debt + ic_loan_pay

    # Opening equity (in opening file, credits are negative -> negate for positive presentation)
    oe_e = oe[oe["entity_id"] == eid].set_index("component")["amount_usd"]
    open_sc = -oe_e["SHARE_CAPITAL"]
    open_re = -oe_e["RETAINED_EARNINGS"]

    # 2025 equity events
    ev_e = ee[ee["entity_id"] == eid]
    contrib_usd = 0.0
    div_usd = 0.0
    for _, ev in ev_e.iterrows():
        s_rate = spot_rates[(ev["currency"], ev["event_date"])]
        if ev["event_type"] == "CAPITAL_CONTRIBUTION":
            contrib_usd += ev["amount"] * s_rate
        elif ev["event_type"] == "DIVIDEND":
            div_usd += ev["amount"] * s_rate

    # Verify dividends in TB (account 3150) match equity events in LC!
    tb_div_lc = ent_tb.loc[3150, "amount_lc"] if 3150 in ent_tb.index else 0.0
    ev_div_lc = ev_e[ev_e["event_type"] == "DIVIDEND"]["amount"].sum()

    # Net income in USD (revenues positive, expenses negative)
    ent_is = tb25[(tb25["entity_id"] == eid) & (tb25["statement"] == "IS")]
    net_income_usd = (-ent_is["amount_lc"] * a_rate).sum()

    close_sc = open_sc + contrib_usd
    close_re = open_re + net_income_usd - div_usd
    net_assets = tot_assets - tot_liab
    close_cta = net_assets - (close_sc + close_re)
    tot_eq = close_sc + close_re + close_cta
    tot_l_eq = tot_liab + tot_eq

    print(f"\n=== {eid} (2025-12-31) ===")
    print(f"  TB div LC={tb_div_lc:,.2f} vs Events div LC={ev_div_lc:,.2f}")
    print(f"  Total Assets: {tot_assets:,.2f}")
    print(f"  Total Liab:   {tot_liab:,.2f}")
    print(f"  Net Assets:   {net_assets:,.2f}")
    print(f"  Share Cap:    {close_sc:,.2f}")
    print(f"  Ret Earnings: {close_re:,.2f} (open={open_re:,.2f} + NI={net_income_usd:,.2f} - div={div_usd:,.2f})")
    print(f"  CTA:          {close_cta:,.2f}")
    print(f"  Total Equity: {tot_eq:,.2f}")
    print(f"  Tot L & Eq:   {tot_l_eq:,.2f}")


```

```text

=== US01 (2025-12-31) ===
  TB div LC=80,000,000.00 vs Events div LC=80,000,000.00
  Total Assets: 1,607,640,000.00
  Total Liab:   688,000,000.00
  Net Assets:   919,640,000.00
  Share Cap:    400,000,000.00
  Ret Earnings: 519,640,000.00 (open=416,000,000.00 + NI=183,640,000.00 - div=80,000,000.00)
  CTA:          0.00
  Total Equity: 919,640,000.00
  Tot L & Eq:   1,607,640,000.00

=== UK01 (2025-12-31) ===
  TB div LC=20,000,000.00 vs Events div LC=20,000,000.00
  Total Assets: 308,870,000.00
  Total Liab:   48,575,000.00
  Net Assets:   260,295,000.00
  Share Cap:    120,000,000.00
  Ret Earnings: 146,725,000.00 (open=140,000,000.00 + NI=34,125,000.00 - div=27,400,000.00)
  CTA:          -6,430,000.00
  Total Equity: 260,295,000.00
  Tot L & Eq:   308,870,000.00

=== DE01 (2025-12-31) ===
  TB div LC=0.00 vs Events div LC=0.00
  Total Assets: 358,857,600.00
  Total Liab:   136,300,000.00
  Net Assets:   222,557,600.00
  Share Cap:    120,000,000.00
  Ret Earnings: 102,946,000.00 (open=80,000,000.00 + NI=22,946,000.00 - div=0.00)
  CTA:          -388,400.00
  Total Equity: 222,557,600.00
  Tot L & Eq:   358,857,600.00

=== FR01 (2025-12-31) ===
  TB div LC=0.00 vs Events div LC=0.00
  Total Assets: 209,380,000.00
  Total Liab:   27,550,000.00
  Net Assets:   181,830,000.00
  Share Cap:    66,000,000.00
  Ret Earnings: 112,625,000.00 (open=92,000,000.00 + NI=20,625,000.00 - div=0.00)
  CTA:          3,205,000.00
  Total Equity: 181,830,000.00
  Tot L & Eq:   209,380,000.00

=== BR01 (2025-12-31) ===
  TB div LC=0.00 vs Events div LC=0.00
  Total Assets: 163,536,987.30
  Total Liab:   72,812,500.00
  Net Assets:   90,724,487.30
  Share Cap:    110,200,000.00
  Ret Earnings: 24,525,120.00 (open=15,000,000.00 + NI=9,525,120.00 - div=0.00)
  CTA:          -44,000,632.70
  Total Equity: 90,724,487.30
  Tot L & Eq:   163,536,987.30

=== JP01 (2025-12-31) ===
  TB div LC=1,600,000,000.00 vs Events div LC=1,600,000,000.00
  Total Assets: 201,025,500.00
  Total Liab:   79,950,000.00
  Net Assets:   121,075,500.00
  Share Cap:    90,000,000.00
  Ret Earnings: 71,360,900.00 (open=70,000,000.00 + NI=12,240,900.00 - div=10,880,000.00)
  CTA:          -40,285,400.00
  Total Equity: 121,075,500.00
  Tot L & Eq:   201,025,500.00


```

```python
with open("data_trial_balances.csv") as f:
    for line in f:
        if "BR01" in line and "2025-12-31" in line:
            print(line.strip())


```

```text
BR01,2025-12-31,PRE_CLOSING,1000,BRL,161636718.75
BR01,2025-12-31,PRE_CLOSING,1100,BRL,180000000.0
BR01,2025-12-31,PRE_CLOSING,1200,BRL,155000000.0
BR01,2025-12-31,PRE_CLOSING,1500,BRL,790000000.0
BR01,2025-12-31,PRE_CLOSING,1510,BRL,-240000000.0
BR01,2025-12-31,PRE_CLOSING,2000,BRL,-130000000.0
BR01,2025-12-31,PRE_CLOSING,2100,BRL,-16000000.0
BR01,2025-12-31,PRE_CLOSING,2700,BRL,-320000000.0
BR01,2025-12-31,PRE_CLOSING,3000,BRL,-460000000.0
BR01,2025-12-31,PRE_CLOSING,3100,BRL,-62500000.0
BR01,2025-12-31,PRE_CLOSING,4000,BRL,-1600000000.0
BR01,2025-12-31,PRE_CLOSING,5000,BRL,1120000000.0
BR01,2025-12-31,PRE_CLOSING,6000,BRL,300000000.0
BR01,2025-12-31,PRE_CLOSING,6100,BRL,60000000.0
BR01,2025-12-31,PRE_CLOSING,7110,BRL,24414062.5
BR01,2025-12-31,PRE_CLOSING,7200,BRL,7500000.0
BR01,2025-12-31,PRE_CLOSING,8000,BRL,29949218.75


```

```python
import pandas as pd

tb = pd.read_csv("data_trial_balances.csv")
fx = pd.read_csv("data_fx_rates.csv")
oe = pd.read_csv("data_opening_translated_equity.csv")
coa = pd.read_csv("data_chart_of_accounts.csv")
ee = pd.read_csv("data_equity_events.csv")
entities = pd.read_csv("data_entities.csv")

closing_rates = fx[fx["rate_type"] == "CLOSING"].set_index(["currency", "rate_date"])["usd_per_unit"]
avg_rates = fx[fx["rate_type"] == "AVERAGE"].set_index("currency")["usd_per_unit"]
spot_rates = fx[fx["rate_type"] == "SPOT"].set_index(["currency", "rate_date"])["usd_per_unit"]

for _, row in tb.iterrows():
    if row["period_end"] == "2024-12-31":
        r = closing_rates[(row["currency"], "2024-12-31")]
    else:
        stmt = coa.loc[coa["account_id"] == row["account_id"], "statement"].iloc[0]
        r = closing_rates[(row["currency"], "2025-12-31")] if stmt == "BS" else avg_rates[row["currency"]]
    val = row["amount_lc"] * r
    if abs(val - round(val, 2)) > 1e-9:
        print("Non-2-decimal value:", row["entity_id"], row["period_end"], row["account_id"], repr(val))


```

```text
Non-2-decimal value: UK01 2025-12-31 1500 268000000.00000003
Non-2-decimal value: DE01 2025-12-31 1000 31737599.999999996
Non-2-decimal value: DE01 2025-12-31 1100 56839999.99999999
Non-2-decimal value: DE01 2025-12-31 1200 63799999.99999999
Non-2-decimal value: DE01 2025-12-31 1510 -129919999.99999999
Non-2-decimal value: DE01 2025-12-31 3000 -115999999.99999999
Non-2-decimal value: DE01 2025-12-31 4000 -462000000.00000006
Non-2-decimal value: DE01 2025-12-31 6100 24200000.000000004
Non-2-decimal value: FR01 2025-12-31 1200 27839999.999999996
Non-2-decimal value: FR01 2025-12-31 5000 192500000.00000003
Non-2-decimal value: FR01 2025-12-31 6000 52800000.00000001
Non-2-decimal value: FR01 2025-12-31 6100 13200000.000000002
Non-2-decimal value: BR01 2025-12-31 1000 25255737.3046875
Non-2-decimal value: BR01 2025-12-31 4000 -262144000.00000003
Non-2-decimal value: BR01 2025-12-31 5000 183500800.00000003
Non-2-decimal value: BR01 2025-12-31 6000 49152000.00000001


```

```python
import os
import shutil

os.makedirs("data", exist_ok=True)
for fn in [
    "data_entities.csv",
    "data_chart_of_accounts.csv",
    "data_trial_balances.csv",
    "data_fx_rates.csv",
    "data_opening_translated_equity.csv",
    "data_equity_events.csv",
    "data_intercompany_balances.csv",
    "data_intercompany_transactions.csv",
    "data_ppe_rollforward_lc.csv",
]:
    if os.path.exists(fn):
        shutil.copy(fn, os.path.join("data", fn))

code = '''"""FY2025 Year-End Close and Consolidation - Step 1: Entity Translation (ASC 830-30)."""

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
        # TB credits (revenues/gains) are negative; presentation revenues/gains are positive.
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
        # Liabilities are credits (negative in TB) and are shown as positive on the BS.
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

    # Opening equity file stores credits as negative; presentation equity is positive.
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
    status = "PASS" if abs(diff) <= tolerance else "FAIL"
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": exp_clean,
        "actual": act_clean,
        "difference": diff,
        "status": status,
    }


def run_validation_checks(
    tables: dict[str, pd.DataFrame], balance_sheets: pd.DataFrame
) -> pd.DataFrame:
    """Run accounting and translation validation checks across all entities and periods."""
    entities = tables["data_entities"]["entity_id"].astype(str).tolist()
    trial_balances = tables["data_trial_balances"]
    opening_equity = tables["data_opening_translated_equity"]
    equity_events = tables["data_equity_events"]
    check_rows: list[dict[str, object]] = []

    # 1. Every trial balance sums to zero
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entities:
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

    # 2. Every translated balance sheet balances at both dates
    bs_indexed = balance_sheets.set_index(["entity_id", "period_end", "line_item"])[
        "amount_usd"
    ]
    for period_end in ("2024-12-31", "2025-12-31"):
        for entity_id in entities:
            total_assets = float(bs_indexed.loc[(entity_id, period_end, "Total assets")])
            total_l_and_e = float(
                bs_indexed.loc[(entity_id, period_end, "Total liabilities and equity")]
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
    for entity_id in entities:
        # Opening file uses debit-positive/credit-negative; presentation CTA has opposite sign.
        expected_cta = -float(open_cta_map[entity_id])
        actual_cta = float(
            bs_indexed.loc[
                (entity_id, "2024-12-31", "Cumulative translation adjustment")
            ]
        )
        check_rows.append(
            make_check_row(
                check="2024-12-31 CTA matches opening translated equity",
                entity_id=entity_id,
                expected=expected_cta,
                actual=actual_cta,
            )
        )

    # 4. 2025 dividends declared in TB (account 3150) match 2025 dividend events in LC
    for entity_id in entities:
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
    return "\\n".join([header, separator, *body])


def print_results(
    entities: pd.DataFrame,
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Print clearly titled translated financial statement tables and validation checks."""
    entity_order = entities["entity_id"].astype(str).tolist()

    for period_end in ("2024-12-31", "2025-12-31"):
        sub = balance_sheets.loc[balance_sheets["period_end"] == period_end]
        pivoted = (
            sub.pivot(index="line_item", columns="entity_id", values="amount_usd")
            .reindex(index=list(BALANCE_SHEET_LINE_ITEMS), columns=entity_order)
            .reset_index()
        )
        print(f"=== Translated Balance Sheet at {period_end} (USD) ===")
        print(render_plain_table(pivoted, set(entity_order)))
        print()

    is_line_order = income_statements["line_item"].drop_duplicates().tolist()
    pivoted_is = (
        income_statements.pivot(
            index="line_item", columns="entity_id", values="amount_usd"
        )
        .reindex(index=is_line_order, columns=entity_order)
        .reset_index()
    )
    print("=== Translated 2025 Income Statement (USD) ===")
    print(render_plain_table(pivoted_is, set(entity_order)))
    print()

    print("=== Validation Checks ===")
    print(
        render_plain_table(
            checks, {"expected", "actual", "difference"}
        )
    )
    print()


def save_outputs(
    output_dir: Path,
    balance_sheets: pd.DataFrame,
    income_statements: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Save translated statements and validation checks to CSV files with 2-decimal precision."""
    output_dir.mkdir(parents=True, exist_ok=True)

    bs_out = balance_sheets.copy()
    bs_out["amount_usd"] = format_numeric_column(bs_out["amount_usd"])
    bs_out.to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    is_out = income_statements.copy()
    is_out["amount_usd"] = format_numeric_column(is_out["amount_usd"])
    is_out.to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    checks_out = checks.copy()
    for col in ("expected", "actual", "difference"):
        checks_out[col] = format_numeric_column(checks_out[col])
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def main() -> None:
    """Execute Step 1 entity-level USD translation and save output tables."""
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"
    output_dir = base_dir / "output" / "turn1"

    tables = load_source_tables(data_dir)
    income_statements = build_all_income_statements(tables)
    balance_sheets = build_all_balance_sheets(tables, income_statements)
    checks = run_validation_checks(tables, balance_sheets)

    print_results(tables["data_entities"], balance_sheets, income_statements, checks)
    save_outputs(output_dir, balance_sheets, income_statements, checks)


if __name__ == "__main__":
    main()
'''

with open("turn1.py", "w", encoding="utf-8") as f:
    f.write(code)

import subprocess
res = subprocess.run(["python", "turn1.py"], capture_output=True, text=True)
print("STDOUT:\n", res.stdout)
print("STDERR:\n", res.stderr)
print("RETURNCODE:", res.returncode)


```

```text
STDOUT:
 === Translated Balance Sheet at 2024-12-31 (USD) ===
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

=== Translated Balance Sheet at 2025-12-31 (USD) ===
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

=== Translated 2025 Income Statement (USD) ===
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

=== Validation Checks ===
check                                            | entity_id |      expected |        actual | difference | status
-------------------------------------------------+-----------+---------------+---------------+------------+-------
Trial balance sums to zero (2024-12-31)          | US01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)          | UK01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)          | DE01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)          | FR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)          | BR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2024-12-31)          | JP01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | US01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | UK01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | DE01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | FR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | BR01      |          0.00 |          0.00 |       0.00 | PASS  
Trial balance sums to zero (2025-12-31)          | JP01      |          0.00 |          0.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | US01      | 1546000000.00 | 1546000000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | UK01      |  278750000.00 |  278750000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | DE01      |  306800000.00 |  306800000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | FR01      |  169520000.00 |  169520000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | BR01      |  145600000.00 |  145600000.00 |       0.00 | PASS  
Translated balance sheet balances (2024-12-31)   | JP01      |  188800000.00 |  188800000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | US01      | 1607640000.00 | 1607640000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | UK01      |  308870000.00 |  308870000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | DE01      |  358857600.00 |  358857600.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | FR01      |  209380000.00 |  209380000.00 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | BR01      |  163536987.30 |  163536987.30 |       0.00 | PASS  
Translated balance sheet balances (2025-12-31)   | JP01      |  201025500.00 |  201025500.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | US01      |          0.00 |          0.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | UK01      |  -25000000.00 |  -25000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | DE01      |  -22160000.00 |  -22160000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | FR01      |  -14480000.00 |  -14480000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | BR01      |  -41000000.00 |  -41000000.00 |       0.00 | PASS  
2024-12-31 CTA matches opening translated equity | JP01      |  -42240000.00 |  -42240000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | US01      |   80000000.00 |   80000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | UK01      |   20000000.00 |   20000000.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | DE01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | FR01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | BR01      |          0.00 |          0.00 |       0.00 | PASS  
2025 dividends in TB match equity events (LC)    | JP01      | 1600000000.00 | 1600000000.00 |       0.00 | PASS  


STDERR:
 OpenBLAS WARNING - could not determine the L2 cache size on this system, assuming 256k

RETURNCODE: 0


```

```python
for fn in ["entity_balance_sheet_usd.csv", "entity_income_statement_usd.csv", "checks.csv"]:
    path = f"output/turn1/{fn}"
    print(f"=== {path} ===")
    with open(path) as f:
        lines = f.readlines()
    print(f"Total lines (incl header): {len(lines)}")
    print("".join(lines[:25]))


```

```text
=== output/turn1/entity_balance_sheet_usd.csv ===
Total lines (incl header): 205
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

=== output/turn1/entity_income_statement_usd.csv ===
Total lines (incl header): 73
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

=== output/turn1/checks.csv ===
Total lines (incl header): 37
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



```

### Summary of Step 1 Translation Logic & Verification
* **Current-Rate Method (ASC 830-30):**
    * **Assets & Liabilities:** Translated at `CLOSING` rates (`2024-12-31` and `2025-12-31`), with `Property plant and equipment - net` combining accounts `1500` and `1510`, and liabilities converted from credit-negative trial balance signs to positive presentation figures.
    * **2025 Income Statement:** All 11 income-statement accounts (`4000`–`8000`) translated at the 2025 `AVERAGE` rate (`2025-01-01` to `2025-12-31`), presented with revenues/gains positive and expenses/losses negative, followed by `Net income`.
    * **Equity & Post-Closing Rollforward:**
        * `2024-12-31 Share capital` and `Retained earnings` come from `data_opening_translated_equity.csv`, and computed CTA reconciles to the exact reported opening CTA for every entity (`US01`: `0.00`, `UK01`: `-25000000.00`, `DE01`: `-22160000.00`, `FR01`: `-14480000.00`, `BR01`: `-41000000.00`, `JP01`: `-42240000.00`).
        * `2025-12-31 Share capital` adds 2025 capital contributions (`BR01` `60,000,000` BRL at `0.17` = `10,200,000.00` USD, bringing `BR01` to `110,200,000.00` USD).
        * `2025-12-31 Retained earnings` rolls forward as $\text{Opening RE} + \text{Net income} - \text{Dividends at event spot rates}$ (`UK01`: `27,400,000.00` USD; `JP01`: `10,880,000.00` USD; `US01`: `80,000,000.00` USD), with `CTA` solving for $\text{Net assets} - (\text{Share capital} + \text{Retained earnings})$.
    * **Outputs:** Written to `output/turn1/entity_balance_sheet_usd.csv`, `output/turn1/entity_income_statement_usd.csv`, and `output/turn1/checks.csv` (all 36 validation checks pass with `0.00` difference).
    
    

* **Current-Rate Method (ASC 830-30):**
* **Assets & Liabilities:** Translated at `CLOSING` rates (`2024-12-31` and `2025-12-31`), with `Property plant and equipment - net` combining accounts `1500` and `1510`, and liabilities converted from credit-negative trial balance signs to positive presentation figures.
* **2025 Income Statement:** All 11 income-statement accounts (`4000`–`8000`) translated at the 2025 `AVERAGE` rate (`2025-01-01` to `2025-12-31`), presented with revenues/gains positive and expenses/losses negative, followed by `Net income`.
* **Equity & Post-Closing Rollforward:**
* `2024-12-31` `Share capital` and `Retained earnings` come from `data_opening_translated_equity.csv`, and computed `CTA` reconciles to the exact reported opening CTA for every entity (`US01`: `0.00`, `UK01`: `-25000000.00`, `DE01`: `-22160000.00`, `FR01`: `-14480000.00`, `BR01`: `-41000000.00`, `JP01`: `-42240000.00`).
* `2025-12-31` `Share capital` adds 2025 capital contributions (`BR01` `60,000,000` BRL at `0.17` = `10,200,000.00` USD, bringing `BR01` to `110,200,000.00` USD).
* `2025-12-31` `Retained earnings` rolls forward as $\text{Opening RE} + \text{Net income} - \text{Dividends at event spot rates}$ (`UK01`: `27,400,000.00` USD; `JP01`: `10,880,000.00` USD; `US01`: `80,000,000.00` USD), with `CTA` solving for $\text{Net assets} - (\text{Share capital} + \text{Retained earnings})$.




* **Outputs:** Written to `output/turn1/entity_balance_sheet_usd.csv`, `output/turn1/entity_income_statement_usd.csv`, and `output/turn1/checks.csv` (all 36 validation checks pass with `0.00` difference).