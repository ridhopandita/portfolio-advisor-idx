"""
Model kuantitatif: Fama-French 5F, Black-Litterman, PMPT
"""
import numpy as np
import pandas as pd


def compute_fama_french(df, params):
    """
    Fama-French 5-Factor: E(R) = Rf + betaMKT*ERP + betaSMB*SMB + betaHML*HML + betaRMW*RMW + betaCMA*CMA
    """
    df = df.copy()
    rf = params['rf']
    erp = params['erp']
    smb = params['smb_premium']
    hml = params['hml_premium']
    rmw = params['rmw_premium']
    cma = params['cma_premium']

    df['ff_mkt_prem'] = df['beta_mkt'] * erp
    df['ff_smb_prem'] = df['beta_smb'] * smb
    df['ff_hml_prem'] = df['beta_hml'] * hml
    df['ff_rmw_prem'] = df['beta_rmw'] * rmw
    df['ff_cma_prem'] = df['beta_cma'] * cma
    df['ff_total_prem'] = (df['ff_mkt_prem'] + df['ff_smb_prem'] +
                           df['ff_hml_prem'] + df['ff_rmw_prem'] + df['ff_cma_prem'])
    df['ff_expected_return'] = rf + df['ff_total_prem']
    df['ff_alpha'] = df['ret_3y'] - df['ff_expected_return']

    return df


def compute_black_litterman(df, params, views=None):
    """
    Black-Litterman (simplified):
    - Pi_equilibrium = Rf + beta_MKT * ERP (CAPM implied)
    - E(R)_BL = (1-confidence) * Pi + confidence * View
    """
    df = df.copy()
    rf = params['rf']
    erp = params['erp']
    confidence = params['bl_confidence']
    risk_aversion = params['risk_aversion']

    # Equilibrium return (CAPM)
    df['bl_pi_eq'] = rf + df['beta_mkt'] * erp

    # Default view: Fama-French expected return
    if views is None:
        df['bl_view'] = df['ff_expected_return']
    else:
        df['bl_view'] = df['ticker'].map(views).fillna(df['ff_expected_return'])

    df['bl_view_diff'] = df['bl_view'] - df['bl_pi_eq']
    df['bl_expected_return'] = (1 - confidence) * df['bl_pi_eq'] + confidence * df['bl_view']

    # Market cap weighted equilibrium
    total_mcap = df['market_cap'].sum()
    df['bl_market_weight'] = df['market_cap'] / total_mcap if total_mcap > 0 else 0

    # Raw BL weight (simplified Markowitz style)
    # w = (1 / lambda * sigma^2) * (E(R) - Rf)
    df['bl_weight_raw'] = ((df['bl_expected_return'] - rf) /
                           (risk_aversion * df['volatility'].clip(lower=0.01) ** 2)).clip(lower=0)

    return df


def compute_pmpt(df, params):
    """
    Post-Modern Portfolio Theory: Sortino, VaR, CVaR, Upside/Downside ratio
    """
    df = df.copy()
    mar = params['mar']
    max_dd_tolerance = params['max_dd_tolerance']

    # Sortino
    df['sortino'] = (df['ret_3y'] - mar) / df['downside_dev'].clip(lower=0.01)

    # Upside potential
    df['upside_pot'] = (df['ret_3y'] - mar).clip(lower=0)
    df['up_down_ratio'] = df['upside_pot'] / df['downside_dev'].clip(lower=0.01)

    # Parametric VaR/CVaR
    df['var_95'] = df['ret_3y'] - 1.645 * df['volatility']
    df['cvar_95'] = df['ret_3y'] - 2.063 * df['volatility']

    # PMPT composite score
    df['pmpt_score'] = (
        0.4 * df['sortino'] +
        0.3 * df['up_down_ratio'] +
        0.3 * (1 - df['max_dd'] / max_dd_tolerance)
    )

    # Grade
    def get_grade(score):
        if score > 1.5: return 'A+'
        elif score > 1.0: return 'A'
        elif score > 0.5: return 'B'
        elif score > 0: return 'C'
        else: return 'D'
    df['pmpt_grade'] = df['pmpt_score'].apply(get_grade)

    return df


def compute_composite_score(df):
    """
    Composite Score (Z-standardized):
    40% BL-Return + 35% FF-Alpha + 25% PMPT-Score
    """
    df = df.copy()

    def zscore(s):
        std = s.std()
        if std == 0 or np.isnan(std):
            return pd.Series(0, index=s.index)
        return (s - s.mean()) / std

    df['z_bl'] = zscore(df['bl_expected_return'])
    df['z_ff_alpha'] = zscore(df['ff_alpha'])
    df['z_pmpt'] = zscore(df['pmpt_score'])

    df['composite_score'] = 0.4 * df['z_bl'] + 0.35 * df['z_ff_alpha'] + 0.25 * df['z_pmpt']

    return df


def optimize_portfolio(df, params):
    """
    Optimasi bobot portofolio berdasarkan composite score:
    - Pilih top N saham (max_stocks)
    - Bobot proportional (composite_score + 2), dengan floor 0.5
    - Cap per saham (max_weight_per_stock)
    """
    df = df.copy()
    max_stocks = int(params['max_stocks'])
    max_weight = params['max_weight']
    capital = params['capital']

    # Rank by composite score
    df = df.sort_values('composite_score', ascending=False).reset_index(drop=True)
    df['rank'] = range(1, len(df) + 1)

    # Select top N
    selected = df.head(max_stocks).copy()

    # Raw weights: composite + 2, floor 0.5
    selected['weight_raw'] = (selected['composite_score'] + 2).clip(lower=0.5)

    # Normalize
    total_raw = selected['weight_raw'].sum()
    if total_raw > 0:
        selected['weight_norm'] = selected['weight_raw'] / total_raw
    else:
        selected['weight_norm'] = 1.0 / len(selected)

    # Cap per stock
    selected['weight_final'] = selected['weight_norm'].clip(upper=max_weight)

    # Renormalize after capping
    total_final = selected['weight_final'].sum()
    if total_final > 0:
        selected['weight_final'] = selected['weight_final'] / total_final

    # Allocation in IDR
    selected['allocation_idr'] = selected['weight_final'] * capital

    # Estimated lots (100 shares per lot)
    selected['est_lots'] = (selected['allocation_idr'] / (selected['price'] * 100)).astype(int)

    return selected


def compute_portfolio_stats(df, selected):
    """Statistik portofolio terpilih"""
    if selected.empty:
        return {}

    weights = selected['weight_final'].values

    return {
        'expected_return_bl': float(np.sum(weights * selected['bl_expected_return'])),
        'expected_return_ff': float(np.sum(weights * selected['ff_expected_return'])),
        'weighted_sortino': float(np.sum(weights * selected['sortino'])),
        'weighted_pmpt_score': float(np.sum(weights * selected['pmpt_score'])),
        'n_stocks': int((weights > 0).sum()),
        'max_allocation': float(weights.max()),
        'herfindahl_index': float(np.sum(weights ** 2)),
        'weighted_volatility': float(np.sum(weights * selected['volatility'])),
        'weighted_max_dd': float(np.sum(weights * selected['max_dd'])),
    }


def run_full_analysis(df, params, views=None):
    """Run full quantitative pipeline"""
    df = compute_fama_french(df, params)
    df = compute_black_litterman(df, params, views)
    df = compute_pmpt(df, params)
    df = compute_composite_score(df)

    selected = optimize_portfolio(df, params)
    stats = compute_portfolio_stats(df, selected)

    return df, selected, stats


def analyze_current_portfolio(db_df, holdings_df, selected_df):
    """
    Analisis portofolio current vs optimal
    holdings_df: DataFrame dengan kolom ticker, lots, avg_buy_price
    """
    if holdings_df.empty:
        return pd.DataFrame()

    result = holdings_df.copy()

    # Merge current price from database
    price_map = db_df.set_index('ticker')['price'].to_dict()
    result['current_price'] = result['ticker'].map(price_map).fillna(0)

    # Value
    result['value_idr'] = result['lots'] * 100 * result['current_price']
    total_value = result['value_idr'].sum()
    result['weight_actual'] = result['value_idr'] / total_value if total_value > 0 else 0

    # Optimal weight from selected
    opt_weights = selected_df.set_index('ticker')['weight_final'].to_dict()
    result['weight_optimal'] = result['ticker'].map(opt_weights).fillna(0)

    # Deviation
    result['deviation'] = result['weight_actual'] - result['weight_optimal']

    # P/L
    result['pl_pct'] = (result['current_price'] - result['avg_buy_price']) / result['avg_buy_price']

    # Action
    def get_action(row):
        if row['weight_optimal'] == 0:
            return 'JUAL'
        elif row['deviation'] > 0.05:
            return 'KURANGI'
        elif row['deviation'] < -0.05:
            return 'TAMBAH'
        else:
            return 'HOLD'
    result['action'] = result.apply(get_action, axis=1)

    # Priority
    def get_priority(row):
        abs_dev = abs(row['deviation'])
        if abs_dev > 0.1:
            return 'TINGGI'
        elif abs_dev > 0.05:
            return 'SEDANG'
        else:
            return 'RENDAH'
    result['priority'] = result.apply(get_priority, axis=1)

    return result
