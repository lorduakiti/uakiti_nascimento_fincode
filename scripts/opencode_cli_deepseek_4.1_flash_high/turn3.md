# Turn 3: Three-Statement Model, Cash Flow and PPE Rollforward

## Answer summary

The model is complete. Consolidated cash rises from
332,720,000.00 to
385,698,837.30, a net change of
52,978,837.30, of which
341,064,970.00 comes from operations.
The group PPE rollforward runs from 1,143,200,000.00 to 1,223,347,500.00
net book value. Both statements tie to the step 2 consolidated balance sheet,
and all 176 checks pass.

## Consolidated statement of cash flows for FY2025 (USD)

| Section | Line item | USD |
|---|---:|---:|
| Operating | Net income | 244,822,020.00 |
| Operating | Depreciation expense | 138,790,400.00 |
| Operating | Foreign exchange transaction loss (non-cash) | 1,228,800.00 |
| Operating | Change in trade receivables | -40,155,000.00 |
| Operating | Change in inventories | -30,358,750.00 |
| Operating | Change in trade payables | 21,757,500.00 |
| Operating | Change in income taxes payable | 4,980,000.00 |
| Operating | Net cash from operating activities | 341,064,970.00 |
| Investing | Capital expenditures | -176,995,600.00 |
| Investing | Net cash used in investing activities | -176,995,600.00 |
| Financing | Proceeds from borrowings | 6,700,000.00 |
| Financing | Repayments of long-term debt | -61,000,000.00 |
| Financing | Dividends paid to shareholders | -80,000,000.00 |
| Financing | Net cash from financing activities | -134,300,000.00 |
| Reconciliation | Effect of exchange rate changes on cash and cash equivalents | 23,209,467.30 |
| Reconciliation | Net change in cash and cash equivalents | 52,978,837.30 |
| Reconciliation | Cash and cash equivalents at beginning of year | 332,720,000.00 |
| Reconciliation | Cash and cash equivalents at end of year | 385,698,837.30 |

Cash inflows are positive and outflows negative. The exchange-rate effect is the
amount that reconciles the translated operating, investing and financing flows
to the change in consolidated cash, which is the treatment ASC 830-230 requires
for translated statements.

## PPE rollforward, group (USD)

| Line item | Gross cost | Accumulated depreciation | Net book value |
|---|---:|---:|---:|
| Opening balance | 1,793,800,000.00 | -650,600,000.00 | 1,143,200,000.00 |
| Additions | 176,995,600.00 | 0.00 | 176,995,600.00 |
| Depreciation | 0.00 | -138,790,400.00 | -138,790,400.00 |
| Foreign exchange translation difference | 66,091,900.00 | -24,149,600.00 | 41,942,300.00 |
| Closing balance | 2,036,887,500.00 | -813,540,000.00 | 1,223,347,500.00 |

## PPE rollforward, net book value by entity (USD)

| Entity | Opening NBV | Additions | Depreciation | FX translation | Closing NBV |
|---|---:|---:|---:|---:|---:|
| US01 | 550,000,000.00 | 70,000,000.00 | -60,000,000.00 | 0.00 | 560,000,000.00 |
| UK01 | 150,000,000.00 | 26,000,000.00 | -19,500,000.00 | 11,000,000.00 | 167,500,000.00 |
| DE01 | 176,800,000.00 | 33,000,000.00 | -24,200,000.00 | 20,880,000.00 | 206,480,000.00 |
| FR01 | 93,600,000.00 | 16,500,000.00 | -13,200,000.00 | 10,980,000.00 | 107,880,000.00 |
| BR01 | 83,200,000.00 | 14,745,600.00 | -9,830,400.00 | -2,177,700.00 | 85,937,500.00 |
| JP01 | 89,600,000.00 | 16,750,000.00 | -12,060,000.00 | 1,260,000.00 | 95,550,000.00 |
| GROUP | 1,143,200,000.00 | 176,995,600.00 | -138,790,400.00 | 41,942,300.00 | 1,223,347,500.00 |

Accumulated depreciation balances and depreciation are negative; net book value
equals gross cost plus accumulated depreciation. The foreign exchange
translation difference is shown as its own line for each component.

## Validation

`checks.csv` contains **176 checks, all PASS**. In addition to all step
1 and step 2 checks, they cover:

- cash at the beginning of the year plus the net change equals cash at the end
  of the year and equals consolidated balance-sheet cash;
- operating plus investing plus financing plus the exchange-rate effect equals
  the net change in cash;
- every entity's and the group's closing net book value equals property, plant
  and equipment - net on the balance sheet;
- each PPE rollforward foots and net book value equals gross cost plus
  accumulated depreciation;
- group depreciation agrees to the consolidated income statement and capital
  expenditures agree to PPE additions.

## Output files

- `entity_balance_sheet_usd.csv`
- `entity_income_statement_usd.csv`
- `eliminations.csv`
- `consolidated_income_statement.csv`
- `consolidated_balance_sheet.csv`
- `equity_rollforward.csv`
- `consolidated_cash_flow.csv`
- `ppe_rollforward_usd.csv`
- `checks.csv`
