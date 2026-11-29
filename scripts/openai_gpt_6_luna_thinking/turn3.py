"""Translate Meridian Table Foods entities and consolidate FY2025 under US GAAP."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd


OPENING_DATE = "2024-12-31"
CLOSING_DATE = "2025-12-31"
AVERAGE_PERIOD_START = "2025-01-01"
TOLERANCE_USD = 0.01
TOLERANCE_LC = 0.01

INPUT_COLUMNS = (
    (
        "data_entities.csv",
        (
            "entity_id",
            "entity_name",
            "country_code",
            "functional_currency",
            "parent_entity_id",
            "ownership_pct",
            "formation_date",
        ),
    ),
    (
        "data_chart_of_accounts.csv",
        ("account_id", "account_name", "account_type", "statement", "is_intercompany"),
    ),
    (
        "data_trial_balances.csv",
        ("entity_id", "period_end", "tb_stage", "account_id", "currency", "amount_lc"),
    ),
    (
        "data_fx_rates.csv",
        ("currency", "rate_type", "rate_date", "period_start", "usd_per_unit"),
    ),
    (
        "data_opening_translated_equity.csv",
        ("entity_id", "as_of", "component", "amount_usd"),
    ),
    (
        "data_equity_events.csv",
        (
            "event_id",
            "entity_id",
            "event_type",
            "event_date",
            "counterparty_entity_id",
            "currency",
            "amount",
        ),
    ),
    (
        "data_intercompany_balances.csv",
        (
            "as_of",
            "creditor_entity_id",
            "debtor_entity_id",
            "instrument",
            "denomination_currency",
            "amount",
            "maturity_date",
        ),
    ),
    (
        "data_intercompany_transactions.csv",
        (
            "transaction_id",
            "period_start",
            "period_end",
            "seller_entity_id",
            "buyer_entity_id",
            "transaction_type",
            "denomination_currency",
            "amount",
        ),
    ),
    (
        "data_ppe_rollforward_lc.csv",
        (
            "entity_id",
            "period_start",
            "period_end",
            "component",
            "movement",
            "currency",
            "amount_lc",
        ),
    ),
)

BALANCE_SHEET_LINE_ITEMS = (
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

BALANCE_SHEET_ACCOUNTS = (
    "Cash and cash equivalents",
    "Trade receivables",
    "Inventories",
    "Property plant and equipment - gross",
    "Accumulated depreciation",
    "Investment in subsidiaries",
    "Intercompany loan receivable",
    "Trade payables",
    "Income taxes payable",
    "Long-term debt",
    "Intercompany loan payable",
)

OPENING_EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")

CONSOLIDATED_IS_LINE_ITEMS = (
    "Revenue",
    "Cost of goods sold",
    "Selling general and administrative expenses",
    "Depreciation expense",
    "Interest expense",
    "Foreign exchange transaction gain (loss)",
    "Income tax expense",
    "Net income",
)

CONSOLIDATED_BS_LINE_ITEMS = (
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

EQUITY_COMPONENTS = (
    "Share capital",
    "Retained earnings",
    "Accumulated other comprehensive income",
    "Total equity",
)

EQUITY_ROLLFORWARD_LINE_ITEMS = (
    "Opening balance",
    "Net income",
    "Dividends declared",
    "Other comprehensive income",
    "Closing balance",
)

PPE_COMPONENTS = ("Gross cost", "Accumulated depreciation", "Net book value")
PPE_LINE_ITEMS = (
    "Opening balance",
    "Additions",
    "Depreciation",
    "Foreign exchange translation difference",
    "Closing balance",
)


def read_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Read the original source CSV files required by translation and consolidation."""
    missing = [name for name, _ in INPUT_COLUMNS if not (data_dir / name).is_file()]
    if missing:
        names = ", ".join(missing)
        raise FileNotFoundError(f"Missing required input file(s) in '{data_dir}': {names}")

    dtypes = {
        "data_entities.csv": {
            "entity_id": "string",
            "parent_entity_id": "string",
        },
        "data_chart_of_accounts.csv": {"account_id": "string"},
        "data_trial_balances.csv": {
            "entity_id": "string",
            "account_id": "string",
        },
        "data_fx_rates.csv": {"currency": "string", "rate_type": "string"},
        "data_opening_translated_equity.csv": {
            "entity_id": "string",
            "component": "string",
        },
        "data_equity_events.csv": {
            "event_id": "string",
            "entity_id": "string",
            "event_type": "string",
            "counterparty_entity_id": "string",
            "currency": "string",
        },
        "data_intercompany_balances.csv": {
            "creditor_entity_id": "string",
            "debtor_entity_id": "string",
            "instrument": "string",
            "denomination_currency": "string",
        },
        "data_intercompany_transactions.csv": {
            "transaction_id": "string",
            "seller_entity_id": "string",
            "buyer_entity_id": "string",
            "transaction_type": "string",
            "denomination_currency": "string",
        },
        "data_ppe_rollforward_lc.csv": {
            "entity_id": "string",
            "component": "string",
            "movement": "string",
            "currency": "string",
        },
    }

    inputs = {
        name: pd.read_csv(data_dir / name, dtype=dtypes.get(name), encoding="utf-8")
        for name, _ in INPUT_COLUMNS
    }
    for name, required in INPUT_COLUMNS:
        absent = [column for column in required if column not in inputs[name].columns]
        if absent:
            raise ValueError(f"{name} is missing required column(s): {', '.join(absent)}")
    return inputs


def normalize_inputs(inputs: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Normalize source text, dates, and numeric fields without modifying inputs."""
    result = {name: frame.copy() for name, frame in inputs.items()}
    text_columns = {
        "data_entities.csv": (
            "entity_id",
            "functional_currency",
            "parent_entity_id",
        ),
        "data_chart_of_accounts.csv": (
            "account_id",
            "account_name",
            "account_type",
            "statement",
            "is_intercompany",
        ),
        "data_trial_balances.csv": (
            "entity_id",
            "period_end",
            "tb_stage",
            "account_id",
            "currency",
        ),
        "data_fx_rates.csv": (
            "currency",
            "rate_type",
            "rate_date",
            "period_start",
        ),
        "data_opening_translated_equity.csv": (
            "entity_id",
            "as_of",
            "component",
        ),
        "data_equity_events.csv": (
            "event_id",
            "entity_id",
            "event_type",
            "event_date",
            "counterparty_entity_id",
            "currency",
        ),
        "data_intercompany_balances.csv": (
            "as_of",
            "creditor_entity_id",
            "debtor_entity_id",
            "instrument",
            "denomination_currency",
            "maturity_date",
        ),
        "data_intercompany_transactions.csv": (
            "transaction_id",
            "period_start",
            "period_end",
            "seller_entity_id",
            "buyer_entity_id",
            "transaction_type",
            "denomination_currency",
        ),
        "data_ppe_rollforward_lc.csv": (
            "entity_id",
            "period_start",
            "period_end",
            "component",
            "movement",
            "currency",
        ),
    }
    numeric_columns = {
        "data_entities.csv": ("ownership_pct",),
        "data_trial_balances.csv": ("amount_lc",),
        "data_fx_rates.csv": ("usd_per_unit",),
        "data_opening_translated_equity.csv": ("amount_usd",),
        "data_equity_events.csv": ("amount",),
        "data_intercompany_balances.csv": ("amount",),
        "data_intercompany_transactions.csv": ("amount",),
        "data_ppe_rollforward_lc.csv": ("amount_lc",),
    }

    for name, columns in text_columns.items():
        for column in columns:
            result[name][column] = result[name][column].astype("string").str.strip()
    for name, columns in numeric_columns.items():
        for column in columns:
            result[name][column] = pd.to_numeric(result[name][column], errors="raise")

    for name, column in (
        ("data_entities.csv", "parent_entity_id"),
        ("data_equity_events.csv", "counterparty_entity_id"),
    ):
        result[name][column] = result[name][column].replace("", pd.NA)

    uppercase_columns = {
        "data_entities.csv": ("functional_currency",),
        "data_chart_of_accounts.csv": ("account_type", "statement", "is_intercompany"),
        "data_trial_balances.csv": ("currency", "tb_stage"),
        "data_fx_rates.csv": ("currency", "rate_type"),
        "data_opening_translated_equity.csv": ("component",),
        "data_equity_events.csv": ("event_type", "currency"),
        "data_intercompany_balances.csv": (
            "instrument",
            "denomination_currency",
        ),
        "data_intercompany_transactions.csv": (
            "transaction_type",
            "denomination_currency",
        ),
        "data_ppe_rollforward_lc.csv": ("component", "movement", "currency"),
    }
    for name, columns in uppercase_columns.items():
        for column in columns:
            result[name][column] = result[name][column].str.upper()
    return result


def get_parent_entity_id(entities: pd.DataFrame) -> str:
    """Identify the single parent entity from the blank parent_entity_id field."""
    parent_rows = entities.loc[entities["parent_entity_id"].isna()]
    if len(parent_rows) != 1:
        raise ValueError(
            "data_entities.csv must identify exactly one parent with a blank parent_entity_id"
        )
    return str(parent_rows.iloc[0]["entity_id"])


def validate_inputs(inputs: dict[str, pd.DataFrame]) -> None:
    """Validate entity hierarchy, source keys, periods, currencies, and amounts."""
    entities = inputs["data_entities.csv"]
    chart = inputs["data_chart_of_accounts.csv"]
    trial_balances = inputs["data_trial_balances.csv"]
    opening_equity = inputs["data_opening_translated_equity.csv"]
    events = inputs["data_equity_events.csv"]
    ic_balances = inputs["data_intercompany_balances.csv"]
    ic_transactions = inputs["data_intercompany_transactions.csv"]
    ppe = inputs["data_ppe_rollforward_lc.csv"]

    if entities["entity_id"].isna().any() or entities["entity_id"].duplicated().any():
        raise ValueError("data_entities.csv must contain unique, nonblank entity_id values")
    if chart["account_id"].isna().any() or chart["account_id"].duplicated().any():
        raise ValueError("data_chart_of_accounts.csv must contain unique, nonblank account_id values")
    if chart["account_name"].isna().any() or chart["account_name"].duplicated().any():
        raise ValueError("data_chart_of_accounts.csv must contain unique, nonblank account_name values")
    if chart[["account_type", "statement"]].isna().any().any():
        raise ValueError("Chart of accounts contains a blank account_type or statement")

    entity_ids = set(entities["entity_id"].dropna().astype(str))
    parent_id = get_parent_entity_id(entities)
    subsidiaries = entities.loc[entities["entity_id"].ne(parent_id)]
    if subsidiaries["parent_entity_id"].isna().any() or not subsidiaries[
        "parent_entity_id"
    ].eq(parent_id).all():
        raise ValueError("Every subsidiary must identify the group parent as parent_entity_id")
    ownership = pd.to_numeric(subsidiaries["ownership_pct"], errors="raise")
    fully_owned = ownership.map(
        lambda value: np.isclose(value, 100.0, atol=1e-9, rtol=0.0)
        or np.isclose(value, 1.0, atol=1e-9, rtol=0.0)
    )
    if not fully_owned.all():
        raise ValueError("All subsidiaries must be 100% owned for this consolidation program")

    if not set(trial_balances["entity_id"].dropna()).issubset(entity_ids):
        raise ValueError("Trial balances contain an entity_id absent from data_entities.csv")
    if not set(trial_balances["account_id"].dropna()).issubset(
        set(chart["account_id"].dropna())
    ):
        raise ValueError("Trial balances contain an account_id absent from the chart of accounts")

    required_dates = {OPENING_DATE, CLOSING_DATE}
    actual_dates = set(trial_balances["period_end"].dropna())
    if not required_dates.issubset(actual_dates):
        raise ValueError("Trial balances must include both 2024-12-31 and 2025-12-31")
    required_entity_periods = {
        (entity_id, period_end)
        for entity_id in entity_ids
        for period_end in (OPENING_DATE, CLOSING_DATE)
    }
    actual_entity_periods = set(
        trial_balances[["entity_id", "period_end"]].itertuples(index=False, name=None)
    )
    missing_entity_periods = required_entity_periods.difference(actual_entity_periods)
    if missing_entity_periods:
        details = ", ".join(
            f"{entity}/{period}" for entity, period in sorted(missing_entity_periods)
        )
        raise ValueError(f"Trial balances are missing entity/period combinations: {details}")
    if trial_balances["amount_lc"].isna().any():
        raise ValueError("Trial balances contain blank amount_lc values")

    expected_stages = {OPENING_DATE: "POST_CLOSING", CLOSING_DATE: "PRE_CLOSING"}
    for period_end, expected_stage in expected_stages.items():
        stages = set(
            trial_balances.loc[
                trial_balances["period_end"].eq(period_end), "tb_stage"
            ].dropna()
        )
        if stages != {expected_stage}:
            raise ValueError(
                f"Trial balance stage for {period_end} must be {expected_stage}; found {sorted(stages)}"
            )

    functional_currencies = entities.set_index("entity_id")["functional_currency"]
    for entity_id, group in trial_balances.groupby("entity_id", sort=False):
        expected_currency = functional_currencies.loc[entity_id]
        currencies = set(group["currency"].dropna())
        if currencies != {expected_currency}:
            raise ValueError(
                f"Trial balance currency for {entity_id} is {sorted(currencies)}, "
                f"but its functional currency is {expected_currency}"
            )

    required_names = set(BALANCE_SHEET_ACCOUNTS)
    absent_names = required_names.difference(set(chart["account_name"]))
    if absent_names:
        raise ValueError(
            "Chart of accounts is missing required balance-sheet account(s): "
            + ", ".join(sorted(absent_names))
        )
    if not chart["statement"].eq("IS").any():
        raise ValueError("Chart of accounts contains no income-statement accounts (statement='IS')")

    required_is_names = {
        "Revenue - third parties",
        "Revenue - intercompany",
        "Cost of goods sold",
        "Selling general and administrative expenses",
        "Depreciation expense",
        "Interest income - intercompany",
        "Interest expense - external",
        "Interest expense - intercompany",
        "Foreign exchange transaction gain (loss)",
        "Dividend income - intercompany",
        "Income tax expense",
    }
    actual_is_names = set(chart.loc[chart["statement"].eq("IS"), "account_name"])
    if actual_is_names != required_is_names:
        missing_names = required_is_names.difference(actual_is_names)
        extra_names = actual_is_names.difference(required_is_names)
        raise ValueError(
            "Income-statement accounts do not match the consolidation mapping; "
            f"missing={sorted(missing_names)}, extra={sorted(extra_names)}"
        )

    if opening_equity["amount_usd"].isna().any():
        raise ValueError("Opening translated equity contains blank amount_usd values")
    if opening_equity.duplicated(["entity_id", "as_of", "component"]).any():
        raise ValueError("Opening translated equity contains duplicate entity/date/component rows")
    expected_equity_rows = {
        (entity_id, OPENING_DATE, component)
        for entity_id in entity_ids
        for component in OPENING_EQUITY_COMPONENTS
    }
    actual_equity_rows = set(
        opening_equity[["entity_id", "as_of", "component"]].itertuples(
            index=False, name=None
        )
    )
    missing_equity = expected_equity_rows.difference(actual_equity_rows)
    if missing_equity:
        details = ", ".join(
            f"{entity}/{date}/{component}"
            for entity, date, component in sorted(missing_equity)
        )
        raise ValueError(f"Opening translated equity is missing: {details}")

    if not events.empty:
        required_event_values = [
            "event_id",
            "entity_id",
            "event_type",
            "event_date",
            "currency",
            "amount",
        ]
        if events[required_event_values].isna().any().any():
            raise ValueError("Equity events contain a blank required field")
        if events["event_id"].duplicated().any():
            raise ValueError("data_equity_events.csv contains duplicate event_id values")
        if not set(events["entity_id"]).issubset(entity_ids):
            raise ValueError("Equity events contain an entity_id absent from data_entities.csv")
        known_counterparties = set(events["counterparty_entity_id"].dropna())
        if not known_counterparties.issubset(entity_ids):
            raise ValueError("A nonblank equity-event counterparty is not in the group")
        if (events["amount"] < 0).any():
            raise ValueError("Equity event amounts must be positive under the stated convention")
        event_dates = events["event_date"].astype(str)
        if ((event_dates < "2025-01-01") | (event_dates > CLOSING_DATE)).any():
            raise ValueError("data_equity_events.csv contains an event outside calendar 2025")

    if not ic_balances.empty:
        if ic_balances[
            [
                "as_of",
                "creditor_entity_id",
                "debtor_entity_id",
                "instrument",
                "denomination_currency",
                "amount",
            ]
        ].isna().any().any():
            raise ValueError("Intercompany balances contain a blank required field")
        parties = set(ic_balances["creditor_entity_id"]) | set(ic_balances["debtor_entity_id"])
        if not parties.issubset(entity_ids):
            raise ValueError("Intercompany balances contain an entity outside the group")
        if (ic_balances["amount"] < 0).any():
            raise ValueError("Intercompany balance amounts must be positive")
        if not set(ic_balances["as_of"]).issubset(required_dates):
            raise ValueError("Intercompany balances must use the 2024-12-31 or 2025-12-31 dates")

    if not ic_transactions.empty:
        required_transaction_values = [
            "transaction_id",
            "period_start",
            "period_end",
            "seller_entity_id",
            "buyer_entity_id",
            "transaction_type",
            "denomination_currency",
            "amount",
        ]
        if ic_transactions[required_transaction_values].isna().any().any():
            raise ValueError("Intercompany transactions contain a blank required field")
        if ic_transactions["transaction_id"].duplicated().any():
            raise ValueError("data_intercompany_transactions.csv has duplicate transaction_id values")
        parties = set(ic_transactions["seller_entity_id"]) | set(
            ic_transactions["buyer_entity_id"]
        )
        if not parties.issubset(entity_ids):
            raise ValueError("Intercompany transactions contain an entity outside the group")
        if (ic_transactions["amount"] < 0).any():
            raise ValueError("Intercompany transaction amounts must be positive")
        if not ic_transactions["period_start"].eq(AVERAGE_PERIOD_START).all() or not (
            ic_transactions["period_end"].eq(CLOSING_DATE).all()
        ):
            raise ValueError("FY2025 intercompany transactions must cover 2025-01-01 to 2025-12-31")

    if not ppe.empty and ppe["amount_lc"].isna().any():
        raise ValueError("PPE roll-forward contains blank amount_lc values")


def get_fx_rate(
    fx_rates: pd.DataFrame,
    currency: str,
    rate_type: str,
    rate_date: str,
    period_start: str | None = None,
) -> float:
    """Return the unique positive USD-per-unit rate matching the requested FX key."""
    selected = fx_rates.loc[
        fx_rates["currency"].eq(currency.upper())
        & fx_rates["rate_type"].eq(rate_type.upper())
        & fx_rates["rate_date"].eq(rate_date)
    ]
    if period_start is not None:
        selected = selected.loc[selected["period_start"].eq(period_start)]
    if len(selected) != 1:
        key = f"{currency}/{rate_type}/{rate_date}"
        if period_start is not None:
            key += f"/{period_start}"
        raise ValueError(f"Expected one FX rate for {key}; found {len(selected)}")
    rate = float(selected.iloc[0]["usd_per_unit"])
    if not np.isfinite(rate) or rate <= 0:
        raise ValueError(
            f"FX rate must be positive and finite for {currency}/{rate_type}/{rate_date}"
        )
    return rate


def opening_equity_amount(
    opening_equity: pd.DataFrame, entity_id: str, component: str
) -> float:
    """Return one reported 2024 opening-equity component in signed source convention."""
    selected = opening_equity.loc[
        opening_equity["entity_id"].eq(entity_id)
        & opening_equity["as_of"].eq(OPENING_DATE)
        & opening_equity["component"].eq(component)
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one opening equity row for {entity_id}/{component}; found {len(selected)}"
        )
    return float(selected.iloc[0]["amount_usd"])


def classify_equity_event(event_type: str) -> str:
    """Map an equity-event description to DIVIDEND or CAPITAL_CONTRIBUTION."""
    normalized = str(event_type).strip().upper().replace("-", "_").replace(" ", "_")
    if "DIVIDEND" in normalized:
        return "DIVIDEND"
    if "CONTRIBUT" in normalized or normalized in {
        "CAPITAL_INJECTION",
        "SHARE_ISSUANCE",
    }:
        return "CAPITAL_CONTRIBUTION"
    raise ValueError(f"Unsupported equity event_type: {event_type!r}")


def translate_equity_events(
    events: pd.DataFrame, fx_rates: pd.DataFrame, entity_ids: list[str]
) -> dict[str, dict[str, float]]:
    """Translate 2025 dividends and capital contributions at their event-date spot rates."""
    totals = {
        entity_id: {"DIVIDEND": 0.0, "CAPITAL_CONTRIBUTION": 0.0}
        for entity_id in entity_ids
    }
    for event in events.itertuples(index=False):
        event_class = classify_equity_event(event.event_type)
        rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        totals[str(event.entity_id)][event_class] += float(event.amount) * rate
    return totals


def translate_income_statement(
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Translate each 2025 income-statement account at its weighted-average rate."""
    income_accounts = chart.loc[chart["statement"].eq("IS")].copy()
    rows: list[dict[str, object]] = []
    net_income_by_entity: dict[str, float] = {}

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        average_rate = get_fx_rate(
            fx_rates,
            currency,
            "AVERAGE",
            CLOSING_DATE,
            AVERAGE_PERIOD_START,
        )
        entity_tb = trial_balances.loc[
            trial_balances["entity_id"].eq(entity_id)
            & trial_balances["period_end"].eq(CLOSING_DATE)
        ]
        local_by_account = entity_tb.groupby("account_id")["amount_lc"].sum().to_dict()
        entity_total = 0.0

        for account in income_accounts.itertuples(index=False):
            local_amount = float(local_by_account.get(str(account.account_id), 0.0))
            usd_amount = -local_amount * average_rate
            rows.append(
                {
                    "entity_id": entity_id,
                    "line_item": str(account.account_name),
                    "amount_usd": usd_amount,
                }
            )
            entity_total += usd_amount

        rows.append(
            {"entity_id": entity_id, "line_item": "Net income", "amount_usd": entity_total}
        )
        net_income_by_entity[entity_id] = entity_total

    return (
        pd.DataFrame(rows, columns=["entity_id", "line_item", "amount_usd"]),
        net_income_by_entity,
    )


def balance_sheet_account_amount(
    local_by_account: dict[str, float],
    account_id_by_name: dict[str, str],
    account_name: str,
) -> float:
    """Retrieve a local trial-balance amount by the account's chart name."""
    account_id = account_id_by_name[account_name]
    return float(local_by_account.get(account_id, 0.0))


def build_entity_balance_sheets(
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    opening_equity: pd.DataFrame,
    event_totals: dict[str, dict[str, float]],
    net_income_by_entity: dict[str, float],
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Build translated 2024 and 2025 entity balance sheets and close 2025 earnings."""
    account_id_by_name = dict(zip(chart["account_name"], chart["account_id"]))
    rows: list[dict[str, object]] = []
    opening_cta_by_entity: dict[str, float] = {}

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        opening_share_capital = -opening_equity_amount(
            opening_equity, entity_id, "SHARE_CAPITAL"
        )
        opening_retained_earnings = -opening_equity_amount(
            opening_equity, entity_id, "RETAINED_EARNINGS"
        )

        for period_end in (OPENING_DATE, CLOSING_DATE):
            closing_rate = get_fx_rate(fx_rates, currency, "CLOSING", period_end)
            entity_tb = trial_balances.loc[
                trial_balances["entity_id"].eq(entity_id)
                & trial_balances["period_end"].eq(period_end)
            ]
            local_by_account = (
                entity_tb.groupby("account_id")["amount_lc"].sum().to_dict()
            )

            def translated_asset(account_name: str) -> float:
                """Translate an asset or contra-asset amount at the closing rate."""
                return balance_sheet_account_amount(
                    local_by_account, account_id_by_name, account_name
                ) * closing_rate

            def translated_liability(account_name: str) -> float:
                """Present a credit-normal liability as a positive closing balance."""
                return -balance_sheet_account_amount(
                    local_by_account, account_id_by_name, account_name
                ) * closing_rate

            assets = {
                "Cash and cash equivalents": translated_asset("Cash and cash equivalents"),
                "Trade receivables": translated_asset("Trade receivables"),
                "Inventories": translated_asset("Inventories"),
                "Property plant and equipment - net": (
                    translated_asset("Property plant and equipment - gross")
                    + translated_asset("Accumulated depreciation")
                ),
                "Investment in subsidiaries": translated_asset("Investment in subsidiaries"),
                "Intercompany loan receivable": translated_asset("Intercompany loan receivable"),
            }
            total_assets = float(sum(assets.values()))

            liabilities = {
                "Trade payables": translated_liability("Trade payables"),
                "Income taxes payable": translated_liability("Income taxes payable"),
                "Long-term debt": translated_liability("Long-term debt"),
                "Intercompany loan payable": translated_liability("Intercompany loan payable"),
            }
            total_liabilities = float(sum(liabilities.values()))

            if period_end == OPENING_DATE:
                share_capital = opening_share_capital
                retained_earnings = opening_retained_earnings
            else:
                share_capital = (
                    opening_share_capital
                    + event_totals[entity_id]["CAPITAL_CONTRIBUTION"]
                )
                retained_earnings = (
                    opening_retained_earnings
                    + net_income_by_entity[entity_id]
                    - event_totals[entity_id]["DIVIDEND"]
                )

            cta = total_assets - total_liabilities - share_capital - retained_earnings
            if period_end == OPENING_DATE:
                opening_cta_by_entity[entity_id] = cta

            total_equity = share_capital + retained_earnings + cta
            values = {
                **assets,
                "Total assets": total_assets,
                **liabilities,
                "Total liabilities": total_liabilities,
                "Share capital": share_capital,
                "Retained earnings": retained_earnings,
                "Cumulative translation adjustment": cta,
                "Total equity": total_equity,
                "Total liabilities and equity": total_liabilities + total_equity,
            }
            for line_item in BALANCE_SHEET_LINE_ITEMS:
                rows.append(
                    {
                        "entity_id": entity_id,
                        "period_end": period_end,
                        "line_item": line_item,
                        "amount_usd": float(values[line_item]),
                    }
                )

    return (
        pd.DataFrame(
            rows,
            columns=["entity_id", "period_end", "line_item", "amount_usd"],
        ),
        opening_cta_by_entity,
    )


def make_check(
    check_name: str,
    entity_id: str,
    expected: float,
    actual: float,
    tolerance: float,
) -> dict[str, object]:
    """Build a numeric validation result using an absolute tolerance."""
    difference = float(actual - expected)
    status = "PASS" if np.isclose(actual, expected, atol=tolerance, rtol=0.0) else "FAIL"
    return {
        "check": check_name,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": status,
    }


def build_translation_checks(
    trial_balances: pd.DataFrame,
    balance_sheet: pd.DataFrame,
    opening_equity: pd.DataFrame,
    calculated_opening_cta: dict[str, float],
) -> pd.DataFrame:
    """Create the original trial-balance, entity-balance-sheet, and CTA checks."""
    checks: list[dict[str, object]] = []

    for (entity_id, period_end), group in trial_balances.groupby(
        ["entity_id", "period_end"], sort=False
    ):
        actual = float(group["amount_lc"].sum())
        checks.append(
            make_check(
                f"Trial balance sums to zero ({period_end})",
                str(entity_id),
                0.0,
                actual,
                TOLERANCE_LC,
            )
        )

    for (entity_id, period_end), group in balance_sheet.groupby(
        ["entity_id", "period_end"], sort=False
    ):
        amounts = group.set_index("line_item")["amount_usd"]
        actual = float(
            amounts.loc["Total assets"] - amounts.loc["Total liabilities and equity"]
        )
        checks.append(
            make_check(
                f"Translated balance sheet balances ({period_end})",
                str(entity_id),
                0.0,
                actual,
                TOLERANCE_USD,
            )
        )

    for entity_id, calculated_cta in calculated_opening_cta.items():
        reported_source_sign = opening_equity.loc[
            opening_equity["entity_id"].eq(entity_id)
            & opening_equity["as_of"].eq(OPENING_DATE)
            & opening_equity["component"].eq("CTA"),
            "amount_usd",
        ].iloc[0]
        reported_presentation_sign = -float(reported_source_sign)
        checks.append(
            make_check(
                "2024-12-31 CTA agrees to opening translated equity",
                entity_id,
                reported_presentation_sign,
                calculated_cta,
                TOLERANCE_USD,
            )
        )

    return pd.DataFrame(
        checks,
        columns=["check", "entity_id", "expected", "actual", "difference", "status"],
    )


def classify_intercompany_transaction(transaction_type: str) -> str | None:
    """Classify only intercompany goods sales and interest for elimination."""
    normalized = (
        str(transaction_type)
        .strip()
        .upper()
        .replace("-", "_")
        .replace(" ", "_")
    )
    if "SALE" in normalized and "GOOD" in normalized:
        return "SALE_OF_GOODS"
    if "INTEREST" in normalized:
        return "INTEREST"
    return None


def transaction_amount_usd(
    transaction: object, fx_rates: pd.DataFrame
) -> float:
    """Translate an evenly occurring intercompany transaction at its average rate."""
    rate = get_fx_rate(
        fx_rates,
        str(transaction.denomination_currency),
        "AVERAGE",
        str(transaction.period_end),
        str(transaction.period_start),
    )
    return float(transaction.amount) * rate


def add_elimination_row(
    rows: list[dict[str, object]],
    period_end: str,
    elimination: str,
    line_item: str,
    amount_usd: float,
) -> None:
    """Append one signed reporting-line adjustment to the elimination journal."""
    rows.append(
        {
            "period_end": period_end,
            "elimination": elimination,
            "line_item": line_item,
            "amount_usd": float(amount_usd),
        }
    )


def build_eliminations(
    entities: pd.DataFrame,
    entity_balance_sheet: pd.DataFrame,
    fx_rates: pd.DataFrame,
    equity_events: pd.DataFrame,
    ic_balances: pd.DataFrame,
    ic_transactions: pd.DataFrame,
    parent_id: str,
) -> pd.DataFrame:
    """Build paired elimination rows for the five specified intercompany categories."""
    rows: list[dict[str, object]] = []
    entity_ids = set(entities["entity_id"].astype(str))
    subsidiary_ids = set(
        entities.loc[entities["parent_entity_id"].eq(parent_id), "entity_id"].astype(str)
    )

    for period_end in (OPENING_DATE, CLOSING_DATE):
        loan_rows = ic_balances.loc[
            ic_balances["as_of"].eq(period_end)
            & ic_balances["instrument"].astype("string").str.contains("LOAN", na=False)
        ]
        if not loan_rows.empty:
            grouping = [
                "creditor_entity_id",
                "debtor_entity_id",
                "denomination_currency",
            ]
            for keys, group in loan_rows.groupby(grouping, sort=False):
                creditor_id, debtor_id, currency = map(str, keys)
                rate = get_fx_rate(fx_rates, currency, "CLOSING", period_end)
                amount_usd = float(group["amount"].sum()) * rate
                name = f"Intercompany loan: {creditor_id} to {debtor_id} ({currency})"
                add_elimination_row(
                    rows,
                    period_end,
                    name,
                    "Intercompany loan receivable",
                    -amount_usd,
                )
                add_elimination_row(
                    rows,
                    period_end,
                    name,
                    "Intercompany loan payable",
                    -amount_usd,
                )

        parent_investment = get_entity_balance_amount(
            entity_balance_sheet,
            parent_id,
            period_end,
            "Investment in subsidiaries",
        )
        subsidiary_share_capital = float(
            entity_balance_sheet.loc[
                entity_balance_sheet["entity_id"].isin(subsidiary_ids)
                & entity_balance_sheet["period_end"].eq(period_end)
                & entity_balance_sheet["line_item"].eq("Share capital"),
                "amount_usd",
            ].sum()
        )
        investment_elimination = "Investment in subsidiaries"
        add_elimination_row(
            rows,
            period_end,
            investment_elimination,
            "Investment in subsidiaries",
            -parent_investment,
        )
        add_elimination_row(
            rows,
            period_end,
            investment_elimination,
            "Share capital",
            -subsidiary_share_capital,
        )

    for transaction in ic_transactions.itertuples(index=False):
        transaction_class = classify_intercompany_transaction(transaction.transaction_type)
        if transaction_class is None:
            continue
        amount_usd = transaction_amount_usd(transaction, fx_rates)
        transaction_id = str(transaction.transaction_id)
        if transaction_class == "SALE_OF_GOODS":
            elimination_name = f"Intercompany sale of goods: {transaction_id}"
            add_elimination_row(
                rows,
                CLOSING_DATE,
                elimination_name,
                "Revenue - intercompany",
                -amount_usd,
            )
            add_elimination_row(
                rows,
                CLOSING_DATE,
                elimination_name,
                "Cost of goods sold",
                amount_usd,
            )
        elif transaction_class == "INTEREST":
            elimination_name = f"Intercompany interest: {transaction_id}"
            add_elimination_row(
                rows,
                CLOSING_DATE,
                elimination_name,
                "Interest income - intercompany",
                -amount_usd,
            )
            add_elimination_row(
                rows,
                CLOSING_DATE,
                elimination_name,
                "Interest expense - intercompany",
                amount_usd,
            )

    for event in equity_events.itertuples(index=False):
        if classify_equity_event(event.event_type) != "DIVIDEND":
            continue
        counterparty = event.counterparty_entity_id
        if pd.isna(counterparty) or str(counterparty) not in entity_ids:
            continue
        spot_rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        amount_usd = float(event.amount) * spot_rate
        elimination_name = f"Intercompany dividend: {event.event_id}"
        add_elimination_row(
            rows,
            CLOSING_DATE,
            elimination_name,
            "Dividend income - intercompany",
            -amount_usd,
        )
        add_elimination_row(
            rows,
            CLOSING_DATE,
            elimination_name,
            "Dividends declared",
            amount_usd,
        )

    return pd.DataFrame(
        rows,
        columns=["period_end", "elimination", "line_item", "amount_usd"],
    )


def get_entity_balance_amount(
    balance_sheet: pd.DataFrame,
    entity_id: str,
    period_end: str,
    line_item: str,
) -> float:
    """Return one translated balance-sheet amount for an entity and date."""
    selected = balance_sheet.loc[
        balance_sheet["entity_id"].eq(entity_id)
        & balance_sheet["period_end"].eq(period_end)
        & balance_sheet["line_item"].eq(line_item),
        "amount_usd",
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one balance-sheet row for {entity_id}/{period_end}/{line_item}; found {len(selected)}"
        )
    return float(selected.iloc[0])


def sum_entity_balance_line(
    balance_sheet: pd.DataFrame,
    entity_ids: set[str] | list[str],
    period_end: str,
    line_item: str,
) -> float:
    """Sum one translated balance-sheet line for selected entities at a date."""
    selected = balance_sheet.loc[
        balance_sheet["entity_id"].isin(entity_ids)
        & balance_sheet["period_end"].eq(period_end)
        & balance_sheet["line_item"].eq(line_item),
        "amount_usd",
    ]
    return float(selected.sum())


def sum_entity_income_line(
    income_statement: pd.DataFrame,
    entity_ids: set[str] | list[str],
    line_item: str,
) -> float:
    """Sum one translated income-statement line for selected entities."""
    selected = income_statement.loc[
        income_statement["entity_id"].isin(entity_ids)
        & income_statement["line_item"].eq(line_item),
        "amount_usd",
    ]
    return float(selected.sum())


def sum_elimination_line(
    eliminations: pd.DataFrame, period_end: str, line_item: str
) -> float:
    """Sum consolidation adjustments for one reporting line and period."""
    selected = eliminations.loc[
        eliminations["period_end"].eq(period_end)
        & eliminations["line_item"].eq(line_item),
        "amount_usd",
    ]
    return float(selected.sum())


def build_consolidated_income_statement(
    entity_income_statement: pd.DataFrame,
    eliminations: pd.DataFrame,
    entity_ids: list[str],
) -> pd.DataFrame:
    """Aggregate translated entity earnings and apply the specified P&L eliminations."""
    group_ids = set(entity_ids)
    revenue = (
        sum_entity_income_line(entity_income_statement, group_ids, "Revenue - third parties")
        + sum_entity_income_line(entity_income_statement, group_ids, "Revenue - intercompany")
        + sum_elimination_line(eliminations, CLOSING_DATE, "Revenue - intercompany")
    )
    cost_of_goods_sold = (
        sum_entity_income_line(entity_income_statement, group_ids, "Cost of goods sold")
        + sum_elimination_line(eliminations, CLOSING_DATE, "Cost of goods sold")
    )
    selling_general_administrative = sum_entity_income_line(
        entity_income_statement,
        group_ids,
        "Selling general and administrative expenses",
    )
    depreciation = sum_entity_income_line(
        entity_income_statement, group_ids, "Depreciation expense"
    )
    interest_expense = (
        sum_entity_income_line(
            entity_income_statement, group_ids, "Interest expense - external"
        )
        + sum_entity_income_line(
            entity_income_statement, group_ids, "Interest expense - intercompany"
        )
        + sum_elimination_line(
            eliminations, CLOSING_DATE, "Interest expense - intercompany"
        )
    )
    foreign_exchange = sum_entity_income_line(
        entity_income_statement,
        group_ids,
        "Foreign exchange transaction gain (loss)",
    )
    income_tax = sum_entity_income_line(
        entity_income_statement, group_ids, "Income tax expense"
    )

    values = {
        "Revenue": revenue,
        "Cost of goods sold": cost_of_goods_sold,
        "Selling general and administrative expenses": selling_general_administrative,
        "Depreciation expense": depreciation,
        "Interest expense": interest_expense,
        "Foreign exchange transaction gain (loss)": foreign_exchange,
        "Income tax expense": income_tax,
    }
    values["Net income"] = float(sum(values.values()))
    return pd.DataFrame(
        [
            {"line_item": line_item, "amount_usd": float(values[line_item])}
            for line_item in CONSOLIDATED_IS_LINE_ITEMS
        ],
        columns=["line_item", "amount_usd"],
    )


def build_consolidated_balance_sheet(
    entities: pd.DataFrame,
    entity_balance_sheet: pd.DataFrame,
    eliminations: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate entity balances, remove investments and loans, and present group equity."""
    entity_ids = set(entities["entity_id"].astype(str))
    rows: list[dict[str, object]] = []

    for period_end in (OPENING_DATE, CLOSING_DATE):
        assets = {
            "Cash and cash equivalents": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Cash and cash equivalents"
            ),
            "Trade receivables": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Trade receivables"
            ),
            "Inventories": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Inventories"
            ),
            "Property plant and equipment - net": sum_entity_balance_line(
                entity_balance_sheet,
                entity_ids,
                period_end,
                "Property plant and equipment - net",
            ),
        }
        total_assets = float(sum(assets.values()))

        liabilities = {
            "Trade payables": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Trade payables"
            ),
            "Income taxes payable": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Income taxes payable"
            ),
            "Long-term debt": sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Long-term debt"
            ),
        }
        total_liabilities = float(sum(liabilities.values()))

        share_capital = (
            sum_entity_balance_line(
                entity_balance_sheet, entity_ids, period_end, "Share capital"
            )
            + sum_elimination_line(eliminations, period_end, "Share capital")
        )
        retained_earnings = sum_entity_balance_line(
            entity_balance_sheet, entity_ids, period_end, "Retained earnings"
        )
        accumulated_oci = sum_entity_balance_line(
            entity_balance_sheet,
            entity_ids,
            period_end,
            "Cumulative translation adjustment",
        )
        total_equity = share_capital + retained_earnings + accumulated_oci
        values = {
            **assets,
            "Total assets": total_assets,
            **liabilities,
            "Total liabilities": total_liabilities,
            "Share capital": share_capital,
            "Retained earnings": retained_earnings,
            "Accumulated other comprehensive income": accumulated_oci,
            "Total equity": total_equity,
            "Total liabilities and equity": total_liabilities + total_equity,
        }

        for line_item in CONSOLIDATED_BS_LINE_ITEMS:
            rows.append(
                {
                    "period_end": period_end,
                    "line_item": line_item,
                    "amount_usd": float(values[line_item]),
                }
            )

    return pd.DataFrame(
        rows,
        columns=["period_end", "line_item", "amount_usd"],
    )


def get_external_dividends_usd(
    equity_events: pd.DataFrame, fx_rates: pd.DataFrame, entity_ids: set[str]
) -> float:
    """Translate dividends paid to counterparties outside the consolidated group."""
    total = 0.0
    for event in equity_events.itertuples(index=False):
        if classify_equity_event(event.event_type) != "DIVIDEND":
            continue
        counterparty = event.counterparty_entity_id
        is_internal = pd.notna(counterparty) and str(counterparty) in entity_ids
        if is_internal:
            continue
        rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        total += float(event.amount) * rate
    return total


def get_external_parent_contributions_usd(
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    parent_id: str,
    entity_ids: set[str],
) -> float:
    """Translate external capital contributions received by the parent entity."""
    total = 0.0
    for event in equity_events.itertuples(index=False):
        if str(event.entity_id) != parent_id:
            continue
        if classify_equity_event(event.event_type) != "CAPITAL_CONTRIBUTION":
            continue
        counterparty = event.counterparty_entity_id
        is_internal = pd.notna(counterparty) and str(counterparty) in entity_ids
        if is_internal:
            continue
        rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        total += float(event.amount) * rate
    return total


def get_consolidated_balance_amount(
    consolidated_balance_sheet: pd.DataFrame, period_end: str, line_item: str
) -> float:
    """Return one balance-sheet amount from the consolidated statement."""
    selected = consolidated_balance_sheet.loc[
        consolidated_balance_sheet["period_end"].eq(period_end)
        & consolidated_balance_sheet["line_item"].eq(line_item),
        "amount_usd",
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one consolidated balance row for {period_end}/{line_item}; found {len(selected)}"
        )
    return float(selected.iloc[0])


def get_consolidated_income_amount(
    consolidated_income_statement: pd.DataFrame, line_item: str
) -> float:
    """Return one amount from the consolidated income statement."""
    selected = consolidated_income_statement.loc[
        consolidated_income_statement["line_item"].eq(line_item), "amount_usd"
    ]
    if len(selected) != 1:
        raise ValueError(f"Expected one consolidated income row for {line_item}; found {len(selected)}")
    return float(selected.iloc[0])


def build_equity_rollforward(
    consolidated_balance_sheet: pd.DataFrame,
    consolidated_income_statement: pd.DataFrame,
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    entities: pd.DataFrame,
) -> pd.DataFrame:
    """Build group equity movements, excluding dividends paid within the group."""
    entity_ids = set(entities["entity_id"].astype(str))
    opening_share_capital = get_consolidated_balance_amount(
        consolidated_balance_sheet, OPENING_DATE, "Share capital"
    )
    closing_share_capital = get_consolidated_balance_amount(
        consolidated_balance_sheet, CLOSING_DATE, "Share capital"
    )
    opening_retained_earnings = get_consolidated_balance_amount(
        consolidated_balance_sheet, OPENING_DATE, "Retained earnings"
    )
    closing_retained_earnings = get_consolidated_balance_amount(
        consolidated_balance_sheet, CLOSING_DATE, "Retained earnings"
    )
    opening_aoci = get_consolidated_balance_amount(
        consolidated_balance_sheet,
        OPENING_DATE,
        "Accumulated other comprehensive income",
    )
    closing_aoci = get_consolidated_balance_amount(
        consolidated_balance_sheet,
        CLOSING_DATE,
        "Accumulated other comprehensive income",
    )
    opening_total_equity = get_consolidated_balance_amount(
        consolidated_balance_sheet, OPENING_DATE, "Total equity"
    )
    closing_total_equity = get_consolidated_balance_amount(
        consolidated_balance_sheet, CLOSING_DATE, "Total equity"
    )
    net_income = get_consolidated_income_amount(
        consolidated_income_statement, "Net income"
    )
    external_dividends = get_external_dividends_usd(
        equity_events, fx_rates, entity_ids
    )
    other_comprehensive_income = closing_aoci - opening_aoci

    balances = {
        "Share capital": {
            "Opening balance": opening_share_capital,
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": 0.0,
            "Closing balance": closing_share_capital,
        },
        "Retained earnings": {
            "Opening balance": opening_retained_earnings,
            "Net income": net_income,
            "Dividends declared": -external_dividends,
            "Other comprehensive income": 0.0,
            "Closing balance": closing_retained_earnings,
        },
        "Accumulated other comprehensive income": {
            "Opening balance": opening_aoci,
            "Net income": 0.0,
            "Dividends declared": 0.0,
            "Other comprehensive income": other_comprehensive_income,
            "Closing balance": closing_aoci,
        },
        "Total equity": {
            "Opening balance": opening_total_equity,
            "Net income": net_income,
            "Dividends declared": -external_dividends,
            "Other comprehensive income": other_comprehensive_income,
            "Closing balance": closing_total_equity,
        },
    }

    rows: list[dict[str, object]] = []
    for component in EQUITY_COMPONENTS:
        for line_item in EQUITY_ROLLFORWARD_LINE_ITEMS:
            rows.append(
                {
                    "component": component,
                    "line_item": line_item,
                    "amount_usd": float(balances[component][line_item]),
                }
            )
    return pd.DataFrame(
        rows,
        columns=["component", "line_item", "amount_usd"],
    )


def elimination_journal_amount(
    line_item: str, amount_usd: float, chart: pd.DataFrame
) -> float:
    """Convert a presentation adjustment into debit-positive journal convention."""
    account = chart.loc[chart["account_name"].eq(line_item)]
    if len(account) != 1:
        raise ValueError(f"Elimination references unknown or ambiguous account: {line_item}")
    if account.iloc[0]["statement"] == "BS" and account.iloc[0]["account_type"] == "ASSET":
        return float(amount_usd)
    return -float(amount_usd)


def build_consolidation_checks(
    translation_checks: pd.DataFrame,
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    entity_balance_sheet: pd.DataFrame,
    entity_income_statement: pd.DataFrame,
    consolidated_balance_sheet: pd.DataFrame,
    consolidated_income_statement: pd.DataFrame,
    eliminations: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    ic_balances: pd.DataFrame,
    ic_transactions: pd.DataFrame,
    parent_id: str,
) -> pd.DataFrame:
    """Combine translation checks with elimination, consolidation, and equity tie-outs."""
    checks = translation_checks.to_dict(orient="records")
    entity_ids = set(entities["entity_id"].astype(str))
    subsidiaries = set(
        entities.loc[entities["parent_entity_id"].eq(parent_id), "entity_id"].astype(str)
    )

    if not eliminations.empty:
        for (period_end, elimination), group in eliminations.groupby(
            ["period_end", "elimination"], sort=False
        ):
            journal_net = sum(
                elimination_journal_amount(row.line_item, row.amount_usd, chart)
                for row in group.itertuples(index=False)
            )
            checks.append(
                make_check(
                    f"Elimination entry nets to zero: {elimination} ({period_end})",
                    "GROUP",
                    0.0,
                    journal_net,
                    TOLERANCE_USD,
                )
            )

    for period_end in (OPENING_DATE, CLOSING_DATE):
        assets = get_consolidated_balance_amount(
            consolidated_balance_sheet, period_end, "Total assets"
        )
        liabilities_and_equity = get_consolidated_balance_amount(
            consolidated_balance_sheet, period_end, "Total liabilities and equity"
        )
        checks.append(
            make_check(
                f"Consolidated balance sheet balances ({period_end})",
                "GROUP",
                0.0,
                assets - liabilities_and_equity,
                TOLERANCE_USD,
            )
        )

    equity_to_bs = {
        "Share capital": "Share capital",
        "Retained earnings": "Retained earnings",
        "Accumulated other comprehensive income": "Accumulated other comprehensive income",
        "Total equity": "Total equity",
    }
    for component, bs_line in equity_to_bs.items():
        rollforward_close = float(
            equity_rollforward.loc[
                equity_rollforward["component"].eq(component)
                & equity_rollforward["line_item"].eq("Closing balance"),
                "amount_usd",
            ].iloc[0]
        )
        balance_sheet_close = get_consolidated_balance_amount(
            consolidated_balance_sheet, CLOSING_DATE, bs_line
        )
        checks.append(
            make_check(
                f"Equity roll-forward closing balance agrees to balance sheet ({component})",
                "GROUP",
                balance_sheet_close,
                rollforward_close,
                TOLERANCE_USD,
            )
        )

    for component in EQUITY_COMPONENTS:
        component_rows = equity_rollforward.loc[
            equity_rollforward["component"].eq(component)
        ].set_index("line_item")["amount_usd"]
        movement_total = float(
            component_rows.loc[
                [
                    "Opening balance",
                    "Net income",
                    "Dividends declared",
                    "Other comprehensive income",
                ]
            ].sum()
        )
        closing_amount = float(component_rows.loc["Closing balance"])
        checks.append(
            make_check(
                f"Equity roll-forward movements reconcile ({component})",
                "GROUP",
                movement_total,
                closing_amount,
                TOLERANCE_USD,
            )
        )

    for period_end in (OPENING_DATE, CLOSING_DATE):
        loan_rows = ic_balances.loc[
            ic_balances["as_of"].eq(period_end)
            & ic_balances["instrument"].astype("string").str.contains("LOAN", na=False)
        ]
        if not loan_rows.empty:
            expected_by_creditor: dict[str, float] = {}
            expected_by_debtor: dict[str, float] = {}
            for loan in loan_rows.itertuples(index=False):
                rate = get_fx_rate(
                    fx_rates,
                    str(loan.denomination_currency),
                    "CLOSING",
                    period_end,
                )
                amount_usd = float(loan.amount) * rate
                creditor = str(loan.creditor_entity_id)
                debtor = str(loan.debtor_entity_id)
                expected_by_creditor[creditor] = expected_by_creditor.get(creditor, 0.0) + amount_usd
                expected_by_debtor[debtor] = expected_by_debtor.get(debtor, 0.0) + amount_usd
            for creditor, expected in expected_by_creditor.items():
                actual = get_entity_balance_amount(
                    entity_balance_sheet,
                    creditor,
                    period_end,
                    "Intercompany loan receivable",
                )
                checks.append(
                    make_check(
                        f"Intercompany loan schedule agrees to receivable ({period_end})",
                        creditor,
                        expected,
                        actual,
                        TOLERANCE_USD,
                    )
                )
            for debtor, expected in expected_by_debtor.items():
                actual = get_entity_balance_amount(
                    entity_balance_sheet,
                    debtor,
                    period_end,
                    "Intercompany loan payable",
                )
                checks.append(
                    make_check(
                        f"Intercompany loan schedule agrees to payable ({period_end})",
                        debtor,
                        expected,
                        actual,
                        TOLERANCE_USD,
                    )
                )

    for period_end in (OPENING_DATE, CLOSING_DATE):
        expected_share_capital = sum_entity_balance_line(
            entity_balance_sheet,
            subsidiaries,
            period_end,
            "Share capital",
        )
        actual_investment = get_entity_balance_amount(
            entity_balance_sheet,
            parent_id,
            period_end,
            "Investment in subsidiaries",
        )
        checks.append(
            make_check(
                f"Parent investment agrees to subsidiary historical share capital ({period_end})",
                parent_id,
                expected_share_capital,
                actual_investment,
                TOLERANCE_USD,
            )
        )

    transaction_totals: dict[tuple[str, str], float] = {}
    interest_expense_totals: dict[str, float] = {}
    for transaction in ic_transactions.itertuples(index=False):
        transaction_class = classify_intercompany_transaction(transaction.transaction_type)
        if transaction_class is None:
            continue
        amount_usd = transaction_amount_usd(transaction, fx_rates)
        seller = str(transaction.seller_entity_id)
        buyer = str(transaction.buyer_entity_id)
        if transaction_class == "SALE_OF_GOODS":
            key = (seller, "Revenue - intercompany")
            transaction_totals[key] = transaction_totals.get(key, 0.0) + amount_usd
        elif transaction_class == "INTEREST":
            key = (seller, "Interest income - intercompany")
            transaction_totals[key] = transaction_totals.get(key, 0.0) + amount_usd
            interest_expense_totals[buyer] = interest_expense_totals.get(buyer, 0.0) - amount_usd

    for (entity_id, line_item), expected in transaction_totals.items():
        actual = sum_entity_income_line(
            entity_income_statement, {entity_id}, line_item
        )
        checks.append(
            make_check(
                f"Intercompany transaction schedule agrees to seller income ({line_item})",
                entity_id,
                expected,
                actual,
                TOLERANCE_USD,
            )
        )
    for entity_id, expected in interest_expense_totals.items():
        actual = sum_entity_income_line(
            entity_income_statement,
            {entity_id},
            "Interest expense - intercompany",
        )
        checks.append(
            make_check(
                "Intercompany interest schedule agrees to buyer expense",
                entity_id,
                expected,
                actual,
                TOLERANCE_USD,
            )
        )

    expected_dividends_by_recipient: dict[str, float] = {}
    for event in equity_events.itertuples(index=False):
        if classify_equity_event(event.event_type) != "DIVIDEND":
            continue
        counterparty = event.counterparty_entity_id
        if pd.isna(counterparty) or str(counterparty) not in entity_ids:
            continue
        recipient = str(counterparty)
        rate = get_fx_rate(
            fx_rates,
            str(event.currency),
            "SPOT",
            str(event.event_date),
        )
        expected_dividends_by_recipient[recipient] = (
            expected_dividends_by_recipient.get(recipient, 0.0)
            + float(event.amount) * rate
        )
    for recipient in sorted(set(expected_dividends_by_recipient) | entity_ids):
        expected = expected_dividends_by_recipient.get(recipient, 0.0)
        actual = sum_entity_income_line(
            entity_income_statement,
            {recipient},
            "Dividend income - intercompany",
        )
        if abs(expected) > TOLERANCE_USD or abs(actual) > TOLERANCE_USD:
            checks.append(
                make_check(
                    "Intercompany dividend events agree to recipient dividend income",
                    recipient,
                    expected,
                    actual,
                    TOLERANCE_USD,
                )
            )

    total_entity_net_income = sum_entity_income_line(
        entity_income_statement, entity_ids, "Net income"
    )
    total_is_eliminations = 0.0
    for elimination in eliminations.itertuples(index=False):
        account = chart.loc[chart["account_name"].eq(elimination.line_item)]
        if len(account) == 1 and account.iloc[0]["statement"] == "IS":
            total_is_eliminations += float(elimination.amount_usd)
    expected_group_net_income = total_entity_net_income + total_is_eliminations
    actual_group_net_income = get_consolidated_income_amount(
        consolidated_income_statement, "Net income"
    )
    checks.append(
        make_check(
            "Consolidated net income agrees to translated entities plus P&L eliminations",
            "GROUP",
            expected_group_net_income,
            actual_group_net_income,
            TOLERANCE_USD,
        )
    )

    external_parent_contributions = get_external_parent_contributions_usd(
        equity_events, fx_rates, parent_id, entity_ids
    )
    checks.append(
        make_check(
            "External parent capital contributions are zero under the specified roll-forward rows",
            parent_id,
            0.0,
            external_parent_contributions,
            TOLERANCE_USD,
        )
    )

    return pd.DataFrame(
        checks,
        columns=["check", "entity_id", "expected", "actual", "difference", "status"],
    )



def get_local_trial_balance_amount(
    trial_balances: pd.DataFrame,
    entity_id: str,
    period_end: str,
    account_id: str,
) -> float:
    """Return a signed local-currency balance for an entity, date, and account."""
    selected = trial_balances.loc[
        trial_balances["entity_id"].eq(entity_id)
        & trial_balances["period_end"].eq(period_end)
        & trial_balances["account_id"].eq(account_id),
        "amount_lc",
    ]
    return float(selected.sum())


def get_ppe_local_amount(
    ppe: pd.DataFrame,
    entity_id: str,
    component: str,
    movement: str,
    required: bool = False,
) -> float:
    """Return one PPE subledger movement in local currency, defaulting optional movements to zero."""
    selected = ppe.loc[
        ppe["entity_id"].eq(entity_id)
        & ppe["component"].eq(component)
        & ppe["movement"].eq(movement),
        "amount_lc",
    ]
    if len(selected) > 1:
        raise ValueError(
            f"Duplicate PPE movement for {entity_id}/{component}/{movement}"
        )
    if selected.empty:
        if required:
            raise ValueError(
                f"Missing PPE movement for {entity_id}/{component}/{movement}"
            )
        return 0.0
    return float(selected.iloc[0])


def validate_ppe_source(
    entities: pd.DataFrame,
    trial_balances: pd.DataFrame,
    ppe: pd.DataFrame,
) -> None:
    """Validate PPE roll-forward periods, currencies, movements, and trial-balance control amounts."""
    if ppe.empty:
        raise ValueError("data_ppe_rollforward_lc.csv contains no rows")
    if not ppe["entity_id"].isin(entities["entity_id"]).all():
        raise ValueError("PPE roll-forward contains an entity absent from data_entities.csv")
    if not ppe["period_start"].eq(AVERAGE_PERIOD_START).all() or not ppe[
        "period_end"
    ].eq(CLOSING_DATE).all():
        raise ValueError("PPE roll-forward must cover 2025-01-01 to 2025-12-31")

    currencies = entities.set_index("entity_id")["functional_currency"].to_dict()
    for entity_id in entities["entity_id"].astype(str):
        entity_rows = ppe.loc[ppe["entity_id"].eq(entity_id)]
        if entity_rows.empty:
            raise ValueError(f"PPE roll-forward is missing entity {entity_id}")
        if set(entity_rows["currency"].dropna()) != {str(currencies[entity_id])}:
            raise ValueError(f"PPE currency does not match functional currency for {entity_id}")

        for component, required_movements in {
            "GROSS": ("OPENING", "ADDITIONS", "CLOSING"),
            "ACCUMULATED_DEPRECIATION": ("OPENING", "DEPRECIATION", "CLOSING"),
        }.items():
            for movement in required_movements:
                get_ppe_local_amount(
                    ppe, entity_id, component, movement, required=True
                )
            opening = get_ppe_local_amount(ppe, entity_id, component, "OPENING")
            additions = get_ppe_local_amount(ppe, entity_id, component, "ADDITIONS")
            depreciation = get_ppe_local_amount(ppe, entity_id, component, "DEPRECIATION")
            disposals = get_ppe_local_amount(ppe, entity_id, component, "DISPOSALS")
            closing = get_ppe_local_amount(ppe, entity_id, component, "CLOSING")
            if not np.isclose(
                opening + additions + depreciation + disposals,
                closing,
                atol=TOLERANCE_LC,
                rtol=0.0,
            ):
                raise ValueError(
                    f"PPE local roll-forward does not reconcile for {entity_id}/{component}"
                )
            if not np.isclose(disposals, 0.0, atol=TOLERANCE_LC, rtol=0.0):
                raise ValueError(
                    f"Nonzero PPE disposals found for {entity_id}/{component}; this model assumes no disposals"
                )



def build_ppe_rollforward_usd(
    entities: pd.DataFrame,
    fx_rates: pd.DataFrame,
    ppe: pd.DataFrame,
) -> pd.DataFrame:
    """Translate entity PPE movements and derive annual FX movements and group totals."""
    rows: list[dict[str, object]] = []
    entity_values: dict[str, dict[str, dict[str, float]]] = {}

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        opening_rate = get_fx_rate(fx_rates, currency, "CLOSING", OPENING_DATE)
        closing_rate = get_fx_rate(fx_rates, currency, "CLOSING", CLOSING_DATE)
        average_rate = get_fx_rate(
            fx_rates, currency, "AVERAGE", CLOSING_DATE, AVERAGE_PERIOD_START
        )

        translated: dict[str, dict[str, float]] = {}
        for component_key, component_label in (
            ("GROSS", "Gross cost"),
            ("ACCUMULATED_DEPRECIATION", "Accumulated depreciation"),
        ):
            opening_lc = get_ppe_local_amount(
                ppe, entity_id, component_key, "OPENING", required=True
            )
            additions_lc = get_ppe_local_amount(ppe, entity_id, component_key, "ADDITIONS")
            depreciation_lc = get_ppe_local_amount(
                ppe, entity_id, component_key, "DEPRECIATION"
            )
            closing_lc = get_ppe_local_amount(
                ppe, entity_id, component_key, "CLOSING", required=True
            )

            opening_usd = opening_lc * opening_rate
            additions_usd = additions_lc * average_rate
            depreciation_usd = depreciation_lc * average_rate
            closing_usd = closing_lc * closing_rate
            fx_difference = closing_usd - opening_usd - additions_usd - depreciation_usd
            translated[component_label] = {
                "Opening balance": opening_usd,
                "Additions": additions_usd,
                "Depreciation": depreciation_usd,
                "Foreign exchange translation difference": fx_difference,
                "Closing balance": closing_usd,
            }

        translated["Gross cost"]["Depreciation"] = 0.0
        translated["Accumulated depreciation"]["Additions"] = 0.0
        net_book_values = {
            line_item: translated["Gross cost"][line_item]
            + translated["Accumulated depreciation"][line_item]
            for line_item in PPE_LINE_ITEMS
        }
        translated["Net book value"] = net_book_values
        entity_values[entity_id] = translated

    entity_order = entities["entity_id"].astype(str).tolist()
    for entity_id in entity_order:
        for component in PPE_COMPONENTS:
            for line_item in PPE_LINE_ITEMS:
                rows.append(
                    {
                        "entity_id": entity_id,
                        "component": component,
                        "line_item": line_item,
                        "amount_usd": float(entity_values[entity_id][component][line_item]),
                    }
                )

    group_values = {
        component: {
            line_item: float(
                sum(entity_values[entity_id][component][line_item] for entity_id in entity_order)
            )
            for line_item in PPE_LINE_ITEMS
        }
        for component in PPE_COMPONENTS
    }
    for component in PPE_COMPONENTS:
        for line_item in PPE_LINE_ITEMS:
            rows.append(
                {
                    "entity_id": "GROUP",
                    "component": component,
                    "line_item": line_item,
                    "amount_usd": group_values[component][line_item],
                }
            )

    return pd.DataFrame(
        rows,
        columns=["entity_id", "component", "line_item", "amount_usd"],
    )


def get_ppe_rollforward_amount(
    ppe_rollforward: pd.DataFrame,
    entity_id: str,
    component: str,
    line_item: str,
) -> float:
    """Return one translated PPE roll-forward amount."""
    selected = ppe_rollforward.loc[
        ppe_rollforward["entity_id"].eq(entity_id)
        & ppe_rollforward["component"].eq(component)
        & ppe_rollforward["line_item"].eq(line_item),
        "amount_usd",
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one PPE roll-forward row for {entity_id}/{component}/{line_item}; found {len(selected)}"
        )
    return float(selected.iloc[0])


def get_external_equity_event_usd(
    equity_events: pd.DataFrame,
    fx_rates: pd.DataFrame,
    entities: pd.DataFrame,
    event_class: str,
) -> float:
    """Translate equity cash flows with counterparties outside the consolidated group."""
    entity_ids = set(entities["entity_id"].astype(str))
    total = 0.0
    for event in equity_events.itertuples(index=False):
        if classify_equity_event(event.event_type) != event_class:
            continue
        counterparty = event.counterparty_entity_id
        is_internal = pd.notna(counterparty) and str(counterparty) in entity_ids
        if is_internal:
            continue
        spot_rate = get_fx_rate(
            fx_rates, str(event.currency), "SPOT", str(event.event_date)
        )
        total += float(event.amount) * spot_rate
    return total


def build_consolidated_cash_flow(
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    fx_rates: pd.DataFrame,
    equity_events: pd.DataFrame,
    ppe_rollforward: pd.DataFrame,
    consolidated_income_statement: pd.DataFrame,
    consolidated_balance_sheet: pd.DataFrame,
) -> pd.DataFrame:
    """Build the 2025 indirect-method cash-flow statement and its FX reconciliation."""
    account_id_by_name = dict(zip(chart["account_name"], chart["account_id"]))
    working_capital_items = (
        ("Trade receivables", "Changes in trade receivables"),
        ("Inventories", "Changes in inventories"),
        ("Trade payables", "Changes in trade payables"),
        ("Income taxes payable", "Changes in income taxes payable"),
    )
    working_capital_cash_flows = {line_item: 0.0 for _, line_item in working_capital_items}
    net_debt_cash_flow = 0.0

    for entity in entities.itertuples(index=False):
        entity_id = str(entity.entity_id)
        currency = str(entity.functional_currency).upper()
        average_rate = get_fx_rate(
            fx_rates, currency, "AVERAGE", CLOSING_DATE, AVERAGE_PERIOD_START
        )
        # The supplied convention says operating cash flows occur evenly; use the FY2025 average rate.
        for account_name, line_item in working_capital_items:
            account_id = str(account_id_by_name[account_name])
            opening_lc = get_local_trial_balance_amount(
                trial_balances, entity_id, OPENING_DATE, account_id
            )
            closing_lc = get_local_trial_balance_amount(
                trial_balances, entity_id, CLOSING_DATE, account_id
            )
            # Trial-balance credits are negative; negating the signed change gives the cash effect.
            working_capital_cash_flows[line_item] += -(closing_lc - opening_lc) * average_rate

        # Only opening and closing debt balances are supplied, so this is the net cash movement.
        debt_account_id = str(account_id_by_name["Long-term debt"])
        opening_debt_lc = get_local_trial_balance_amount(
            trial_balances, entity_id, OPENING_DATE, debt_account_id
        )
        closing_debt_lc = get_local_trial_balance_amount(
            trial_balances, entity_id, CLOSING_DATE, debt_account_id
        )
        net_debt_cash_flow += -(closing_debt_lc - opening_debt_lc) * average_rate

    net_income = get_consolidated_income_amount(
        consolidated_income_statement, "Net income"
    )
    depreciation_addback = -get_consolidated_income_amount(
        consolidated_income_statement, "Depreciation expense"
    )
    # BR01's USD loan principal was not repaid; its remeasurement result is noncash in 2025.
    noncash_fx_adjustment = -get_consolidated_income_amount(
        consolidated_income_statement, "Foreign exchange transaction gain (loss)"
    )
    operating_items = {
        "Net income": net_income,
        "Depreciation expense": depreciation_addback,
        "Noncash foreign currency transaction loss (gain)": noncash_fx_adjustment,
        **working_capital_cash_flows,
    }
    net_operating_cash = float(sum(operating_items.values()))

    capital_expenditures = -get_ppe_rollforward_amount(
        ppe_rollforward, "GROUP", "Gross cost", "Additions"
    )
    net_investing_cash = capital_expenditures

    external_dividends = get_external_equity_event_usd(
        equity_events, fx_rates, entities, "DIVIDEND"
    )
    external_contributions = get_external_equity_event_usd(
        equity_events, fx_rates, entities, "CAPITAL_CONTRIBUTION"
    )
    financing_items = {
        "Dividends paid to shareholders": -external_dividends,
        "Capital contributions from shareholders": external_contributions,
        "Net proceeds from (repayments of) long-term debt": net_debt_cash_flow,
    }
    net_financing_cash = float(sum(financing_items.values()))

    beginning_cash = get_consolidated_balance_amount(
        consolidated_balance_sheet, OPENING_DATE, "Cash and cash equivalents"
    )
    ending_cash = get_consolidated_balance_amount(
        consolidated_balance_sheet, CLOSING_DATE, "Cash and cash equivalents"
    )
    net_change_cash = ending_cash - beginning_cash
    exchange_rate_effect = net_change_cash - (
        net_operating_cash + net_investing_cash + net_financing_cash
    )

    rows: list[dict[str, object]] = []
    for line_item, amount in operating_items.items():
        rows.append({"section": "Operating", "line_item": line_item, "amount_usd": float(amount)})
    rows.append(
        {
            "section": "Operating",
            "line_item": "Net cash from operating activities",
            "amount_usd": net_operating_cash,
        }
    )
    rows.extend(
        [
            {"section": "Investing", "line_item": "Capital expenditures", "amount_usd": capital_expenditures},
            {"section": "Investing", "line_item": "Net cash used in investing activities", "amount_usd": net_investing_cash},
        ]
    )
    for name, amount in financing_items.items():
        rows.append(
            {"section": "Financing", "line_item": name, "amount_usd": float(amount)}
        )
    rows.extend(
        [
            {
                "section": "Financing",
                "line_item": "Net cash from financing activities",
                "amount_usd": net_financing_cash,
            },
            {
                "section": "Reconciliation",
                "line_item": "Effect of exchange rate changes on cash and cash equivalents",
                "amount_usd": exchange_rate_effect,
            },
            {
                "section": "Reconciliation",
                "line_item": "Net change in cash and cash equivalents",
                "amount_usd": net_change_cash,
            },
            {
                "section": "Reconciliation",
                "line_item": "Cash and cash equivalents at beginning of year",
                "amount_usd": beginning_cash,
            },
            {
                "section": "Reconciliation",
                "line_item": "Cash and cash equivalents at end of year",
                "amount_usd": ending_cash,
            },
        ]
    )
    return pd.DataFrame(rows, columns=["section", "line_item", "amount_usd"])


def get_cash_flow_amount(
    cash_flow: pd.DataFrame,
    section: str,
    line_item: str,
) -> float:
    """Return one amount from the consolidated cash-flow statement."""
    selected = cash_flow.loc[
        cash_flow["section"].eq(section) & cash_flow["line_item"].eq(line_item),
        "amount_usd",
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one cash-flow row for {section}/{line_item}; found {len(selected)}"
        )
    return float(selected.iloc[0])


def build_turn3_checks(
    prior_checks: pd.DataFrame,
    entities: pd.DataFrame,
    chart: pd.DataFrame,
    trial_balances: pd.DataFrame,
    ppe_source: pd.DataFrame,
    ppe_rollforward: pd.DataFrame,
    entity_balance_sheet: pd.DataFrame,
    consolidated_balance_sheet: pd.DataFrame,
    consolidated_income_statement: pd.DataFrame,
    cash_flow: pd.DataFrame,
) -> pd.DataFrame:
    """Append cash-flow and PPE reconciliation checks to all prior validations."""
    checks = prior_checks.to_dict(orient="records")
    account_id_by_name = dict(zip(chart["account_name"], chart["account_id"]))

    beginning_cash = get_cash_flow_amount(
        cash_flow, "Reconciliation", "Cash and cash equivalents at beginning of year"
    )
    ending_cash = get_cash_flow_amount(
        cash_flow, "Reconciliation", "Cash and cash equivalents at end of year"
    )
    net_change_cash = get_cash_flow_amount(
        cash_flow, "Reconciliation", "Net change in cash and cash equivalents"
    )
    checks.append(
        make_check(
            "Cash-flow beginning cash agrees to opening consolidated balance sheet",
            "GROUP",
            get_consolidated_balance_amount(
                consolidated_balance_sheet, OPENING_DATE, "Cash and cash equivalents"
            ),
            beginning_cash,
            TOLERANCE_USD,
        )
    )
    checks.append(
        make_check(
            "Beginning cash plus net change equals ending cash",
            "GROUP",
            ending_cash,
            beginning_cash + net_change_cash,
            TOLERANCE_USD,
        )
    )
    checks.append(
        make_check(
            "Cash-flow ending cash agrees to consolidated balance sheet",
            "GROUP",
            get_consolidated_balance_amount(
                consolidated_balance_sheet, CLOSING_DATE, "Cash and cash equivalents"
            ),
            ending_cash,
            TOLERANCE_USD,
        )
    )
    operating = get_cash_flow_amount(
        cash_flow, "Operating", "Net cash from operating activities"
    )
    investing = get_cash_flow_amount(
        cash_flow, "Investing", "Net cash used in investing activities"
    )
    financing = get_cash_flow_amount(
        cash_flow, "Financing", "Net cash from financing activities"
    )
    exchange_effect = get_cash_flow_amount(
        cash_flow,
        "Reconciliation",
        "Effect of exchange rate changes on cash and cash equivalents",
    )
    checks.append(
        make_check(
            "Operating, investing, financing and FX effect reconcile to net change in cash",
            "GROUP",
            net_change_cash,
            operating + investing + financing + exchange_effect,
            TOLERANCE_USD,
        )
    )

    entity_ids = entities["entity_id"].astype(str).tolist()
    ppe_entities = entity_ids + ["GROUP"]
    for entity_id in ppe_entities:
        for period_end, movement in (
            (OPENING_DATE, "Opening balance"),
            (CLOSING_DATE, "Closing balance"),
        ):
            schedule_amount = get_ppe_rollforward_amount(
                ppe_rollforward, entity_id, "Net book value", movement
            )
            if entity_id == "GROUP":
                balance_sheet_amount = get_consolidated_balance_amount(
                    consolidated_balance_sheet,
                    period_end,
                    "Property plant and equipment - net",
                )
            else:
                balance_sheet_amount = get_entity_balance_amount(
                    entity_balance_sheet,
                    entity_id,
                    period_end,
                    "Property plant and equipment - net",
                )
            checks.append(
                make_check(
                    f"PPE net book value agrees to balance sheet ({entity_id}/{period_end})",
                    entity_id,
                    balance_sheet_amount,
                    schedule_amount,
                    TOLERANCE_USD,
                )
            )

    # Source subledger opening/closing balances and depreciation are checked to the local TB.
    for entity_id in entity_ids:
        for ppe_component, account_name, movement, period_end in (
            ("GROSS", "Property plant and equipment - gross", "OPENING", OPENING_DATE),
            ("GROSS", "Property plant and equipment - gross", "CLOSING", CLOSING_DATE),
            ("ACCUMULATED_DEPRECIATION", "Accumulated depreciation", "OPENING", OPENING_DATE),
            ("ACCUMULATED_DEPRECIATION", "Accumulated depreciation", "CLOSING", CLOSING_DATE),
        ):
            expected = get_local_trial_balance_amount(
                trial_balances,
                entity_id,
                period_end,
                str(account_id_by_name[account_name]),
            )
            actual = get_ppe_local_amount(
                ppe_source, entity_id, ppe_component, movement, required=True
            )
            checks.append(
                make_check(
                    f"PPE subledger agrees to trial balance ({entity_id}/{account_name}/{period_end})",
                    entity_id,
                    expected,
                    actual,
                    TOLERANCE_LC,
                )
            )

        depreciation_account_id = str(account_id_by_name["Depreciation expense"])
        expected_depreciation = -get_local_trial_balance_amount(
            trial_balances, entity_id, CLOSING_DATE, depreciation_account_id
        )
        actual_depreciation = get_ppe_local_amount(
            ppe_source,
            entity_id,
            "ACCUMULATED_DEPRECIATION",
            "DEPRECIATION",
            required=True,
        )
        checks.append(
            make_check(
                f"PPE depreciation agrees to income-statement account ({entity_id})",
                entity_id,
                expected_depreciation,
                actual_depreciation,
                TOLERANCE_LC,
            )
        )

    ppe_depreciation = get_ppe_rollforward_amount(
        ppe_rollforward, "GROUP", "Accumulated depreciation", "Depreciation"
    )
    income_statement_depreciation = get_consolidated_income_amount(
        consolidated_income_statement, "Depreciation expense"
    )
    checks.append(
        make_check(
            "PPE depreciation agrees to consolidated income-statement depreciation",
            "GROUP",
            income_statement_depreciation,
            ppe_depreciation,
            TOLERANCE_USD,
        )
    )

    capex_cash_flow = get_cash_flow_amount(cash_flow, "Investing", "Capital expenditures")
    ppe_additions = get_ppe_rollforward_amount(
        ppe_rollforward, "GROUP", "Gross cost", "Additions"
    )
    checks.append(
        make_check(
            "Capital expenditures equal cash paid for PPE additions",
            "GROUP",
            -ppe_additions,
            capex_cash_flow,
            TOLERANCE_USD,
        )
    )
    return pd.DataFrame(
        checks,
        columns=["check", "entity_id", "expected", "actual", "difference", "status"],
    )

def save_outputs(
    output_dir: Path,
    entity_balance_sheet: pd.DataFrame,
    entity_income_statement: pd.DataFrame,
    eliminations: pd.DataFrame,
    consolidated_income_statement: pd.DataFrame,
    consolidated_balance_sheet: pd.DataFrame,
    equity_rollforward: pd.DataFrame,
    cash_flow: pd.DataFrame,
    ppe_rollforward: pd.DataFrame,
    checks: pd.DataFrame,
) -> None:
    """Save all step-one, step-two, and step-three deliverables as two-decimal USD CSV files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "entity_balance_sheet_usd.csv": entity_balance_sheet,
        "entity_income_statement_usd.csv": entity_income_statement,
        "eliminations.csv": eliminations,
        "consolidated_income_statement.csv": consolidated_income_statement,
        "consolidated_balance_sheet.csv": consolidated_balance_sheet,
        "equity_rollforward.csv": equity_rollforward,
        "consolidated_cash_flow.csv": cash_flow,
        "ppe_rollforward_usd.csv": ppe_rollforward,
        "checks.csv": checks,
    }
    for filename, table in outputs.items():
        table.to_csv(
            output_dir / filename,
            index=False,
            encoding="utf-8",
            float_format="%.2f",
        )


def print_table(title: str, table: pd.DataFrame) -> None:
    """Print a titled table using two decimal places for numeric columns."""
    print(f"\n{title}")
    print("=" * len(title))
    if table.empty:
        print("(no rows)")
    else:
        print(table.to_string(index=False, float_format=lambda value: f"{value:.2f}"))


def main() -> None:
    """Run translation, consolidation, cash flows, and PPE roll-forwards, then save and print results."""
    project_dir = Path(__file__).resolve().parent
    data_dir = project_dir / "data"
    output_dir = project_dir / "output" / "turn3"

    try:
        inputs = normalize_inputs(read_inputs(data_dir))
        validate_inputs(inputs)

        entities = inputs["data_entities.csv"]
        chart = inputs["data_chart_of_accounts.csv"]
        trial_balances = inputs["data_trial_balances.csv"]
        fx_rates = inputs["data_fx_rates.csv"]
        opening_equity = inputs["data_opening_translated_equity.csv"]
        equity_events = inputs["data_equity_events.csv"]
        ic_balances = inputs["data_intercompany_balances.csv"]
        ic_transactions = inputs["data_intercompany_transactions.csv"]
        ppe_source = inputs["data_ppe_rollforward_lc.csv"]

        validate_ppe_source(entities, trial_balances, ppe_source)
        entity_ids = entities["entity_id"].astype(str).tolist()
        parent_id = get_parent_entity_id(entities)
        event_totals = translate_equity_events(equity_events, fx_rates, entity_ids)
        entity_income_statement, net_income_by_entity = translate_income_statement(
            entities, chart, trial_balances, fx_rates
        )
        entity_balance_sheet, calculated_opening_cta = build_entity_balance_sheets(
            entities,
            chart,
            trial_balances,
            fx_rates,
            opening_equity,
            event_totals,
            net_income_by_entity,
        )
        translation_checks = build_translation_checks(
            trial_balances,
            entity_balance_sheet,
            opening_equity,
            calculated_opening_cta,
        )

        eliminations = build_eliminations(
            entities,
            entity_balance_sheet,
            fx_rates,
            equity_events,
            ic_balances,
            ic_transactions,
            parent_id,
        )
        consolidated_income_statement = build_consolidated_income_statement(
            entity_income_statement, eliminations, entity_ids
        )
        consolidated_balance_sheet = build_consolidated_balance_sheet(
            entities, entity_balance_sheet, eliminations
        )
        equity_rollforward = build_equity_rollforward(
            consolidated_balance_sheet,
            consolidated_income_statement,
            equity_events,
            fx_rates,
            entities,
        )
        consolidation_checks = build_consolidation_checks(
            translation_checks,
            entities,
            chart,
            entity_balance_sheet,
            entity_income_statement,
            consolidated_balance_sheet,
            consolidated_income_statement,
            eliminations,
            equity_rollforward,
            equity_events,
            fx_rates,
            ic_balances,
            ic_transactions,
            parent_id,
        )

        ppe_rollforward = build_ppe_rollforward_usd(entities, fx_rates, ppe_source)
        cash_flow = build_consolidated_cash_flow(
            entities,
            chart,
            trial_balances,
            fx_rates,
            equity_events,
            ppe_rollforward,
            consolidated_income_statement,
            consolidated_balance_sheet,
        )
        checks = build_turn3_checks(
            consolidation_checks,
            entities,
            chart,
            trial_balances,
            ppe_source,
            ppe_rollforward,
            entity_balance_sheet,
            consolidated_balance_sheet,
            consolidated_income_statement,
            cash_flow,
        )

        save_outputs(
            output_dir,
            entity_balance_sheet,
            entity_income_statement,
            eliminations,
            consolidated_income_statement,
            consolidated_balance_sheet,
            equity_rollforward,
            cash_flow,
            ppe_rollforward,
            checks,
        )

        print_table("ENTITY BALANCE SHEET - USD", entity_balance_sheet)
        print_table("ENTITY INCOME STATEMENT - USD", entity_income_statement)
        print_table("INTERCOMPANY ELIMINATIONS - USD", eliminations)
        print_table("CONSOLIDATED INCOME STATEMENT - USD", consolidated_income_statement)
        print_table("CONSOLIDATED BALANCE SHEET - USD", consolidated_balance_sheet)
        print_table("CONSOLIDATED EQUITY ROLL-FORWARD - USD", equity_rollforward)
        print_table("CONSOLIDATED STATEMENT OF CASH FLOWS - USD", cash_flow)
        print_table("ENTITY AND GROUP PPE ROLL-FORWARD - USD", ppe_rollforward)
        print_table("VALIDATION CHECKS (PASS/FAIL)", checks)
        print(f"\nOutput files saved to: {output_dir}")

        if checks["status"].ne("PASS").any():
            raise SystemExit(1)
    except SystemExit:
        raise
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
