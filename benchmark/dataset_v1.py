"""Economic drivers of the fictitious Meridian Table Foods group, FY2025 (dataset v1).

Everything here is an input decision, written as exact Decimal values. build_db.py derives the
trial balances, sub-ledgers and opening translated equity from these drivers and checks the
invariants of the spec (section 6.2) before writing the database.

Conventions:
- Opening balances (2024-12-31) use the ledger sign: debit positive, credit negative.
- Activity drivers are natural magnitudes (a cost of 10 is +10); build_db.py applies the signs.
- FX rates are USD per one unit of currency; the rates are illustrative, not market data.
"""

from decimal import Decimal as D

DATA_VERSION = "v1"
PRIOR_END = "2024-12-31"
FY_START = "2025-01-01"
FY_END = "2025-12-31"

# entity_id, entity_name, country_code, functional_currency, parent_entity_id, ownership_pct, formation_date
ENTITIES = (
    ("US01", "Meridian Table Foods Inc.", "US", "USD", None, D("1"), "1998-03-02"),
    ("UK01", "Meridian Table Foods UK Ltd", "GB", "GBP", "US01", D("1"), "2007-05-14"),
    ("DE01", "Meridian Lebensmittel GmbH", "DE", "EUR", "US01", D("1"), "2009-09-01"),
    ("FR01", "Meridian Alimentaire SAS", "FR", "EUR", "US01", D("1"), "2012-02-20"),
    ("BR01", "Meridian Alimentos Ltda", "BR", "BRL", "US01", D("1"), "2014-07-07"),
    ("JP01", "Meridian Foods Japan KK", "JP", "JPY", "US01", D("1"), "2016-11-01"),
)

# account_id, account_name, account_type, statement, is_intercompany
ACCOUNTS = (
    ("1000", "Cash and cash equivalents", "ASSET", "BS", "N"),
    ("1100", "Trade receivables", "ASSET", "BS", "N"),
    ("1200", "Inventories", "ASSET", "BS", "N"),
    ("1500", "Property plant and equipment - gross", "ASSET", "BS", "N"),
    ("1510", "Accumulated depreciation", "ASSET", "BS", "N"),
    ("1600", "Investment in subsidiaries", "ASSET", "BS", "Y"),
    ("1700", "Intercompany loan receivable", "ASSET", "BS", "Y"),
    ("2000", "Trade payables", "LIABILITY", "BS", "N"),
    ("2100", "Income taxes payable", "LIABILITY", "BS", "N"),
    ("2500", "Long-term debt", "LIABILITY", "BS", "N"),
    ("2700", "Intercompany loan payable", "LIABILITY", "BS", "Y"),
    ("3000", "Share capital", "EQUITY", "BS", "N"),
    ("3100", "Retained earnings", "EQUITY", "BS", "N"),
    ("3150", "Dividends declared", "EQUITY", "BS", "N"),
    ("4000", "Revenue - third parties", "REVENUE", "IS", "N"),
    ("4100", "Revenue - intercompany", "REVENUE", "IS", "Y"),
    ("5000", "Cost of goods sold", "EXPENSE", "IS", "N"),
    ("6000", "Selling general and administrative expenses", "EXPENSE", "IS", "N"),
    ("6100", "Depreciation expense", "EXPENSE", "IS", "N"),
    ("7000", "Interest income - intercompany", "REVENUE", "IS", "Y"),
    ("7100", "Interest expense - external", "EXPENSE", "IS", "N"),
    ("7110", "Interest expense - intercompany", "EXPENSE", "IS", "Y"),
    ("7200", "Foreign exchange transaction gain (loss)", "EXPENSE", "IS", "N"),
    ("7300", "Dividend income - intercompany", "REVENUE", "IS", "Y"),
    ("8000", "Income tax expense", "EXPENSE", "IS", "N"),
)

# currency, rate_type, rate_date, period_start, usd_per_unit
FX_RATES = (
    ("USD", "CLOSING", PRIOR_END, None, D("1")),
    ("USD", "CLOSING", FY_END, None, D("1")),
    ("USD", "SPOT", "2025-12-15", None, D("1")),
    ("USD", "AVERAGE", FY_END, FY_START, D("1")),
    ("GBP", "CLOSING", PRIOR_END, None, D("1.25")),
    ("GBP", "CLOSING", FY_END, None, D("1.34")),
    ("GBP", "AVERAGE", FY_END, FY_START, D("1.30")),
    ("GBP", "SPOT", "2025-06-30", None, D("1.37")),
    ("EUR", "CLOSING", PRIOR_END, None, D("1.04")),
    ("EUR", "CLOSING", FY_END, None, D("1.16")),
    ("EUR", "AVERAGE", FY_END, FY_START, D("1.10")),
    ("BRL", "CLOSING", PRIOR_END, None, D("0.16")),
    ("BRL", "CLOSING", FY_END, None, D("0.15625")),
    ("BRL", "AVERAGE", FY_END, FY_START, D("0.16384")),
    ("BRL", "SPOT", "2025-06-30", None, D("0.17")),
    ("JPY", "CLOSING", PRIOR_END, None, D("0.0064")),
    ("JPY", "CLOSING", FY_END, None, D("0.0065")),
    ("JPY", "AVERAGE", FY_END, FY_START, D("0.0067")),
    ("JPY", "SPOT", "2025-09-30", None, D("0.0068")),
)

# Post-closing trial balances at 2024-12-31 in local currency (debit +, credit -).
OPENING_BALANCES = {
    "US01": {"1000": D("180000000"), "1100": D("150000000"), "1200": D("120000000"),
             "1500": D("900000000"), "1510": D("-350000000"), "1600": D("496000000"),
             "1700": D("50000000"), "2000": D("-110000000"), "2100": D("-20000000"),
             "2500": D("-600000000"), "3000": D("-400000000"), "3100": D("-416000000")},
    "UK01": {"1000": D("40000000"), "1100": D("35000000"), "1200": D("28000000"),
             "1500": D("180000000"), "1510": D("-60000000"), "2000": D("-30000000"),
             "2100": D("-5000000"), "3000": D("-80000000"), "3100": D("-108000000")},
    "DE01": {"1000": D("30000000"), "1100": D("45000000"), "1200": D("50000000"),
             "1500": D("260000000"), "1510": D("-90000000"), "2000": D("-40000000"),
             "2100": D("-4000000"), "2500": D("-80000000"), "3000": D("-100000000"),
             "3100": D("-71000000")},
    "FR01": {"1000": D("18000000"), "1100": D("30000000"), "1200": D("25000000"),
             "1500": D("140000000"), "1510": D("-50000000"), "2000": D("-22000000"),
             "2100": D("-3000000"), "3000": D("-60000000"), "3100": D("-78000000")},
    "BR01": {"1000": D("90000000"), "1100": D("160000000"), "1200": D("140000000"),
             "1500": D("700000000"), "1510": D("-180000000"), "2000": D("-120000000"),
             "2100": D("-15000000"), "2700": D("-312500000"), "3000": D("-400000000"),
             "3100": D("-62500000")},
    "JP01": {"1000": D("6000000000"), "1100": D("5500000000"), "1200": D("4000000000"),
             "1500": D("22000000000"), "1510": D("-8000000000"), "2000": D("-4500000000"),
             "2100": D("-600000000"), "2500": D("-6000000000"), "3000": D("-10000000000"),
             "3100": D("-8400000000")},
}

# Equity in USD at 2024-12-31 as reported last year (debit +, credit -). Share capital is at
# historical rates; the CTA component is derived by build_db.py so the three components tie
# to the opening net assets at the 2024 closing rate.
OPENING_EQUITY_USD = {
    "US01": {"SHARE_CAPITAL": D("-400000000"), "RETAINED_EARNINGS": D("-416000000")},
    "UK01": {"SHARE_CAPITAL": D("-120000000"), "RETAINED_EARNINGS": D("-140000000")},
    "DE01": {"SHARE_CAPITAL": D("-120000000"), "RETAINED_EARNINGS": D("-80000000")},
    "FR01": {"SHARE_CAPITAL": D("-66000000"), "RETAINED_EARNINGS": D("-92000000")},
    "BR01": {"SHARE_CAPITAL": D("-100000000"), "RETAINED_EARNINGS": D("-15000000")},
    "JP01": {"SHARE_CAPITAL": D("-90000000"), "RETAINED_EARNINGS": D("-70000000")},
}

ZERO = D("0")
ACTIVITY_KEYS = (
    "revenue_third", "revenue_ic", "cogs", "sga", "depreciation", "interest_income_ic",
    "interest_expense_ext", "interest_expense_ic", "fx_loss", "dividend_income", "income_tax",
    "delta_ar", "delta_inventory", "delta_ap", "delta_tax_payable", "capex", "debt_change",
)


def activity(**values: D) -> dict:
    """FY2025 activity drivers for one entity; unspecified drivers are zero."""
    unknown = set(values) - set(ACTIVITY_KEYS)
    if unknown:
        raise KeyError(f"unknown activity drivers: {sorted(unknown)}")
    return {key: values.get(key, ZERO) for key in ACTIVITY_KEYS}


# FY2025 activity in local currency. delta_* are increases of the balance (natural sign);
# debt_change > 0 is new borrowing; fx_loss is BR01's non-cash remeasurement loss on the
# USD-denominated intercompany loan (USD 50m: BRL 312.5m at 0.16 -> BRL 320m at 0.15625).
ACTIVITY = {
    "US01": activity(revenue_third=D("1200000000"), revenue_ic=D("110000000"), cogs=D("780000000"),
                     sga=D("260000000"), depreciation=D("60000000"), interest_income_ic=D("4000000"),
                     interest_expense_ext=D("30000000"), dividend_income=D("38280000"),
                     income_tax=D("38640000"), delta_ar=D("12000000"), delta_inventory=D("8000000"),
                     delta_ap=D("6000000"), delta_tax_payable=D("2000000"), capex=D("70000000"),
                     debt_change=D("-50000000")),
    "UK01": activity(revenue_third=D("320000000"), cogs=D("200000000"), sga=D("70000000"),
                     depreciation=D("15000000"), income_tax=D("8750000"), delta_ar=D("3000000"),
                     delta_inventory=D("2000000"), delta_ap=D("1000000"),
                     delta_tax_payable=D("250000"), capex=D("20000000")),
    "DE01": activity(revenue_third=D("420000000"), cogs=D("290000000"), sga=D("75000000"),
                     depreciation=D("22000000"), interest_expense_ext=D("3200000"),
                     income_tax=D("8940000"), delta_ar=D("4000000"), delta_inventory=D("5000000"),
                     delta_ap=D("3000000"), delta_tax_payable=D("500000"), capex=D("30000000"),
                     debt_change=D("-10000000")),
    "FR01": activity(revenue_third=D("260000000"), cogs=D("175000000"), sga=D("48000000"),
                     depreciation=D("12000000"), income_tax=D("6250000"), delta_ar=D("2000000"),
                     delta_inventory=D("-1000000"), delta_ap=D("-1500000"),
                     delta_tax_payable=D("250000"), capex=D("15000000")),
    "BR01": activity(revenue_third=D("1600000000"), cogs=D("1120000000"), sga=D("300000000"),
                     depreciation=D("60000000"), interest_expense_ic=D("24414062.50"),
                     fx_loss=D("7500000"), income_tax=D("29949218.75"), delta_ar=D("20000000"),
                     delta_inventory=D("15000000"), delta_ap=D("10000000"),
                     delta_tax_payable=D("1000000"), capex=D("90000000")),
    "JP01": activity(revenue_third=D("40000000000"), cogs=D("27000000000"), sga=D("8500000000"),
                     depreciation=D("1800000000"), interest_expense_ext=D("90000000"),
                     income_tax=D("783000000"), delta_ar=D("300000000"), delta_inventory=D("200000000"),
                     delta_ap=D("150000000"), delta_tax_payable=D("50000000"), capex=D("2500000000"),
                     debt_change=D("1000000000")),
}

# event_id, entity_id, event_type, event_date, counterparty_entity_id, currency, amount.
# DIVIDEND: entity_id declares and pays (same date) to the counterparty (None = external shareholders).
# CAPITAL_CONTRIBUTION: entity_id receives new share capital from the counterparty.
EQUITY_EVENTS = (
    ("EV-2025-001", "UK01", "DIVIDEND", "2025-06-30", "US01", "GBP", D("20000000")),
    ("EV-2025-002", "BR01", "CAPITAL_CONTRIBUTION", "2025-06-30", "US01", "BRL", D("60000000")),
    ("EV-2025-003", "JP01", "DIVIDEND", "2025-09-30", "US01", "JPY", D("1600000000")),
    ("EV-2025-004", "US01", "DIVIDEND", "2025-12-15", None, "USD", D("80000000")),
)

# as_of, creditor_entity_id, debtor_entity_id, instrument, denomination_currency, amount, maturity_date
INTERCOMPANY_BALANCES = (
    (PRIOR_END, "US01", "BR01", "LOAN", "USD", D("50000000"), "2028-12-31"),
    (FY_END, "US01", "BR01", "LOAN", "USD", D("50000000"), "2028-12-31"),
)

# transaction_id, period_start, period_end, seller (lender), buyer (borrower), type, denomination_currency, amount
INTERCOMPANY_TRANSACTIONS = (
    ("IC-2025-001", FY_START, FY_END, "US01", "DE01", "SALE_OF_GOODS", "EUR", D("60000000")),
    ("IC-2025-002", FY_START, FY_END, "US01", "FR01", "SALE_OF_GOODS", "EUR", D("40000000")),
    ("IC-2025-003", FY_START, FY_END, "US01", "BR01", "INTEREST", "USD", D("4000000")),
)
