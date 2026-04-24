"""
Page 3: Rekomendasi Portofolio Optimal
"""
import numpy as np
import pandas as pd
import streamlit as st

from utils.models import run_full_analysis, analyze_current_portfolio

st.set_page_config(page_title="Rekomendasi", page_icon="🎯", layout="wide")

st.title("🎯 Rekomendasi Portofolio Optimal")
st.caption("Top saham berdasarkan Composite Score (40% BL + 35% FF-Alpha + 25% PMPT)")

# Check data
if st.session_state.stock_data is None:
    st.error("⚠️ Data saham belum tersedia. Silakan update data di halaman **📊 Database Saham** dulu.")
    st.stop()

# Run analysis
if st.button("🔄 Run / Refresh Analisis", type="primary"):
    st.session_state.analysis_df = None

if st.session_state.analysis_df is None:
    with st.spinner("Menjalankan analisis kuantitatif..."):
        params = st.session_state['_get_analysis_params']()
        try:
            analysis_df, selected, stats = run_full_analysis(
                st.session_state.stock_data,
                params,
                views=st.session_state.custom_views or None
            )
            st.session_state.analysis_df = analysis_df
            st.session_state.selected_portfolio = selected
            st.session_state.portfolio_stats = stats
            st.success("✅ Analisis selesai")
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

analysis_df = st.session_state.analysis_df
selected = st.session_state.selected_portfolio
stats = st.session_state.portfolio_stats

# === SUMMARY METRICS ===
st.subheader("📊 Ringkasan Portofolio Rekomendasi")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Expected Return (BL)",
              f"{stats['expected_return_bl']*100:+.2f}%",
              f"{(stats['expected_return_bl']-st.session_state.rf)*100:+.2f}% vs Rf")
with col2:
    st.metric("Expected Return (FF)",
              f"{stats['expected_return_ff']*100:+.2f}%")
with col3:
    st.metric("Jumlah Saham", f"{stats['n_stocks']}")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Weighted Sortino", f"{stats['weighted_sortino']:.2f}")
with col2:
    st.metric("Weighted Volatility", f"{stats['weighted_volatility']*100:.1f}%")
with col3:
    st.metric("Max DD Expected", f"{stats['weighted_max_dd']*100:.1f}%")

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Alokasi Tertinggi", f"{stats['max_allocation']*100:.1f}%")
with col2:
    st.metric("Herfindahl Index", f"{stats['herfindahl_index']:.3f}",
              help="Lower = more diversified. <0.15 = good diversification")
with col3:
    div_score = 1 / stats['herfindahl_index'] if stats['herfindahl_index'] > 0 else 0
    st.metric("Effective N Stocks", f"{div_score:.1f}")

st.markdown("---")

# === TOP PORTFOLIO ===
st.subheader("🏆 Top Saham Rekomendasi")

display = selected.copy()
display['rank'] = range(1, len(display) + 1)

# Add BUY/HOLD based on current holdings
current_tickers = st.session_state.holdings['ticker'].tolist() if not st.session_state.holdings.empty else []
display['status'] = display['ticker'].apply(
    lambda t: '🟢 Sudah dimiliki' if t in current_tickers else '🔵 BELI BARU'
)

table = display[[
    'rank', 'ticker', 'nama', 'sektor',
    'weight_final', 'allocation_idr', 'price', 'est_lots',
    'ff_expected_return', 'bl_expected_return', 'sortino', 'status'
]].copy()

table.columns = ['#', 'Kode', 'Nama', 'Sektor', 'Bobot', 'Alokasi IDR',
                 'Harga', 'Est. Lot', 'E(R) FF', 'E(R) BL', 'Sortino', 'Status']

# Format
table['Bobot'] = (table['Bobot'] * 100).round(2).astype(str) + '%'
table['Alokasi IDR'] = table['Alokasi IDR'].apply(lambda x: f"Rp {x:,.0f}")
table['Harga'] = table['Harga'].apply(lambda x: f"Rp {x:,.0f}")
table['E(R) FF'] = (table['E(R) FF'] * 100).round(2).astype(str) + '%'
table['E(R) BL'] = (table['E(R) BL'] * 100).round(2).astype(str) + '%'
table['Sortino'] = table['Sortino'].round(2)

st.dataframe(table, hide_index=True, use_container_width=True)

# Total row
total_weight = selected['weight_final'].sum()
total_alloc = selected['allocation_idr'].sum()
total_lots = selected['est_lots'].sum()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Bobot", f"{total_weight*100:.1f}%")
with col2:
    st.metric("Total Alokasi", f"Rp {total_alloc:,.0f}")
with col3:
    st.metric("Total Lot", f"{total_lots:,}")

# Sektor distribution
st.markdown("---")
st.subheader("🏢 Distribusi Sektor")

sektor_dist = selected.groupby('sektor').agg(
    n_stocks=('ticker', 'count'),
    weight=('weight_final', 'sum'),
    allocation=('allocation_idr', 'sum')
).reset_index().sort_values('weight', ascending=False)

col1, col2 = st.columns([1, 1])
with col1:
    st.bar_chart(sektor_dist.set_index('sektor')['weight'])

with col2:
    display_sektor = sektor_dist.copy()
    display_sektor['weight'] = (display_sektor['weight'] * 100).round(1).astype(str) + '%'
    display_sektor['allocation'] = display_sektor['allocation'].apply(lambda x: f"Rp {x:,.0f}")
    display_sektor.columns = ['Sektor', 'Jml', 'Bobot', 'Alokasi']
    st.dataframe(display_sektor, hide_index=True, use_container_width=True)

# === REBALANCING vs CURRENT ===
if not st.session_state.holdings.empty:
    st.markdown("---")
    st.subheader("🔄 Analisis Portofolio Saat Ini")

    holdings_analysis = analyze_current_portfolio(
        st.session_state.stock_data,
        st.session_state.holdings,
        selected
    )

    if not holdings_analysis.empty:
        # Color-code by action
        action_colors = {
            'JUAL': '🔴',
            'KURANGI': '🟠',
            'HOLD': '🟢',
            'TAMBAH': '🟡',
        }
        holdings_analysis['Aksi'] = holdings_analysis['action'].map(
            lambda x: f"{action_colors.get(x, '⚪')} {x}"
        )

        rebal = holdings_analysis[[
            'ticker', 'lots', 'current_price', 'value_idr',
            'weight_actual', 'weight_optimal', 'deviation',
            'pl_pct', 'Aksi', 'priority'
        ]].copy()

        rebal.columns = ['Kode', 'Lot', 'Harga', 'Nilai', 'Bobot Now',
                         'Bobot Opt', 'Deviasi', 'P/L', 'Aksi', 'Prioritas']
        rebal['Harga'] = rebal['Harga'].apply(lambda x: f"Rp {x:,.0f}")
        rebal['Nilai'] = rebal['Nilai'].apply(lambda x: f"Rp {x:,.0f}")
        for col in ['Bobot Now', 'Bobot Opt', 'Deviasi', 'P/L']:
            rebal[col] = (rebal[col] * 100).round(2).astype(str) + '%'

        st.dataframe(rebal, hide_index=True, use_container_width=True)

        # Summary
        n_jual = (holdings_analysis['action'] == 'JUAL').sum()
        n_kurangi = (holdings_analysis['action'] == 'KURANGI').sum()
        n_hold = (holdings_analysis['action'] == 'HOLD').sum()
        n_tambah = (holdings_analysis['action'] == 'TAMBAH').sum()

        st.markdown("#### Ringkasan Aksi")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🔴 JUAL", n_jual)
        with col2:
            st.metric("🟠 KURANGI", n_kurangi)
        with col3:
            st.metric("🟢 HOLD", n_hold)
        with col4:
            st.metric("🟡 TAMBAH", n_tambah)

        # Status rekomendasi
        if n_jual + n_kurangi >= 3:
            status = "⚠️ **PERLU REBALANCING BESAR**"
            color = "error"
        elif n_jual + n_kurangi >= 1:
            status = "🟡 **PERLU ADJUSTMENT MINOR**"
            color = "warning"
        else:
            status = "✅ **PORTOFOLIO SUDAH OPTIMAL**"
            color = "success"

        if color == "error":
            st.error(status)
        elif color == "warning":
            st.warning(status)
        else:
            st.success(status)
else:
    st.markdown("---")
    st.info("💡 Belum ada portofolio saat ini. Silakan input di halaman **💼 Portofolio Saya** untuk analisis rebalancing.")

# === DOWNLOAD ===
st.markdown("---")
col1, col2 = st.columns(2)
with col1:
    csv_selected = selected.to_csv(index=False)
    st.download_button(
        "💾 Download Rekomendasi (CSV)",
        csv_selected,
        file_name=f"rekomendasi_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )
with col2:
    csv_full = analysis_df.to_csv(index=False)
    st.download_button(
        "💾 Download Full Analysis (CSV)",
        csv_full,
        file_name=f"full_analysis_{pd.Timestamp.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )

st.caption("⚠️ **Disclaimer**: Rekomendasi dari model kuantitatif, BUKAN saran investasi resmi. Konsultasikan penasihat keuangan.")
