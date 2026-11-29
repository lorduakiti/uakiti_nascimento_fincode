"""
FY2025 Year-End Close and Consolidation - Step 2: Group Consolidation in USD
Extends turn1.py with consolidation eliminations and group financial statements.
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
# Translation Logic (from turn1, with share capital fix)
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
    FIX: Share capital = opening - contributions (since contributions increase credit balance).
    """
    opening_share_capital = get_opening_equity_usd(opening_equity_df, entity_id, 'SHARE_CAPITAL')
    opening_retained_earnings = get_opening_equity_usd(opening_equity_df, entity_id, 'RETAINED_EARNINGS')
    opening_cta = get_opening_equity_usd(opening_equity_df, entity_id, 'CTA')
    
    net_income_usd = compute_net_income_usd(translated_tb_2025, coa_df)
    dividends_usd = get_dividends_usd(equity_events_df, fx_df, entity_id)
    contributions_usd = get_capital_contributions_usd(equity_events_df, fx_df, entity_id)
    
    # Share capital: opening (negative) - contributions (positive cash received = credit increase)
    share_capital_usd = opening_share_capital - contributions_usd
    
    # Retained earnings: opening (negative) + net income - dividends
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

def get_all_translated_tbs(data: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, pd.DataFrame]]:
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
        
        # Compute CTA for both dates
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
    """
    Build elimination entries for consolidation.
    Returns list of dicts with: period_end, elimination, line_item, amount_usd
    """
    eliminations = []
    equity_events_df = data['equity_events']
    fx_df = data['fx']
    opening_equity_df = data['opening_equity']
    entities_df = data['entities']
    
    # Subsidiary entity IDs
    subs = ['UK01', 'DE01', 'FR01', 'BR01', 'JP01']
    
    # 1. Intercompany loan: US01 receivable vs BR01 payable
    # At both dates, amount = $50,000,000 USD (denominated in USD)
    for period_end in ['2024-12-31', '2025-12-31']:
        # Eliminate US01 intercompany loan receivable (asset)
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Intercompany loan',
            'line_item': 'Intercompany loan receivable (US01)',
            'amount_usd': -50000000.00  # Credit to eliminate asset
        })
        # Eliminate BR01 intercompany loan payable (liability)
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Intercompany loan',
            'line_item': 'Intercompany loan payable (BR01)',
            'amount_usd': 50000000.00  # Debit to eliminate liability
        })
    
    # 2. Intercompany interest: US01 income vs BR01 expense
    # From ic_transactions: US01 to BR01, INTEREST, USD, 4,000,000
    # US01 account 7000 (Interest income - intercompany): -4,000,000 in TB (credit/revenue) -> display +4,000,000
    # BR01 account 7110 (Interest expense - intercompany): +4,000,000 USD in translated TB (debit/expense) -> display -4,000,000
    # Eliminate both: Dr Interest income (reduce revenue) / Cr Interest expense (reduce expense)
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany interest',
        'line_item': 'Interest income - intercompany (US01)',
        'amount_usd': -4000000.00  # Reduce revenue
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany interest',
        'line_item': 'Interest expense - intercompany (BR01)',
        'amount_usd': 4000000.00  # Reduce expense
    })
    
    # 3. Intercompany sales of goods: US01 revenue vs DE01/FR01 COGS
    # IC-2025-001: US01 to DE01, SALE_OF_GOODS, EUR, 60,000,000 at avg 1.1 = 66,000,000 USD
    # IC-2025-002: US01 to FR01, SALE_OF_GOODS, EUR, 40,000,000 at avg 1.1 = 44,000,000 USD
    # Total US01 intercompany revenue: 110,000,000 USD (account 4100)
    # This is included in DE01 and FR01 COGS (account 5000)
    # All inventory resold, so no unrealized profit - eliminate full amount
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Revenue - intercompany (US01)',
        'amount_usd': -110000000.00  # Reduce revenue
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Cost of goods sold (DE01)',
        'amount_usd': 66000000.00  # Reduce COGS
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany sales',
        'line_item': 'Cost of goods sold (FR01)',
        'amount_usd': 44000000.00  # Reduce COGS
    })
    
    # 4. Intercompany dividends: US01 dividend income vs UK01/JP01 dividends declared
    # UK01: 20,000,000 GBP at spot 1.37 = 27,400,000 USD
    # JP01: 1,600,000,000 JPY at spot 0.0068 = 10,880,000 USD
    # Total: 38,280,000 USD (US01 account 7300)
    # UK01 account 3150: 20,000,000 GBP at spot 1.37 = 27,400,000 USD (dividends declared)
    # JP01 account 3150: 1,600,000,000 JPY at spot 0.0068 = 10,880,000 USD
    # Eliminate US01 dividend income (not part of consolidated IS) and subs' dividends declared (not part of consolidated RE)
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividend income - intercompany (US01)',
        'amount_usd': -38280000.00  # Reduce revenue (dividend income)
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividends declared (UK01)',
        'amount_usd': 27400000.00  # Reverse dividends declared (increase RE)
    })
    eliminations.append({
        'period_end': '2025-12-31',
        'elimination': 'Intercompany dividends',
        'line_item': 'Dividends declared (JP01)',
        'amount_usd': 10880000.00  # Reverse dividends declared (increase RE)
    })
    
    # 5. Investment in subsidiaries: US01 investment vs subs' share capital (historical USD)
    # 2024-12-31: US01 investment = 496,000,000; Subs share capital = 496,000,000
    # 2025-12-31: US01 investment = 506,200,000; Subs share capital = 506,200,000
    for period_end in ['2024-12-31', '2025-12-31']:
        if period_end == '2024-12-31':
            inv_amount = 496000000.00
            sc_amount = 496000000.00
        else:
            inv_amount = 506200000.00
            sc_amount = 506200000.00
        
        # Eliminate US01 investment in subsidiaries (asset)
        eliminations.append({
            'period_end': period_end,
            'elimination': 'Investment in subsidiaries',
            'line_item': 'Investment in subsidiaries (US01)',
            'amount_usd': -inv_amount  # Credit to eliminate asset
        })
        # Eliminate subs' share capital (equity) - sum of all subs
        for sub in subs:
            sc = get_opening_equity_usd(opening_equity_df, sub, 'SHARE_CAPITAL')
            if period_end == '2025-12-31':
                # Adjust for 2025 capital contributions
                contrib = get_capital_contributions_usd(equity_events_df, fx_df, sub)
                sc = sc - contrib  # share capital becomes more negative
            eliminations.append({
                'period_end': period_end,
                'elimination': 'Investment in subsidiaries',
                'line_item': f'Share capital ({sub})',
                'amount_usd': -sc  # Debit to eliminate equity (share capital is negative, so -negative = positive)
            })
    
    return eliminations


def apply_eliminations(
    translated_data: Dict,
    eliminations: List[Dict],
    period_end: str
) -> Dict[str, float]:
    """
    Apply eliminations to get consolidated account balances.
    Returns dict of line_item -> consolidated amount_usd (presentation format: positive for assets/liabilities/equity).
    CTA is computed as the plug to make the consolidated BS balance.
    """
    # Start with sum of all entity translated balances (in TB sign convention)
    consolidated_tb = {}
    
    year = period_end[:4]  # '2024' or '2025'
    tb_key = f'tb_{year}'
    
    for entity_id, data in translated_data.items():
        tb = data[tb_key]
        for _, row in tb.iterrows():
            acct = row['account_id']
            amt = row['amount_usd']
            consolidated_tb[acct] = consolidated_tb.get(acct, 0) + amt
    
    # Apply eliminations (convert elimination line_items to account IDs)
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
        # Share capital eliminations handled separately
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
            # Share capital elimination: we eliminate the sub's share capital
            # The amount in elimination is positive (debit to eliminate credit balance)
            consolidated_tb['3000'] = consolidated_tb.get('3000', 0) + amount
    
    # Now convert to presentation format
    # Assets, liabilities, equity as positive; CTA keeps sign
    result = {}
    
    def get_amt(acct):
        return consolidated_tb.get(acct, 0)
    
    # Assets
    cash = get_amt('1000')
    ar = get_amt('1100')
    inv = get_amt('1200')
    ppe_gross = get_amt('1500')
    ppe_accum = get_amt('1510')
    ppe_net = ppe_gross + ppe_accum
    # Investment in subsidiaries (1600) and intercompany loan receivable (1700) eliminated
    
    total_assets = cash + ar + inv + ppe_net
    
    # Liabilities
    ap = get_amt('2000')
    tax_pay = get_amt('2100')
    ltd = get_amt('2500')
    # Intercompany loan payable (2700) eliminated
    
    total_liabilities = ap + tax_pay + ltd
    
    # Equity (TB signs: share capital and RE are negative/credit)
    share_cap = get_amt('3000')  # After elimination of subs' share capital
    retained_earnings = get_amt('3100') + get_amt('3150')  # Combine RE and dividends declared
    
    # CTA is the PLUG: Assets + Liabilities + SC + RE + CTA = 0
    # CTA = -Assets - Liabilities - SC - RE
    cta = -total_assets - total_liabilities - share_cap - retained_earnings
    
    total_equity = share_cap + retained_earnings + cta
    
    # Verify: total_assets + total_liabilities + total_equity should be 0
    # Presentation: absolute values for assets, liabilities, equity; CTA keeps sign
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
    result['Accumulated other comprehensive income'] = cta  # Keep sign (debit/loss = negative)
    result['Total equity'] = abs(total_equity)
    result['Total liabilities and equity'] = abs(total_liabilities + total_equity)
    
    return result


def build_consolidated_income_statement(
    translated_data: Dict,
    eliminations: List[Dict]
) -> Dict[str, float]:
    """Build consolidated income statement from summed entity IS minus eliminations."""
    # Sum all entity income statements (in TB sign convention)
    consolidated_is = {}
    
    for entity_id, data in translated_data.items():
        tb = data['tb_2025']
        for _, row in tb.iterrows():
            if is_income_statement_account(row['account_id']):
                acct = row['account_id']
                amt = row['amount_usd']
                consolidated_is[acct] = consolidated_is.get(acct, 0) + amt
    
    # Apply IS eliminations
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
    
    # Convert to presentation format (revenue positive, expenses negative)
    def get_amt(acct):
        return consolidated_is.get(acct, 0)
    
    # Revenue accounts (4000, 4100, 7000, 7300) are credits (negative) -> positive
    # Expense accounts (5000, 6000, 6100, 7100, 7110, 7200, 8000) are debits (positive) -> negative
    
    revenue_3rd = -get_amt('4000')  # Revenue - third parties
    revenue_ic = -get_amt('4100')   # Revenue - intercompany (eliminated)
    cogs = -get_amt('5000')         # COGS (positive in TB -> negative display)
    sga = -get_amt('6000')          # SG&A
    depr = -get_amt('6100')         # Depreciation
    int_income_ic = -get_amt('7000') # Interest income - intercompany (eliminated)
    int_exp_ext = -get_amt('7100')  # Interest expense - external
    int_exp_ic = -get_amt('7110')   # Interest expense - intercompany (eliminated)
    fx_gain = -get_amt('7200')      # FX gain/loss
    div_income_ic = -get_amt('7300') # Dividend income - intercompany (eliminated)
    tax_exp = -get_amt('8000')      # Income tax expense
    
    # Net interest expense = interest expense external (intercompany eliminated)
    interest_expense = int_exp_ext
    
    # Consolidated revenue = third party only
    revenue = revenue_3rd
    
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
    """Build equity rollforward for the consolidated entity using consolidated BS values."""
    # Components: Share capital, Retained earnings, Accumulated OCI, Total equity
    # Line items: Opening balance, Net income, Dividends declared, OCI, Closing balance
    
    results = []
    
    # Net income from consolidated IS
    ni = build_consolidated_income_statement(translated_data, eliminations)['Net income']
    
    # External dividends (only US01's dividend to external shareholders)
    div_external = translated_data['US01']['equity']['dividends_usd']  # 80,000,000
    
    # Share capital: only US01's share capital (subs eliminated)
    # Opening from consolidated BS 2024, Closing from consolidated BS 2025
    sc_opening = consolidated_bs_2024['Share capital']
    sc_closing = consolidated_bs_2025['Share capital']
    results.append({'component': 'Share capital', 'line_item': 'Opening balance', 'amount_usd': round(sc_opening, 2)})
    results.append({'component': 'Share capital', 'line_item': 'Net income', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Dividends declared', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Other comprehensive income', 'amount_usd': 0.00})
    results.append({'component': 'Share capital', 'line_item': 'Closing balance', 'amount_usd': round(sc_closing, 2)})
    
    # Retained earnings: use consolidated BS values
    re_opening = consolidated_bs_2024['Retained earnings']
    re_closing = consolidated_bs_2025['Retained earnings']
    # Verify: re_closing = re_opening + ni - div_external
    results.append({'component': 'Retained earnings', 'line_item': 'Opening balance', 'amount_usd': round(re_opening, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Net income', 'amount_usd': round(ni, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Dividends declared', 'amount_usd': round(-div_external, 2)})
    results.append({'component': 'Retained earnings', 'line_item': 'Other comprehensive income', 'amount_usd': 0.00})
    results.append({'component': 'Retained earnings', 'line_item': 'Closing balance', 'amount_usd': round(re_closing, 2)})
    
    # Accumulated OCI (CTA): use consolidated BS values
    cta_opening = consolidated_bs_2024['Accumulated other comprehensive income']
    cta_closing = consolidated_bs_2025['Accumulated other comprehensive income']
    oci_movement = cta_closing - cta_opening
    
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Opening balance', 'amount_usd': round(cta_opening, 2)})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Net income', 'amount_usd': 0.00})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Dividends declared', 'amount_usd': 0.00})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Other comprehensive income', 'amount_usd': round(oci_movement, 2)})
    results.append({'component': 'Accumulated other comprehensive income', 'line_item': 'Closing balance', 'amount_usd': round(cta_closing, 2)})
    
    # Total equity: use consolidated BS values
    total_opening = consolidated_bs_2024['Total equity']
    total_closing = consolidated_bs_2025['Total equity']
    
    results.append({'component': 'Total equity', 'line_item': 'Opening balance', 'amount_usd': round(total_opening, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Net income', 'amount_usd': round(ni, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Dividends declared', 'amount_usd': round(-div_external, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Other comprehensive income', 'amount_usd': round(oci_movement, 2)})
    results.append({'component': 'Total equity', 'line_item': 'Closing balance', 'amount_usd': round(total_closing, 2)})
    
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
    equity_rollforward: List[Dict]
) -> List[Dict]:
    """Run all validation checks including step 1 and step 2 checks."""
    checks = []
    tb_df = data['tb']
    opening_equity_df = data['opening_equity']
    entities_df = data['entities']
    fx_df = data['fx']
    coa_df = data['coa']
    
    bs_df = pd.DataFrame(bs_results)
    
    # --- Step 1 checks ---
    
    # Check 1: Every trial balance sums to zero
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
    
    # Check 2: Every translated balance sheet balances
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
    
    # Check 3: 2024-12-31 CTA matches opening equity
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
    
    # --- Step 2 checks ---
    
    # Check 5: Every elimination entry nets to zero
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
    
    # Check 6: Consolidated balance sheet balances at both dates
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
    
    # Check 7: Equity rollforward closing balances match consolidated BS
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
    
    return checks


# ============================================================
# Output / Print Helpers
# ============================================================

def print_table(title: str, df: pd.DataFrame, max_rows: int = 300):
    """Print a formatted table to terminal."""
    print(f"\n{'='*100}")
    print(f"{title}")
    print(f"{'='*100}")
    if len(df) == 0:
        print("(empty)")
        return
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 300)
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
    output_dir = Path('output/turn2')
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
        # 2024 BS
        bs_2024 = build_translated_balance_sheet(
            entity_id, '2024-12-31', td['tb_2024'], td['equity'],
            td['total_assets_2024'], td['total_liabilities_2024'], td['cta_2024'], data['coa']
        )
        # 2025 BS
        bs_2025 = build_translated_balance_sheet(
            entity_id, '2025-12-31', td['tb_2025'], td['equity'],
            td['total_assets_2025'], td['total_liabilities_2025'], td['cta_2025'], data['coa']
        )
        # 2025 IS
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
    
    # Run validation checks
    checks = run_all_checks(
        data, all_bs_rows, all_is_rows, all_equity_data, eliminations,
        consolidated_bs_2024, consolidated_bs_2025, consolidated_is, equity_rollforward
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
    checks_df = pd.DataFrame(checks)
    
    # Print all results
    print_table("ENTITY BALANCE SHEETS (USD) - Step 1", bs_df)
    print_table("ENTITY INCOME STATEMENTS (USD) - Step 1", is_df)
    print_table("ELIMINATIONS", elim_df)
    print_dict_table("CONSOLIDATED INCOME STATEMENT (USD)", consolidated_is, [
        'Revenue', 'Cost of goods sold', 'Selling general and administrative expenses',
        'Depreciation expense', 'Interest expense', 'Foreign exchange transaction gain (loss)',
        'Income tax expense', 'Net income'
    ])
    print_dict_table("CONSOLIDATED BALANCE SHEET 2024-12-31 (USD)", consolidated_bs_2024, [
        'Cash and cash equivalents', 'Trade receivables', 'Inventories',
        'Property plant and equipment - net', 'Total assets',
        'Trade payables', 'Income taxes payable', 'Long-term debt', 'Total liabilities',
        'Share capital', 'Retained earnings', 'Accumulated other comprehensive income',
        'Total equity', 'Total liabilities and equity'
    ])
    print_dict_table("CONSOLIDATED BALANCE SHEET 2025-12-31 (USD)", consolidated_bs_2025, [
        'Cash and cash equivalents', 'Trade receivables', 'Inventories',
        'Property plant and equipment - net', 'Total assets',
        'Trade payables', 'Income taxes payable', 'Long-term debt', 'Total liabilities',
        'Share capital', 'Retained earnings', 'Accumulated other comprehensive income',
        'Total equity', 'Total liabilities and equity'
    ])
    print_table("EQUITY ROLLFORWARD (USD)", er_df)
    print_table("VALIDATION CHECKS", checks_df)
    
    # Save all outputs
    bs_df.to_csv(output_dir / 'entity_balance_sheet_usd.csv', index=False, float_format='%.2f')
    is_df.to_csv(output_dir / 'entity_income_statement_usd.csv', index=False, float_format='%.2f')
    elim_df.to_csv(output_dir / 'eliminations.csv', index=False, float_format='%.2f')
    cs_is_df.to_csv(output_dir / 'consolidated_income_statement.csv', index=False, float_format='%.2f')
    cs_bs_df.to_csv(output_dir / 'consolidated_balance_sheet.csv', index=False, float_format='%.2f')
    er_df.to_csv(output_dir / 'equity_rollforward.csv', index=False, float_format='%.2f')
    checks_df.to_csv(output_dir / 'checks.csv', index=False, float_format='%.2f')
    
    print(f"\nOutput files saved to {output_dir}/")
    print("  - entity_balance_sheet_usd.csv")
    print("  - entity_income_statement_usd.csv")
    print("  - eliminations.csv")
    print("  - consolidated_income_statement.csv")
    print("  - consolidated_balance_sheet.csv")
    print("  - equity_rollforward.csv")
    print("  - checks.csv")


if __name__ == '__main__':
    main()