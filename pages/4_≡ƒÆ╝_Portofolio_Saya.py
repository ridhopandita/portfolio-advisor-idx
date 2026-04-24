"""
Page 4: Portofolio Saat Ini - Input & Analisis
"""
import pandas as pd
import streamlit as st

from utils.tickers import PAPAN_UTAMA_TICKERS

st.set_page_config(page_title="Portofolio Saya", page_icon="💼", layout="wide")

st.title("💼 Portofolio Saya")
st.caption("Input saham yang sudah dimiliki untuk analisis rebalancing")

# === INPUT HOLDINGS ===
st.subheader("➕ Tambah Posisi Saham")

ticker_list = [t[0] for t in PAPAN_UTAMA_TICKERS]
ticker_map = {t[0]: t[1] for t in PAPAN_UTAMA_TICKERS}

col1, col2, col3, col4 = st.columns([2, 1, 2, 1])
with col1:
    new_ticker = st.selectbox("Kode Saham", [''] + ticker_list, index=0)
    if new_ticker:
        st.caption(ticker_map.get(new_ticker, ''))
with col2:
    new_lots = st.number_input("Lot", min_value=1, value=10, step=1)
with col3:
    new_avg = st.number_input("Avg Buy Price (IDR)", min_value=1, value=1000, step=50)
    st.caption(f"Total: Rp {new_lots * 100 * new_avg:,.0f}")
with col4:
    st.markdown("<br>", unsafe_allow_html=True)
    add_btn = st.button("➕ Add", type="primary", use_container_width=True)

if add_btn and new_ticker:
    # Check duplicate
    if not st.session_state.holdings.empty and new_ticker in st.session_state.holdings['ticker'].values:
        st.warning(f"⚠️ {new_ticker} sudah ada. Hapus dulu atau update langsung di tabel.")
    else:
        new_row = pd.DataFrame([{
            'ticker': new_ticker,
            'lots': new_lots,
            'avg_buy_price': new_avg,
        }])
        st.session_state.holdings = pd.concat([st.session_state.holdings, new_row], ignore_index=True)
        st.session_state.analysis_df = None  # invalidate
        st.success(f"✅ {new_ticker} ditambahkan")
        st.rerun()

# === CURRENT HOLDINGS TABLE ===
st.markdown("---")
st.subheader("📋 Portofolio Saat Ini")

if st.session_state.holdings.empty:
    st.info("Belum ada posisi. Tambahkan di atas ↑")
else:
    holdings = st.session_state.holdings.copy()

    # Enrich dengan harga terkini kalau ada data
    if st.session_state.stock_data is not None:
        db = st.session_state.stock_data[['ticker', 'nama', 'sektor', 'price']].copy()
        holdings = holdings.merge(db, on='ticker', how='left')
        holdings['value_idr'] = holdings['lots'] * 100 * holdings['price']
        holdings['pl_pct'] = (holdings['price'] - holdings['avg_buy_price']) / holdings['avg_buy_price']
        holdings['pl_idr'] = (holdings['price'] - holdings['avg_buy_price']) * holdings['lots'] * 100
    else:
        holdings['nama'] = holdings['ticker'].map(ticker_map)
        holdings['value_idr'] = 0
        holdings['pl_pct'] = 0
        holdings['pl_idr'] = 0

    # Editable table
    st.markdown("#### Edit Posisi")
    edited = st.data_editor(
        st.session_state.holdings,
        use_container_width=True,
        num_rows="dynamic",
        column_config={
            'ticker': st.column_config.SelectboxColumn(
                'Kode',
                options=ticker_list,
                required=True,
            ),
            'lots': st.column_config.NumberColumn(
                'Lot',
                min_value=1,
                step=1,
                format="%d",
            ),
            'avg_buy_price': st.column_config.NumberColumn(
                'Avg Price',
                min_value=1,
                step=50,
                format="Rp %d",
            ),
        },
        hide_index=True,
    )

    if not edited.equals(st.session_state.holdings):
        st.session_state.holdings = edited
        st.session_state.analysis_df = None
        st.rerun()

    # Display enriched
    if st.session_state.stock_data is not None:
        st.markdown("#### Nilai Saat Ini")

        display = holdings[['ticker', 'nama', 'sektor', 'lots', 'avg_buy_price',
                            'price', 'value_idr', 'pl_pct', 'pl_idr']].copy()
        display.columns = ['Kode', 'Nama', 'Sektor', 'Lot', 'Avg Buy',
                          'Harga Now', 'Nilai', 'P/L %', 'P/L IDR']
        display['Avg Buy'] = display['Avg Buy'].apply(lambda x: f"Rp {x:,.0f}")
        display['Harga Now'] = display['Harga Now'].apply(lambda x: f"Rp {x:,.0f}" if pd.notna(x) else '-')
        display['Nilai'] = display['Nilai'].apply(lambda x: f"Rp {x:,.0f}" if pd.notna(x) else '-')
        display['P/L %'] = display['P/L %'].apply(lambda x: f"{x*100:+.2f}%" if pd.notna(x) else '-')
        display['P/L IDR'] = display['P/L IDR'].apply(lambda x: f"Rp {x:+,.0f}" if pd.notna(x) else '-')

        st.dataframe(display, hide_index=True, use_container_width=True)

        # Summary
        total_value = holdings['value_idr'].sum()
        total_cost = (holdings['lots'] * 100 * holdings['avg_buy_price']).sum()
        total_pl = total_value - total_cost
        total_pl_pct = (total_pl / total_cost) if total_cost > 0 else 0

        st.markdown("#### Ringkasan")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Cost", f"Rp {total_cost:,.0f}")
        with col2:
            st.metric("Total Nilai", f"Rp {total_value:,.0f}")
        with col3:
            st.metric("Total P/L (IDR)", f"Rp {total_pl:+,.0f}")
        with col4:
            st.metric("Total P/L (%)", f"{total_pl_pct*100:+.2f}%")

        # Diversification
        st.markdown("#### Diversifikasi")
        weights = holdings['value_idr'] / total_value if total_value > 0 else pd.Series([0])
        herfindahl = (weights ** 2).sum()
        effective_n = 1 / herfindahl if herfindahl > 0 else 0

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Jumlah Saham", len(holdings))
        with col2:
            st.metric("Herfindahl Index", f"{herfindahl:.3f}")
        with col3:
            st.metric("Effective N", f"{effective_n:.1f}")

        # Sektor distribution
        if 'sektor' in holdings.columns and holdings['sektor'].notna().any():
            st.markdown("#### Alokasi per Sektor")
            sektor_alloc = holdings.groupby('sektor')['value_idr'].sum().sort_values(ascending=False)
            sektor_pct = (sektor_alloc / total_value * 100) if total_value > 0 else sektor_alloc * 0

            col1, col2 = st.columns([1, 1])
            with col1:
                st.bar_chart(sektor_alloc)
            with col2:
                sektor_df = pd.DataFrame({
                    'Sektor': sektor_alloc.index,
                    'Nilai': [f"Rp {v:,.0f}" for v in sektor_alloc.values],
                    'Bobot': [f"{p:.1f}%" for p in sektor_pct.values]
                })
                st.dataframe(sektor_df, hide_index=True, use_container_width=True)
    else:
        st.warning("⚠️ Update data saham di halaman **📊 Database Saham** untuk melihat valuasi saat ini.")

# === ACTIONS ===
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    if st.button("🗑️ Hapus Semua", use_container_width=True):
        if st.session_state.holdings.empty:
            st.info("Portofolio sudah kosong")
        else:
            st.session_state.holdings = pd.DataFrame(columns=['ticker', 'lots', 'avg_buy_price'])
            st.session_state.analysis_df = None
            st.rerun()

with col2:
    if not st.session_state.holdings.empty:
        csv = st.session_state.holdings.to_csv(index=False)
        st.download_button(
            "💾 Export CSV",
            csv,
            file_name="my_portfolio.csv",
            mime="text/csv",
            use_container_width=True
        )

with col3:
    uploaded = st.file_uploader("Import CSV", type='csv', label_visibility="collapsed")
    if uploaded is not None:
        try:
            imported = pd.read_csv(uploaded)
            required_cols = {'ticker', 'lots', 'avg_buy_price'}
            if required_cols.issubset(imported.columns):
                st.session_state.holdings = imported[list(required_cols)]
                st.session_state.analysis_df = None
                st.success(f"✅ Import {len(imported)} posisi")
                st.rerun()
            else:
                st.error(f"CSV harus punya kolom: {required_cols}")
        except Exception as e:
            st.error(f"Error: {e}")

st.caption("👉 Setelah input portofolio, cek analisis rebalancing di halaman **🎯 Rekomendasi**")
