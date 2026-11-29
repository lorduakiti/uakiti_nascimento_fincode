"""
FY2025 Year-End Close and Consolidation - Step 1: Entity Translation to USD
Translates each entity's trial balances into USD using the current-rate method (ASC 830-30).
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')


# ============================================================
# Data Loading Functions
# ============================================================

def load_entities(path: Path) -> pd.DataFrame:
    """Load entity master data."""
    return pd.read_csv(path)


def load_chart_of_accounts(path: Path) -> pd.DataFrame:
    """Load chart of accounts."""
    df = pd.read_csv(path)
    df['account_id'] = df['account_id'].astype(str)
    return df


def load_trial_balances(path: Path) -> pd.DataFrame:
    """Load trial balances."""
    df = pd.read_csv(path)
    df['account_id'] = df['account_id'].astype(str)
    return df


def load_fx_rates(path: Path) -> pd.DataFrame:
    """Load FX rates."""
    return pd.read_csv(path)


def load_opening_translated_equity(path: Path) -> pd.DataFrame:
    """Load opening translated equity (2024-12-31)."""
    return pd.read_csv(path)


def load_equity_events(path: Path) -> pd.DataFrame:
    """Load 2025 equity events (dividends, capital contributions)."""
    return pd.read_csv(path)


def load_intercompany_balances(path: Path) -> pd.DataFrame:
    """Load intercompany balances."""
    return pd.read_csv(path)


def load_intercompany_transactions(path: Path) -> pd.DataFrame:
    """Load intercompany transactions."""
    return pd.read_csv(path)


def load_ppe_rollforward(path: Path) -> pd.DataFrame:
    """Load PPE rollforward in local currency."""
    return pd.read_csv(path)


def load_all_data(data_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load all input CSV files."""
    return {
        'entities': load_entities(data_dir / 'data_entities.csv'),
        'coa': load_chart_of_accounts(data_dir / 'data_chart_of_accounts.csv'),
        'tb': load_trial_balances(data_dir / 'data_trial_balances.csv'),
        'fx': load_fx_rates(data_dir / 'data_fx_rates.csv'),
        'opening_equity': load_opening_translated_equity(data_dir / 'data_opening_translated_equity.csv'),
        'equity_events': load_equity_events(data_dir / 'data_equity_events.csv'),
        'ic_balances': load_intercompany_balances(data_dir / 'data_intercompany_balances.csv'),
        'ic_transactions': load_intercompany_transactions(data_dir / 'data_intercompany_transactions.csv'),
        'ppe_rollforward': load_ppe_rollforward(data_dir / 'data_ppe_rollforward_lc.csv'),
    }


# ============================================================
# FX Rate Helpers
# ============================================================

def get_fx_rate(fx_df: pd.DataFrame, currency: str, rate_type: str, rate_date: str, period_start: str = '') -> float:
    """Get FX rate for a currency/date combination."""
    mask = (fx_df['currency'] == currency) & (fx_df['rate_type'] == rate_type) & (fx_df['rate_date'] == rate_date)
    if period_start:
        mask = mask & (fx_df['period_start'] == period_start)
    result = fx_df[mask]
    if len(result) == 0:
        raise ValueError(f"FX rate not found: currency={currency}, rate_type={rate_type}, rate_date={rate_date}, period_start={period_start}")
    return float(result['usd_per_unit'].iloc[0])


def get_closing_rate(fx_df: pd.DataFrame, currency: str, date: str) -> float:
    """Get closing rate for a currency at a date."""
    return get_fx_rate(fx_df, currency, 'CLOSING', date)


def get_average_rate(fx_df: pd.DataFrame, currency: str, period_end: str, period_start: str) -> float:
    """Get average rate for a currency over a period."""
    return get_fx_rate(fx_df, currency, 'AVERAGE', period_end, period_start)


def get_spot_rate(fx_df: pd.DataFrame, currency: str, date: str) -> float:
    """Get spot rate for a currency at a date."""
    return get_fx_rate(fx_df, currency, 'SPOT', date)


# ============================================================
# Translation Logic
# ============================================================

def get_entity_functional_currency(entities_df: pd.DataFrame, entity_id: str) -> str:
    """Get functional currency for an entity."""
    row = entities_df[entities_df['entity_id'] == entity_id]
    if len(row) == 0:
        raise ValueError(f"Entity {entity_id} not found")
    return row['functional_currency'].iloc[0]


# Account category definitions (as strings)
ASSET_ACCOUNTS = {'1000', '1100', '1200', '1500', '1510', '1600', '1700'}
LIABILITY_ACCOUNTS = {'2000', '2100', '2500', '2700'}
EQUITY_ACCOUNTS = {'3000', '3100', '3150'}
BS_ACCOUNTS = ASSET_ACCOUNTS | LIABILITY_ACCOUNTS | EQUITY_ACCOUNTS


def is_income_statement_account(account_id: str) -> bool:
    """Check if account is an income statement account (>= 4000)."""
    try:
        return int(account_id) >= 4000
    except ValueError:
        return False


def translate_trial_balance(
    tb_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    entities_df: pd.DataFrame,
    entity_id: str,
    period_end: str,
    tb_stage: str
) -> pd.DataFrame:
    """
    Translate a trial balance from local currency to USD.
    Returns DataFrame with columns: entity_id, period_end, tb_stage, account_id, currency, amount_lc, amount_usd, rate
    """
    entity_tb = tb_df[(tb_df['entity_id'] == entity_id) & 
                       (tb_df['period_end'] == period_end) & 
                       (tb_df['tb_stage'] == tb_stage)].copy()
    
    if len(entity_tb) == 0:
        return pd.DataFrame()
    
    func_currency = get_entity_functional_currency(entities_df, entity_id)
    
    # Determine rate for each account
    def get_rate(row):
        account_id = row['account_id']
        currency = row['currency']
        
        # USD entity - no translation needed
        if func_currency == 'USD':
            return 1.0
        
        # Balance sheet accounts use closing rate
        if account_id in BS_ACCOUNTS:
            return get_closing_rate(fx_df, currency, period_end)
        # Income statement accounts use average rate (2025 only)
        elif is_income_statement_account(account_id):
            return get_average_rate(fx_df, currency, '2025-12-31', '2025-01-01')
        else:
            return get_closing_rate(fx_df, currency, period_end)
    
    entity_tb['rate'] = entity_tb.apply(get_rate, axis=1)
    entity_tb['amount_usd'] = entity_tb['amount_lc'] * entity_tb['rate']
    
    return entity_tb


def compute_net_income_usd(
    translated_tb: pd.DataFrame,
    coa_df: pd.DataFrame
) -> float:
    """Compute net income in USD from translated income statement accounts."""
    is_account_ids = set(coa_df[coa_df['statement'] == 'IS']['account_id'].tolist())
    is_tb = translated_tb[translated_tb['account_id'].isin(is_account_ids)]
    # In TB: revenues are credits (negative), expenses are debits (positive)
    # Net income = Revenues - Expenses = -sum(all IS account balances)
    return -is_tb['amount_usd'].sum()


def get_dividends_usd(
    equity_events_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    entity_id: str
) -> float:
    """Get total dividends paid by entity in USD."""
    divs = equity_events_df[(equity_events_df['entity_id'] == entity_id) & 
                            (equity_events_df['event_type'] == 'DIVIDEND')]
    total_usd = 0.0
    for _, row in divs.iterrows():
        spot_rate = get_spot_rate(fx_df, row['currency'], row['event_date'])
        total_usd += row['amount'] * spot_rate
    return total_usd


def get_capital_contributions_usd(
    equity_events_df: pd.DataFrame,
    fx_df: pd.DataFrame,
    entity_id: str
) -> float:
    """Get total capital contributions received by entity in USD."""
    contribs = equity_events_df[(equity_events_df['entity_id'] == entity_id) & 
                                (equity_events_df['event_type'] == 'CAPITAL_CONTRIBUTION')]
    total_usd = 0.0
    for _, row in contribs.iterrows():
        spot_rate = get_spot_rate(fx_df, row['currency'], row['event_date'])
        total_usd += row['amount'] * spot_rate
    return total_usd


def get_opening_equity_usd(
    opening_equity_df: pd.DataFrame,
    entity_id: str,
    component: str
) -> float:
    """Get opening equity component in USD."""
    row = opening_equity_df[(opening_equity_df['entity_id'] == entity_id) & 
                            (opening_equity_df['as_of'] == '2024-12-31') & 
                            (opening_equity_df['component'] == component)]
    if len(row) == 0:
        return 0.0
    return float(row['amount_usd'].iloc[0])


def compute_equity_components(
    entity_id: str,
    func_currency: str,
    fx_df: pd.DataFrame,
    opening_equity_df: pd.DataFrame,
    equity_events_df: pd.DataFrame,
    translated_tb_2025: pd.DataFrame,
    coa_df: pd.DataFrame
) -> Dict[str, float]:
    """
    Compute equity components for 2025-12-31 post-closing balance sheet.
    Returns dict with share_capital_usd, retained_earnings_usd, net_income_usd, dividends_usd, etc.
    """
    # Opening equity from prior year (2024-12-31) - already in USD at historical rates
    opening_share_capital = get_opening_equity_usd(opening_equity_df, entity_id, 'SHARE_CAPITAL')
    opening_retained_earnings = get_opening_equity_usd(opening_equity_df, entity_id, 'RETAINED_EARNINGS')
    opening_cta = get_opening_equity_usd(opening_equity_df, entity_id, 'CTA')
    
    # 2025 net income (USD) - translated at average rate
    net_income_usd = compute_net_income_usd(translated_tb_2025, coa_df)
    
    # 2025 dividends (USD) - at spot rate on declaration date
    dividends_usd = get_dividends_usd(equity_events_df, fx_df, entity_id)
    
    # 2025 capital contributions (USD) - at spot rate on contribution date
    contributions_usd = get_capital_contributions_usd(equity_events_df, fx_df, entity_id)
    
    # Share capital at 2025-12-31 = opening (historical) + contributions at spot
    share_capital_usd = opening_share_capital + contributions_usd
    
    # Retained earnings at 2025-12-31 = opening RE (historical) + net income - dividends
    retained_earnings_usd = opening_retained_earnings + net_income_usd - dividends_usd
    
    return {
        'share_capital_usd': share_capital_usd,
        'retained_earnings_usd': retained_earnings_usd,
        'net_income_usd': net_income_usd,
        'dividends_usd': dividends_usd,
        'contributions_usd': contributions_usd,
        'opening_share_capital': opening_share_capital,
        'opening_retained_earnings': opening_retained_earnings,
        'opening_cta': opening_cta
    }


def build_translated_balance_sheet(
    entity_id: str,
    period_end: str,
    translated_tb: pd.DataFrame,
    equity_components: Dict[str, float],
    total_assets_usd: float,
    total_liabilities_usd: float,
    cta_usd: float,
    coa_df: pd.DataFrame
) -> List[Dict]:
    """
    Build translated balance sheet line items for an entity at a date.
    Returns list of dicts with keys: entity_id, period_end, line_item, amount_usd
    Per requirements: Assets, liabilities and equity shown as positive numbers; 
    a debit (loss) CTA is negative.
    """
    line_items = [
        ('Cash and cash equivalents', '1000', 'asset'),
        ('Trade receivables', '1100', 'asset'),
        ('Inventories', '1200', 'asset'),
        ('Property plant and equipment - net', 'PPE_NET', 'asset'),
        ('Investment in subsidiaries', '1600', 'asset'),
        ('Intercompany loan receivable', '1700', 'asset'),
        ('Total assets', 'TOTAL_ASSETS', 'asset'),
        ('Trade payables', '2000', 'liability'),
        ('Income taxes payable', '2100', 'liability'),
        ('Long-term debt', '2500', 'liability'),
        ('Intercompany loan payable', '2700', 'liability'),
        ('Total liabilities', 'TOTAL_LIABILITIES', 'liability'),
        ('Share capital', '3000', 'equity'),
        ('Retained earnings', '3100', 'equity'),
        ('Cumulative translation adjustment', 'CTA', 'cta'),
        ('Total equity', 'TOTAL_EQUITY', 'equity'),
        ('Total liabilities and equity', 'TOTAL_L_E', 'total_l_e'),
    ]
    
    results = []
    
    # Helper to get account amount from translated TB (for asset/liability accounts only)
    def get_account_amount(account_id: str) -> float:
        row = translated_tb[translated_tb['account_id'] == account_id]
        if len(row) == 0:
            return 0.0
        return float(row['amount_usd'].iloc[0])
    
    # PPE net = gross (1500) + accumulated depreciation (1510, which is negative)
    ppe_gross = get_account_amount('1500')
    ppe_accum_depr = get_account_amount('1510')
    ppe_net = ppe_gross + ppe_accum_depr  # accum_depr is already negative
    
    # Use appropriate equity values based on period
    if period_end == '2024-12-31':
        share_capital_usd = equity_components['opening_share_capital']
        retained_earnings_usd = equity_components['opening_retained_earnings']
    else:  # 2025-12-31
        share_capital_usd = equity_components['share_capital_usd']
        retained_earnings_usd = equity_components['retained_earnings_usd']
    
    total_equity_usd = share_capital_usd + retained_earnings_usd + cta_usd
    total_l_e_usd = total_liabilities_usd + total_equity_usd
    
    for line_item, account_id, category in line_items:
        if account_id == 'PPE_NET':
            amount = ppe_net
        elif account_id == 'TOTAL_ASSETS':
            amount = total_assets_usd
        elif account_id == 'TOTAL_LIABILITIES':
            amount = total_liabilities_usd
        elif account_id == '3000':  # Share capital
            amount = share_capital_usd
        elif account_id == '3100':  # Retained earnings
            amount = retained_earnings_usd
        elif account_id == 'CTA':
            amount = cta_usd
        elif account_id == 'TOTAL_EQUITY':
            amount = total_equity_usd
        elif account_id == 'TOTAL_L_E':
            amount = total_l_e_usd
        else:
            amount = get_account_amount(account_id)
        
        # Presentation: assets, liabilities, equity as positive; CTA keeps sign (debit/loss = negative)
        if category in ('asset', 'liability', 'equity', 'total_l_e'):
            display_amount = abs(amount)
        else:  # CTA
            display_amount = amount  # Keep sign: negative = debit/loss
        
        results.append({
            'entity_id': entity_id,
            'period_end': period_end,
            'line_item': line_item,
            'amount_usd': round(display_amount, 2)
        })
    
    return results


def build_translated_income_statement(
    entity_id: str,
    translated_tb: pd.DataFrame,
    coa_df: pd.DataFrame
) -> List[Dict]:
    """
    Build translated income statement for an entity.
    Returns list of dicts with keys: entity_id, line_item, amount_usd
    """
    is_accounts = coa_df[coa_df['statement'] == 'IS'].sort_values('account_id')
    results = []
    
    for _, acct in is_accounts.iterrows():
        account_id = acct['account_id']
        account_name = acct['account_name']
        row = translated_tb[translated_tb['account_id'] == account_id]
        amount_usd = float(row['amount_usd'].iloc[0]) if len(row) > 0 else 0.0
        
        # Revenue accounts are credits (negative in TB) -> show as positive
        # Expense accounts are debits (positive in TB) -> show as negative
        if acct['account_type'] == 'REVENUE':
            display_amount = -amount_usd  # Make revenues positive
        else:
            display_amount = -amount_usd  # Make expenses negative
        
        results.append({
            'entity_id': entity_id,
            'line_item': account_name,
            'amount_usd': round(display_amount, 2)
        })
    
    # Net income row
    net_income = compute_net_income_usd(translated_tb, coa_df)
    results.append({
        'entity_id': entity_id,
        'line_item': 'Net income',
        'amount_usd': round(net_income, 2)
    })
    
    return results


# ============================================================
# Validation Checks
# ============================================================

def run_validation_checks(
    data: Dict[str, pd.DataFrame],
    bs_results: List[Dict],
    is_results: List[Dict],
    equity_data: Dict[str, Dict]
) -> List[Dict]:
    """Run all validation checks."""
    checks = []
    tb_df = data['tb']
    opening_equity_df = data['opening_equity']
    entities_df = data['entities']
    fx_df = data['fx']
    coa_df = data['coa']
    
    bs_df = pd.DataFrame(bs_results)
    
    # Check 1: Every trial balance sums to zero (in LC)
    for entity_id in entities_df['entity_id'].tolist():
        for period_end in ['2024-12-31', '2025-12-31']:
            for tb_stage in ['POST_CLOSING', 'PRE_CLOSING']:
                entity_tb = tb_df[(tb_df['entity_id'] == entity_id) & 
                                   (tb_df['period_end'] == period_end) & 
                                   (tb_df['tb_stage'] == tb_stage)]
                if len(entity_tb) > 0:
                    tb_sum = entity_tb['amount_lc'].sum()
                    checks.append({
                        'check': f'TB sums to zero - {entity_id} {period_end} {tb_stage}',
                        'entity_id': entity_id,
                        'expected': 0.0,
                        'actual': round(tb_sum, 2),
                        'difference': round(tb_sum, 2),
                        'status': 'PASS' if abs(tb_sum) < 0.01 else 'FAIL'
                    })
    
    # Check 2: Every translated balance sheet balances at both dates
    # In presentation format: Total Assets = Total Liabilities and Equity (both positive)
    for entity_id in entities_df['entity_id'].tolist():
        for period_end in ['2024-12-31', '2025-12-31']:
            entity_bs = bs_df[(bs_df['entity_id'] == entity_id) & (bs_df['period_end'] == period_end)]
            if len(entity_bs) > 0:
                total_assets_row = entity_bs[entity_bs['line_item'] == 'Total assets']
                total_l_e_row = entity_bs[entity_bs['line_item'] == 'Total liabilities and equity']
                if len(total_assets_row) > 0 and len(total_l_e_row) > 0:
                    total_assets = total_assets_row['amount_usd'].iloc[0]
                    total_l_e = total_l_e_row['amount_usd'].iloc[0]
                    diff = total_assets - total_l_e
                    checks.append({
                        'check': f'BS balances - {entity_id} {period_end}',
                        'entity_id': entity_id,
                        'expected': round(total_l_e, 2),
                        'actual': round(total_assets, 2),
                        'difference': round(diff, 2),
                        'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
                    })
    
    # Check 3: 2024-12-31 CTA computed equals CTA in opening_translated_equity
    for entity_id in entities_df['entity_id'].tolist():
        expected_cta = get_opening_equity_usd(opening_equity_df, entity_id, 'CTA')
        entity_bs_2024 = bs_df[(bs_df['entity_id'] == entity_id) & (bs_df['period_end'] == '2024-12-31')]
        cta_row = entity_bs_2024[entity_bs_2024['line_item'] == 'Cumulative translation adjustment']
        if len(cta_row) > 0:
            actual_cta = cta_row['amount_usd'].iloc[0]
            diff = actual_cta - expected_cta
            checks.append({
                'check': f'2024-12-31 CTA matches opening equity - {entity_id}',
                'entity_id': entity_id,
                'expected': round(expected_cta, 2),
                'actual': round(actual_cta, 2),
                'difference': round(diff, 2),
                'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
            })
    
    # Check 4: Income statement nets to net income
    for entity_id in entities_df['entity_id'].tolist():
        entity_is = [r for r in is_results if r['entity_id'] == entity_id]
        is_accounts = [r for r in entity_is if r['line_item'] != 'Net income']
        net_income_row = [r for r in entity_is if r['line_item'] == 'Net income']
        if len(net_income_row) > 0:
            sum_is = sum(r['amount_usd'] for r in is_accounts)
            net_income = net_income_row[0]['amount_usd']
            diff = sum_is - net_income
            checks.append({
                'check': f'IS nets to net income - {entity_id}',
                'entity_id': entity_id,
                'expected': round(net_income, 2),
                'actual': round(sum_is, 2),
                'difference': round(diff, 2),
                'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
            })
    
    return checks


# ============================================================
# Main Processing
# ============================================================

def process_entity(
    entity_id: str,
    data: Dict[str, pd.DataFrame]
) -> Tuple[List[Dict], List[Dict], Dict]:
    """
    Process a single entity: translate TBs, compute equity, build BS and IS.
    Returns: (bs_rows, is_rows, equity_components)
    """
    entities_df = data['entities']
    coa_df = data['coa']
    fx_df = data['fx']
    opening_equity_df = data['opening_equity']
    equity_events_df = data['equity_events']
    tb_df = data['tb']
    
    func_currency = get_entity_functional_currency(entities_df, entity_id)
    
    # Translate 2024-12-31 TB (POST_CLOSING)
    tb_2024 = translate_trial_balance(tb_df, fx_df, entities_df, entity_id, '2024-12-31', 'POST_CLOSING')
    
    # Translate 2025-12-31 TB (PRE_CLOSING)
    tb_2025 = translate_trial_balance(tb_df, fx_df, entities_df, entity_id, '2025-12-31', 'PRE_CLOSING')
    
    # Compute equity components for 2025
    equity_components = compute_equity_components(
        entity_id, func_currency, fx_df, opening_equity_df, equity_events_df,
        tb_2025, coa_df
    )
    
    # Compute total assets and liabilities for 2024-12-31 (exclude equity accounts)
    tb_2024_assets = tb_2024[tb_2024['account_id'].isin(ASSET_ACCOUNTS)]
    tb_2024_liabilities = tb_2024[tb_2024['account_id'].isin(LIABILITY_ACCOUNTS)]
    
    total_assets_2024 = tb_2024_assets['amount_usd'].sum()
    total_liabilities_2024 = tb_2024_liabilities['amount_usd'].sum()
    
    # For 2024, CTA is the plug: Assets + Liabilities + SC + RE + CTA = 0 (TB sign convention)
    # Assets are positive, Liabilities/SC/RE are negative (credits)
    # CTA = -Assets - Liabilities - SC - RE
    cta_2024 = -total_assets_2024 - total_liabilities_2024 - equity_components['opening_share_capital'] - equity_components['opening_retained_earnings']
    
    # Build 2024-12-31 balance sheet
    bs_2024 = build_translated_balance_sheet(
        entity_id, '2024-12-31', tb_2024,
        equity_components,
        total_assets_2024, total_liabilities_2024, cta_2024, coa_df
    )
    
    # Compute total assets and liabilities for 2025-12-31 (exclude equity accounts)
    tb_2025_assets = tb_2025[tb_2025['account_id'].isin(ASSET_ACCOUNTS)]
    tb_2025_liabilities = tb_2025[tb_2025['account_id'].isin(LIABILITY_ACCOUNTS)]
    
    total_assets_2025 = tb_2025_assets['amount_usd'].sum()
    total_liabilities_2025 = tb_2025_liabilities['amount_usd'].sum()
    
    # For 2025, CTA is the plug: Assets + Liabilities + SC + RE + CTA = 0 (TB sign convention)
    share_capital_2025 = equity_components['share_capital_usd']
    retained_earnings_2025 = equity_components['retained_earnings_usd']
    cta_2025 = -total_assets_2025 - total_liabilities_2025 - share_capital_2025 - retained_earnings_2025
    
    # Build 2025-12-31 balance sheet (post-closing)
    bs_2025 = build_translated_balance_sheet(
        entity_id, '2025-12-31', tb_2025,
        equity_components,
        total_assets_2025, total_liabilities_2025, cta_2025, coa_df
    )
    
    # Build 2025 income statement
    is_2025 = build_translated_income_statement(entity_id, tb_2025, coa_df)
    
    return bs_2024 + bs_2025, is_2025, equity_components


def print_table(title: str, df: pd.DataFrame, max_rows: int = 200):
    """Print a formatted table to terminal."""
    print(f"\n{'='*80}")
    print(f"{title}")
    print(f"{'='*80}")
    if len(df) == 0:
        print("(empty)")
        return
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 200)
    pd.set_option('display.max_rows', max_rows)
    pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
    print(df.to_string(index=False))
    print()


def main():
    """Main entry point."""
    data_dir = Path('data')
    output_dir = Path('output/turn1')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load all data
    print("Loading data...")
    data = load_all_data(data_dir)
    
    entities_df = data['entities']
    entity_ids = entities_df['entity_id'].tolist()
    
    all_bs_rows = []
    all_is_rows = []
    all_equity_data = {}
    
    # Process each entity
    for entity_id in entity_ids:
        print(f"Processing {entity_id}...")
        bs_rows, is_rows, equity_components = process_entity(entity_id, data)
        all_bs_rows.extend(bs_rows)
        all_is_rows.extend(is_rows)
        all_equity_data[entity_id] = equity_components
    
    # Create DataFrames
    bs_df = pd.DataFrame(all_bs_rows)
    is_df = pd.DataFrame(all_is_rows)
    
    # Run validation checks
    checks = run_validation_checks(data, all_bs_rows, all_is_rows, all_equity_data)
    checks_df = pd.DataFrame(checks)
    
    # Print results
    print_table("ENTITY BALANCE SHEETS (USD)", bs_df)
    print_table("ENTITY INCOME STATEMENTS (USD)", is_df)
    print_table("VALIDATION CHECKS", checks_df)
    
    # Save outputs
    bs_df.to_csv(output_dir / 'entity_balance_sheet_usd.csv', index=False, float_format='%.2f')
    is_df.to_csv(output_dir / 'entity_income_statement_usd.csv', index=False, float_format='%.2f')
    checks_df.to_csv(output_dir / 'checks.csv', index=False, float_format='%.2f')
    
    print(f"\nOutput files saved to {output_dir}/")
    print("  - entity_balance_sheet_usd.csv")
    print("  - entity_income_statement_usd.csv")
    print("  - checks.csv")


if __name__ == '__main__':
    main()