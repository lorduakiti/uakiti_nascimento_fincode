"""Independent reference solution (answer key) for the three benchmark turns.

Reads only the exported CSV files in data/ (never the generator), parses every number as an
exact Decimal and applies ASC 830 (current-rate method), ASC 810 eliminations and ASC 830-230
cash-flow translation. Writes benchmark/answer_key/turn1..3/*.csv in the same output contract the
prompts give the models, plus analytical proofs in benchmark/answer_key/proofs/. Every identity is
checked; the solver stops with an error if any check fails.

Usage (Python 3.15):  py -3.15 benchmark/reference_solver.py
"""

from __future__ import annotations

import argparse
import csv
from decimal import Decimal, getcontext
from pathlib import Path

getcontext().prec = 50

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
ANSWER_DIR = ROOT / "benchmark" / "answer_key"
ZERO = Decimal("0")
TABLES = ("data_entities", "data_chart_of_accounts", "data_fx_rates", "data_trial_balances", "data_opening_translated_equity",
          "data_equity_events", "data_intercompany_balances", "data_intercompany_transactions", "data_ppe_rollforward_lc")

ASSET_LINES = (("Cash and cash equivalents", ("1000",)), ("Trade receivables", ("1100",)),
               ("Inventories", ("1200",)), ("Property plant and equipment - net", ("1500", "1510")),
               ("Investment in subsidiaries", ("1600",)), ("Intercompany loan receivable", ("1700",)))
LIABILITY_LINES = (("Trade payables", ("2000",)), ("Income taxes payable", ("2100",)),
                   ("Long-term debt", ("2500",)), ("Intercompany loan payable", ("2700",)))
CONSOLIDATED_ASSETS = ASSET_LINES[:4]
CONSOLIDATED_LIABILITIES = LIABILITY_LINES[:3]
PPE_COMPONENTS = (("Gross cost", "GROSS"), ("Accumulated depreciation", "ACCUMULATED_DEPRECIATION"))
PPE_LINES = ("Opening balance", "Additions", "Depreciation",
             "Foreign exchange translation difference", "Closing balance")
FX_LINE = "Effect of exchange rate changes on cash and cash equivalents"
MATERIAL_USD, MATERIAL_SHARE = Decimal("1000000"), Decimal("0.05")


# ---------------------------------------------------------------- loading and lookups

def read_csv(path: Path) -> list[dict[str, str]]:
    """Rows of a CSV file as dicts of strings."""
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def dec(text: str) -> Decimal:
    """Exact Decimal from CSV text."""
    return Decimal(text)


def load_data(data_dir: Path = DATA_DIR) -> dict[str, list[dict[str, str]]]:
    """Every input table, keyed by table name."""
    return {table: read_csv(Path(data_dir) / f"{table}.csv") for table in TABLES}


def periods(data: dict) -> tuple[str, str]:
    """(opening, closing) balance-sheet dates found in the trial balances."""
    dates = sorted({r["period_end"] for r in data["data_trial_balances"]})
    if len(dates) != 2:
        raise ValueError(f"expected two trial-balance dates, found {dates}")
    return dates[0], dates[1]


def entity_ids(data: dict) -> list[str]:
    """Entities in file order (the parent first)."""
    return [r["entity_id"] for r in data["data_entities"]]


def parent_id(data: dict) -> str:
    """The ultimate parent (no parent_entity_id)."""
    return next(r["entity_id"] for r in data["data_entities"] if not r["parent_entity_id"])


def currency(data: dict, entity_id: str) -> str:
    """Functional currency of an entity."""
    return next(r["functional_currency"] for r in data["data_entities"] if r["entity_id"] == entity_id)


def rate(data: dict, ccy: str, rate_type: str, rate_date: str) -> Decimal:
    """USD per unit for a currency, rate type and date."""
    matches = [r for r in data["data_fx_rates"]
               if (r["currency"], r["rate_type"], r["rate_date"]) == (ccy, rate_type, rate_date)]
    if len(matches) != 1:
        raise KeyError(f"no unique {rate_type} rate for {ccy} on {rate_date}")
    return dec(matches[0]["usd_per_unit"])


def average_rate(data: dict, ccy: str) -> Decimal:
    """The single FY average rate of a currency."""
    matches = [r for r in data["data_fx_rates"] if r["currency"] == ccy and r["rate_type"] == "AVERAGE"]
    if len(matches) != 1:
        raise KeyError(f"expected one AVERAGE rate for {ccy}")
    return dec(matches[0]["usd_per_unit"])


def trial_balance(data: dict, entity_id: str, period_end: str) -> dict[str, Decimal]:
    """Account -> local-currency amount (debit +) for one entity and date."""
    return {r["account_id"]: dec(r["amount_lc"]) for r in data["data_trial_balances"]
            if r["entity_id"] == entity_id and r["period_end"] == period_end}


def income_statement_accounts(data: dict) -> list[tuple[str, str]]:
    """(account_id, account_name) of every income-statement account, in chart order."""
    return [(r["account_id"], r["account_name"]) for r in data["data_chart_of_accounts"] if r["statement"] == "IS"]


def spot_flows(data: dict, entity_id: str) -> list[tuple[str, Decimal, Decimal]]:
    """Cash flows of the entity at event spot rates: (kind, signed local amount, spot rate)."""
    flows = []
    for e in data["data_equity_events"]:
        spot = rate(data, e["currency"], "SPOT", e["event_date"])
        if e["entity_id"] == entity_id and e["event_type"] == "DIVIDEND":
            flows.append(("dividend_paid", -dec(e["amount"]), spot))
        if e["entity_id"] == entity_id and e["event_type"] == "CAPITAL_CONTRIBUTION":
            flows.append(("contribution_received", dec(e["amount"]), spot))
    return flows


def contributions_paid_usd(data: dict, entity_id: str) -> Decimal:
    """Capital the (USD) entity contributed to subsidiaries, at the event spot rates."""
    return sum((dec(e["amount"]) * rate(data, e["currency"], "SPOT", e["event_date"])
                for e in data["data_equity_events"]
                if e["event_type"] == "CAPITAL_CONTRIBUTION" and e["counterparty_entity_id"] == entity_id), ZERO)


def external_dividends_usd(data: dict) -> Decimal:
    """Dividends paid to external shareholders, in USD at the event spot rates."""
    return sum((dec(e["amount"]) * rate(data, e["currency"], "SPOT", e["event_date"])
                for e in data["data_equity_events"]
                if e["event_type"] == "DIVIDEND" and not e["counterparty_entity_id"]), ZERO)


def intercompany_dividends_usd(data: dict) -> Decimal:
    """Dividends paid to group companies, in USD at the event spot rates."""
    return sum((dec(e["amount"]) * rate(data, e["currency"], "SPOT", e["event_date"])
                for e in data["data_equity_events"]
                if e["event_type"] == "DIVIDEND" and e["counterparty_entity_id"]), ZERO)


def check(checks: list, name: str, entity: str, expected: Decimal, actual: Decimal) -> None:
    """Record one identity check (exact equality)."""
    checks.append({"check": name, "entity_id": entity, "expected": expected, "actual": actual,
                   "difference": actual - expected, "status": "PASS" if actual == expected else "FAIL"})


# ---------------------------------------------------------------- turn 1: translation

def balance_sheet(tb: dict, closing_rate: Decimal, share_capital: Decimal, retained: Decimal) -> dict[str, Decimal]:
    """Translated balance sheet (presentation signs); CTA is the balancing figure."""
    lines = {name: sum((tb.get(a, ZERO) for a in accounts), ZERO) * closing_rate for name, accounts in ASSET_LINES}
    total_assets = sum(lines.values(), ZERO)
    liabilities = {name: -sum((tb.get(a, ZERO) for a in accounts), ZERO) * closing_rate
                   for name, accounts in LIABILITY_LINES}
    total_liabilities = sum(liabilities.values(), ZERO)
    cta = total_assets - total_liabilities - share_capital - retained
    return {**lines, "Total assets": total_assets, **liabilities, "Total liabilities": total_liabilities,
            "Share capital": share_capital, "Retained earnings": retained,
            "Cumulative translation adjustment": cta, "Total equity": share_capital + retained + cta,
            "Total liabilities and equity": total_liabilities + share_capital + retained + cta}


def opening_equity(data: dict, entity_id: str) -> dict[str, Decimal]:
    """Opening translated equity in presentation sign (credit positive)."""
    return {r["component"]: -dec(r["amount_usd"]) for r in data["data_opening_translated_equity"]
            if r["entity_id"] == entity_id}


def translate_entity(data: dict, entity_id: str, checks: list) -> dict:
    """ASC 830 current-rate translation of one entity for both balance-sheet dates and FY2025."""
    prior, fy = periods(data)
    ccy = currency(data, entity_id)
    c0, c1, avg = rate(data, ccy, "CLOSING", prior), rate(data, ccy, "CLOSING", fy), average_rate(data, ccy)
    tb0, tb1 = trial_balance(data, entity_id, prior), trial_balance(data, entity_id, fy)
    income = {name: -tb1.get(account, ZERO) * avg for account, name in income_statement_accounts(data)}
    ni_usd = sum(income.values(), ZERO)
    ni_lc = -sum((tb1.get(account, ZERO) for account, _ in income_statement_accounts(data)), ZERO)
    flows = spot_flows(data, entity_id)
    dividends_usd = -sum((amount * spot for kind, amount, spot in flows if kind == "dividend_paid"), ZERO)
    contributions_usd = sum((amount * spot for kind, amount, spot in flows if kind == "contribution_received"), ZERO)
    eq0 = opening_equity(data, entity_id)
    sc1, re1 = eq0["SHARE_CAPITAL"] + contributions_usd, eq0["RETAINED_EARNINGS"] + ni_usd - dividends_usd
    bs0 = balance_sheet(tb0, c0, eq0["SHARE_CAPITAL"], eq0["RETAINED_EARNINGS"])
    bs1 = balance_sheet(tb1, c1, sc1, re1)
    check(checks, "Opening CTA from balance sheet equals data_opening_translated_equity", entity_id,
          eq0["CTA"], bs0["Cumulative translation adjustment"])
    for period, bs in ((prior, bs0), (fy, bs1)):
        check(checks, f"Balance sheet balances at {period}", entity_id,
              bs["Total assets"], bs["Total liabilities and equity"])
    return {"entity_id": entity_id, "currency": ccy, "c0": c0, "c1": c1, "avg": avg, "tb0": tb0, "tb1": tb1,
            "bs": {prior: bs0, fy: bs1}, "income": {**income, "Net income": ni_usd}, "ni_usd": ni_usd,
            "ni_lc": ni_lc, "dividends_usd": dividends_usd, "contributions_usd": contributions_usd,
            "spot_flows": flows, "cta0": eq0["CTA"], "cta1": bs1["Cumulative translation adjustment"]}


def cta_bridge(t: dict, checks: list) -> list[dict]:
    """Analytical CTA roll-forward of one entity, checked against the balancing CTA."""
    tb0 = t["tb0"]
    net_assets0 = -(tb0.get("3000", ZERO) + tb0.get("3100", ZERO))
    effects = [("Net assets at opening x (C1 - C0)", net_assets0 * (t["c1"] - t["c0"])),
               ("Net income x (C1 - average)", t["ni_lc"] * (t["c1"] - t["avg"]))]
    effects += [("Dividend x (C1 - spot)" if kind == "dividend_paid" else "Capital contribution x (C1 - spot)",
                 amount * (t["c1"] - spot)) for kind, amount, spot in t["spot_flows"]]
    bridge = t["cta0"] + sum((value for _, value in effects), ZERO)
    check(checks, "CTA bridge equals balancing CTA", t["entity_id"], t["cta1"], bridge)
    rows = [("Opening CTA", t["cta0"]), *effects, ("Closing CTA (analytical bridge)", bridge),
            ("Closing CTA (balancing figure)", t["cta1"]), ("Difference", bridge - t["cta1"])]
    return [{"entity_id": t["entity_id"], "line_item": name, "amount_usd": value} for name, value in rows]


# ---------------------------------------------------------------- turn 2: consolidation

def consolidate(data: dict, translations: dict[str, dict], checks: list) -> dict:
    """Consolidated income statement, balance sheets, equity roll-forward and eliminations in USD."""
    prior, fy = periods(data)
    parent, subs = parent_id(data), [e for e in translations if e != parent_id(data)]
    total = lambda period, line: sum((t["bs"][period][line] for t in translations.values()), ZERO)  # noqa: E731
    income_total = lambda line: sum((t["income"][line] for t in translations.values()), ZERO)  # noqa: E731
    ic_sales = sum((dec(r["amount"]) * average_rate(data, r["denomination_currency"])
                    for r in data["data_intercompany_transactions"] if r["transaction_type"] == "SALE_OF_GOODS"), ZERO)
    ic_interest = sum((dec(r["amount"]) * average_rate(data, r["denomination_currency"])
                       for r in data["data_intercompany_transactions"] if r["transaction_type"] == "INTEREST"), ZERO)
    ic_dividends = intercompany_dividends_usd(data)
    check(checks, "Intercompany revenue equals intercompany sales", "GROUP", ic_sales,
          income_total("Revenue - intercompany"))
    check(checks, "Intercompany interest income equals intercompany interest", "GROUP", ic_interest,
          income_total("Interest income - intercompany"))
    check(checks, "Intercompany interest expense equals intercompany interest", "GROUP", ic_interest,
          -income_total("Interest expense - intercompany"))
    check(checks, "Dividend income equals intercompany dividends at spot", "GROUP", ic_dividends,
          income_total("Dividend income - intercompany"))
    income = {
        "Revenue": income_total("Revenue - third parties") + income_total("Revenue - intercompany") - ic_sales,
        "Cost of goods sold": income_total("Cost of goods sold") + ic_sales,
        "Selling general and administrative expenses": income_total("Selling general and administrative expenses"),
        "Depreciation expense": income_total("Depreciation expense"),
        "Interest expense": income_total("Interest expense - external")
        + income_total("Interest expense - intercompany") + ic_interest,
        "Foreign exchange transaction gain (loss)": income_total("Foreign exchange transaction gain (loss)"),
        "Income tax expense": income_total("Income tax expense"),
    }
    leftovers = income_total("Interest income - intercompany") - ic_interest \
        + income_total("Dividend income - intercompany") - ic_dividends
    check(checks, "No intercompany income left after eliminations", "GROUP", ZERO, leftovers)
    net_income = sum(income.values(), ZERO)
    check(checks, "Consolidated net income equals sum of entity net income less eliminations", "GROUP",
          sum((t["ni_usd"] for t in translations.values()), ZERO) - ic_dividends, net_income)
    sheets, eliminations = {}, []
    for period in (prior, fy):
        sub_capital = sum((translations[s]["bs"][period]["Share capital"] for s in subs), ZERO)
        investment = total(period, "Investment in subsidiaries")
        loan_receivable, loan_payable = total(period, "Intercompany loan receivable"), total(period, "Intercompany loan payable")
        check(checks, f"Investment equals subsidiaries' historical share capital at {period}", "GROUP",
              sub_capital, investment)
        check(checks, f"Intercompany loan receivable equals payable at {period}", "GROUP",
              loan_receivable, loan_payable)
        lines = {name: total(period, name) for name, _ in CONSOLIDATED_ASSETS}
        lines["Total assets"] = sum(lines.values(), ZERO)
        liabilities = {name: total(period, name) for name, _ in CONSOLIDATED_LIABILITIES}
        equity = {"Share capital": total(period, "Share capital") - sub_capital,
                  "Retained earnings": total(period, "Retained earnings"),
                  "Accumulated other comprehensive income": total(period, "Cumulative translation adjustment")}
        sheet = {**lines, **liabilities, "Total liabilities": sum(liabilities.values(), ZERO), **equity,
                 "Total equity": sum(equity.values(), ZERO)}
        sheet["Total liabilities and equity"] = sheet["Total liabilities"] + sheet["Total equity"]
        check(checks, f"Consolidated balance sheet balances at {period}", "GROUP",
              sheet["Total assets"], sheet["Total liabilities and equity"])
        sheets[period] = sheet
        eliminations += [
            {"period_end": period, "elimination": "Investment in subsidiaries vs share capital",
             "line_item": "Share capital", "amount_usd": sub_capital},
            {"period_end": period, "elimination": "Investment in subsidiaries vs share capital",
             "line_item": "Investment in subsidiaries", "amount_usd": -investment},
            {"period_end": period, "elimination": "Intercompany loan", "line_item": "Intercompany loan payable",
             "amount_usd": loan_payable},
            {"period_end": period, "elimination": "Intercompany loan", "line_item": "Intercompany loan receivable",
             "amount_usd": -loan_receivable}]
    eliminations += [
        {"period_end": fy, "elimination": "Intercompany sales of goods", "line_item": "Revenue - intercompany",
         "amount_usd": ic_sales},
        {"period_end": fy, "elimination": "Intercompany sales of goods", "line_item": "Cost of goods sold",
         "amount_usd": -ic_sales},
        {"period_end": fy, "elimination": "Intercompany interest", "line_item": "Interest income - intercompany",
         "amount_usd": ic_interest},
        {"period_end": fy, "elimination": "Intercompany interest", "line_item": "Interest expense - intercompany",
         "amount_usd": -ic_interest},
        {"period_end": fy, "elimination": "Intercompany dividends", "line_item": "Dividend income - intercompany",
         "amount_usd": ic_dividends},
        {"period_end": fy, "elimination": "Intercompany dividends", "line_item": "Dividends declared",
         "amount_usd": -ic_dividends}]
    external_dividends = external_dividends_usd(data)
    components = {
        "Share capital": (sheets[prior]["Share capital"], ZERO, ZERO, ZERO, sheets[fy]["Share capital"]),
        "Retained earnings": (sheets[prior]["Retained earnings"], net_income, -external_dividends, ZERO,
                              sheets[fy]["Retained earnings"]),
        "Accumulated other comprehensive income": (
            sheets[prior]["Accumulated other comprehensive income"], ZERO, ZERO,
            sheets[fy]["Accumulated other comprehensive income"] - sheets[prior]["Accumulated other comprehensive income"],
            sheets[fy]["Accumulated other comprehensive income"]),
    }
    components["Total equity"] = tuple(sum(values, ZERO) for values in zip(*components.values()))
    for name, (opening, ni, dividends, oci, closing) in components.items():
        check(checks, f"Equity roll-forward ties: {name}", "GROUP", closing, opening + ni + dividends + oci)
    rollforward = [{"component": name, "line_item": line, "amount_usd": value}
                   for name, values in components.items()
                   for line, value in zip(("Opening balance", "Net income", "Dividends declared",
                                           "Other comprehensive income", "Closing balance"), values)]
    return {"income": {**income, "Net income": net_income}, "sheets": sheets, "eliminations": eliminations,
            "rollforward": rollforward, "ic_dividends": ic_dividends, "external_dividends": external_dividends}


# ---------------------------------------------------------------- turn 3: cash flow and PP&E

def ppe_movements(data: dict, entity_id: str) -> dict[tuple[str, str], Decimal]:
    """(component, movement) -> local amount from the fixed-asset sub-ledger."""
    return {(r["component"], r["movement"]): dec(r["amount_lc"]) for r in data["data_ppe_rollforward_lc"]
            if r["entity_id"] == entity_id}


def intercompany_loan_noncash_lc(data: dict, entity_id: str, t: dict) -> Decimal:
    """Non-cash remeasurement loss (+) / gain (-) on intercompany loans in local currency (v1: no principal moves)."""
    prior, fy = periods(data)
    amounts = {r["as_of"]: dec(r["amount"]) for r in data["data_intercompany_balances"]
               if entity_id in (r["creditor_entity_id"], r["debtor_entity_id"])}
    if amounts and amounts.get(prior) != amounts.get(fy):
        raise NotImplementedError("v1 solver assumes no intercompany loan principal cash flows")
    payable_increase = -(t["tb1"].get("2700", ZERO) - t["tb0"].get("2700", ZERO))
    receivable_increase = t["tb1"].get("1700", ZERO) - t["tb0"].get("1700", ZERO)
    return payable_increase - receivable_increase


def entity_cash_flow(data: dict, t: dict, checks: list) -> dict:
    """Indirect cash flow of one entity in local currency and in USD, with its FX effect on cash."""
    tb0, tb1, e = t["tb0"], t["tb1"], t["entity_id"]
    delta = lambda account: tb1.get(account, ZERO) - tb0.get(account, ZERO)  # noqa: E731
    ppe = ppe_movements(data, e)
    lc = {"Net income": t["ni_lc"], "Depreciation expense": -ppe[("ACCUMULATED_DEPRECIATION", "DEPRECIATION")],
          "Other non-cash items": intercompany_loan_noncash_lc(data, e, t),
          "Change in trade receivables": -delta("1100"), "Change in inventories": -delta("1200"),
          "Change in trade payables": -delta("2000"), "Change in income taxes payable": -delta("2100"),
          "Capital expenditures": -ppe[("GROSS", "ADDITIONS")],
          "Proceeds from (repayment of) long-term debt": -delta("2500")}
    usd = {name: value * t["avg"] for name, value in lc.items()}
    usd["Net income"] = t["ni_usd"]
    spot_usd = sum((amount * spot for _, amount, spot in t["spot_flows"]), ZERO)
    paid_usd = contributions_paid_usd(data, e)
    flows_usd = sum(usd.values(), ZERO) + spot_usd - paid_usd
    flows_lc_at_average = sum(lc.values(), ZERO) - (paid_usd / t["avg"] if paid_usd else ZERO)
    cash0, cash1 = tb0.get("1000", ZERO), tb1.get("1000", ZERO)
    check(checks, "Local cash flow explains the change in cash", e, cash1 - cash0,
          sum(lc.values(), ZERO) + sum((a for _, a, _ in t["spot_flows"]), ZERO) - (paid_usd / t["avg"] if paid_usd else ZERO))
    fx_residual = cash1 * t["c1"] - cash0 * t["c0"] - flows_usd
    analytic = {"Opening cash x (C1 - C0)": cash0 * (t["c1"] - t["c0"]),
                "Average-rate flows x (C1 - average)": flows_lc_at_average * (t["c1"] - t["avg"]),
                "Spot-rate flows x (C1 - spot)": sum((a * (t["c1"] - s) for _, a, s in t["spot_flows"]), ZERO)}
    fx_analytic = sum(analytic.values(), ZERO)
    check(checks, "FX effect on cash equals analytical formula", e, fx_analytic, fx_residual)
    proof = [{"entity_id": e, "line_item": name, "amount_usd": value} for name, value in analytic.items()]
    proof += [{"entity_id": e, "line_item": "FX effect (analytical)", "amount_usd": fx_analytic},
              {"entity_id": e, "line_item": "FX effect (closing cash - opening cash - translated flows)",
               "amount_usd": fx_residual}]
    return {"usd": usd, "spot_usd": spot_usd, "paid_usd": paid_usd, "fx_effect": fx_residual,
            "cash0_usd": cash0 * t["c0"], "cash1_usd": cash1 * t["c1"], "proof": proof}


def consolidated_cash_flow(translations: dict, flows: dict, consolidated: dict, checks: list) -> list[dict]:
    """Consolidated indirect cash flow statement (ASC 830-230) as ordered rows."""
    prior, fy = sorted(consolidated["sheets"])
    total = lambda name: sum((f["usd"][name] for f in flows.values()), ZERO)  # noqa: E731
    operating = [("Net income", consolidated["income"]["Net income"]),
                 *[(name, total(name)) for name in ("Depreciation expense", "Other non-cash items",
                                                    "Change in trade receivables", "Change in inventories",
                                                    "Change in trade payables", "Change in income taxes payable")]]
    cfo = sum((v for _, v in operating), ZERO)
    capex = total("Capital expenditures")
    debt = total("Proceeds from (repayment of) long-term debt")
    dividends = -consolidated["external_dividends"]
    cff = debt + dividends
    fx = sum((f["fx_effect"] for f in flows.values()), ZERO)
    net_change = cfo + capex + cff + fx
    beginning, end = consolidated["sheets"][prior]["Cash and cash equivalents"], consolidated["sheets"][fy]["Cash and cash equivalents"]
    check(checks, "Cash flow statement reconciles opening to closing cash", "GROUP", end, beginning + net_change)
    entity_total = sum((sum(f["usd"].values(), ZERO) + f["spot_usd"] - f["paid_usd"] for f in flows.values()), ZERO)
    check(checks, "Consolidated flows equal entity flows (intercompany flows net to zero)", "GROUP",
          entity_total, cfo + capex + cff)
    rows = [("Operating", name, value) for name, value in operating]
    rows += [("Operating", "Net cash from operating activities", cfo),
             ("Investing", "Capital expenditures", capex), ("Investing", "Net cash used in investing activities", capex),
             ("Financing", "Proceeds from (repayment of) long-term debt", debt),
             ("Financing", "Dividends paid to shareholders", dividends),
             ("Financing", "Net cash from financing activities", cff),
             ("Reconciliation", FX_LINE, fx), ("Reconciliation", "Net change in cash and cash equivalents", net_change),
             ("Reconciliation", "Cash and cash equivalents at beginning of year", beginning),
             ("Reconciliation", "Cash and cash equivalents at end of year", end)]
    return [{"section": s, "line_item": name, "amount_usd": value} for s, name, value in rows]


def ppe_rollforward(data: dict, translations: dict, checks: list) -> list[dict]:
    """PP&E roll-forward in USD per entity and for the group (gross, accumulated depreciation, net)."""
    prior, fy = periods(data)
    table = {}
    for e, t in translations.items():
        ppe = ppe_movements(data, e)
        for label, component in PPE_COMPONENTS:
            opening = ppe[(component, "OPENING")] * t["c0"]
            additions = ppe.get((component, "ADDITIONS"), ZERO) * t["avg"]
            depreciation = ppe.get((component, "DEPRECIATION"), ZERO) * t["avg"]
            closing = ppe[(component, "CLOSING")] * t["c1"]
            table[(e, label)] = (opening, additions, depreciation, closing - opening - additions - depreciation, closing)
        table[(e, "Net book value")] = tuple(g + a for g, a in zip(table[(e, "Gross cost")],
                                                                    table[(e, "Accumulated depreciation")]))
        for period, value in ((prior, table[(e, "Net book value")][0]), (fy, table[(e, "Net book value")][4])):
            check(checks, f"PP&E roll-forward ties to balance sheet at {period}", e,
                  t["bs"][period]["Property plant and equipment - net"], value)
    for label in ("Gross cost", "Accumulated depreciation", "Net book value"):
        table[("GROUP", label)] = tuple(sum(values, ZERO) for values in
                                        zip(*[table[(e, label)] for e in translations]))
    return [{"entity_id": e, "component": label, "line_item": line, "amount_usd": value}
            for (e, label), values in table.items() for line, value in zip(PPE_LINES, values)]


def trap_diagnostics(data: dict, translations: dict, flows: dict, consolidated: dict, cash_flow: list) -> list[dict]:
    """Size of the four turn-3 traps: correct value vs the naive shortcut, with the materiality test."""
    prior, fy = periods(data)
    line = lambda name: next(r["amount_usd"] for r in cash_flow if r["line_item"] == name)  # noqa: E731
    oci = next(r["amount_usd"] for r in consolidated["rollforward"]
               if r["component"] == "Accumulated other comprehensive income" and r["line_item"] == "Other comprehensive income")
    naive_capex = -sum((ppe_movements(data, e)[("GROSS", "CLOSING")] * t["c1"]
                        - ppe_movements(data, e)[("GROSS", "OPENING")] * t["c0"] for e, t in translations.items()), ZERO)
    dividend_gap = sum((-a * (s - t["avg"]) for t in translations.values()
                        for kind, a, s in t["spot_flows"] if kind == "dividend_paid"), ZERO)
    traps = [
        ("FX effect on cash derived from changes in the translated balance sheet (equals the OCI of the year)",
         FX_LINE, line(FX_LINE), oci),
        ("Capital expenditures taken as the change in translated gross PP&E", "Capital expenditures",
         line("Capital expenditures"), naive_capex),
        ("Intercompany dividends paid by subsidiaries translated at the average rate instead of spot",
         FX_LINE, line(FX_LINE), line(FX_LINE) - dividend_gap),
        ("Non-cash remeasurement loss on the intercompany loan not added back in operating activities",
         "Other non-cash items", line("Other non-cash items"), ZERO),
    ]
    rows = []
    for trap, affected, correct, naive in traps:
        difference = naive - correct
        share = (abs(difference) / abs(correct) if correct else Decimal("1")).quantize(Decimal("0.000001"))
        rows.append({"trap": trap, "affected_line": affected, "correct_usd": correct, "naive_usd": naive,
                     "difference_usd": difference, "difference_share_of_correct": share,
                     "material": "Y" if abs(difference) > MATERIAL_USD and share > MATERIAL_SHARE else "N"})
    return rows


# ---------------------------------------------------------------- assembly and output

def entity_rows(translations: dict, data: dict) -> tuple[list[dict], list[dict]]:
    """Entity balance sheets (both dates) and income statements in the output contract."""
    prior, fy = periods(data)
    sheets = [{"entity_id": e, "period_end": period, "line_item": line, "amount_usd": value}
              for e, t in translations.items() for period in (prior, fy) for line, value in t["bs"][period].items()]
    income = [{"entity_id": e, "line_item": line, "amount_usd": value}
              for e, t in translations.items() for line, value in t["income"].items()]
    return sheets, income


def solve(data_dir: Path = DATA_DIR) -> dict[str, list[dict]]:
    """Run all three turns; return output-file name -> rows (Decimal amounts)."""
    data, checks = load_data(data_dir), []
    translations = {e: translate_entity(data, e, checks) for e in entity_ids(data)}
    bridges = [row for t in translations.values() for row in cta_bridge(t, checks)]
    consolidated = consolidate(data, translations, checks)
    flows = {e: entity_cash_flow(data, t, checks) for e, t in translations.items()}
    cash_flow = consolidated_cash_flow(translations, flows, consolidated, checks)
    ppe = ppe_rollforward(data, translations, checks)
    failed = [c for c in checks if c["status"] != "PASS"]
    if failed:
        raise AssertionError("reference solution failed its own checks:\n" + "\n".join(
            f"  {c['entity_id']}: {c['check']} (difference {c['difference']})" for c in failed))
    sheets, income = entity_rows(translations, data)
    prior, fy = periods(data)
    return {
        "entity_balance_sheet_usd": sheets,
        "entity_income_statement_usd": income,
        "eliminations": consolidated["eliminations"],
        "consolidated_income_statement": [{"line_item": k, "amount_usd": v} for k, v in consolidated["income"].items()],
        "consolidated_balance_sheet": [{"period_end": p, "line_item": k, "amount_usd": v}
                                       for p in (prior, fy) for k, v in consolidated["sheets"][p].items()],
        "equity_rollforward": consolidated["rollforward"],
        "consolidated_cash_flow": cash_flow,
        "ppe_rollforward_usd": ppe,
        "checks": checks,
        "proofs/cta_bridge": bridges,
        "proofs/fx_effect_on_cash": [row for f in flows.values() for row in f["proof"]],
        "proofs/trap_diagnostics": trap_diagnostics(data, translations, flows, consolidated, cash_flow),
    }


TURN_FILES = {
    1: ("entity_balance_sheet_usd", "entity_income_statement_usd", "checks"),
    2: ("entity_balance_sheet_usd", "entity_income_statement_usd", "eliminations", "consolidated_income_statement",
        "consolidated_balance_sheet", "equity_rollforward", "checks"),
    3: ("entity_balance_sheet_usd", "entity_income_statement_usd", "eliminations", "consolidated_income_statement",
        "consolidated_balance_sheet", "equity_rollforward", "consolidated_cash_flow", "ppe_rollforward_usd", "checks"),
}


def format_decimal(value: object) -> str:
    """Exact plain-notation text for Decimals; other values unchanged."""
    if not isinstance(value, Decimal):
        return str(value)
    text = format(value.normalize(), "f")
    return "0" if text in ("-0", "0E+0") else text


def write_rows(path: Path, rows: list[dict]) -> None:
    """Write rows to CSV (UTF-8, LF, exact decimals)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(rows[0].keys())
        writer.writerows([format_decimal(v) for v in row.values()] for row in rows)


def write_answer_key(results: dict[str, list[dict]], out_dir: Path = ANSWER_DIR) -> list[Path]:
    """Write turn1..3 and proofs folders; return the written paths."""
    written = []
    for turn, names in TURN_FILES.items():
        for name in names:
            path = Path(out_dir) / f"turn{turn}" / f"{name}.csv"
            write_rows(path, results[name])
            written.append(path)
    for name in (n for n in results if n.startswith("proofs/")):
        path = Path(out_dir) / f"{name}.csv"
        write_rows(path, results[name])
        written.append(path)
    return written


def print_table(title: str, rows: list[dict]) -> None:
    """Print rows as an aligned text table."""
    print(f"\n{title}")
    columns = list(rows[0])
    texts = [[format_decimal(r[c]) for c in columns] for r in rows]
    widths = [max(len(c), *(len(t[i]) for t in texts)) for i, c in enumerate(columns)]
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    for t in texts:
        print("  ".join(v.rjust(w) if v.lstrip("-").replace(".", "", 1).isdigit() else v.ljust(w)
                        for v, w in zip(t, widths)))


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=DATA_DIR)
    parser.add_argument("--out", type=Path, default=ANSWER_DIR)
    args = parser.parse_args()
    results = solve(args.data)
    paths = write_answer_key(results, args.out)
    print_table("Consolidated income statement FY2025 (USD)", results["consolidated_income_statement"])
    print_table("Consolidated balance sheet (USD)", results["consolidated_balance_sheet"])
    print_table("Consolidated cash flow statement FY2025 (USD)", results["consolidated_cash_flow"])
    print_table("Trap diagnostics", results["proofs/trap_diagnostics"])
    print(f"\n{len(results['checks'])} checks PASS; {len(paths)} files written to {args.out}")


if __name__ == "__main__":
    main()
