```python
import os, glob
import pandas as pd

print("CWD:", os.getcwd())
print("Files in CWD:", sorted(os.listdir('.')))
if os.path.exists('data'):
    print("Files in data/:", sorted(os.listdir('data')))

for fn in sorted(glob.glob('*.csv') + glob.glob('data/*.csv')):
    print("\n" + "="*60)
    print("FILE:", fn)
    df = pd.read_csv(fn, dtype=str)
    print("Shape:", df.shape)
    print(df.to_string(index=False))


```

```text
CWD: /home/bard
Files in CWD: ['data_chart_of_accounts.csv', 'data_entities.csv', 'data_equity_events.csv', 'data_fx_rates.csv', 'data_intercompany_balances.csv', 'data_intercompany_transactions.csv', 'data_opening_translated_equity.csv', 'data_ppe_rollforward_lc.csv', 'data_trial_balances.csv']

============================================================
FILE: data_chart_of_accounts.csv
Shape: (25, 5)
account_id                                account_name account_type statement is_intercompany
      1000                   Cash and cash equivalents        ASSET        BS               N
      1100                           Trade receivables        ASSET        BS               N
      1200                                 Inventories        ASSET        BS               N
      1500        Property plant and equipment - gross        ASSET        BS               N
      1510                    Accumulated depreciation        ASSET        BS               N
      1600                  Investment in subsidiaries        ASSET        BS               Y
      1700                Intercompany loan receivable        ASSET        BS               Y
      2000                              Trade payables    LIABILITY        BS               N
      2100                        Income taxes payable    LIABILITY        BS               N
      2500                              Long-term debt    LIABILITY        BS               N
      2700                   Intercompany loan payable    LIABILITY        BS               Y
      3000                               Share capital       EQUITY        BS               N
      3100                           Retained earnings       EQUITY        BS               N
      3150                          Dividends declared       EQUITY        BS               N
      4000                     Revenue - third parties      REVENUE        IS               N
      4100                      Revenue - intercompany      REVENUE        IS               Y
      5000                          Cost of goods sold      EXPENSE        IS               N
      6000 Selling general and administrative expenses      EXPENSE        IS               N
      6100                        Depreciation expense      EXPENSE        IS               N
      7000              Interest income - intercompany      REVENUE        IS               Y
      7100                 Interest expense - external      EXPENSE        IS               N
      7110             Interest expense - intercompany      EXPENSE        IS               Y
      7200    Foreign exchange transaction gain (loss)      EXPENSE        IS               N
      7300              Dividend income - intercompany      REVENUE        IS               Y
      8000                          Income tax expense      EXPENSE        IS               N

============================================================
FILE: data_entities.csv
Shape: (6, 7)
entity_id                 entity_name country_code functional_currency parent_entity_id ownership_pct formation_date
     US01   Meridian Table Foods Inc.           US                 USD              NaN           1.0     1998-03-02
     UK01 Meridian Table Foods UK Ltd           GB                 GBP             US01           1.0     2007-05-14
     DE01  Meridian Lebensmittel GmbH           DE                 EUR             US01           1.0     2009-09-01
     FR01    Meridian Alimentaire SAS           FR                 EUR             US01           1.0     2012-02-20
     BR01     Meridian Alimentos Ltda           BR                 BRL             US01           1.0     2014-07-07
     JP01     Meridian Foods Japan KK           JP                 JPY             US01           1.0     2016-11-01

============================================================
FILE: data_equity_events.csv
Shape: (4, 7)
   event_id entity_id           event_type event_date counterparty_entity_id currency       amount
EV-2025-001      UK01             DIVIDEND 2025-06-30                   US01      GBP   20000000.0
EV-2025-002      BR01 CAPITAL_CONTRIBUTION 2025-06-30                   US01      BRL   60000000.0
EV-2025-003      JP01             DIVIDEND 2025-09-30                   US01      JPY 1600000000.0
EV-2025-004      US01             DIVIDEND 2025-12-15                    NaN      USD   80000000.0

============================================================
FILE: data_fx_rates.csv
Shape: (19, 5)
currency rate_type  rate_date period_start usd_per_unit
     USD   CLOSING 2024-12-31          NaN          1.0
     USD   CLOSING 2025-12-31          NaN          1.0
     USD      SPOT 2025-12-15          NaN          1.0
     USD   AVERAGE 2025-12-31   2025-01-01          1.0
     GBP   CLOSING 2024-12-31          NaN         1.25
     GBP   CLOSING 2025-12-31          NaN         1.34
     GBP   AVERAGE 2025-12-31   2025-01-01          1.3
     GBP      SPOT 2025-06-30          NaN         1.37
     EUR   CLOSING 2024-12-31          NaN         1.04
     EUR   CLOSING 2025-12-31          NaN         1.16
     EUR   AVERAGE 2025-12-31   2025-01-01          1.1
     BRL   CLOSING 2024-12-31          NaN         0.16
     BRL   CLOSING 2025-12-31          NaN      0.15625
     BRL   AVERAGE 2025-12-31   2025-01-01      0.16384
     BRL      SPOT 2025-06-30          NaN         0.17
     JPY   CLOSING 2024-12-31          NaN       0.0064
     JPY   CLOSING 2025-12-31          NaN       0.0065
     JPY   AVERAGE 2025-12-31   2025-01-01       0.0067
     JPY      SPOT 2025-09-30          NaN       0.0068

============================================================
FILE: data_intercompany_balances.csv
Shape: (2, 7)
     as_of creditor_entity_id debtor_entity_id instrument denomination_currency     amount maturity_date
2024-12-31               US01             BR01       LOAN                   USD 50000000.0    2028-12-31
2025-12-31               US01             BR01       LOAN                   USD 50000000.0    2028-12-31

============================================================
FILE: data_intercompany_transactions.csv
Shape: (3, 8)
transaction_id period_start period_end seller_entity_id buyer_entity_id transaction_type denomination_currency     amount
   IC-2025-001   2025-01-01 2025-12-31             US01            DE01    SALE_OF_GOODS                   EUR 60000000.0
   IC-2025-002   2025-01-01 2025-12-31             US01            FR01    SALE_OF_GOODS                   EUR 40000000.0
   IC-2025-003   2025-01-01 2025-12-31             US01            BR01         INTEREST                   USD  4000000.0

============================================================
FILE: data_opening_translated_equity.csv
Shape: (18, 4)
entity_id      as_of         component   amount_usd
     US01 2024-12-31     SHARE_CAPITAL -400000000.0
     US01 2024-12-31 RETAINED_EARNINGS -416000000.0
     US01 2024-12-31               CTA          0.0
     UK01 2024-12-31     SHARE_CAPITAL -120000000.0
     UK01 2024-12-31 RETAINED_EARNINGS -140000000.0
     UK01 2024-12-31               CTA   25000000.0
     DE01 2024-12-31     SHARE_CAPITAL -120000000.0
     DE01 2024-12-31 RETAINED_EARNINGS  -80000000.0
     DE01 2024-12-31               CTA   22160000.0
     FR01 2024-12-31     SHARE_CAPITAL  -66000000.0
     FR01 2024-12-31 RETAINED_EARNINGS  -92000000.0
     FR01 2024-12-31               CTA   14480000.0
     BR01 2024-12-31     SHARE_CAPITAL -100000000.0
     BR01 2024-12-31 RETAINED_EARNINGS  -15000000.0
     BR01 2024-12-31               CTA   41000000.0
     JP01 2024-12-31     SHARE_CAPITAL  -90000000.0
     JP01 2024-12-31 RETAINED_EARNINGS  -70000000.0
     JP01 2024-12-31               CTA   42240000.0

============================================================
FILE: data_ppe_rollforward_lc.csv
Shape: (48, 7)
entity_id period_start period_end                component     movement currency     amount_lc
     US01   2025-01-01 2025-12-31                    GROSS      OPENING      USD   900000000.0
     US01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      USD    70000000.0
     US01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      USD           0.0
     US01   2025-01-01 2025-12-31                    GROSS      CLOSING      USD   970000000.0
     US01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      USD  -350000000.0
     US01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      USD   -60000000.0
     US01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      USD           0.0
     US01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      USD  -410000000.0
     UK01   2025-01-01 2025-12-31                    GROSS      OPENING      GBP   180000000.0
     UK01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      GBP    20000000.0
     UK01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      GBP           0.0
     UK01   2025-01-01 2025-12-31                    GROSS      CLOSING      GBP   200000000.0
     UK01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      GBP   -60000000.0
     UK01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      GBP   -15000000.0
     UK01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      GBP           0.0
     UK01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      GBP   -75000000.0
     DE01   2025-01-01 2025-12-31                    GROSS      OPENING      EUR   260000000.0
     DE01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      EUR    30000000.0
     DE01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      EUR           0.0
     DE01   2025-01-01 2025-12-31                    GROSS      CLOSING      EUR   290000000.0
     DE01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      EUR   -90000000.0
     DE01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      EUR   -22000000.0
     DE01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      EUR           0.0
     DE01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      EUR  -112000000.0
     FR01   2025-01-01 2025-12-31                    GROSS      OPENING      EUR   140000000.0
     FR01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      EUR    15000000.0
     FR01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      EUR           0.0
     FR01   2025-01-01 2025-12-31                    GROSS      CLOSING      EUR   155000000.0
     FR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      EUR   -50000000.0
     FR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      EUR   -12000000.0
     FR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      EUR           0.0
     FR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      EUR   -62000000.0
     BR01   2025-01-01 2025-12-31                    GROSS      OPENING      BRL   700000000.0
     BR01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      BRL    90000000.0
     BR01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      BRL           0.0
     BR01   2025-01-01 2025-12-31                    GROSS      CLOSING      BRL   790000000.0
     BR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      BRL  -180000000.0
     BR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      BRL   -60000000.0
     BR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      BRL           0.0
     BR01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      BRL  -240000000.0
     JP01   2025-01-01 2025-12-31                    GROSS      OPENING      JPY 22000000000.0
     JP01   2025-01-01 2025-12-31                    GROSS    ADDITIONS      JPY  2500000000.0
     JP01   2025-01-01 2025-12-31                    GROSS    DISPOSALS      JPY           0.0
     JP01   2025-01-01 2025-12-31                    GROSS      CLOSING      JPY 24500000000.0
     JP01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      OPENING      JPY -8000000000.0
     JP01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION DEPRECIATION      JPY -1800000000.0
     JP01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION    DISPOSALS      JPY           0.0
     JP01   2025-01-01 2025-12-31 ACCUMULATED_DEPRECIATION      CLOSING      JPY -9800000000.0

============================================================
FILE: data_trial_balances.csv
Shape: (161, 6)
entity_id period_end     tb_stage account_id currency      amount_lc
     US01 2024-12-31 POST_CLOSING       1000      USD    180000000.0
     US01 2024-12-31 POST_CLOSING       1100      USD    150000000.0
     US01 2024-12-31 POST_CLOSING       1200      USD    120000000.0
     US01 2024-12-31 POST_CLOSING       1500      USD    900000000.0
     US01 2024-12-31 POST_CLOSING       1510      USD   -350000000.0
     US01 2024-12-31 POST_CLOSING       1600      USD    496000000.0
     US01 2024-12-31 POST_CLOSING       1700      USD     50000000.0
     US01 2024-12-31 POST_CLOSING       2000      USD   -110000000.0
     US01 2024-12-31 POST_CLOSING       2100      USD    -20000000.0
     US01 2024-12-31 POST_CLOSING       2500      USD   -600000000.0
     US01 2024-12-31 POST_CLOSING       3000      USD   -400000000.0
     US01 2024-12-31 POST_CLOSING       3100      USD   -416000000.0
     US01 2025-12-31  PRE_CLOSING       1000      USD    201440000.0
     US01 2025-12-31  PRE_CLOSING       1100      USD    162000000.0
     US01 2025-12-31  PRE_CLOSING       1200      USD    128000000.0
     US01 2025-12-31  PRE_CLOSING       1500      USD    970000000.0
     US01 2025-12-31  PRE_CLOSING       1510      USD   -410000000.0
     US01 2025-12-31  PRE_CLOSING       1600      USD    506200000.0
     US01 2025-12-31  PRE_CLOSING       1700      USD     50000000.0
     US01 2025-12-31  PRE_CLOSING       2000      USD   -116000000.0
     US01 2025-12-31  PRE_CLOSING       2100      USD    -22000000.0
     US01 2025-12-31  PRE_CLOSING       2500      USD   -550000000.0
     US01 2025-12-31  PRE_CLOSING       3000      USD   -400000000.0
     US01 2025-12-31  PRE_CLOSING       3100      USD   -416000000.0
     US01 2025-12-31  PRE_CLOSING       3150      USD     80000000.0
     US01 2025-12-31  PRE_CLOSING       4000      USD  -1200000000.0
     US01 2025-12-31  PRE_CLOSING       4100      USD   -110000000.0
     US01 2025-12-31  PRE_CLOSING       5000      USD    780000000.0
     US01 2025-12-31  PRE_CLOSING       6000      USD    260000000.0
     US01 2025-12-31  PRE_CLOSING       6100      USD     60000000.0
     US01 2025-12-31  PRE_CLOSING       7000      USD     -4000000.0
     US01 2025-12-31  PRE_CLOSING       7100      USD     30000000.0
     US01 2025-12-31  PRE_CLOSING       7300      USD    -38280000.0
     US01 2025-12-31  PRE_CLOSING       8000      USD     38640000.0
     UK01 2024-12-31 POST_CLOSING       1000      GBP     40000000.0
     UK01 2024-12-31 POST_CLOSING       1100      GBP     35000000.0
     UK01 2024-12-31 POST_CLOSING       1200      GBP     28000000.0
     UK01 2024-12-31 POST_CLOSING       1500      GBP    180000000.0
     UK01 2024-12-31 POST_CLOSING       1510      GBP    -60000000.0
     UK01 2024-12-31 POST_CLOSING       2000      GBP    -30000000.0
     UK01 2024-12-31 POST_CLOSING       2100      GBP     -5000000.0
     UK01 2024-12-31 POST_CLOSING       3000      GBP    -80000000.0
     UK01 2024-12-31 POST_CLOSING       3100      GBP   -108000000.0
     UK01 2025-12-31  PRE_CLOSING       1000      GBP     37500000.0
     UK01 2025-12-31  PRE_CLOSING       1100      GBP     38000000.0
     UK01 2025-12-31  PRE_CLOSING       1200      GBP     30000000.0
     UK01 2025-12-31  PRE_CLOSING       1500      GBP    200000000.0
     UK01 2025-12-31  PRE_CLOSING       1510      GBP    -75000000.0
     UK01 2025-12-31  PRE_CLOSING       2000      GBP    -31000000.0
     UK01 2025-12-31  PRE_CLOSING       2100      GBP     -5250000.0
     UK01 2025-12-31  PRE_CLOSING       3000      GBP    -80000000.0
     UK01 2025-12-31  PRE_CLOSING       3100      GBP   -108000000.0
     UK01 2025-12-31  PRE_CLOSING       3150      GBP     20000000.0
     UK01 2025-12-31  PRE_CLOSING       4000      GBP   -320000000.0
     UK01 2025-12-31  PRE_CLOSING       5000      GBP    200000000.0
     UK01 2025-12-31  PRE_CLOSING       6000      GBP     70000000.0
     UK01 2025-12-31  PRE_CLOSING       6100      GBP     15000000.0
     UK01 2025-12-31  PRE_CLOSING       8000      GBP      8750000.0
     DE01 2024-12-31 POST_CLOSING       1000      EUR     30000000.0
     DE01 2024-12-31 POST_CLOSING       1100      EUR     45000000.0
     DE01 2024-12-31 POST_CLOSING       1200      EUR     50000000.0
     DE01 2024-12-31 POST_CLOSING       1500      EUR    260000000.0
     DE01 2024-12-31 POST_CLOSING       1510      EUR    -90000000.0
     DE01 2024-12-31 POST_CLOSING       2000      EUR    -40000000.0
     DE01 2024-12-31 POST_CLOSING       2100      EUR     -4000000.0
     DE01 2024-12-31 POST_CLOSING       2500      EUR    -80000000.0
     DE01 2024-12-31 POST_CLOSING       3000      EUR   -100000000.0
     DE01 2024-12-31 POST_CLOSING       3100      EUR    -71000000.0
     DE01 2025-12-31  PRE_CLOSING       1000      EUR     27360000.0
     DE01 2025-12-31  PRE_CLOSING       1100      EUR     49000000.0
     DE01 2025-12-31  PRE_CLOSING       1200      EUR     55000000.0
     DE01 2025-12-31  PRE_CLOSING       1500      EUR    290000000.0
     DE01 2025-12-31  PRE_CLOSING       1510      EUR   -112000000.0
     DE01 2025-12-31  PRE_CLOSING       2000      EUR    -43000000.0
     DE01 2025-12-31  PRE_CLOSING       2100      EUR     -4500000.0
     DE01 2025-12-31  PRE_CLOSING       2500      EUR    -70000000.0
     DE01 2025-12-31  PRE_CLOSING       3000      EUR   -100000000.0
     DE01 2025-12-31  PRE_CLOSING       3100      EUR    -71000000.0
     DE01 2025-12-31  PRE_CLOSING       4000      EUR   -420000000.0
     DE01 2025-12-31  PRE_CLOSING       5000      EUR    290000000.0
     DE01 2025-12-31  PRE_CLOSING       6000      EUR     75000000.0
     DE01 2025-12-31  PRE_CLOSING       6100      EUR     22000000.0
     DE01 2025-12-31  PRE_CLOSING       7100      EUR      3200000.0
     DE01 2025-12-31  PRE_CLOSING       8000      EUR      8940000.0
     FR01 2024-12-31 POST_CLOSING       1000      EUR     18000000.0
     FR01 2024-12-31 POST_CLOSING       1100      EUR     30000000.0
     FR01 2024-12-31 POST_CLOSING       1200      EUR     25000000.0
     FR01 2024-12-31 POST_CLOSING       1500      EUR    140000000.0
     FR01 2024-12-31 POST_CLOSING       1510      EUR    -50000000.0
     FR01 2024-12-31 POST_CLOSING       2000      EUR    -22000000.0
     FR01 2024-12-31 POST_CLOSING       2100      EUR     -3000000.0
     FR01 2024-12-31 POST_CLOSING       3000      EUR    -60000000.0
     FR01 2024-12-31 POST_CLOSING       3100      EUR    -78000000.0
     FR01 2025-12-31  PRE_CLOSING       1000      EUR     31500000.0
     FR01 2025-12-31  PRE_CLOSING       1100      EUR     32000000.0
     FR01 2025-12-31  PRE_CLOSING       1200      EUR     24000000.0
     FR01 2025-12-31  PRE_CLOSING       1500      EUR    155000000.0
     FR01 2025-12-31  PRE_CLOSING       1510      EUR    -62000000.0
     FR01 2025-12-31  PRE_CLOSING       2000      EUR    -20500000.0
     FR01 2025-12-31  PRE_CLOSING       2100      EUR     -3250000.0
     FR01 2025-12-31  PRE_CLOSING       3000      EUR    -60000000.0
     FR01 2025-12-31  PRE_CLOSING       3100      EUR    -78000000.0
     FR01 2025-12-31  PRE_CLOSING       4000      EUR   -260000000.0
     FR01 2025-12-31  PRE_CLOSING       5000      EUR    175000000.0
     FR01 2025-12-31  PRE_CLOSING       6000      EUR     48000000.0
     FR01 2025-12-31  PRE_CLOSING       6100      EUR     12000000.0
     FR01 2025-12-31  PRE_CLOSING       8000      EUR      6250000.0
     BR01 2024-12-31 POST_CLOSING       1000      BRL     90000000.0
     BR01 2024-12-31 POST_CLOSING       1100      BRL    160000000.0
     BR01 2024-12-31 POST_CLOSING       1200      BRL    140000000.0
     BR01 2024-12-31 POST_CLOSING       1500      BRL    700000000.0
     BR01 2024-12-31 POST_CLOSING       1510      BRL   -180000000.0
     BR01 2024-12-31 POST_CLOSING       2000      BRL   -120000000.0
     BR01 2024-12-31 POST_CLOSING       2100      BRL    -15000000.0
     BR01 2024-12-31 POST_CLOSING       2700      BRL   -312500000.0
     BR01 2024-12-31 POST_CLOSING       3000      BRL   -400000000.0
     BR01 2024-12-31 POST_CLOSING       3100      BRL    -62500000.0
     BR01 2025-12-31  PRE_CLOSING       1000      BRL   161636718.75
     BR01 2025-12-31  PRE_CLOSING       1100      BRL    180000000.0
     BR01 2025-12-31  PRE_CLOSING       1200      BRL    155000000.0
     BR01 2025-12-31  PRE_CLOSING       1500      BRL    790000000.0
     BR01 2025-12-31  PRE_CLOSING       1510      BRL   -240000000.0
     BR01 2025-12-31  PRE_CLOSING       2000      BRL   -130000000.0
     BR01 2025-12-31  PRE_CLOSING       2100      BRL    -16000000.0
     BR01 2025-12-31  PRE_CLOSING       2700      BRL   -320000000.0
     BR01 2025-12-31  PRE_CLOSING       3000      BRL   -460000000.0
     BR01 2025-12-31  PRE_CLOSING       3100      BRL    -62500000.0
     BR01 2025-12-31  PRE_CLOSING       4000      BRL  -1600000000.0
     BR01 2025-12-31  PRE_CLOSING       5000      BRL   1120000000.0
     BR01 2025-12-31  PRE_CLOSING       6000      BRL    300000000.0
     BR01 2025-12-31  PRE_CLOSING       6100      BRL     60000000.0
     BR01 2025-12-31  PRE_CLOSING       7110      BRL     24414062.5
     BR01 2025-12-31  PRE_CLOSING       7200      BRL      7500000.0
     BR01 2025-12-31  PRE_CLOSING       8000      BRL    29949218.75
     JP01 2024-12-31 POST_CLOSING       1000      JPY   6000000000.0
     JP01 2024-12-31 POST_CLOSING       1100      JPY   5500000000.0
     JP01 2024-12-31 POST_CLOSING       1200      JPY   4000000000.0
     JP01 2024-12-31 POST_CLOSING       1500      JPY  22000000000.0
     JP01 2024-12-31 POST_CLOSING       1510      JPY  -8000000000.0
     JP01 2024-12-31 POST_CLOSING       2000      JPY  -4500000000.0
     JP01 2024-12-31 POST_CLOSING       2100      JPY   -600000000.0
     JP01 2024-12-31 POST_CLOSING       2500      JPY  -6000000000.0
     JP01 2024-12-31 POST_CLOSING       3000      JPY -10000000000.0
     JP01 2024-12-31 POST_CLOSING       3100      JPY  -8400000000.0
     JP01 2025-12-31  PRE_CLOSING       1000      JPY   6227000000.0
     JP01 2025-12-31  PRE_CLOSING       1100      JPY   5800000000.0
     JP01 2025-12-31  PRE_CLOSING       1200      JPY   4200000000.0
     JP01 2025-12-31  PRE_CLOSING       1500      JPY  24500000000.0
     JP01 2025-12-31  PRE_CLOSING       1510      JPY  -9800000000.0
     JP01 2025-12-31  PRE_CLOSING       2000      JPY  -4650000000.0
     JP01 2025-12-31  PRE_CLOSING       2100      JPY   -650000000.0
     JP01 2025-12-31  PRE_CLOSING       2500      JPY  -7000000000.0
     JP01 2025-12-31  PRE_CLOSING       3000      JPY -10000000000.0
     JP01 2025-12-31  PRE_CLOSING       3100      JPY  -8400000000.0
     JP01 2025-12-31  PRE_CLOSING       3150      JPY   1600000000.0
     JP01 2025-12-31  PRE_CLOSING       4000      JPY -40000000000.0
     JP01 2025-12-31  PRE_CLOSING       5000      JPY  27000000000.0
     JP01 2025-12-31  PRE_CLOSING       6000      JPY   8500000000.0
     JP01 2025-12-31  PRE_CLOSING       6100      JPY   1800000000.0
     JP01 2025-12-31  PRE_CLOSING       7100      JPY     90000000.0
     JP01 2025-12-31  PRE_CLOSING       8000      JPY    783000000.0


```

```python
import pandas as pd
import numpy as np

entities = pd.read_csv('data_entities.csv')
coa = pd.read_csv('data_chart_of_accounts.csv')
tb = pd.read_csv('data_trial_balances.csv')
fx = pd.read_csv('data_fx_rates.csv')
open_eq = pd.read_csv('data_opening_translated_equity.csv')
events = pd.read_csv('data_equity_events.csv')

# Check TB sums to zero
print("--- TB SUM CHECK ---")
tb_sums = tb.groupby(['entity_id', 'period_end'])['amount_lc'].sum()
print(tb_sums)

# Helper to get FX rate
def get_fx_rate(fx_df, currency, rate_type, rate_date, period_start=None):
    mask = (fx_df['currency'] == currency) & (fx_df['rate_type'] == rate_type) & (fx_df['rate_date'] == rate_date)
    if period_start is not None:
        mask = mask & (fx_df['period_start'] == period_start)
    rows = fx_df[mask]
    assert len(rows) == 1, f"Expected 1 rate for {currency}, {rate_type}, {rate_date}, {period_start}, got {len(rows)}"
    return float(rows.iloc[0]['usd_per_unit'])

# Check 2024 and 2025 translations
entity_ids = entities['entity_id'].tolist()
is_accounts = coa[coa['statement'] == 'IS'].sort_values('account_id')
bs_asset_accounts = coa[(coa['statement'] == 'BS') & (coa['account_type'] == 'ASSET')]['account_id'].tolist()
bs_liab_accounts = coa[(coa['statement'] == 'BS') & (coa['account_type'] == 'LIABILITY')]['account_id'].tolist()

for eid in entity_ids:
    curr = entities.loc[entities['entity_id'] == eid, 'functional_currency'].iloc[0]
    r24 = get_fx_rate(fx, curr, 'CLOSING', '2024-12-31')
    r25 = get_fx_rate(fx, curr, 'CLOSING', '2025-12-31')
    ravg = get_fx_rate(fx, curr, 'AVERAGE', '2025-12-31', '2025-01-01')
    
    # 2024 BS
    tb24 = tb[(tb['entity_id'] == eid) & (tb['period_end'] == '2024-12-31')]
    a24 = tb24[tb24['account_id'].isin(bs_asset_accounts)]['amount_lc'].sum() * r24
    l24 = -tb24[tb24['account_id'].isin(bs_liab_accounts)]['amount_lc'].sum() * r24
    na24 = a24 - l24
    
    oe = open_eq[open_eq['entity_id'] == eid].set_index('component')['amount_usd']
    sc24 = -float(oe['SHARE_CAPITAL'])
    re24 = -float(oe['RETAINED_EARNINGS'])
    cta24_file = -float(oe['CTA'])
    cta24_calc = na24 - sc24 - re24
    
    # 2025 IS
    tb25 = tb[(tb['entity_id'] == eid) & (tb['period_end'] == '2025-12-31')]
    ni25 = -tb25[tb25['account_id'].isin(is_accounts['account_id'])]['amount_lc'].sum() * ravg
    
    # 2025 events
    ev_e = events[events['entity_id'] == eid]
    div25 = 0.0
    cap25 = 0.0
    for _, row in ev_e.iterrows():
        spot = get_fx_rate(fx, row['currency'], 'SPOT', row['event_date'])
        if row['event_type'] == 'DIVIDEND':
            div25 += float(row['amount']) * spot
        elif row['event_type'] == 'CAPITAL_CONTRIBUTION':
            cap25 += float(row['amount']) * spot
            
    # 2025 BS
    a25 = tb25[tb25['account_id'].isin(bs_asset_accounts)]['amount_lc'].sum() * r25
    l25 = -tb25[tb25['account_id'].isin(bs_liab_accounts)]['amount_lc'].sum() * r25
    na25 = a25 - l25
    
    sc25 = sc24 + cap25
    re25 = re24 + ni25 - div25
    cta25_calc = na25 - sc25 - re25
    
    print(f"\n=== {eid} ({curr}) ===")
    print(f"2024: Assets={a24:,.2f}, Liab={l24:,.2f}, NA={na24:,.2f}, SC={sc24:,.2f}, RE={re24:,.2f}, CTA_calc={cta24_calc:,.2f}, CTA_file={cta24_file:,.2f}, diff={cta24_calc-cta24_file:.6f}")
    print(f"2025: NI={ni25:,.2f}, Div={div25:,.2f}, Cap={cap25:,.2f}")
    print(f"2025: Assets={a25:,.2f}, Liab={l25:,.2f}, NA={na25:,.2f}, SC={sc25:,.2f}, RE={re25:,.2f}, CTA={cta25_calc:,.2f}, CTA_change={cta25_calc-cta24_calc:,.2f}")


```

```text
--- TB SUM CHECK ---
entity_id  period_end
BR01       2024-12-31    0.0
           2025-12-31    0.0
DE01       2024-12-31    0.0
           2025-12-31    0.0
FR01       2024-12-31    0.0
           2025-12-31    0.0
JP01       2024-12-31    0.0
           2025-12-31    0.0
UK01       2024-12-31    0.0
           2025-12-31    0.0
US01       2024-12-31    0.0
           2025-12-31    0.0
Name: amount_lc, dtype: float64

=== US01 (USD) ===
2024: Assets=1,546,000,000.00, Liab=730,000,000.00, NA=816,000,000.00, SC=400,000,000.00, RE=416,000,000.00, CTA_calc=0.00, CTA_file=-0.00, diff=0.000000
2025: NI=183,640,000.00, Div=80,000,000.00, Cap=0.00
2025: Assets=1,607,640,000.00, Liab=688,000,000.00, NA=919,640,000.00, SC=400,000,000.00, RE=519,640,000.00, CTA=0.00, CTA_change=0.00

=== UK01 (GBP) ===
2024: Assets=278,750,000.00, Liab=43,750,000.00, NA=235,000,000.00, SC=120,000,000.00, RE=140,000,000.00, CTA_calc=-25,000,000.00, CTA_file=-25,000,000.00, diff=0.000000
2025: NI=34,125,000.00, Div=27,400,000.00, Cap=0.00
2025: Assets=308,870,000.00, Liab=48,575,000.00, NA=260,295,000.00, SC=120,000,000.00, RE=146,725,000.00, CTA=-6,430,000.00, CTA_change=18,570,000.00

=== DE01 (EUR) ===
2024: Assets=306,800,000.00, Liab=128,960,000.00, NA=177,840,000.00, SC=120,000,000.00, RE=80,000,000.00, CTA_calc=-22,160,000.00, CTA_file=-22,160,000.00, diff=0.000000
2025: NI=22,946,000.00, Div=0.00, Cap=0.00
2025: Assets=358,857,600.00, Liab=136,300,000.00, NA=222,557,600.00, SC=120,000,000.00, RE=102,946,000.00, CTA=-388,400.00, CTA_change=21,771,600.00

=== FR01 (EUR) ===
2024: Assets=169,520,000.00, Liab=26,000,000.00, NA=143,520,000.00, SC=66,000,000.00, RE=92,000,000.00, CTA_calc=-14,480,000.00, CTA_file=-14,480,000.00, diff=0.000000
2025: NI=20,625,000.00, Div=0.00, Cap=0.00
2025: Assets=209,380,000.00, Liab=27,550,000.00, NA=181,830,000.00, SC=66,000,000.00, RE=112,625,000.00, CTA=3,205,000.00, CTA_change=17,685,000.00

=== BR01 (BRL) ===
2024: Assets=145,600,000.00, Liab=71,600,000.00, NA=74,000,000.00, SC=100,000,000.00, RE=15,000,000.00, CTA_calc=-41,000,000.00, CTA_file=-41,000,000.00, diff=0.000000
2025: NI=9,525,120.00, Div=0.00, Cap=10,200,000.00
2025: Assets=163,536,987.30, Liab=72,812,500.00, NA=90,724,487.30, SC=110,200,000.00, RE=24,525,120.00, CTA=-44,000,632.70, CTA_change=-3,000,632.70

=== JP01 (JPY) ===
2024: Assets=188,800,000.00, Liab=71,040,000.00, NA=117,760,000.00, SC=90,000,000.00, RE=70,000,000.00, CTA_calc=-42,240,000.00, CTA_file=-42,240,000.00, diff=0.000000
2025: NI=12,240,900.00, Div=10,880,000.00, Cap=0.00
2025: Assets=201,025,500.00, Liab=79,950,000.00, NA=121,075,500.00, SC=90,000,000.00, RE=71,360,900.00, CTA=-40,285,400.00, CTA_change=1,954,600.00


```

```python
from decimal import Decimal
import pandas as pd

tb = pd.read_csv('data_trial_balances.csv', dtype=str)
fx = pd.read_csv('data_fx_rates.csv', dtype=str)

br25 = tb[(tb['entity_id'] == 'BR01') & (tb['period_end'] == '2025-12-31')]
r25 = Decimal('0.15625')
ravg = Decimal('0.16384')

print("--- BR01 2025 exact Decimal translation ---")
for _, row in br25.iterrows():
    amt = Decimal(row['amount_lc'])
    acc = int(row['account_id'])
    if acc < 3000:
        usd = amt * r25
    elif acc >= 4000:
        usd = -amt * ravg
    else:
        continue
    print(f"Acc {acc}: LC={amt} -> USD={usd} (float: {float(usd):.6f})")


```

```text
--- BR01 2025 exact Decimal translation ---
Acc 1000: LC=161636718.75 -> USD=25255737.3046875 (float: 25255737.304688)
Acc 1100: LC=180000000.0 -> USD=28125000.000000 (float: 28125000.000000)
Acc 1200: LC=155000000.0 -> USD=24218750.000000 (float: 24218750.000000)
Acc 1500: LC=790000000.0 -> USD=123437500.000000 (float: 123437500.000000)
Acc 1510: LC=-240000000.0 -> USD=-37500000.000000 (float: -37500000.000000)
Acc 2000: LC=-130000000.0 -> USD=-20312500.000000 (float: -20312500.000000)
Acc 2100: LC=-16000000.0 -> USD=-2500000.000000 (float: -2500000.000000)
Acc 2700: LC=-320000000.0 -> USD=-50000000.000000 (float: -50000000.000000)
Acc 4000: LC=-1600000000.0 -> USD=262144000.000000 (float: 262144000.000000)
Acc 5000: LC=1120000000.0 -> USD=-183500800.000000 (float: -183500800.000000)
Acc 6000: LC=300000000.0 -> USD=-49152000.000000 (float: -49152000.000000)
Acc 6100: LC=60000000.0 -> USD=-9830400.000000 (float: -9830400.000000)
Acc 7110: LC=24414062.5 -> USD=-4000000.000000 (float: -4000000.000000)
Acc 7200: LC=7500000.0 -> USD=-1228800.000000 (float: -1228800.000000)
Acc 8000: LC=29949218.75 -> USD=-4906880.0000000 (float: -4906880.000000)


```

```python
import pandas as pd

# Check every single translated number across all entities and both years for fractional cents
entities = pd.read_csv('data_entities.csv')
coa = pd.read_csv('data_chart_of_accounts.csv')
tb = pd.read_csv('data_trial_balances.csv')
fx = pd.read_csv('data_fx_rates.csv')

for _, row in tb.iterrows():
    eid = row['entity_id']
    pe = row['period_end']
    acc = row['account_id']
    curr = row['currency']
    amt = row['amount_lc']
    stmt = coa.loc[coa['account_id'] == acc, 'statement'].iloc[0]
    if stmt == 'BS' and acc < 3000:
        rate = fx[(fx['currency'] == curr) & (fx['rate_type'] == 'CLOSING') & (fx['rate_date'] == pe)]['usd_per_unit'].iloc[0]
        usd = amt * rate
    elif stmt == 'IS':
        rate = fx[(fx['currency'] == curr) & (fx['rate_type'] == 'AVERAGE') & (fx['rate_date'] == '2025-12-31')]['usd_per_unit'].iloc[0]
        usd = -amt * rate
    else:
        continue
    if abs(usd - round(usd, 2)) > 1e-9:
        print(f"Fractional cents: {eid} {pe} acc={acc} lc={amt} rate={rate} usd={usd:.10f}")


```

```text
Fractional cents: UK01 2025-12-31 acc=1500 lc=200000000.0 rate=1.34 usd=268000000.0000000298
Fractional cents: DE01 2025-12-31 acc=1000 lc=27360000.0 rate=1.16 usd=31737599.9999999963
Fractional cents: DE01 2025-12-31 acc=1100 lc=49000000.0 rate=1.16 usd=56839999.9999999925
Fractional cents: DE01 2025-12-31 acc=1200 lc=55000000.0 rate=1.16 usd=63799999.9999999925
Fractional cents: DE01 2025-12-31 acc=1510 lc=-112000000.0 rate=1.16 usd=-129919999.9999999851
Fractional cents: DE01 2025-12-31 acc=4000 lc=-420000000.0 rate=1.1 usd=462000000.0000000596
Fractional cents: DE01 2025-12-31 acc=6100 lc=22000000.0 rate=1.1 usd=-24200000.0000000037
Fractional cents: FR01 2025-12-31 acc=1200 lc=24000000.0 rate=1.16 usd=27839999.9999999963
Fractional cents: FR01 2025-12-31 acc=5000 lc=175000000.0 rate=1.1 usd=-192500000.0000000298
Fractional cents: FR01 2025-12-31 acc=6000 lc=48000000.0 rate=1.1 usd=-52800000.0000000075
Fractional cents: FR01 2025-12-31 acc=6100 lc=12000000.0 rate=1.1 usd=-13200000.0000000019
Fractional cents: BR01 2025-12-31 acc=1000 lc=161636718.75 rate=0.15625 usd=25255737.3046875000
Fractional cents: BR01 2025-12-31 acc=4000 lc=-1600000000.0 rate=0.16384 usd=262144000.0000000298
Fractional cents: BR01 2025-12-31 acc=5000 lc=1120000000.0 rate=0.16384 usd=-183500800.0000000298
Fractional cents: BR01 2025-12-31 acc=6000 lc=300000000.0 rate=0.16384 usd=-49152000.0000000075


```

```python
import os
import shutil
from pathlib import Path

# Set up data/ folder in sandbox to mirror user's project layout
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
for fn in Path(".").glob("data_*.csv"):
    target = data_dir / fn.name
    if not target.exists():
        shutil.copy(fn, target)

print("data/ contents:", sorted(p.name for p in data_dir.glob("*.csv")))


```

```text
data/ contents: ['data_chart_of_accounts.csv', 'data_entities.csv', 'data_equity_events.csv', 'data_fx_rates.csv', 'data_intercompany_balances.csv', 'data_intercompany_transactions.csv', 'data_opening_translated_equity.csv', 'data_ppe_rollforward_lc.csv', 'data_trial_balances.csv']


```

```python
script_code = '''"""FY2025 Year-End Close & Consolidation - Step 1: ASC 830-30 Entity Translation.

Translates each Meridian Table Foods group entity's 2024-12-31 and 2025-12-31
trial balances into USD under the current-rate method (ASC 830-30), outputs
post-closing balance sheets, 2025 income statements, and validation checks.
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

BALANCE_SHEET_LINE_ORDER: tuple[str, ...] = (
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
    """Load all source CSV files from the data directory as raw strings."""
    file_map = {
        "entities": "data_entities.csv",
        "coa": "data_chart_of_accounts.csv",
        "trial_balances": "data_trial_balances.csv",
        "fx_rates": "data_fx_rates.csv",
        "opening_equity": "data_opening_translated_equity.csv",
        "equity_events": "data_equity_events.csv",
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
    """Compute 2025 dividends and capital contributions in local currency and USD."""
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
        for line_item in BALANCE_SHEET_LINE_ORDER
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

    bs_df = pd.DataFrame(bs_rows)
    is_df = pd.DataFrame(is_rows)
    return bs_df, is_df, bs_summary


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


def run_validation_checks(
    inputs: dict[str, pd.DataFrame],
    bs_summary: dict[tuple[str, str], dict[str, Decimal]],
    opening_period: str,
    closing_period: str,
    period_start: str,
) -> pd.DataFrame:
    """Run accounting and translation integrity checks across all entities and periods."""
    entities = inputs["entities"]
    trial_balances = inputs["trial_balances"]
    opening_equity = inputs["opening_equity"]
    equity_events = inputs["equity_events"]
    fx_rates = inputs["fx_rates"]
    ppe_rf = inputs["ppe_rollforward"]

    checks: list[dict[str, Any]] = []
    entity_rows = list(entities.iterrows())

    # 1. Trial balances sum to zero at both dates
    for period_end in (opening_period, closing_period):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_sum = sum(tb_lookup.values(), ZERO)
            checks.append(
                build_check_row(
                    f"trial_balance_zero_{period_end}", entity_id, ZERO, tb_sum
                )
            )

    # 2. Translated balance sheets balance at both dates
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

    # 3. Computed 2024-12-31 CTA matches prior-year reported CTA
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

    # 4. Reporting-currency entities have zero CTA at closing date
    for _, entity in entity_rows:
        if entity["functional_currency"] == "USD":
            entity_id = entity["entity_id"]
            computed_cta = bs_summary[(entity_id, closing_period)][
                "Cumulative translation adjustment"
            ]
            checks.append(
                build_check_row(
                    f"usd_entity_cta_zero_{closing_period}",
                    entity_id,
                    ZERO,
                    computed_cta,
                )
            )

    # 5. Equity events in LC tie to trial balance accounts 3000 and 3150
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

    # 6. PPE net LC ties to fixed-asset rollforward sub-ledger
    for movement, period_end in (("OPENING", opening_period), ("CLOSING", closing_period)):
        for _, entity in entity_rows:
            entity_id = entity["entity_id"]
            tb_lookup = build_tb_lookup(trial_balances, entity_id, period_end)
            tb_ppe_net = tb_lookup.get("1500", ZERO) + tb_lookup.get("1510", ZERO)
            rf_subset = ppe_rf.loc[
                (ppe_rf["entity_id"] == entity_id) & (ppe_rf["movement"] == movement)
            ]
            rf_ppe_net = sum(
                (to_decimal(v) for v in rf_subset["amount_lc"]), ZERO
            )
            checks.append(
                build_check_row(
                    f"ppe_net_lc_matches_subledger_{period_end}",
                    entity_id,
                    rf_ppe_net,
                    tb_ppe_net,
                )
            )

    return pd.DataFrame(checks)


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
    """Print a financial statement with line items as rows and entities as columns."""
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
    right_cols = set(range(1, len(headers)))
    print(f"\\n{title}")
    print("=" * len(title))
    print(format_text_table(headers, rows, right_cols))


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
    checks_df: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write all output CSV files with plain numeric formatting (>= 2 decimals)."""
    output_dir.mkdir(parents=True, exist_ok=True)

    bs_out = pd.DataFrame(
        {
            "entity_id": bs_df["entity_id"],
            "period_end": bs_df["period_end"],
            "line_item": bs_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in bs_df["amount_usd"]],
        }
    )
    bs_out.to_csv(output_dir / "entity_balance_sheet_usd.csv", index=False)

    is_out = pd.DataFrame(
        {
            "entity_id": is_df["entity_id"],
            "line_item": is_df["line_item"],
            "amount_usd": [format_csv_amount(v) for v in is_df["amount_usd"]],
        }
    )
    is_out.to_csv(output_dir / "entity_income_statement_usd.csv", index=False)

    checks_out = pd.DataFrame(
        {
            "check": checks_df["check"],
            "entity_id": checks_df["entity_id"],
            "expected": [format_csv_amount(v) for v in checks_df["expected"]],
            "actual": [format_csv_amount(v) for v in checks_df["actual"]],
            "difference": [format_csv_amount(v) for v in checks_df["difference"]],
            "status": checks_df["status"],
        }
    )
    checks_out.to_csv(output_dir / "checks.csv", index=False)


def main(
    data_dir: Path = Path("data"),
    output_dir: Path = Path("output") / "turn1",
) -> None:
    """Execute Step 1 entity trial-balance translation, checks, printing, and export."""
    inputs = load_inputs(data_dir)
    opening_period, closing_period, period_start = identify_periods(
        inputs["trial_balances"], inputs["fx_rates"]
    )
    entity_order = inputs["entities"]["entity_id"].tolist()

    bs_df, is_df, bs_summary = translate_all_entities(
        inputs, opening_period, closing_period, period_start
    )
    checks_df = run_validation_checks(
        inputs, bs_summary, opening_period, closing_period, period_start
    )

    is_line_order = (
        inputs["coa"]
        .loc[inputs["coa"]["statement"] == "IS"]
        .sort_values(by="account_id", key=lambda col: col.astype(int))["account_name"]
        .tolist()
        + ["Net income"]
    )

    for period_end in (opening_period, closing_period):
        period_bs = bs_df.loc[bs_df["period_end"] == period_end]
        stage_label = "Post-Closing"
        print_statement_matrix(
            f"Translated Entity Balance Sheets ({period_end}, {stage_label}) - USD",
            period_bs,
            list(BALANCE_SHEET_LINE_ORDER),
            entity_order,
        )

    print_statement_matrix(
        f"Translated Entity Income Statements ({period_start} to {closing_period}) - USD",
        is_df,
        is_line_order,
        entity_order,
    )
    print_validation_checks(checks_df)
    save_outputs(bs_df, is_df, checks_df, output_dir)
    print(f"Saved output files to: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
'''

Path("turn1.py").write_text(script_code, encoding="utf-8")

import subprocess, sys
result = subprocess.run([sys.executable, "turn1.py"], capture_output=True, text=True)
print("RETURN CODE:", result.returncode)
print("STDERR:", result.stderr)
print(result.stdout)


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

Validation Checks
=================
check                                              | entity_id |          expected |            actual | difference | status
---------------------------------------------------+-----------+-------------------+-------------------+------------+-------
trial_balance_zero_2024-12-31                      | US01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                      | UK01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                      | DE01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                      | FR01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                      | BR01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2024-12-31                      | JP01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | US01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | UK01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | DE01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | FR01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | BR01      |              0.00 |              0.00 |       0.00 | PASS  
trial_balance_zero_2025-12-31                      | JP01      |              0.00 |              0.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | US01      |  1,546,000,000.00 |  1,546,000,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | UK01      |    278,750,000.00 |    278,750,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | DE01      |    306,800,000.00 |    306,800,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | FR01      |    169,520,000.00 |    169,520,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | BR01      |    145,600,000.00 |    145,600,000.00 |       0.00 | PASS  
balance_sheet_balances_2024-12-31                  | JP01      |    188,800,000.00 |    188,800,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | US01      |  1,607,640,000.00 |  1,607,640,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | UK01      |    308,870,000.00 |    308,870,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | DE01      |    358,857,600.00 |    358,857,600.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | FR01      |    209,380,000.00 |    209,380,000.00 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | BR01      |    163,536,987.30 |    163,536,987.30 |       0.00 | PASS  
balance_sheet_balances_2025-12-31                  | JP01      |    201,025,500.00 |    201,025,500.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | US01      |              0.00 |              0.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | UK01      |    -25,000,000.00 |    -25,000,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | DE01      |    -22,160,000.00 |    -22,160,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | FR01      |    -14,480,000.00 |    -14,480,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | BR01      |    -41,000,000.00 |    -41,000,000.00 |       0.00 | PASS  
opening_cta_matches_prior_year_2024-12-31          | JP01      |    -42,240,000.00 |    -42,240,000.00 |       0.00 | PASS  
usd_entity_cta_zero_2025-12-31                     | US01      |              0.00 |              0.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | US01      |     80,000,000.00 |     80,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | US01      |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | US01      |   -416,000,000.00 |   -416,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | UK01      |     20,000,000.00 |     20,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | UK01      |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | UK01      |   -108,000,000.00 |   -108,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | DE01      |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | DE01      |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | DE01      |    -71,000,000.00 |    -71,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | FR01      |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | FR01      |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | FR01      |    -78,000,000.00 |    -78,000,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | BR01      |              0.00 |              0.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | BR01      |     60,000,000.00 |     60,000,000.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | BR01      |    -62,500,000.00 |    -62,500,000.00 |       0.00 | PASS  
dividends_lc_match_tb_2025-12-31                   | JP01      |  1,600,000,000.00 |  1,600,000,000.00 |       0.00 | PASS  
capital_contributions_lc_match_tb_2025-12-31       | JP01      |              0.00 |              0.00 |       0.00 | PASS  
opening_retained_earnings_lc_continuity_2025-12-31 | JP01      | -8,400,000,000.00 | -8,400,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | US01      |    550,000,000.00 |    550,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | UK01      |    120,000,000.00 |    120,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | DE01      |    170,000,000.00 |    170,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | FR01      |     90,000,000.00 |     90,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | BR01      |    520,000,000.00 |    520,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2024-12-31            | JP01      | 14,000,000,000.00 | 14,000,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | US01      |    560,000,000.00 |    560,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | UK01      |    125,000,000.00 |    125,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | DE01      |    178,000,000.00 |    178,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | FR01      |     93,000,000.00 |     93,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | BR01      |    550,000,000.00 |    550,000,000.00 |       0.00 | PASS  
ppe_net_lc_matches_subledger_2025-12-31            | JP01      | 14,700,000,000.00 | 14,700,000,000.00 |       0.00 | PASS  

Validation summary: 61/61 checks passed.
Saved output files to: /home/bard/output/turn1



```

```python
from pathlib import Path
import pandas as pd

for fn in ["entity_balance_sheet_usd.csv", "entity_income_statement_usd.csv", "checks.csv"]:
    p = Path("output/turn1") / fn
    print("=" * 70)
    print(f"FILE: {p}")
    text = p.read_text(encoding="utf-8")
    lines = text.splitlines()
    print(f"Total lines (incl header): {len(lines)}")
    print("Header:", lines[0])
    # Print first 20 and last 10 lines (or all if <= 40)
    if len(lines) <= 40:
        print(text)
    else:
        print("\n".join(lines[:20]))
        print("...")
        print("\n".join(lines[-20:]))

# Programmatically verify CSV format rules:
# 1. No thousands separators in amount columns
# 2. At least 2 decimal places in all numeric columns
# 3. Exact line item order for BS
import re
dec_re = re.compile(r"^-?\d+\.\d{2,}$")

bs = pd.read_csv("output/turn1/entity_balance_sheet_usd.csv", dtype=str)
assert list(bs.columns) == ["entity_id", "period_end", "line_item", "amount_usd"]
assert len(bs) == 6 * 2 * 17
bad_bs = [v for v in bs["amount_usd"] if not dec_re.match(v)]
print("\nBad BS formats:", bad_bs)

inc = pd.read_csv("output/turn1/entity_income_statement_usd.csv", dtype=str)
assert list(inc.columns) == ["entity_id", "line_item", "amount_usd"]
assert len(inc) == 6 * 12
bad_is = [v for v in inc["amount_usd"] if not dec_re.match(v)]
print("Bad IS formats:", bad_is)

chk = pd.read_csv("output/turn1/checks.csv", dtype=str)
assert list(chk.columns) == ["check", "entity_id", "expected", "actual", "difference", "status"]
assert (chk["status"] == "PASS").all()
bad_chk = [v for col in ["expected", "actual", "difference"] for v in chk[col] if not dec_re.match(v)]
print("Bad checks formats:", bad_chk)

# Also verify Python syntax/AST: no classes, docstring on every function
import ast
tree = ast.parse(Path("turn1.py").read_text(encoding="utf-8"))
classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
missing_docs = [f.name for f in funcs if not ast.get_docstring(f)]
print("Classes defined:", classes)
print("Total functions:", len(funcs), "Missing docstrings:", missing_docs)


```

```text
======================================================================
FILE: output/turn1/entity_balance_sheet_usd.csv
Total lines (incl header): 205
Header: entity_id,period_end,line_item,amount_usd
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
US01,2025-12-31,Cash and cash equivalents,201440000.00
US01,2025-12-31,Trade receivables,162000000.00
...
JP01,2024-12-31,Cumulative translation adjustment,-42240000.00
JP01,2024-12-31,Total equity,117760000.00
JP01,2024-12-31,Total liabilities and equity,188800000.00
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
======================================================================
FILE: output/turn1/entity_income_statement_usd.csv
Total lines (incl header): 73
Header: entity_id,line_item,amount_usd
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
...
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
======================================================================
FILE: output/turn1/checks.csv
Total lines (incl header): 62
Header: check,entity_id,expected,actual,difference,status
check,entity_id,expected,actual,difference,status
trial_balance_zero_2024-12-31,US01,0.00,0.00,0.00,PASS
trial_balance_zero_2024-12-31,UK01,0.00,0.00,0.00,PASS
trial_balance_zero_2024-12-31,DE01,0.00,0.00,0.00,PASS
trial_balance_zero_2024-12-31,FR01,0.00,0.00,0.00,PASS
trial_balance_zero_2024-12-31,BR01,0.00,0.00,0.00,PASS
trial_balance_zero_2024-12-31,JP01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,US01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,UK01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,DE01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,FR01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,BR01,0.00,0.00,0.00,PASS
trial_balance_zero_2025-12-31,JP01,0.00,0.00,0.00,PASS
balance_sheet_balances_2024-12-31,US01,1546000000.00,1546000000.00,0.00,PASS
balance_sheet_balances_2024-12-31,UK01,278750000.00,278750000.00,0.00,PASS
balance_sheet_balances_2024-12-31,DE01,306800000.00,306800000.00,0.00,PASS
balance_sheet_balances_2024-12-31,FR01,169520000.00,169520000.00,0.00,PASS
balance_sheet_balances_2024-12-31,BR01,145600000.00,145600000.00,0.00,PASS
balance_sheet_balances_2024-12-31,JP01,188800000.00,188800000.00,0.00,PASS
balance_sheet_balances_2025-12-31,US01,1607640000.00,1607640000.00,0.00,PASS
...
capital_contributions_lc_match_tb_2025-12-31,FR01,0.00,0.00,0.00,PASS
opening_retained_earnings_lc_continuity_2025-12-31,FR01,-78000000.00,-78000000.00,0.00,PASS
dividends_lc_match_tb_2025-12-31,BR01,0.00,0.00,0.00,PASS
capital_contributions_lc_match_tb_2025-12-31,BR01,60000000.00,60000000.00,0.00,PASS
opening_retained_earnings_lc_continuity_2025-12-31,BR01,-62500000.00,-62500000.00,0.00,PASS
dividends_lc_match_tb_2025-12-31,JP01,1600000000.00,1600000000.00,0.00,PASS
capital_contributions_lc_match_tb_2025-12-31,JP01,0.00,0.00,0.00,PASS
opening_retained_earnings_lc_continuity_2025-12-31,JP01,-8400000000.00,-8400000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,US01,550000000.00,550000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,UK01,120000000.00,120000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,DE01,170000000.00,170000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,FR01,90000000.00,90000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,BR01,520000000.00,520000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2024-12-31,JP01,14000000000.00,14000000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,US01,560000000.00,560000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,UK01,125000000.00,125000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,DE01,178000000.00,178000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,FR01,93000000.00,93000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,BR01,550000000.00,550000000.00,0.00,PASS
ppe_net_lc_matches_subledger_2025-12-31,JP01,14700000000.00,14700000000.00,0.00,PASS

Bad BS formats: []
Bad IS formats: []
Bad checks formats: []
Classes defined: []
Total functions: 20 Missing docstrings: []


```

```python
import pandas as pd
bs = pd.read_csv("output/turn1/entity_balance_sheet_usd.csv", dtype=str)
print(bs[(bs["entity_id"] == "BR01") & (bs["period_end"] == "2025-12-31")].to_string(index=False))


```

```text
entity_id period_end                          line_item        amount_usd
     BR01 2025-12-31          Cash and cash equivalents  25255737.3046875
     BR01 2025-12-31                  Trade receivables       28125000.00
     BR01 2025-12-31                        Inventories       24218750.00
     BR01 2025-12-31 Property plant and equipment - net       85937500.00
     BR01 2025-12-31         Investment in subsidiaries              0.00
     BR01 2025-12-31       Intercompany loan receivable              0.00
     BR01 2025-12-31                       Total assets 163536987.3046875
     BR01 2025-12-31                     Trade payables       20312500.00
     BR01 2025-12-31               Income taxes payable        2500000.00
     BR01 2025-12-31                     Long-term debt              0.00
     BR01 2025-12-31          Intercompany loan payable       50000000.00
     BR01 2025-12-31                  Total liabilities       72812500.00
     BR01 2025-12-31                      Share capital      110200000.00
     BR01 2025-12-31                  Retained earnings       24525120.00
     BR01 2025-12-31  Cumulative translation adjustment -44000632.6953125
     BR01 2025-12-31                       Total equity  90724487.3046875
     BR01 2025-12-31       Total liabilities and equity 163536987.3046875


```

```python
print(open("turn1.py", encoding="utf-8").read()[:100])
print("Check newline escapes in turn1.py:", repr(open("turn1.py", encoding="utf-8").read().split("return ")[-1][:40]))
# Check for any accidental double backslashes
content = open("turn1.py", encoding="utf-8").read()
print("Contains literal backslash-n?:", "\\n" in content)
# Wait: check how \n appeared in print_statement_matrix
for i, line in enumerate(content.splitlines(), 1):
    if "print(" in line or "join(" in line:
        print(f"L{i}: {line}")


```

```text
"""FY2025 Year-End Close & Consolidation - Step 1: ASC 830-30 Entity Translation.

Translates each M
Check newline escapes in turn1.py: '"\\n".join(lines)\n\n\ndef print_statement_m'
Contains literal backslash-n?: True
L532:         return " | ".join(parts)
L534:     separator = "-+-".join("-" * width for width in widths)
L537:     return "\n".join(lines)
L558:     print(f"\n{title}")
L559:     print("=" * len(title))
L560:     print(format_text_table(headers, rows, right_cols))
L578:     print(f"\n{title}")
L579:     print("=" * len(title))
L580:     print(format_text_table(headers, rows, {2, 3, 4}))
L583:     print(f"\nValidation summary: {n_pass}/{n_total} checks passed.")
L671:     print(f"Saved output files to: {output_dir.resolve()}")


```

All six entities translate cleanly under ASC 830-30 with **61/61 validation checks passing (0.00 difference across every trial balance, balance sheet, and prior-year CTA reconciliation)**. Using exact `Decimal` arithmetic avoids IEEE-754 floating-point drift on rates such as `1.16` and `0.16384` while preserving the exact fractional-cent value on BR01's 2025 ending cash (`161,636,718.75 BRL × 0.15625 = 25,255,737.3046875 USD`).

### `turn1.py`

Save this file in the project root alongside `data/` and run `python turn1.py`.


---

### Verified Key Results (USD)

#### 2024-12-31 Balance Sheets (Post-Closing)

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | --- | --- | --- | --- | --- | --- |
| Cash and cash equivalents | 180,000,000.00 | 50,000,000.00 | 31,200,000.00 | 18,720,000.00 | 14,400,000.00 | 38,400,000.00 |
| Trade receivables | 150,000,000.00 | 43,750,000.00 | 46,800,000.00 | 31,200,000.00 | 25,600,000.00 | 35,200,000.00 |
| Inventories | 120,000,000.00 | 35,000,000.00 | 52,000,000.00 | 26,000,000.00 | 22,400,000.00 | 25,600,000.00 |
| Property plant and equipment - net | 550,000,000.00 | 150,000,000.00 | 176,800,000.00 | 93,600,000.00 | 83,200,000.00 | 89,600,000.00 |
| Investment in subsidiaries | 496,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |
| Trade payables | 110,000,000.00 | 37,500,000.00 | 41,600,000.00 | 22,880,000.00 | 19,200,000.00 | 28,800,000.00 |
| Income taxes payable | 20,000,000.00 | 6,250,000.00 | 4,160,000.00 | 3,120,000.00 | 2,400,000.00 | 3,840,000.00 |
| Long-term debt | 600,000,000.00 | 0.00 | 83,200,000.00 | 0.00 | 0.00 | 38,400,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| **Total liabilities** | **730,000,000.00** | **43,750,000.00** | **128,960,000.00** | **26,000,000.00** | **71,600,000.00** | **71,040,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 100,000,000.00 | 90,000,000.00 |
| Retained earnings | 416,000,000.00 | 140,000,000.00 | 80,000,000.00 | 92,000,000.00 | 15,000,000.00 | 70,000,000.00 |
| Cumulative translation adjustment | 0.00 | -25,000,000.00 | -22,160,000.00 | -14,480,000.00 | -41,000,000.00 | -42,240,000.00 |
| **Total equity** | **816,000,000.00** | **235,000,000.00** | **177,840,000.00** | **143,520,000.00** | **74,000,000.00** | **117,760,000.00** |
| **Total liabilities and equity** | **1,546,000,000.00** | **278,750,000.00** | **306,800,000.00** | **169,520,000.00** | **145,600,000.00** | **188,800,000.00** |

#### 2025-12-31 Balance Sheets (Post-Closing)

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | --- | --- | --- | --- | --- | --- |
| Cash and cash equivalents | 201,440,000.00 | 50,250,000.00 | 31,737,600.00 | 36,540,000.00 | 25,255,737.30 | 40,475,500.00 |
| Trade receivables | 162,000,000.00 | 50,920,000.00 | 56,840,000.00 | 37,120,000.00 | 28,125,000.00 | 37,700,000.00 |
| Inventories | 128,000,000.00 | 40,200,000.00 | 63,800,000.00 | 27,840,000.00 | 24,218,750.00 | 27,300,000.00 |
| Property plant and equipment - net | 560,000,000.00 | 167,500,000.00 | 206,480,000.00 | 107,880,000.00 | 85,937,500.00 | 95,550,000.00 |
| Investment in subsidiaries | 506,200,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Intercompany loan receivable | 50,000,000.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| **Total assets** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |
| Trade payables | 116,000,000.00 | 41,540,000.00 | 49,880,000.00 | 23,780,000.00 | 20,312,500.00 | 30,225,000.00 |
| Income taxes payable | 22,000,000.00 | 7,035,000.00 | 5,220,000.00 | 3,770,000.00 | 2,500,000.00 | 4,225,000.00 |
| Long-term debt | 550,000,000.00 | 0.00 | 81,200,000.00 | 0.00 | 0.00 | 45,500,000.00 |
| Intercompany loan payable | 0.00 | 0.00 | 0.00 | 0.00 | 50,000,000.00 | 0.00 |
| **Total liabilities** | **688,000,000.00** | **48,575,000.00** | **136,300,000.00** | **27,550,000.00** | **72,812,500.00** | **79,950,000.00** |
| Share capital | 400,000,000.00 | 120,000,000.00 | 120,000,000.00 | 66,000,000.00 | 110,200,000.00 | 90,000,000.00 |
| Retained earnings | 519,640,000.00 | 146,725,000.00 | 102,946,000.00 | 112,625,000.00 | 24,525,120.00 | 71,360,900.00 |
| Cumulative translation adjustment | 0.00 | -6,430,000.00 | -388,400.00 | 3,205,000.00 | -44,000,632.70 | -40,285,400.00 |
| **Total equity** | **919,640,000.00** | **260,295,000.00** | **222,557,600.00** | **181,830,000.00** | **90,724,487.30** | **121,075,500.00** |
| **Total liabilities and equity** | **1,607,640,000.00** | **308,870,000.00** | **358,857,600.00** | **209,380,000.00** | **163,536,987.30** | **201,025,500.00** |

#### FY2025 Income Statements

| Line item | US01 | UK01 | DE01 | FR01 | BR01 | JP01 |
| --- | --- | --- | --- | --- | --- | --- |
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
| **Net income** | **183,640,000.00** | **34,125,000.00** | **22,946,000.00** | **20,625,000.00** | **9,525,120.00** | **12,240,900.00** |

### Output Files & Checks

* **`output/turn1/entity_balance_sheet_usd.csv`:** 204 rows (6 entities × 2 dates × 17 ordered line items), plain numeric format with exact precision (at least 2 decimals; BR01 2025 cash exports as `25255737.3046875` and CTA as `-44000632.6953125`).
* **`output/turn1/entity_income_statement_usd.csv`:** 72 rows (6 entities × 11 chart-of-accounts IS items + `Net income`).
* **`output/turn1/checks.csv`:** 61 checks covering trial balance zero-sums (12), balance sheet balancing (12), 2024-12-31 CTA reconciliation to `data_opening_translated_equity.csv` (6), US01 2025 zero-CTA verification (1), equity-event tie-outs to accounts 3000/3100/3150 (18), and net PPE tie-outs to `data_ppe_rollforward_lc.csv` (12) — all **PASS** with `0.00` difference.