"""
Data fetcher untuk saham IDX
Menggunakan yfinance + Streamlit caching
"""
import time
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import streamlit as st
import yfinance as yf

from utils.tickers import PAPAN_UTAMA_TICKERS

BENCHMARK = '^JKSE'
HISTORY_YEARS = 3
TRADING_DAYS_PER_YEAR = 252


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_benchmark():
    """Fetch IHSG data sebagai benchmark (cache 1 jam)"""
    end = datetime.today()
    start = end - timedelta(days=HISTORY_YEARS * 365 + 30)

    try:
        data = yf.download(BENCHMARK, start=start, end=end,
                          progress=False, auto_adjust=True)
        if data.empty:
            return None

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        return data['Close'].pct_change().dropna()
    except Exception as e:
        st.error(f"Gagal fetch IHSG: {e}")
        return None


def compute_metrics(prices, benchmark_returns):
    """Hitung metrics dari price history"""
    returns = prices.pct_change().dropna()

    if len(returns) < 60:
        return None

    n_days = len(returns)
    n_years = n_days / TRADING_DAYS_PER_YEAR

    # Return 1Y
    if len(prices) >= TRADING_DAYS_PER_YEAR:
        ret_1y = float(prices.iloc[-1] / prices.iloc[-TRADING_DAYS_PER_YEAR] - 1)
    else:
        ret_1y = float(prices.iloc[-1] / prices.iloc[0] - 1)

    # Return annualized
    total_ret = float(prices.iloc[-1] / prices.iloc[0] - 1)
    ret_ann = (1 + total_ret) ** (1 / n_years) - 1 if n_years > 0 else total_ret

    # Volatility
    vol = float(returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR))

    # Downside deviation (MAR 8%)
    daily_mar = 0.08 / TRADING_DAYS_PER_YEAR
    downside = returns[returns < daily_mar] - daily_mar
    dd_dev = float(np.sqrt((downside ** 2).mean()) * np.sqrt(TRADING_DAYS_PER_YEAR)) if len(downside) > 0 else 0.01

    # Max Drawdown
    cummax = prices.cummax()
    drawdown = (prices - cummax) / cummax
    max_dd = float(abs(drawdown.min()))

    # Beta vs IHSG
    common_dates = returns.index.intersection(benchmark_returns.index)
    if len(common_dates) < 60:
        beta_mkt = 1.0
    else:
        r_stock = returns.loc[common_dates].values
        r_bench = benchmark_returns.loc[common_dates].values
        cov = np.cov(r_stock, r_bench)[0, 1]
        var_bench = np.var(r_bench)
        beta_mkt = float(cov / var_bench) if var_bench > 0 else 1.0

    return {
        'ret_1y': ret_1y,
        'ret_3y': ret_ann,
        'volatility': vol,
        'downside_dev': dd_dev,
        'max_dd': max_dd,
        'beta_mkt': beta_mkt,
    }


def safe_num(val, default):
    """Convert value to float safely"""
    if val is None:
        return default
    try:
        v = float(val)
        if np.isnan(v) or np.isinf(v):
            return default
        return v
    except (ValueError, TypeError):
        return default


def fetch_single_stock(ticker_sym, benchmark_returns):
    """Fetch data 1 saham"""
    yf_sym = f"{ticker_sym}.JK"

    try:
        ticker = yf.Ticker(yf_sym)
        info = ticker.info

        end = datetime.today()
        start = end - timedelta(days=HISTORY_YEARS * 365 + 30)
        hist = ticker.history(start=start, end=end, auto_adjust=True)

        if hist.empty or len(hist) < 60:
            return None

        prices = hist['Close']
        metrics = compute_metrics(prices, benchmark_returns)
        if metrics is None:
            return None

        current_price = float(prices.iloc[-1])

        market_cap = safe_num(info.get('marketCap'), 0) / 1e12
        pe = safe_num(info.get('trailingPE') or info.get('forwardPE'), 15.0)
        pb = safe_num(info.get('priceToBook'), 2.0)
        roe = safe_num(info.get('returnOnEquity'), 0.15)
        roa = safe_num(info.get('returnOnAssets'), 0.05)
        der = safe_num(info.get('debtToEquity'), 50)
        if der > 10:  # yfinance returns as percentage
            der = der / 100
        div_yield = safe_num(info.get('dividendYield'), 0.02)
        if div_yield > 1:
            div_yield = div_yield / 100
        eps_growth = safe_num(info.get('earningsGrowth') or info.get('earningsQuarterlyGrowth'), 0.05)

        return {
            'ticker': ticker_sym,
            'price': current_price,
            'market_cap': max(market_cap, 0.01),
            'pe': pe,
            'pb': max(pb, 0.1),
            'roe': roe,
            'roa': roa,
            'der': der,
            'div_yield': div_yield,
            'eps_growth': eps_growth,
            'beta_mkt': metrics['beta_mkt'],
            'ret_1y': metrics['ret_1y'],
            'ret_3y': metrics['ret_3y'],
            'volatility': metrics['volatility'],
            'downside_dev': metrics['downside_dev'],
            'max_dd': metrics['max_dd'],
        }
    except Exception:
        return None


def compute_proxy_betas(df):
    """Hitung proxy beta SMB, HML, RMW, CMA"""
    if df.empty:
        return df

    df = df.copy()

    # SMB: kecil = loading positif
    df['log_mcap'] = np.log(df['market_cap'].clip(lower=0.01))
    z_size = -(df['log_mcap'] - df['log_mcap'].mean()) / df['log_mcap'].std()
    df['beta_smb'] = z_size.clip(-1.5, 1.5) * 0.3

    # HML: value = loading positif
    inv_pb = 1 / df['pb'].clip(lower=0.1)
    z_value = (inv_pb - inv_pb.mean()) / inv_pb.std()
    df['beta_hml'] = z_value.clip(-1.5, 1.5) * 0.3

    # RMW: profitable = loading positif
    z_prof = (df['roe'] - df['roe'].mean()) / df['roe'].std()
    df['beta_rmw'] = z_prof.clip(-1.5, 1.5) * 0.3

    # CMA: konservatif = loading positif
    z_invest = -((df['eps_growth'] - df['eps_growth'].mean()) / df['eps_growth'].std())
    df['beta_cma'] = z_invest.clip(-1.5, 1.5) * 0.2

    for col in ['beta_smb', 'beta_hml', 'beta_rmw', 'beta_cma']:
        df[col] = df[col].fillna(0.0)

    return df.drop(columns=['log_mcap'], errors='ignore')


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_all_stocks(_progress_callback=None):
    """Fetch data untuk semua saham. Cache 1 jam."""
    benchmark_returns = fetch_benchmark()
    if benchmark_returns is None:
        return pd.DataFrame(), "Gagal fetch IHSG benchmark"

    all_data = []
    n = len(PAPAN_UTAMA_TICKERS)
    failed = []

    for i, (kode, nama, sektor) in enumerate(PAPAN_UTAMA_TICKERS):
        if _progress_callback:
            _progress_callback(i, n, kode)

        data = fetch_single_stock(kode, benchmark_returns)
        if data:
            data['nama'] = nama
            data['sektor'] = sektor
            all_data.append(data)
        else:
            failed.append(kode)

        time.sleep(0.05)  # Small delay

    if not all_data:
        return pd.DataFrame(), "Tidak ada data yang berhasil diambil"

    df = pd.DataFrame(all_data)
    df = compute_proxy_betas(df)

    # Compute Sharpe & Sortino
    rf = 0.0675
    mar = 0.08
    df['sharpe'] = (df['ret_3y'] - rf) / df['volatility'].clip(lower=0.01)
    df['sortino'] = (df['ret_3y'] - mar) / df['downside_dev'].clip(lower=0.01)

    # Reorder columns
    col_order = ['ticker', 'nama', 'sektor', 'price', 'market_cap',
                 'pe', 'pb', 'roe', 'roa', 'der', 'div_yield', 'eps_growth',
                 'beta_mkt', 'beta_smb', 'beta_hml', 'beta_rmw', 'beta_cma',
                 'ret_1y', 'ret_3y', 'volatility', 'downside_dev', 'max_dd',
                 'sharpe', 'sortino']
    df = df[[c for c in col_order if c in df.columns]]

    msg = f"Berhasil: {len(all_data)}/{n} saham"
    if failed:
        msg += f". Gagal: {', '.join(failed[:10])}{'...' if len(failed) > 10 else ''}"

    return df, msg
