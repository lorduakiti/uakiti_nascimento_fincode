"""Meridian Table Foods - FY2025 year-end close, step 1: translate entity trial balances into USD.

ASC 830-30 current-rate method applied to every entity:
  * assets and liabilities at the closing rate of each balance-sheet date;
  * income-statement accounts at the 2025 average rate;
  * share capital at historical USD (prior-year report) plus 2025 contributions at spot;
  * dividends at the spot rate of the declaration date;
  * retained earnings = opening retained earnings + net income - dividends;
  * cumulative translation adjustment (CTA) = translated net assets - other equity.

Run from the project root, next to the data/ folder:  python turn1.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output" / "turn1"

TOLERANCE = 0.01  # absolute PASS/FAIL tolerance, in the unit of the amounts compared

# Balance-sheet presentation: (line item, chart accounts that roll into it), in output order.
ASSET_LINES = (
    ("Cash and cash equivalents", ("1000",)),
    ("Trade receivables", ("1100",)),
    ("Inventories", ("1200",)),
    ("Property plant and equipment - net", ("1500", "1510")),
    ("Investment in subsidiaries", ("1600",)),
    ("Intercompany loan receivable", ("1700",)),
)
LIABILITY_LINES = (
    ("Trade payables", ("2000",)),
    ("Income taxes payable", ("2100",)),
    ("Long-term debt", ("2500",)),
    ("Intercompany loan payable", ("2700",)),
)
SHARE_CAPITAL_ACCOUNT = "3000"
RETAINED_EARNINGS_ACCOUNT = "3100"
DIVIDENDS_ACCOUNT = "3150"
DEPRECIATION_ACCOUNT = "6100"
PPE_ACCOUNTS = ("1500", "1510")

TOTAL_ASSETS = "Total assets"
TOTAL_LIABILITIES = "Total liabilities"
SHARE_CAPITAL = "Share capital"
RETAINED_EARNINGS = "Retained earnings"
CTA = "Cumulative translation adjustment"
TOTAL_EQUITY = "Total equity"
TOTAL_LIABILITIES_AND_EQUITY = "Total liabilities and equity"
NET_INCOME = "Net income"

DIVIDEND = "DIVIDEND"
CAPITAL_CONTRIBUTION = "CAPITAL_CONTRIBUTION"
EQUITY_COMPONENTS = ("SHARE_CAPITAL", "RETAINED_EARNINGS", "CTA")


# --------------------------------------------------------------------------- loading


def read_input(file_name: str, text_columns: tuple[str, ...]) -> pd.DataFrame:
    """Read one original input CSV from data/, keeping identifier and date columns as text."""
    return pd.read_csv(
        DATA_DIR / file_name,
        encoding="utf-8",
        sep=",",
        decimal=".",
        dtype={column: str for column in text_columns},
    )


def load_inputs() -> dict[str, pd.DataFrame]:
    """Load the input tables used by this step."""
    return {
        "entities": read_input("data_entities.csv", ("entity_id", "functional_currency", "parent_entity_id")),
        "coa": read_input("data_chart_of_accounts.csv", ("account_id", "account_name", "account_type", "statement")),
        "tb": read_input("data_trial_balances.csv", ("entity_id", "period_end", "tb_stage", "account_id", "currency")),
        "fx": read_input("data_fx_rates.csv", ("currency", "rate_type", "rate_date", "period_start")),
        "opening_equity": read_input("data_opening_translated_equity.csv", ("entity_id", "as_of", "component")),
        "events": read_input(
            "data_equity_events.csv",
            ("event_id", "entity_id", "event_type", "event_date", "counterparty_entity_id", "currency"),
        ),
        "ppe": read_input("data_ppe_rollforward_lc.csv", ("entity_id", "period_end", "component", "movement")),
    }


# --------------------------------------------------------------------------- periods and validation


def single_value(values: pd.Series, label: str) -> str:
    """Return the only distinct non-empty value of a column; raise if there is not exactly one."""
    distinct = sorted(set(values.dropna()))
    if len(distinct) != 1:
        raise ValueError(f"Expected exactly one {label}, found {distinct}")
    return str(distinct[0])


def period_dates(tb: pd.DataFrame) -> dict[str, str]:
    """Derive the opening date, closing date and first day of the period from the trial-balance stages."""
    opening = single_value(tb.loc[tb["tb_stage"] == "POST_CLOSING", "period_end"], "post-closing TB date")
    closing = single_value(tb.loc[tb["tb_stage"] == "PRE_CLOSING", "period_end"], "pre-closing TB date")
    start = (pd.Timestamp(opening) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    return {"opening": opening, "closing": closing, "start": start}


def mapped_balance_sheet_accounts() -> set[str]:
    """Return every balance-sheet account this step knows how to present."""
    line_accounts = {account for _, accounts in ASSET_LINES + LIABILITY_LINES for account in accounts}
    return line_accounts | {SHARE_CAPITAL_ACCOUNT, RETAINED_EARNINGS_ACCOUNT, DIVIDENDS_ACCOUNT}


def currency_mismatches(frame: pd.DataFrame, entities: pd.DataFrame, label: str) -> list[str]:
    """List entities whose rows in a table are not in the entity's functional currency."""
    merged = frame.merge(entities[["entity_id", "functional_currency"]], on="entity_id", how="left")
    bad = merged.loc[merged["currency"] != merged["functional_currency"], ["entity_id", "currency"]]
    return [
        f"{label} of {entity} is in {currency}, not its functional currency"
        for entity, currency in bad.drop_duplicates().itertuples(index=False, name=None)
    ]


def validate_inputs(data: dict[str, pd.DataFrame], dates: dict[str, str]) -> None:
    """Stop with a clear message when the inputs break an assumption this step relies on."""
    entities, coa, tb, events = data["entities"], data["coa"], data["tb"], data["events"]
    balance_sheet_accounts = set(coa.loc[coa["statement"] == "BS", "account_id"])
    problems = [
        *[f"TB account {a} is not in the chart of accounts"
          for a in sorted(set(tb["account_id"]) - set(coa["account_id"]))],
        *[f"balance-sheet account {a} has no line item"
          for a in sorted(balance_sheet_accounts - mapped_balance_sheet_accounts())],
        *[f"{e} has no trial balance at {d}"
          for e in entities["entity_id"] for d in (dates["opening"], dates["closing"])
          if not ((tb["entity_id"] == e) & (tb["period_end"] == d)).any()],
        *currency_mismatches(tb, entities, "trial balance"),
        *currency_mismatches(events, entities, "equity event"),
        *[f"unknown equity event type {t}"
          for t in sorted(set(events["event_type"]) - {DIVIDEND, CAPITAL_CONTRIBUTION})],
    ]
    if problems:
        raise ValueError("Input validation failed:\n  - " + "\n  - ".join(problems))


# --------------------------------------------------------------------------- rates and balances


def lookup_rate(fx: pd.DataFrame, currency: str, rate_type: str, rate_date: str,
                period_start: str | None = None) -> float:
    """Return USD per unit of a currency for one rate type and date; raise if missing or ambiguous."""
    mask = (fx["currency"] == currency) & (fx["rate_type"] == rate_type) & (fx["rate_date"] == rate_date)
    if period_start is not None:
        mask = mask & (fx["period_start"] == period_start)
    matches = fx.loc[mask, "usd_per_unit"]
    if len(matches) != 1:
        detail = f" for the period from {period_start}" if period_start else ""
        raise ValueError(f"Expected one {rate_type} rate for {currency} on {rate_date}{detail}, found {len(matches)}")
    return float(matches.iloc[0])


def entity_rates(fx: pd.DataFrame, currency: str, dates: dict[str, str]) -> dict[str, float]:
    """Collect the opening closing rate, the closing rate and the period average rate for one currency."""
    return {
        "opening": lookup_rate(fx, currency, "CLOSING", dates["opening"]),
        "closing": lookup_rate(fx, currency, "CLOSING", dates["closing"]),
        "average": lookup_rate(fx, currency, "AVERAGE", dates["closing"], dates["start"]),
    }


def account_balances(tb: pd.DataFrame, coa: pd.DataFrame, entity_id: str, period_end: str) -> pd.Series:
    """Return an entity's local-currency balance for every chart account at one date (debit positive)."""
    rows = tb.loc[(tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)]
    return rows.groupby("account_id")["amount_lc"].sum().reindex(coa["account_id"], fill_value=0.0)


def tb_total(tb: pd.DataFrame, entity_id: str, period_end: str) -> float:
    """Sum every trial-balance row of an entity at one date, straight from the input."""
    mask = (tb["entity_id"] == entity_id) & (tb["period_end"] == period_end)
    return float(tb.loc[mask, "amount_lc"].sum())


def accounts_where(coa: pd.DataFrame, column: str, values: tuple[str, ...]) -> list[str]:
    """Return the chart accounts whose given attribute takes one of the given values."""
    return list(coa.loc[coa[column].isin(values), "account_id"])


def line_amount(balances: pd.Series, accounts) -> float:
    """Sum the local-currency balances of the accounts that make up one line."""
    return float(balances.loc[list(accounts)].sum())


def net_assets_lc(balances: pd.Series, coa: pd.DataFrame) -> float:
    """Net assets in local currency: the sum of all asset and liability balances."""
    return line_amount(balances, accounts_where(coa, "account_type", ("ASSET", "LIABILITY")))


def net_income_lc(balances: pd.Series, coa: pd.DataFrame) -> float:
    """Net income in local currency from the open income-statement accounts (profit positive)."""
    return 0.0 - line_amount(balances, accounts_where(coa, "statement", ("IS",)))


def ppe_amount(ppe: pd.DataFrame, entity_id: str, period_end: str, movement: str,
               component: str | None = None) -> float:
    """Sum the fixed-asset sub-ledger for one entity and movement, optionally for one component."""
    mask = (ppe["entity_id"] == entity_id) & (ppe["period_end"] == period_end) & (ppe["movement"] == movement)
    if component is not None:
        mask = mask & (ppe["component"] == component)
    return float(ppe.loc[mask, "amount_lc"].sum())


# --------------------------------------------------------------------------- equity inputs


def prior_year_equity(opening_equity: pd.DataFrame, entity_id: str, as_of: str) -> dict[str, float]:
    """Return the entity's equity in USD as reported at the opening date, credit balances positive."""
    rows = opening_equity.loc[(opening_equity["entity_id"] == entity_id) & (opening_equity["as_of"] == as_of)]
    amounts = rows.groupby("component")["amount_usd"].sum()
    missing = [component for component in EQUITY_COMPONENTS if component not in amounts.index]
    if missing:
        raise ValueError(f"{entity_id}: no prior-year translated equity {missing} at {as_of}")
    return {component: 0.0 - float(amounts[component]) for component in EQUITY_COMPONENTS}


def translate_equity_events(events: pd.DataFrame, fx: pd.DataFrame, dates: dict[str, str]) -> pd.DataFrame:
    """Translate the period's dividends and capital contributions at the spot rate of each event date."""
    in_period = events.loc[(events["event_date"] >= dates["start"]) & (events["event_date"] <= dates["closing"])]
    spot_rates = [
        lookup_rate(fx, currency, "SPOT", event_date)
        for currency, event_date in zip(in_period["currency"], in_period["event_date"])
    ]
    return (
        in_period.assign(spot_rate=spot_rates, amount_usd=lambda frame: frame["amount"] * frame["spot_rate"])
        .reset_index(drop=True)
    )


def event_total(events: pd.DataFrame, event_type: str, column: str) -> float:
    """Sum one column ('amount' in local currency or 'amount_usd') of an entity's events of one type."""
    return float(events.loc[events["event_type"] == event_type, column].sum())


# --------------------------------------------------------------------------- translation


def translate_income_statement(balances: pd.Series, coa: pd.DataFrame, average_rate: float) -> pd.DataFrame:
    """Translate each income-statement account at the average rate; revenues/gains +, expenses/losses -."""
    accounts = coa.loc[coa["statement"] == "IS", ["account_id", "account_name"]]
    amounts = (0.0 - balances.loc[list(accounts["account_id"])].to_numpy(dtype=float)) * average_rate
    lines = pd.DataFrame({"line_item": list(accounts["account_name"]), "amount_usd": amounts})
    total = pd.DataFrame({"line_item": [NET_INCOME], "amount_usd": [float(amounts.sum())]})
    return pd.concat([lines, total], ignore_index=True)


def build_balance_sheet(balances: pd.Series, closing_rate: float, share_capital: float,
                        retained_earnings: float) -> pd.Series:
    """Translate assets and liabilities at the closing rate; the CTA balances equity to net assets."""
    assets = {name: line_amount(balances, accounts) * closing_rate for name, accounts in ASSET_LINES}
    liabilities = {
        name: (0.0 - line_amount(balances, accounts)) * closing_rate for name, accounts in LIABILITY_LINES
    }
    total_assets = sum(assets.values())
    total_liabilities = sum(liabilities.values())
    cta = total_assets - total_liabilities - share_capital - retained_earnings
    total_equity = share_capital + retained_earnings + cta
    return pd.Series(
        {
            **assets,
            TOTAL_ASSETS: total_assets,
            **liabilities,
            TOTAL_LIABILITIES: total_liabilities,
            SHARE_CAPITAL: share_capital,
            RETAINED_EARNINGS: retained_earnings,
            CTA: cta,
            TOTAL_EQUITY: total_equity,
            TOTAL_LIABILITIES_AND_EQUITY: total_liabilities + total_equity,
        },
        dtype=float,
    )


def build_context(entity: pd.Series, data: dict[str, pd.DataFrame], dates: dict[str, str],
                  events_usd: pd.DataFrame) -> dict:
    """Gather one entity's local-currency balances, translation rates and translated equity events."""
    entity_id, currency = entity["entity_id"], entity["functional_currency"]
    return {
        "entity_id": entity_id,
        "currency": currency,
        "rates": entity_rates(data["fx"], currency, dates),
        "opening_lc": account_balances(data["tb"], data["coa"], entity_id, dates["opening"]),
        "closing_lc": account_balances(data["tb"], data["coa"], entity_id, dates["closing"]),
        "events": events_usd.loc[events_usd["entity_id"] == entity_id],
    }


def translate_entity(ctx: dict, data: dict[str, pd.DataFrame], dates: dict[str, str]) -> dict:
    """Translate one entity: opening and closing balance sheets, income statement and equity flows."""
    rates = ctx["rates"]
    prior = prior_year_equity(data["opening_equity"], ctx["entity_id"], dates["opening"])
    income = translate_income_statement(ctx["closing_lc"], data["coa"], rates["average"])
    net_income = float(income["amount_usd"].iloc[-1])
    contributions = event_total(ctx["events"], CAPITAL_CONTRIBUTION, "amount_usd")
    dividends = event_total(ctx["events"], DIVIDEND, "amount_usd")
    return {
        "prior": prior,
        "income": income,
        "net_income": net_income,
        "contributions": contributions,
        "dividends": dividends,
        "bs_open": build_balance_sheet(
            ctx["opening_lc"], rates["opening"], prior["SHARE_CAPITAL"], prior["RETAINED_EARNINGS"]
        ),
        "bs_close": build_balance_sheet(
            ctx["closing_lc"],
            rates["closing"],
            prior["SHARE_CAPITAL"] + contributions,
            prior["RETAINED_EARNINGS"] + net_income - dividends,
        ),
    }


# --------------------------------------------------------------------------- checks


def check_row(check: str, entity_id: str, expected: float, actual: float) -> dict:
    """Build one check record; the difference is actual minus expected."""
    difference = float(actual) - float(expected)
    return {
        "check": check,
        "entity_id": entity_id,
        "expected": float(expected),
        "actual": float(actual),
        "difference": difference,
        "status": "PASS" if abs(difference) <= TOLERANCE else "FAIL",
    }


def analytical_cta_movement(ctx: dict, coa: pd.DataFrame) -> float:
    """Recompute the year's translation adjustment from its drivers, independently of the CTA plug.

    Opening net assets move from the opening to the closing rate, net income from the average to
    the closing rate, and each contribution (+) or dividend (-) from its spot to the closing rate.
    """
    rates, events = ctx["rates"], ctx["events"]
    on_net_assets = net_assets_lc(ctx["opening_lc"], coa) * (rates["closing"] - rates["opening"])
    on_net_income = net_income_lc(ctx["closing_lc"], coa) * (rates["closing"] - rates["average"])
    direction = np.where((events["event_type"] == CAPITAL_CONTRIBUTION).to_numpy(), 1.0, -1.0)
    on_events = float(np.sum(
        direction
        * events["amount"].to_numpy(dtype=float)
        * (rates["closing"] - events["spot_rate"].to_numpy(dtype=float))
    ))
    return on_net_assets + on_net_income + on_events


def entity_checks(ctx: dict, translated: dict, data: dict[str, pd.DataFrame], dates: dict[str, str]) -> list[dict]:
    """Build the validation checks for one entity, in a fixed order."""
    entity_id, coa, tb, ppe = ctx["entity_id"], data["coa"], data["tb"], data["ppe"]
    opening, closing = dates["opening"], dates["closing"]
    opening_lc, closing_lc = ctx["opening_lc"], ctx["closing_lc"]
    opening_bs, closing_bs = translated["bs_open"], translated["bs_close"]
    return [
        check_row(f"TB sums to zero (LC) at {opening}", entity_id, 0.0, tb_total(tb, entity_id, opening)),
        check_row(f"TB sums to zero (LC) at {closing}", entity_id, 0.0, tb_total(tb, entity_id, closing)),
        check_row(f"BS balances (USD) at {opening}: assets = liabilities + equity", entity_id,
                  opening_bs[TOTAL_ASSETS], opening_bs[TOTAL_LIABILITIES_AND_EQUITY]),
        check_row(f"BS balances (USD) at {closing}: assets = liabilities + equity", entity_id,
                  closing_bs[TOTAL_ASSETS], closing_bs[TOTAL_LIABILITIES_AND_EQUITY]),
        check_row(f"CTA at {opening} = prior-year reported CTA (USD)", entity_id,
                  translated["prior"]["CTA"], opening_bs[CTA]),
        check_row("CTA movement = analytical translation adjustment (USD)", entity_id,
                  analytical_cta_movement(ctx, coa), closing_bs[CTA] - opening_bs[CTA]),
        check_row(f"Opening RE carried forward (LC): account {RETAINED_EARNINGS_ACCOUNT} {closing} = {opening}",
                  entity_id, opening_lc[RETAINED_EARNINGS_ACCOUNT], closing_lc[RETAINED_EARNINGS_ACCOUNT]),
        check_row(f"Dividends (LC): account {DIVIDENDS_ACCOUNT} = equity events", entity_id,
                  event_total(ctx["events"], DIVIDEND, "amount"), closing_lc[DIVIDENDS_ACCOUNT]),
        check_row(f"Share capital increase (LC): account {SHARE_CAPITAL_ACCOUNT} = contributions", entity_id,
                  event_total(ctx["events"], CAPITAL_CONTRIBUTION, "amount"),
                  opening_lc[SHARE_CAPITAL_ACCOUNT] - closing_lc[SHARE_CAPITAL_ACCOUNT]),
        check_row(f"PPE net (LC) at {opening}: TB = fixed-asset sub-ledger", entity_id,
                  ppe_amount(ppe, entity_id, closing, "OPENING"), line_amount(opening_lc, PPE_ACCOUNTS)),
        check_row(f"PPE net (LC) at {closing}: TB = fixed-asset sub-ledger", entity_id,
                  ppe_amount(ppe, entity_id, closing, "CLOSING"), line_amount(closing_lc, PPE_ACCOUNTS)),
        check_row(f"Depreciation (LC): account {DEPRECIATION_ACCOUNT} = sub-ledger", entity_id,
                  0.0 - ppe_amount(ppe, entity_id, closing, "DEPRECIATION", "ACCUMULATED_DEPRECIATION"),
                  closing_lc[DEPRECIATION_ACCOUNT]),
    ]


def collect_checks(contexts: list[dict], translated: list[dict], data: dict[str, pd.DataFrame],
                   dates: dict[str, str]) -> pd.DataFrame:
    """Run every entity's checks and list them grouped by check, then by entity."""
    frames = [
        pd.DataFrame(entity_checks(ctx, tr, data, dates)).assign(
            check_order=lambda frame: np.arange(len(frame)), entity_order=position
        )
        for position, (ctx, tr) in enumerate(zip(contexts, translated))
    ]
    return (
        pd.concat(frames, ignore_index=True)
        .sort_values(["check_order", "entity_order"], kind="stable")
        .drop(columns=["check_order", "entity_order"])
        .reset_index(drop=True)
    )


# --------------------------------------------------------------------------- result tables


def long_rows(entity_id: str, period_end: str, balance_sheet: pd.Series) -> pd.DataFrame:
    """Turn one translated balance sheet into output rows (entity, date, line item, amount)."""
    return pd.DataFrame({
        "entity_id": entity_id,
        "period_end": period_end,
        "line_item": list(balance_sheet.index),
        "amount_usd": balance_sheet.to_numpy(dtype=float),
    })


def balance_sheet_output(ctx: dict, translated: dict, dates: dict[str, str]) -> pd.DataFrame:
    """Return an entity's translated balance sheets at both dates as long-format rows."""
    return pd.concat(
        [
            long_rows(ctx["entity_id"], dates["opening"], translated["bs_open"]),
            long_rows(ctx["entity_id"], dates["closing"], translated["bs_close"]),
        ],
        ignore_index=True,
    )


def income_statement_output(ctx: dict, translated: dict) -> pd.DataFrame:
    """Return an entity's translated income statement as output rows."""
    return translated["income"].assign(entity_id=ctx["entity_id"])[["entity_id", "line_item", "amount_usd"]]


def rates_table(contexts: list[dict], dates: dict[str, str]) -> pd.DataFrame:
    """Tabulate the rates applied to each entity (USD per unit of functional currency)."""
    return pd.DataFrame([
        {
            "entity_id": ctx["entity_id"],
            "currency": ctx["currency"],
            f"closing {dates['opening']}": ctx["rates"]["opening"],
            f"closing {dates['closing']}": ctx["rates"]["closing"],
            f"average {dates['start']} to {dates['closing']}": ctx["rates"]["average"],
        }
        for ctx in contexts
    ])


def events_table(events_usd: pd.DataFrame) -> pd.DataFrame:
    """Select the translated equity events for display."""
    columns = ["event_id", "entity_id", "event_type", "event_date", "currency", "amount", "spot_rate", "amount_usd"]
    return events_usd[columns].rename(columns={"amount": "amount_lc"})


def rollforward_column(translated: dict) -> dict[str, float]:
    """Return one entity's equity movements in USD, from the prior-year report to the closing balance sheet."""
    opening_bs, closing_bs, prior = translated["bs_open"], translated["bs_close"], translated["prior"]
    return {
        "Share capital - opening (historical)": prior["SHARE_CAPITAL"],
        "Capital contributions (spot rate)": translated["contributions"],
        "Share capital - closing": closing_bs[SHARE_CAPITAL],
        "Retained earnings - opening": prior["RETAINED_EARNINGS"],
        "Net income (average rate)": translated["net_income"],
        "Dividends declared (spot rate)": 0.0 - translated["dividends"],
        "Retained earnings - closing": closing_bs[RETAINED_EARNINGS],
        "CTA - opening (recomputed)": opening_bs[CTA],
        "CTA - translation adjustment for the year": closing_bs[CTA] - opening_bs[CTA],
        "CTA - closing": closing_bs[CTA],
        "Total equity - closing": closing_bs[TOTAL_EQUITY],
    }


def rollforward_table(contexts: list[dict], translated: list[dict]) -> pd.DataFrame:
    """Lay out every entity's equity roll-forward side by side."""
    columns = {ctx["entity_id"]: rollforward_column(tr) for ctx, tr in zip(contexts, translated)}
    components = list(next(iter(columns.values())).keys())
    return pd.DataFrame({
        "component": components,
        **{entity: [values[c] for c in components] for entity, values in columns.items()},
    })


def wide_table(long_frame: pd.DataFrame, entity_order: list[str]) -> pd.DataFrame:
    """Pivot long-format rows into line items (rows) by entity (columns), keeping the line order."""
    line_order = list(dict.fromkeys(long_frame["line_item"]))
    wide = long_frame.pivot(index="line_item", columns="entity_id", values="amount_usd")
    return (
        wide.reindex(index=line_order, columns=entity_order)
        .rename_axis(index="line_item", columns=None)
        .reset_index()
    )


# --------------------------------------------------------------------------- display and output


def clean_number(value: float) -> float:
    """Round away floating-point noise and negative zero before display or export."""
    return round(float(value), 6) + 0.0


def format_cell(value, pattern: str | None) -> str:
    """Format one cell: numbers with the given pattern, text as is, empty values blank."""
    if pattern is None:
        return "" if pd.isna(value) else str(value)
    return pattern.format(clean_number(value))


def align_row(cells: list[str], widths: list[int], numeric: list[bool]) -> str:
    """Pad cells to their column widths: numbers right-aligned, text left-aligned."""
    return "  ".join(c.rjust(w) if n else c.ljust(w) for c, w, n in zip(cells, widths, numeric))


def render_table(frame: pd.DataFrame, title: str, number_format: str = "{:,.2f}",
                 formats: dict[str, str] | None = None) -> str:
    """Render a DataFrame as a titled plain-text table."""
    overrides = formats or {}
    headers = [str(column) for column in frame.columns]
    numeric = [pd.api.types.is_numeric_dtype(frame[column]) for column in frame.columns]
    patterns = [overrides.get(h, number_format) if n else None for h, n in zip(headers, numeric)]
    rows = [
        [format_cell(value, pattern) for value, pattern in zip(record, patterns)]
        for record in frame.itertuples(index=False, name=None)
    ]
    widths = [max([len(h), *(len(row[i]) for row in rows)]) for i, h in enumerate(headers)]
    body = [
        align_row(headers, widths, numeric),
        align_row(["-" * w for w in widths], widths, numeric),
        *(align_row(row, widths, numeric) for row in rows),
    ]
    return "\n".join([title, "=" * len(title), *body])


def print_report(results: dict, dates: dict[str, str], entity_order: list[str]) -> None:
    """Print every result table, the validation checks and a pass/fail summary."""
    balance_sheet, checks = results["balance_sheet"], results["checks"]
    period = f"{dates['start']} to {dates['closing']}"
    sections = [
        render_table(results["rates"], "Translation rates (USD per unit of functional currency)",
                     number_format="{:.6f}"),
        render_table(results["events"], f"Equity events {period}, translated at the spot rate of the event date",
                     formats={"spot_rate": "{:.6f}"}),
        render_table(wide_table(balance_sheet.loc[balance_sheet["period_end"] == dates["opening"]], entity_order),
                     f"Translated balance sheet at {dates['opening']} (USD)"),
        render_table(wide_table(balance_sheet.loc[balance_sheet["period_end"] == dates["closing"]], entity_order),
                     f"Translated balance sheet at {dates['closing']}, after closing (USD)"),
        render_table(wide_table(results["income_statement"], entity_order),
                     f"Translated income statement {period} (USD)"),
        render_table(results["rollforward"], f"Translated equity roll-forward {period} (USD)"),
        render_table(checks, "Validation checks"),
    ]
    failed = int((checks["status"] == "FAIL").sum())
    summary = f"{len(checks) - failed} of {len(checks)} checks passed" + (f"; {failed} FAILED" if failed else "")
    print("\n\n".join(sections) + "\n\n" + summary)


def write_output(frame: pd.DataFrame, file_name: str) -> Path:
    """Save a result table to output/turn1/ with plain two-decimal numbers (no thousands separators)."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    numeric = frame.select_dtypes(include="number").columns
    cleaned = frame.assign(**{column: frame[column].map(clean_number) for column in numeric})
    path = OUTPUT_DIR / file_name
    cleaned.to_csv(path, index=False, float_format="%.2f", encoding="utf-8", lineterminator="\n")
    return path


# --------------------------------------------------------------------------- main


def main() -> None:
    """Run step 1: load and validate inputs, translate every entity, print and save the results."""
    data = load_inputs()
    dates = period_dates(data["tb"])
    validate_inputs(data, dates)
    events_usd = translate_equity_events(data["events"], data["fx"], dates)
    contexts = [build_context(entity, data, dates, events_usd) for _, entity in data["entities"].iterrows()]
    translated = [translate_entity(ctx, data, dates) for ctx in contexts]
    results = {
        "rates": rates_table(contexts, dates),
        "events": events_table(events_usd),
        "balance_sheet": pd.concat(
            [balance_sheet_output(ctx, tr, dates) for ctx, tr in zip(contexts, translated)], ignore_index=True
        ),
        "income_statement": pd.concat(
            [income_statement_output(ctx, tr) for ctx, tr in zip(contexts, translated)], ignore_index=True
        ),
        "rollforward": rollforward_table(contexts, translated),
        "checks": collect_checks(contexts, translated, data, dates),
    }
    print_report(results, dates, list(data["entities"]["entity_id"]))
    saved = [
        write_output(results["balance_sheet"], "entity_balance_sheet_usd.csv"),
        write_output(results["income_statement"], "entity_income_statement_usd.csv"),
        write_output(results["checks"], "checks.csv"),
    ]
    print("\nOutput files:\n" + "\n".join(f"  {path.relative_to(BASE_DIR)}" for path in saved))


if __name__ == "__main__":
    main()
