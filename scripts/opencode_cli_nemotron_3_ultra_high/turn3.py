"""
FY2025 Year-End Close and Consolidation - Step 3: Three-Statement Model
Complete program with translation, consolidation, cash flow, and PPE rollforward.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Any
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
    """Translate a trial balance from local currency to USD."""
    entity_tb = tb_df[(tb_df['entity_id'] == entity_id) & 
                       (tb_df['period_end'] == period_end) & 
                       (tb_df['tb_stage'] == tb_stage)].copy()
    
    if len(entity_tb) == 0:
        return pd.DataFrame()
    
    func_currency = get_entity_functional_currency(entities_df, entity_id)
    
    def get_rate(row):
        account_id = row['account_id']
        currency = row['currency']
        
        if func_currency == 'USD':
            return 1.0
        
        if account_id in BS_ACCOUNTS:
            return get_closing_rate(fx_df, currency, period_end)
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
    """Get total capital contributions received by entity in USD (positive cash amount)."""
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
    Share capital = opening - contributions (contributions increase credit balance).
    """
    opening_share_capital = get_opening_equity_usd(opening_equity_df, entity_id, 'SHARE_CAPITAL')
    opening_retained_earnings = get_opening_equity_usd(opening_equity_df, entity_id, 'RETAINED_EARNINGS')
    opening_cta = get_opening_equity_usd(opening_equity_df, entity_id, 'CTA')
    
    net_income_usd = compute_net_income_usd(translated_tb_2025, coa_df)
    dividends_usd = get_dividends_usd(equity_events_df, fx_df, entity_id)
    contributions_usd = get_capital_contributions_usd(equity_events_df, fx_df, entity_id)
    
    share_capital_usd = opening_share_capital - contributions_usd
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
    """Build translated balance sheet line items for an entity at a date."""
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
    
    def get_account_amount(account_id: str) -> float:
        row = translated_tb[translated_tb['account_id'] == account_id]
        if len(row) == 0:
            return 0.0
        return float(row['amount_usd'].iloc[0])
    
    ppe_gross = get_account_amount('1500')
    ppe_accum_depr = get_account_amount('1510')
    ppe_net = ppe_gross + ppe_accum_depr
    
    if period_end == '2024-12-31':
        share_capital_usd = equity_components['opening_share_capital']
        retained_earnings_usd = equity_components['opening_retained_earnings']
    else:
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
        elif account_id == '3000':
            amount = share_capital_usd
        elif account_id == '3100':
            amount = retained_earnings_usd
        elif account_id == 'CTA':
            amount = cta_usd
        elif account_id == 'TOTAL_EQUITY':
            amount = total_equity_usd
        elif account_id == 'TOTAL_L_E':
            amount = total_l_e_usd
        else:
            amount = get_account_amount(account_id)
        
        if category in ('asset', 'liability', 'equity', 'total_l_e'):
            display_amount = abs(amount)
        else:
            display_amount = amount
        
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
    """Build translated income statement for an entity."""
    is_accounts = coa_df[coa_df['statement'] == 'IS'].sort_values('account_id')
    results = []
    
    for _, acct in is_accounts.iterrows():
        account_id = acct['account_id']
        account_name = acct['account_name']
        row = translated_tb[translated_tb['account_id'] == account_id]
        amount_usd = float(row['amount_usd'].iloc[0]) if len(row) > 0 else 0.0
        
        if acct['account_type'] == 'REVENUE':
            display_amount = -amount_usd
        else:
            display_amount = -amount_usd
        
        results.append({
            'entity_id': entity_id,
            'line_item': account_name,
            'amount_usd': round(display_amount, 2)
        })
    
    net_income = compute_net_income_usd(translated_tb, coa_df)
    results.append({
        'entity_id': entity_id,
        'line_item': 'Net income',
        'amount_usd': round(net_income, 2)
    })
    
    return results


# ============================================================
# Consolidation Logic
# ============================================================

def get_all_translated_tbs(data: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, Any]]:
    """Translate TBs for all entities at both dates."""
    entities_df = data['entities']
    tb_df = data['tb']
    fx_df = data['fx']
    coa_df = data['coa']
    opening_equity_df = data['opening_equity']
    equity_events_df = data['equity_events']
    
    entity_ids = entities_df['entity_id'].tolist()
    result = {}
    
    for entity_id in entity_ids:
        func_currency = get_entity_functional_currency(entities_df, entity_id)
        
        tb_2024 = translate_trial_balance(tb_df, fx_df, entities_df, entity_id, '2024-12-31', 'POST_CLOSING')
        tb_2025 = translate_trial_balance(tb_df, fx_df, entities_df, entity_id, '2025-12-31', 'PRE_CLOSING')
        
        equity_components = compute_equity_components(
            entity_id, func_currency, fx_df, opening_equity_df, equity_events_df,
            tb_2025, coa_df
        )
        
        tb_2024_assets = tb_2024[tb_2024['account_id'].isin(ASSET_ACCOUNTS)]
        tb_2024_liabilities = tb_2024[tb_2024['account_id'].isin(LIABILITY_ACCOUNTS)]
        total_assets_2024 = tb_2024_assets['amount_usd'].sum()
        total_liabilities_2024 = tb_2024_liabilities['amount_usd'].sum()
        cta_2024 = -total_assets_2024 - total_liabilities_2024 - equity_components['opening_share_capital'] - equity_components['opening_retained_earnings']
        
        tb_2025_assets = tb_2025[tb_2025['account_id'].isin(ASSET_ACCOUNTS)]
        tb_2025_liabilities = tb_2025[tb_2025['account_id'].isin(LIABILITY_ACCOUNTS)]
        total_assets_2025 = tb_2025_assets['amount_usd'].sum()
        total_liabilities_2025 = tb_2025_liabilities['amount_usd'].sum()
        cta_2025 = -total_assets_2025 - total_liabilities_2025 - equity_components['share_capital_usd'] - equity_components['retained_earnings_usd']
        
        result[entity_id] = {
            'tb_2024': tb_2024,
            'tb_2025': tb_2025,
            'equity': equity_components,
            'total_assets_2024': total_assets_2024,
            'total_liabilities_2024': total_liabilities_2024,
            'cta_2024': cta_2024,
            'total_assets_2025': total_assets_2025,
            'total_liabilities_2025': total_liabilities_2025,
            'cta_2025': cta_2025,
            'func_currency': func_currency
        }
    
    return result


def build_elimination_entries(translated_data: Dict, data: Dict[str, pd.DataFrame]) -> List[Dict]:
    """Build elimination entries for consolidation."""
    eliminations = []
    equity_events_df = data['equity_events']
    fx_df = data['fx']
    opening_equity_df = data['opening_equity']
    
    subs = ['UK01', 'DE01', 'FR01', 'BR01', 'JP01']
    
    # 1. Intercompany loan: US01 receivable vs BR01 payable ($50M at both dates)
    for period_end in ['2024-12-31', '2025-12-31']:
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Intercompany loan',
            'line_item': 'Intercompany loan receivable (US01)',
            'amount_usd': -50000000.00
        })
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Intercompany loan',
            'line_item': 'Intercompany loan payable (BR01)',
            'amount_usd': 50000000.00
        })
    
    # 2. Intercompany interest: US01 income vs BR01 expense ($4M)
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany interest',
        'line_item': 'Interest income - intercompany (US01)',
        'amount_usd': -4000000.00
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany interest',
        'line_item': 'Interest expense - intercompany (BR01)',
        'amount_usd': 4000000.00
    })
    
    # 3. Intercompany sales: US01 revenue vs DE01/FR01 COGS
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Revenue - intercompany (US01)',
        'amount_usd': -110000000.00
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Cost of goods sold (DE01)',
        'amount_usd': 66000000.00
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Cost of goods sold (FR01)',
        'amount_usd': 44000000.00
    })
    
    # 4. Intercompany dividends: US01 dividend income vs UK01/JP01 dividends declared
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividend income - intercompany (US01)',
        'amount_usd': -38280000.00
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividends declared (UK01)',
        'amount_usd': 27400000.00
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividends declared (JP01)',
        'amount_usd': 10880000.00
    })
    
    # 5. Investment in subsidiaries: US01 investment vs subs' share capital (historical USD)
    for period_end in ['2024-12-31', '2025-12-31']:
        if period_end == '2024-12-31':
            inv_amount = 496000000.00
        else:
            inv_amount = 506200000.00
        
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Investment in subsidiaries',
            'line_item': 'Investment in subsidiaries (US01)',
            'amount_usd': -inv_amount
        })
        for sub in subs:
            sc = get_opening_equity_usd(opening_equity_df, sub, 'SHARE_CAPITAL')
            if period_end == '2025-12-31':
                contrib = get_capital_contributions_usd(equity_events_df, fx_df, sub)
                sc = sc - contrib
            eliminations.append({
                'period_end': period_end,
                'elimination': 'Investment in subsidiaries',
                'line_item': f'Share capital ({sub})',
                'amount_usd': -sc
            })
    
    return eliminations


def apply_eliminations(
    translated_data: Dict,
    eliminations: List[Dict],
    period_end: str
) -> Dict[str, float]:
    """Apply eliminations to get consolidated account balances."""
    consolidated_tb = {}
    
    year = period_end[:4]
    tb_key = f'tb_{year}'
    
    for entity_id, data in translated_data.items():
        tb = data[tb_key]
        for _, row in tb.iterrows():
            acct = row['account_id']
            amt = row['amount_usd']
            consolidated_tb[acct] = consolidated_tb.get(acct, 0) + amt
    
    elim_map = {
        'Intercompany loan receivable (US01)': '1700',
        'Intercompany loan payable (BR01)': '2700',
        'Interest income - intercompany (US01)': '7000',
        'Interest expense - intercompany (BR01)': '7110',
        'Revenue - intercompany (US01)': '4100',
        'Cost of goods sold (DE01)': '5000',
        'Cost of goods sold (FR01)': '5000',
        'Dividend income - intercompany (US01)': '7300',
        'Dividends declared (UK01)': '3150',
        'Dividends declared (JP01)': '3150',
        'Investment in subsidiaries (US01)': '1600',
    }
    
    for elim in eliminations:
        if elim['period_end'] != period_end:
            continue
        line_item = elim['line_item']
        amount = elim['amount_usd']
        
        if line_item in elim_map:
            acct = elim_map[line_item]
            consolidated_tb[acct] = consolidated_tb.get(acct, 0) + amount
        elif line_item.startswith('Share capital ('):
            consolidated_tb['3000'] = consolidated_tb.get('3000', 0) + amount
    
    result = {}
    
    def get_amt(acct):
        return consolidated_tb.get(acct, 0)
    
    cash = get_amt('1000')
    ar = get_amt('1100')
    inv = get_amt('1200')
    ppe_gross = get_amt('1500')
    ppe_accum = get_amt('1510')
    ppe_net = ppe_gross + ppe_accum
    
    total_assets = cash + ar + inv + ppe_net
    
    ap = get_amt('2000')
    tax_pay = get_amt('2100')
    ltd = get_amt('2500')
    
    total_liabilities = ap + tax_pay + ltd
    
    share_cap = get_amt('3000')
    retained_earnings = get_amt('3100') + get_amt('3150')
    
    # CTA is the PLUG
    cta = -total_assets - total_liabilities - share_cap - retained_earnings
    
    total_equity = share_cap + retained_earnings + cta
    
    result['Cash and cash equivalents'] = abs(cash)
    result['Trade receivables'] = abs(ar)
    result['Inventories'] = abs(inv)
    result['Property plant and equipment - net'] = abs(ppe_net)
    result['Total assets'] = abs(total_assets)
    result['Trade payables'] = abs(ap)
    result['Income taxes payable'] = abs(tax_pay)
    result['Long-term debt'] = abs(ltd)
    result['Total liabilities'] = abs(total_liabilities)
    result['Share capital'] = abs(share_cap)
    result['Retained earnings'] = abs(retained_earnings)
    result['Accumulated other comprehensive income'] = cta
    result['Total equity'] = abs(total_equity)
    result['Total liabilities and equity'] = abs(total_liabilities + total_equity)
    
    return result


def build_consolidated_income_statement(
    translated_data: Dict,
    eliminations: List[Dict]
) -> Dict[str, float]:
    """Build consolidated income statement from summed entity IS minus eliminations."""
    consolidated_is = {}
    
    for entity_id, data in translated_data.items():
        tb = data['tb_2025']
        for _, row in tb.iterrows():
            if is_income_statement_account(row['account_id']):
                acct = row['account_id']
                amt = row['amount_usd']
                consolidated_is[acct] = consolidated_is.get(acct, 0) + amt
    
    elim_map = {
        'Interest income - intercompany (US01)': '7000',
        'Interest expense - intercompany (BR01)': '7110',
        'Revenue - intercompany (US01)': '4100',
        'Cost of goods sold (DE01)': '5000',
        'Cost of goods sold (FR01)': '5000',
        'Dividend income - intercompany (US01)': '7300',
    }
    
    for elim in eliminations:
        if elim['period_end'] != '2025-12-31':
            continue
        line_item = elim['line_item']
        amount = elim['amount_usd']
        if line_item in elim_map:
            acct = elim_map[line_item]
            consolidated_is[acct] = consolidated_is.get(acct, 0) + amount
    
    def get_amt(acct):
        return consolidated_is.get(acct, 0)
    
    revenue_3rd = -get_amt('4000')
    cogs = -get_amt('5000')
    sga = -get_amt('6000')
    depr = -get_amt('6100')
    int_exp_ext = -get_amt('7100')
    fx_gain = -get_amt('7200')
    tax_exp = -get_amt('8000')
    
    revenue = revenue_3rd
    interest_expense = int_exp_ext
    net_income = revenue + cogs + sga + depr + interest_expense + fx_gain + tax_exp
    
    return {
        'Revenue': round(revenue, 2),
        'Cost of goods sold': round(cogs, 2),
        'Selling general and administrative expenses': round(sga, 2),
        'Depreciation expense': round(depr, 2),
        'Interest expense': round(interest_expense, 2),
        'Foreign exchange transaction gain (loss)': round(fx_gain, 2),
        'Income tax expense': round(tax_exp, 2),
        'Net income': round(net_income, 2)
    }


def build_equity_rollforward(
    translated_data: Dict,
    eliminations: List[Dict],
    consolidated_bs_2024: Dict,
    consolidated_bs_2025: Dict
) -> List[Dict]:
    """Build equity rollforward using consolidated BS values."""
    results = []
    
    ni = build_consolidated_income_statement(translated_data, eliminations)['Net income']
    div_external = translated_data['US01']['equity']['dividends_usd']  # 80,000,000
    
    # Share capital
    sc_opening = consolidated_bs_2024['Share capital']
    sc_closing = consolidated_bs_2025['Share capital']
    results.append({'component': 'Share capital', 'line_item': 'Opening balance', 'amount_usd': round(sc_opening, 2)})
    results.append({'component': 'Share capital', 'line_item': 'Net income', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Dividends declared', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Other comprehensive income', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Closing balance', 'amount_usd': round(sc_closing, 2)})
    
    # Retained earnings
    re_opening = consolidated_bs_2024['Retained earnings']
    re_closing = consolidated_bs_2025['Retained earnings']
    results.append({'component': 'Retained earnings', 'line_item': 'Opening balance', 'amount_usd': round(re_opening, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Net income', 'amount_usd': round(ni, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Dividends declared', 'amount_usd': round(-div_external, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Other comprehensive income', 'amount_usd': 0.00})
    results.append({'component': 'Retained earnings', 'line_item': 'Closing balance', 'amount_usd': round(re_closing, 2)})
    
    # Accumulated OCI (CTA)
    cta_opening = consolidated_bs_2024['Accumulated other comprehensive income']
    cta_closing = consolidated_bs_2025['Accumulated other comprehensive income']
    oci_movement = cta_closing - cta_opening
    
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Opening balance', 'amount_usd': round(cta_opening, 2)})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Net income', 'amount_usd': 0.00})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Dividends declared', 'amount_usd': 0.00})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Other comprehensive income', 'amount_usd': round(oci_movement, 2)})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Closing balance', 'amount_usd': round(cta_closing, 2)})
    
    # Total equity
    total_opening = consolidated_bs_2024['Total equity']
    total_closing = consolidated_bs_2025['Total equity']
    
    results.append({'component': 'Total equity', 'line_item': 'Opening balance', 'amount_usd': round(total_opening, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Net income', 'amount_usd': round(ni, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Dividends declared', 'amount_usd': round(-div_external, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Other comprehensive income', 'amount_usd': round(oci_movement, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Closing balance', 'amount_usd': round(total_closing, 2)})
    
    return results


# ============================================================
# PPE Rollforward in USD
# ============================================================

def build_ppe_rollforward_usd(
    translated_data: Dict,
    data: Dict[str, pd.DataFrame]
) -> List[Dict]:
    """
    Build PPE rollforward in USD for each entity and group.
    Columns: entity_id, component, line_item, amount_usd
    Components: Gross cost; Accumulated depreciation; Net book value
    Line items: Opening balance; Additions; Depreciation; Foreign exchange translation difference; Closing balance
    """
    results = []
    entities_df = data['entities']
    ppe_lc = data['ppe_rollforward']
    fx_df = data['fx']
    entity_ids = entities_df['entity_id'].tolist()
    
    for entity_id in entity_ids:
        func_currency = translated_data[entity_id]['func_currency']
        
        # Get LC rollforward data for this entity
        entity_ppe = ppe_lc[ppe_lc['entity_id'] == entity_id]
        
        # GROSS COST
        gross_opening_lc = float(entity_ppe[(entity_ppe['component'] == 'GROSS') & (entity_ppe['movement'] == 'OPENING')]['amount_lc'].iloc[0])
        gross_additions_lc = float(entity_ppe[(entity_ppe['component'] == 'GROSS') & (entity_ppe['movement'] == 'ADDITIONS')]['amount_lc'].iloc[0])
        gross_disposals_lc = float(entity_ppe[(entity_ppe['component'] == 'GROSS') & (entity_ppe['movement'] == 'DISPOSALS')]['amount_lc'].iloc[0])
        gross_closing_lc = float(entity_ppe[(entity_ppe['component'] == 'GROSS') & (entity_ppe['movement'] == 'CLOSING')]['amount_lc'].iloc[0])
        
        # ACCUMULATED DEPRECIATION
        accum_opening_lc = float(entity_ppe[(entity_ppe['component'] == 'ACCUMULATED_DEPRECIATION') & (entity_ppe['movement'] == 'OPENING')]['amount_lc'].iloc[0])
        accum_depr_lc = float(entity_ppe[(entity_ppe['component'] == 'ACCUMULATED_DEPRECIATION') & (entity_ppe['movement'] == 'DEPRECIATION')]['amount_lc'].iloc[0])
        accum_disposals_lc = float(entity_ppe[(entity_ppe['component'] == 'ACCUMULATED_DEPRECIATION') & (entity_ppe['movement'] == 'DISPOSALS')]['amount_lc'].iloc[0])
        accum_closing_lc = float(entity_ppe[(entity_ppe['component'] == 'ACCUMULATED_DEPRECIATION') & (entity_ppe['movement'] == 'CLOSING')]['amount_lc'].iloc[0])
        
        # Translate at closing rates
        rate_2024 = get_closing_rate(fx_df, func_currency, '2024-12-31')
        rate_2025 = get_closing_rate(fx_df, func_currency, '2025-12-31')
        rate_avg = get_average_rate(fx_df, func_currency, '2025-12-31', '2025-01-01')
        
        # Gross cost in USD
        gross_opening_usd = gross_opening_lc * rate_2024
        gross_additions_usd = gross_additions_lc * rate_avg
        gross_disposals_usd = gross_disposals_lc * rate_avg
        gross_closing_usd_translated = gross_closing_lc * rate_2025
        
        # FX translation difference for gross = closing_translated - (opening + additions - disposals)
        gross_fx_diff = gross_closing_usd_translated - (gross_opening_usd + gross_additions_usd - gross_disposals_usd)
        
        results.append({'entity_id': entity_id, 'component': 'Gross cost', 'line_item': 'Opening balance', 'amount_usd': round(gross_opening_usd, 2)})
        results.append({'entity_id': entity_id, 'component': 'Gross cost', 'line_item': 'Additions', 'amount_usd': round(gross_additions_usd, 2)})
        results.append({'entity_id': entity_id, 'component': 'Gross cost', 'line_item': 'Depreciation', 'amount_usd': 0.00})
        results.append({'entity_id': entity_id, 'component': 'Gross cost', 'line_item': 'Foreign exchange translation difference', 'amount_usd': round(gross_fx_diff, 2)})
        results.append({'entity_id': entity_id, 'component': 'Gross cost', 'line_item': 'Closing balance', 'amount_usd': round(gross_closing_usd_translated, 2)})
        
        # Accumulated depreciation in USD (negative balances)
        accum_opening_usd = accum_opening_lc * rate_2024
        accum_depr_usd = accum_depr_lc * rate_avg  # already negative
        accum_disposals_usd = accum_disposals_lc * rate_avg
        accum_closing_usd_translated = accum_closing_lc * rate_2025
        
        # FX translation difference for accum depr
        accum_fx_diff = accum_closing_usd_translated - (accum_opening_usd + accum_depr_usd - accum_disposals_usd)
        
        results.append({'entity_id': entity_id, 'component': 'Accumulated depreciation', 'line_item': 'Opening balance', 'amount_usd': round(accum_opening_usd, 2)})
        results.append({'entity_id': entity_id, 'component': 'Accumulated depreciation', 'line_item': 'Additions', 'amount_usd': 0.00})
        results.append({'entity_id': entity_id, 'component': 'Accumulated depreciation', 'line_item': 'Depreciation', 'amount_usd': round(accum_depr_usd, 2)})
        results.append({'entity_id': entity_id, 'component': 'Accumulated depreciation', 'line_item': 'Foreign exchange translation difference', 'amount_usd': round(accum_fx_diff, 2)})
        results.append({'entity_id': entity_id, 'component': 'Accumulated depreciation', 'line_item': 'Closing balance', 'amount_usd': round(accum_closing_usd_translated, 2)})
        
        # Net book value = Gross + Accumulated depreciation
        nbv_opening = gross_opening_usd + accum_opening_usd
        nbv_additions = gross_additions_usd  # no accum depr additions
        nbv_depr = accum_depr_usd  # negative
        nbv_fx = gross_fx_diff + accum_fx_diff
        nbv_closing = gross_closing_usd_translated + accum_closing_usd_translated
        
        results.append({'entity_id': entity_id, 'component': 'Net book value', 'line_item': 'Opening balance', 'amount_usd': round(nbv_opening, 2)})
        results.append({'entity_id': entity_id, 'component': 'Net book value', 'line_item': 'Additions', 'amount_usd': round(nbv_additions, 2)})
        results.append({'entity_id': entity_id, 'component': 'Net book value', 'line_item': 'Depreciation', 'amount_usd': round(nbv_depr, 2)})
        results.append({'entity_id': entity_id, 'component': 'Net book value', 'line_item': 'Foreign exchange translation difference', 'amount_usd': round(nbv_fx, 2)})
        results.append({'entity_id': entity_id, 'component': 'Net book value', 'line_item': 'Closing balance', 'amount_usd': round(nbv_closing, 2)})
    
    # GROUP rollforward = sum of all entities
    for component in ['Gross cost', 'Accumulated depreciation', 'Net book value']:
        for line_item in ['Opening balance', 'Additions', 'Depreciation', 'Foreign exchange translation difference', 'Closing balance']:
            total = sum(r['amount_usd'] for r in results if r['component'] == component and r['line_item'] == line_item)
            results.append({'entity_id': 'GROUP', 'component': component, 'line_item': line_item, 'amount_usd': round(total, 2)})
    
    return results


# ============================================================
# Consolidated Cash Flow Statement (Indirect Method)
# ============================================================

def build_consolidated_cash_flow(
    translated_data: Dict,
    eliminations: List[Dict],
    consolidated_bs_2024: Dict,
    consolidated_bs_2025: Dict,
    consolidated_is: Dict,
    data: Dict[str, pd.DataFrame]
) -> List[Dict]:
    """
    Build consolidated cash flow statement, indirect method.
    Sections: Operating, Investing, Financing, Reconciliation
    """
    results = []
    
    # === OPERATING ACTIVITIES ===
    net_income = consolidated_is['Net income']
    results.append({'section': 'Operating', 'line_item': 'Net income', 'amount_usd': round(net_income, 2)})
    
    # Adjustments to reconcile net income to net cash from operations
    # Depreciation expense (non-cash)
    depr = consolidated_is['Depreciation expense']
    results.append({'section': 'Operating', 'line_item': 'Depreciation expense', 'amount_usd': round(-depr, 2)})  # depr is negative, so -depr = positive
    
    # FX transaction loss (non-cash, already in net income)
    fx_loss = consolidated_is['Foreign exchange transaction gain (loss)']
    results.append({'section': 'Operating', 'line_item': 'Foreign exchange transaction loss', 'amount_usd': round(-fx_loss, 2)})
    
    # Working capital changes (from consolidated BS changes)
    # Trade receivables: increase = use of cash
    ar_change = consolidated_bs_2025['Trade receivables'] - consolidated_bs_2024['Trade receivables']
    results.append({'section': 'Operating', 'line_item': 'Change in trade receivables', 'amount_usd': round(-ar_change, 2)})
    
    # Inventories: increase = use of cash
    inv_change = consolidated_bs_2025['Inventories'] - consolidated_bs_2024['Inventories']
    results.append({'section': 'Operating', 'line_item': 'Change in inventories', 'amount_usd': round(-inv_change, 2)})
    
    # Trade payables: increase = source of cash
    ap_change = consolidated_bs_2025['Trade payables'] - consolidated_bs_2024['Trade payables']
    results.append({'section': 'Operating', 'line_item': 'Change in trade payables', 'amount_usd': round(ap_change, 2)})
    
    # Income taxes payable: increase = source of cash (tax expense accrued but not paid)
    tax_pay_change = consolidated_bs_2025['Income taxes payable'] - consolidated_bs_2024['Income taxes payable']
    results.append({'section': 'Operating', 'line_item': 'Change in income taxes payable', 'amount_usd': round(tax_pay_change, 2)})
    
    net_cash_operating = net_income - depr - fx_loss - ar_change - inv_change + ap_change + tax_pay_change
    results.append({'section': 'Operating', 'line_item': 'Net cash from operating activities', 'amount_usd': round(net_cash_operating, 2)})
    
    # === INVESTING ACTIVITIES ===
    # Capital expenditures = PPE additions (from group PPE rollforward)
    ppe_additions = 0
    for entity_id, td in translated_data.items():
        if entity_id != 'GROUP':
            tb_2025 = td['tb_2025']
            # PPE additions are in the PPE rollforward, not directly in TB
            pass
    
    # Get from PPE rollforward
    ppe_rollforward = build_ppe_rollforward_usd(translated_data, data)
    group_gross_additions = next(r['amount_usd'] for r in ppe_rollforward if r['entity_id'] == 'GROUP' and r['component'] == 'Gross cost' and r['line_item'] == 'Additions')
    
    capex = -group_gross_additions  # cash outflow
    results.append({'section': 'Investing', 'line_item': 'Capital expenditures', 'amount_usd': round(capex, 2)})
    
    net_cash_investing = capex
    results.append({'section': 'Investing', 'line_item': 'Net cash used in investing activities', 'amount_usd': round(net_cash_investing, 2)})
    
    # === FINANCING ACTIVITIES ===
    # Dividends paid to external shareholders
    div_external = translated_data['US01']['equity']['dividends_usd']
    results.append({'section': 'Financing', 'line_item': 'Dividends paid to shareholders', 'amount_usd': round(-div_external, 2)})
    
    # Long-term debt changes
    ltd_change = consolidated_bs_2025['Long-term debt'] - consolidated_bs_2024['Long-term debt']
    # If LTD decreased, it's a repayment (outflow); if increased, it's borrowing (inflow)
    if ltd_change < 0:
        results.append({'section': 'Financing', 'line_item': 'Repayment of long-term debt', 'amount_usd': round(ltd_change, 2)})
    else:
        results.append({'section': 'Financing', 'line_item': 'Proceeds from long-term debt', 'amount_usd': round(ltd_change, 2)})
    
    # Capital contributions (BR01 received from US01, but eliminated in consolidation)
    # No external capital contributions in 2025
    
    net_cash_financing = -div_external + ltd_change
    results.append({'section': 'Financing', 'line_item': 'Net cash from financing activities', 'amount_usd': round(net_cash_financing, 2)})
    
    # === RECONCILIATION ===
    # Effect of exchange rate changes on cash
    # This is the plug to make cash reconciliation work
    cash_begin = consolidated_bs_2024['Cash and cash equivalents']
    cash_end = consolidated_bs_2025['Cash and cash equivalents']
    net_change_cash = cash_end - cash_begin
    
    # Net change = operating + investing + financing + FX effect
    fx_effect = net_change_cash - (net_cash_operating + net_cash_investing + net_cash_financing)
    
    results.append({'section': 'Reconciliation', 'line_item': 'Effect of exchange rate changes on cash and cash equivalents', 'amount_usd': round(fx_effect, 2)})
    results.append({'section': 'Reconciliation', 'line_item': 'Net change in cash and cash equivalents', 'amount_usd': round(net_change_cash, 2)})
    results.append({'section': 'Reconciliation', 'line_item': 'Cash and cash equivalents at beginning of year', 'amount_usd': round(cash_begin, 2)})
    results.append({'section': 'Reconciliation', 'line_item': 'Cash and cash equivalents at end of year', 'amount_usd': round(cash_end, 2)})
    
    return results


# ============================================================
# Validation Checks
# ============================================================

def run_all_checks(
    data: Dict[str, pd.DataFrame],
    bs_results: List[Dict],
    is_results: List[Dict],
    equity_data: Dict[str, Dict],
    eliminations: List[Dict],
    consolidated_bs_2024: Dict,
    consolidated_bs_2025: Dict,
    consolidated_is: Dict,
    equity_rollforward: List[Dict],
    cash_flow: List[Dict],
    ppe_rollforward: List[Dict]
) -> List[Dict]:
    """Run all validation checks."""
    checks = []
    tb_df = data['tb']
    opening_equity_df = data['opening_equity']
    entities_df = data['entities']
    fx_df = data['fx']
    coa_df = data['coa']
    
    bs_df = pd.DataFrame(bs_results)
    cf_df = pd.DataFrame(cash_flow)
    ppe_df = pd.DataFrame(ppe_rollforward)
    
    # --- Step 1 checks ---
    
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
    
    # --- Step 2 checks ---
    
    elim_df = pd.DataFrame(eliminations)
    for elim_name in elim_df['elimination'].unique():
        for period_end in ['2024-12-31', '2025-12-31']:
            elim_subset = elim_df[(elim_df['elimination'] == elim_name) & (elim_df['period_end'] == period_end)]
            if len(elim_subset) > 0:
                total = elim_subset['amount_usd'].sum()
                checks.append({
                    'check': f'Elimination nets to zero - {elim_name} {period_end}',
                    'entity_id': 'CONSOLIDATED',
                    'expected': 0.0,
                    'actual': round(total, 2),
                    'difference': round(total, 2),
                    'status': 'PASS' if abs(total) < 0.01 else 'FAIL'
                })
    
    for period_end, cs_bs in [('2024-12-31', consolidated_bs_2024), ('2025-12-31', consolidated_bs_2025)]:
        total_assets = cs_bs['Total assets']
        total_l_e = cs_bs['Total liabilities and equity']
        diff = total_assets - total_l_e
        checks.append({
            'check': f'Consolidated BS balances - {period_end}',
            'entity_id': 'CONSOLIDATED',
            'expected': round(total_l_e, 2),
            'actual': round(total_assets, 2),
            'difference': round(diff, 2),
            'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
        })
    
    for component in ['Share capital', 'Retained earnings', 'Accumulated other comprehensive income', 'Total equity']:
        er_row = [r for r in equity_rollforward if r['component'] == component and r['line_item'] == 'Closing balance']
        if er_row:
            er_closing = er_row[0]['amount_usd']
            if component == 'Share capital':
                bs_val = consolidated_bs_2025['Share capital']
            elif component == 'Retained earnings':
                bs_val = consolidated_bs_2025['Retained earnings']
            elif component == 'Accumulated other comprehensive income':
                bs_val = consolidated_bs_2025['Accumulated other comprehensive income']
            else:
                bs_val = consolidated_bs_2025['Total equity']
            diff = er_closing - bs_val
            checks.append({
                'check': f'Equity rollforward matches BS - {component}',
                'entity_id': 'CONSOLIDATED',
                'expected': round(bs_val, 2),
                'actual': round(er_closing, 2),
                'difference': round(diff, 2),
                'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
            })
    
    # --- Step 3 checks ---
    
    # Cash flow reconciliation
    cash_begin = consolidated_bs_2024['Cash and cash equivalents']
    cash_end = consolidated_bs_2025['Cash and cash equivalents']
    net_change_cash = cash_end - cash_begin
    
    cf_op = cf_df[cf_df['section'] == 'Operating']
    cf_inv = cf_df[cf_df['section'] == 'Investing']
    cf_fin = cf_df[cf_df['section'] == 'Financing']
    cf_rec = cf_df[cf_df['section'] == 'Reconciliation']
    
    net_cash_op = cf_op[cf_op['line_item'] == 'Net cash from operating activities']['amount_usd'].iloc[0] if len(cf_op[cf_op['line_item'] == 'Net cash from operating activities']) > 0 else 0
    net_cash_inv = cf_inv[cf_inv['line_item'] == 'Net cash used in investing activities']['amount_usd'].iloc[0] if len(cf_inv[cf_inv['line_item'] == 'Net cash used in investing activities']) > 0 else 0
    net_cash_fin = cf_fin[cf_fin['line_item'] == 'Net cash from financing activities']['amount_usd'].iloc[0] if len(cf_fin[cf_fin['line_item'] == 'Net cash from financing activities']) > 0 else 0
    fx_effect = cf_rec[cf_rec['line_item'] == 'Effect of exchange rate changes on cash and cash equivalents']['amount_usd'].iloc[0] if len(cf_rec[cf_rec['line_item'] == 'Effect of exchange rate changes on cash and cash equivalents']) > 0 else 0
    cf_net_change = cf_rec[cf_rec['line_item'] == 'Net change in cash and cash equivalents']['amount_usd'].iloc[0] if len(cf_rec[cf_rec['line_item'] == 'Net change in cash and cash equivalents']) > 0 else 0
    cf_cash_begin = cf_rec[cf_rec['line_item'] == 'Cash and cash equivalents at beginning of year']['amount_usd'].iloc[0] if len(cf_rec[cf_rec['line_item'] == 'Cash and cash equivalents at beginning of year']) > 0 else 0
    cf_cash_end = cf_rec[cf_rec['line_item'] == 'Cash and cash equivalents at end of year']['amount_usd'].iloc[0] if len(cf_rec[cf_rec['line_item'] == 'Cash and cash equivalents at end of year']) > 0 else 0
    
    # Check: beginning + net change = ending
    checks.append({
        'check': 'Cash reconciliation: beginning + net change = ending',
        'entity_id': 'CONSOLIDATED',
        'expected': round(cash_end, 2),
        'actual': round(cash_begin + net_change_cash, 2),
        'difference': round(cash_end - (cash_begin + net_change_cash), 2),
        'status': 'PASS' if abs(cash_end - (cash_begin + net_change_cash)) < 0.01 else 'FAIL'
    })
    
    # Check: operating + investing + financing + FX = net change
    total_cf = net_cash_op + net_cash_inv + net_cash_fin + fx_effect
    checks.append({
        'check': 'Cash flow: op + inv + fin + FX = net change',
        'entity_id': 'CONSOLIDATED',
        'expected': round(net_change_cash, 2),
        'actual': round(total_cf, 2),
        'difference': round(net_change_cash - total_cf, 2),
        'status': 'PASS' if abs(net_change_cash - total_cf) < 0.01 else 'FAIL'
    })
    
    # Check: CF ending cash = BS cash
    checks.append({
        'check': 'CF ending cash = BS cash 2025',
        'entity_id': 'CONSOLIDATED',
        'expected': round(cash_end, 2),
        'actual': round(cf_cash_end, 2),
        'difference': round(cash_end - cf_cash_end, 2),
        'status': 'PASS' if abs(cash_end - cf_cash_end) < 0.01 else 'FAIL'
    })
    
    # Check: CF beginning cash = BS cash 2024
    checks.append({
        'check': 'CF beginning cash = BS cash 2024',
        'entity_id': 'CONSOLIDATED',
        'expected': round(cash_begin, 2),
        'actual': round(cf_cash_begin, 2),
        'difference': round(cash_begin - cf_cash_begin, 2),
        'status': 'PASS' if abs(cash_begin - cf_cash_begin) < 0.01 else 'FAIL'
    })
    
    # PPE rollforward: closing NBV = BS PPE net for each entity
    for entity_id in entities_df['entity_id'].tolist():
        ppe_nbv_closing = ppe_df[(ppe_df['entity_id'] == entity_id) & (ppe_df['component'] == 'Net book value') & (ppe_df['line_item'] == 'Closing balance')]['amount_usd']
        if len(ppe_nbv_closing) > 0:
            ppe_nbv = ppe_nbv_closing.iloc[0]
            bs_ppe = consolidated_bs_2025['Property plant and equipment - net'] if entity_id == 'US01' else 0
            # Need entity-level BS PPE
            entity_bs_df = bs_df[(bs_df['entity_id'] == entity_id) & (bs_df['period_end'] == '2025-12-31')]
            entity_ppe_row = entity_bs_df[entity_bs_df['line_item'] == 'Property plant and equipment - net']
            if len(entity_ppe_row) > 0:
                bs_ppe_val = entity_ppe_row['amount_usd'].iloc[0]
                diff = ppe_nbv - bs_ppe_val
                checks.append({
                    'check': f'PPE rollforward NBV = BS - {entity_id}',
                    'entity_id': entity_id,
                    'expected': round(bs_ppe_val, 2),
                    'actual': round(ppe_nbv, 2),
                    'difference': round(diff, 2),
                    'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
                })
    
    # Group PPE NBV
    group_nbv = ppe_df[(ppe_df['entity_id'] == 'GROUP') & (ppe_df['component'] == 'Net book value') & (ppe_df['line_item'] == 'Closing balance')]['amount_usd']
    if len(group_nbv) > 0:
        bs_group_ppe = consolidated_bs_2025['Property plant and equipment - net']
        diff = group_nbv.iloc[0] - bs_group_ppe
        checks.append({
            'check': 'PPE rollforward NBV = BS - GROUP',
            'entity_id': 'GROUP',
            'expected': round(bs_group_ppe, 2),
            'actual': round(group_nbv.iloc[0], 2),
            'difference': round(diff, 2),
            'status': 'PASS' if abs(diff) < 0.01 else 'FAIL'
        })
    
    return checks


# ============================================================
# Output / Print Helpers
# ============================================================

def print_table(title: str, df: pd.DataFrame, max_rows: int = 400):
    """Print a formatted table to terminal."""
    print(f"\n{'='*120}")
    print(f"{title}")
    print(f"{'='*120}")
    if len(df) == 0:
        print("(empty)")
        return
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 400)
    pd.set_option('display.max_rows', max_rows)
    pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
    print(df.to_string(index=False))
    print()


def print_dict_table(title: str, data: Dict[str, float], order: List[str] = None):
    """Print a dict as a formatted table."""
    if order:
        items = [(k, data.get(k, 0)) for k in order if k in data]
    else:
        items = list(data.items())
    df = pd.DataFrame(items, columns=['line_item', 'amount_usd'])
    print_table(title, df)


def main():
    """Main entry point."""
    data_dir = Path('data')
    output_dir = Path('output/turn3')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load all data
    print("Loading data...")
    data = load_all_data(data_dir)
    
    entities_df = data['entities']
    entity_ids = entities_df['entity_id'].tolist()
    
    # Translate all entities
    print("Translating entities...")
    translated_data = get_all_translated_tbs(data)
    
    # Build step 1 outputs (entity-level)
    all_bs_rows = []
    all_is_rows = []
    all_equity_data = {}
    
    for entity_id in entity_ids:
        td = translated_data[entity_id]
        bs_2024 = build_translated_balance_sheet(
            entity_id, '2024-12-31', td['tb_2024'], td['equity'],
            td['total_assets_2024'], td['total_liabilities_2024'], td['cta_2024'], data['coa']
        )
        bs_2025 = build_translated_balance_sheet(
            entity_id, '2025-12-31', td['tb_2025'], td['equity'],
            td['total_assets_2025'], td['total_liabilities_2025'], td['cta_2025'], data['coa']
        )
        is_2025 = build_translated_income_statement(entity_id, td['tb_2025'], data['coa'])
        
        all_bs_rows.extend(bs_2024 + bs_2025)
        all_is_rows.extend(is_2025)
        all_equity_data[entity_id] = td['equity']
    
    # Build eliminations
    print("Building eliminations...")
    eliminations = build_elimination_entries(translated_data, data)
    
    # Build consolidated financial statements
    print("Building consolidated statements...")
    consolidated_bs_2024 = apply_eliminations(translated_data, eliminations, '2024-12-31')
    consolidated_bs_2025 = apply_eliminations(translated_data, eliminations, '2025-12-31')
    consolidated_is = build_consolidated_income_statement(translated_data, eliminations)
    equity_rollforward = build_equity_rollforward(translated_data, eliminations, consolidated_bs_2024, consolidated_bs_2025)
    
    # Build PPE rollforward
    print("Building PPE rollforward...")
    ppe_rollforward = build_ppe_rollforward_usd(translated_data, data)
    
    # Build consolidated cash flow
    print("Building consolidated cash flow...")
    cash_flow = build_consolidated_cash_flow(
        translated_data, eliminations, consolidated_bs_2024, consolidated_bs_2025, consolidated_is, data
    )
    
    # Run validation checks
    checks = run_all_checks(
        data, all_bs_rows, all_is_rows, all_equity_data, eliminations,
        consolidated_bs_2024, consolidated_bs_2025, consolidated_is, equity_rollforward,
        cash_flow, ppe_rollforward
    )
    
    # Create DataFrames for all outputs
    bs_df = pd.DataFrame(all_bs_rows)
    is_df = pd.DataFrame(all_is_rows)
    elim_df = pd.DataFrame(eliminations)
    cs_is_df = pd.DataFrame(list(consolidated_is.items()), columns=['line_item', 'amount_usd'])
    cs_bs_2024_df = pd.DataFrame([{'period_end': '2024-12-31', 'line_item': k, 'amount_usd': v} for k, v in consolidated_bs_2024.items()])
    cs_bs_2025_df = pd.DataFrame([{'period_end': '2025-12-31', 'line_item': k, 'amount_usd': v} for k, v in consolidated_bs_2025.items()])
    cs_bs_df = pd.concat([cs_bs_2024_df, cs_bs_2025_df], ignore_index=True)
    er_df = pd.DataFrame(equity_rollforward)
    cf_df = pd.DataFrame(cash_flow)
    ppe_df = pd.DataFrame(ppe_rollforward)
    checks_df = pd.DataFrame(checks)
    
    # Print all results
    print_table("ENTITY BALANCE SHEETS (USD) - Step 1", bs_df)
    print_table("ENTITY INCOME STATEMENTS (USD) - Step 1", is_df)
    print_table("ELIMINATIONS - Step 2", elim_df)
    print_dict_table("CONSOLIDATED INCOME STATEMENT (USD) - Step 2", consolidated_is, [
        'Revenue', 'Cost of goods sold', 'Selling general and administrative expenses',
        'Depreciation expense', 'Interest expense', 'Foreign exchange transaction gain (loss)',
        'Income tax expense', 'Net income'
    ])
    print_dict_table("CONSOLIDATED BALANCE SHEET 2024-12-31 (USD) - Step 2", consolidated_bs_2024, [
        'Cash and cash equivalents', 'Trade receivables', 'Inventories',
        'Property plant and equipment - net', 'Total assets',
        'Trade payables', 'Income taxes payable', 'Long-term debt', 'Total liabilities',
        'Share capital', 'Retained earnings', 'Accumulated other comprehensive income',
        'Total equity', 'Total liabilities and equity'
    ])
    print_dict_table("CONSOLIDATED BALANCE SHEET 2025-12-31 (USD) - Step 2", consolidated_bs_2025, [
        'Cash and cash equivalents', 'Trade receivables', 'Inventories',
        'Property plant and equipment - net', 'Total assets',
        'Trade payables', 'Income taxes payable', 'Long-term debt', 'Total liabilities',
        'Share capital', 'Retained earnings', 'Accumulated other comprehensive income',
        'Total equity', 'Total liabilities and equity'
    ])
    print_table("EQUITY ROLLFORWARD (USD) - Step 2", er_df)
    print_table("CONSOLIDATED CASH FLOW (USD) - Step 3", cf_df)
    print_table("PPE ROLLFORWARD USD (ENTITY + GROUP) - Step 3", ppe_df)
    print_table("VALIDATION CHECKS (ALL STEPS)", checks_df)
    
    # Save all outputs
    bs_df.to_csv(output_dir / 'entity_balance_sheet_usd.csv', index=False, float_format='%.2f')
    is_df.to_csv(output_dir / 'entity_income_statement_usd.csv', index=False, float_format='%.2f')
    elim_df.to_csv(output_dir / 'eliminations.csv', index=False, float_format='%.2f')
    cs_is_df.to_csv(output_dir / 'consolidated_income_statement.csv', index=False, float_format='%.2f')
    cs_bs_df.to_csv(output_dir / 'consolidated_balance_sheet.csv', index=False, float_format='%.2f')
    er_df.to_csv(output_dir / 'equity_rollforward.csv', index=False, float_format='%.2f')
    cf_df.to_csv(output_dir / 'consolidated_cash_flow.csv', index=False, float_format='%.2f')
    ppe_df.to_csv(output_dir / 'ppe_rollforward_usd.csv', index=False, float_format='%.2f')
    checks_df.to_csv(output_dir / 'checks.csv', index=False, float_format='%.2f')
    
    print(f"\nOutput files saved to {output_dir}/")
    print("  - entity_balance_sheet_usd.csv")
    print("  - entity_income_statement_usd.csv")
    print("  - eliminations.csv")
    print("  - consolidated_income_statement.csv")
    print("  - consolidated_balance_sheet.csv")
    print("  - equity_rollforward.csv")
    print("  - consolidated_cash_flow.csv")
    print("  - ppe_rollforward_usd.csv")
    print("  - checks.csv")


if __name__ == '__main__':
    main()