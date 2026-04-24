"""
Page 2: Database Saham - Update & View
"""
import time
from datetime import datetime

import pandas as pd
import streamlit as st

from utils.data_fetcher import fetch_all_stocks
from utils.tickers import PAPAN_UTAMA_TICKERS

st.set_page_config(page_title="Database Saham", page_icon="📊", layout="wide")

st.title("📊 Database Saham Papan Utama BEI")
st.caption(f"{len(PAPAN_UTAMA_TICKERS)} saham · Data dari Yahoo Finance")

# Info box
with st.expander("ℹ️ Tentang Data Ini"):
    st.markdown("""
    **Data yang di-fetch dari Yahoo Finance:**
    - **Fundamental**: Harga, Market Cap, P/E, P/B, ROE, ROA, DER, Div Yield, EPS Growth
    - **Historis (3 tahun)**: Return 1Y/3Y, Volatilitas, Downside Deviation, Max Drawdown
    - **Beta Market**: Regresi OLS saham vs IHSG (^JKSE)
    - **Beta SMB/HML/RMW/CMA**: Proxy fundamental (bukan regresi sejati factor portfolio)

    **Cache**: Data di-cache 1 jam. Tekan "Force Update" untuk refresh.

    **Durasi update**: ~3-8 menit untuk 158 saham (tergantung kecepatan koneksi).
    """)

# Status
col1, col2, col3 = st.columns([2, 2, 1])
with col1:
    if st.session_state.stock_data is not None:
        st.success(f"✅ {len(st.session_state.stock_data)} saham ter-update")
    else:
        st.warning("⚠️ Belum ada data")

with col2:
    if st.session_state.last_update:
        elapsed = datetime.now() - st.session_state.last_update
        mins = int(elapsed.total_seconds() / 60)
        st.info(f"🕐 {mins} menit lalu")

with col3:
    force = st.button("🔄 Force Update", use_container_width=True, help="Clear cache dan fetch ulang")

# === UPDATE BUTTON ===
st.markdown("### 🚀 Update Data")

col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("Klik tombol di samping untuk fetch data terkini dari Yahoo Finance.")
with col2:
    do_update = st.button("▶️ Mulai Update", type="primary", use_container_width=True)

if force:
    fetch_all_stocks.clear()
    st.cache_data.clear()
    st.success("Cache cleared! Klik 'Mulai Update' untuk fetch ulang.")

if do_update:
    progress_bar = st.progress(0)
    status_text = st.empty()
    start_time = time.time()

    def update_progress(i, n, ticker):
        pct = (i + 1) / n
        elapsed = time.time() - start_time
        eta = (elapsed / (i + 1)) * (n - i - 1) if i > 0 else 0
        progress_bar.progress(pct)
        status_text.text(f"[{i+1}/{n}] {ticker}... (ETA: {eta:.0f}s)")

    try:
        with st.spinner("Fetching IHSG & semua saham..."):
            df, msg = fetch_all_stocks(_progress_callback=update_progress)

        progress_bar.progress(1.0)
        status_text.text(f"✅ Selesai dalam {time.time()-start_time:.0f} detik")

        if not df.empty:
            st.session_state.stock_data = df
            st.session_state.last_update = datetime.now()
            st.session_state.update_message = msg
            st.session_state.analysis_df = None  # invalidate analysis cache

            st.success(f"✅ {msg}")
            st.balloons()
        else:
            st.error(f"❌ {msg}")
    except Exception as e:
        st.error(f"❌ Error: {e}")
        st.info("💡 Coba: Klik 'Force Update' lalu 'Mulai Update' lagi")

# === DATA DISPLAY ===
if st.session_state.stock_data is not None:
    df = st.session_state.stock_data.copy()

    st.markdown("---")
    st.subheader("📋 Data Saham")

    # Sector filter
    sectors = ['Semua'] + sorted(df['sektor'].unique().tolist())
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_sector = st.selectbox("Filter Sektor", sectors)
    with col2:
        sort_by = st.selectbox("Urut Berdasarkan",
            ['Market Cap', 'Return 3Y', 'Sortino', 'Sharpe', 'PE Ratio', 'ROE'])

    if selected_sector != 'Semua':
        df = df[df['sektor'] == selected_sector]

    sort_map = {
        'Market Cap': ('market_cap', False),
        'Return 3Y': ('ret_3y', False),
        'Sortino': ('sortino', False),
        'Sharpe': ('sharpe', False),
        'PE Ratio': ('pe', True),
        'ROE': ('roe', False),
    }
    sort_col, ascending = sort_map[sort_by]
    df = df.sort_values(sort_col, ascending=ascending)

    # Summary stats
    st.markdown("#### Statistik Sektor")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Jumlah Saham", f"{len(df)}")
    with col2:
        st.metric("Avg Return 3Y", f"{df['ret_3y'].mean()*100:+.1f}%")
    with col3:
        st.metric("Avg Volatilitas", f"{df['volatility'].mean()*100:.1f}%")
    with col4:
        st.metric("Avg Sortino", f"{df['sortino'].mean():.2f}")

    # Display table
    st.markdown("#### Detail")

    # Pilih kolom untuk ditampilkan
    display_cols = st.multiselect(
        "Kolom",
        options=['ticker', 'nama', 'sektor', 'price', 'market_cap',
                 'pe', 'pb', 'roe', 'roa', 'der', 'div_yield', 'eps_growth',
                 'beta_mkt', 'beta_smb', 'beta_hml', 'beta_rmw', 'beta_cma',
                 'ret_1y', 'ret_3y', 'volatility', 'downside_dev', 'max_dd',
                 'sharpe', 'sortino'],
        default=['ticker', 'sektor', 'price', 'market_cap', 'pe', 'pb',
                 'roe', 'ret_3y', 'volatility', 'sortino']
    )

    # Formatting
    display_df = df[display_cols].copy()

    # Format columns
    pct_cols = ['roe', 'roa', 'div_yield', 'eps_growth', 'ret_1y', 'ret_3y',
                'volatility', 'downside_dev', 'max_dd']
    for col in pct_cols:
        if col in display_df.columns:
            display_df[col] = (display_df[col] * 100).round(2)

    num_cols = ['price', 'market_cap', 'pe', 'pb', 'der',
                'beta_mkt', 'beta_smb', 'beta_hml', 'beta_rmw', 'beta_cma',
                'sharpe', 'sortino']
    for col in num_cols:
        if col in display_df.columns:
            display_df[col] = display_df[col].round(2)

    if 'price' in display_df.columns:
        display_df['price'] = display_df['price'].astype(int)

    # Rename for display
    rename_map = {
        'ticker': 'Kode', 'nama': 'Nama', 'sektor': 'Sektor',
        'price': 'Harga', 'market_cap': 'MCap(T)',
        'pe': 'P/E', 'pb': 'P/B', 'roe': 'ROE%', 'roa': 'ROA%',
        'der': 'DER', 'div_yield': 'Div%', 'eps_growth': 'EPS_G%',
        'beta_mkt': 'βMKT', 'beta_smb': 'βSMB', 'beta_hml': 'βHML',
        'beta_rmw': 'βRMW', 'beta_cma': 'βCMA',
        'ret_1y': 'Ret1Y%', 'ret_3y': 'Ret3Y%',
        'volatility': 'Vol%', 'downside_dev': 'DD%', 'max_dd': 'MaxDD%',
        'sharpe': 'Sharpe', 'sortino': 'Sortino',
    }
    display_df = display_df.rename(columns=rename_map)

    st.dataframe(display_df, hide_index=True, use_container_width=True, height=500)

    # Download
    csv = df.to_csv(index=False)
    st.download_button(
        "💾 Download CSV",
        csv,
        file_name=f"portfolio_data_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

else:
    st.markdown("---")
    st.info("""
    ### 📝 Cara Update Data

    1. Pastikan Anda sudah isi **📝 Input Profil** dulu
    2. Klik tombol **"▶️ Mulai Update"** di atas
    3. Tunggu proses selesai (3-8 menit)
    4. Data akan tersimpan di cache selama 1 jam
    5. Lanjut ke halaman **🎯 Rekomendasi**
    """)
