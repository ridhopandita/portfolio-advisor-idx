"""
Page 5: Analisis Detail per Saham (Fama-French, Black-Litterman, PMPT)
"""
import numpy as np
import pandas as pd
import streamlit as st

from utils.models import run_full_analysis

st.set_page_config(page_title="Analisis Detail", page_icon="📈", layout="wide")

st.title("📈 Analisis Detail per Saham")
st.caption("Deep dive: Fama-French breakdown · Black-Litterman · PMPT")

# Check data
if st.session_state.stock_data is None:
    st.error("⚠️ Data saham belum tersedia. Update di halaman **📊 Database Saham**.")
    st.stop()

# Ensure analysis ran
if st.session_state.analysis_df is None:
    with st.spinner("Running analysis..."):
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
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

df = st.session_state.analysis_df

# === TAB 1: SINGLE STOCK DEEP DIVE ===
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Per Saham", "📊 Fama-French", "🔀 Black-Litterman", "📉 PMPT"])

with tab1:
    st.subheader("🔍 Pilih Saham untuk Analisis Detail")

    col1, col2 = st.columns([2, 1])
    with col1:
        ticker_options = sorted(df['ticker'].tolist())
        selected_ticker = st.selectbox("Kode Saham", ticker_options)
    with col2:
        if selected_ticker:
            row = df[df['ticker'] == selected_ticker].iloc[0]
            st.metric("Composite Rank",
                      f"#{df['composite_score'].rank(ascending=False).loc[row.name]:.0f}",
                      f"of {len(df)}")

    if selected_ticker:
        row = df[df['ticker'] == selected_ticker].iloc[0]

        st.markdown(f"### {row['ticker']} — {row['nama']}")
        st.caption(f"Sektor: {row['sektor']}")

        # Price & fundamentals
        st.markdown("#### 💰 Fundamental")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Harga", f"Rp {row['price']:,.0f}")
            st.metric("P/E", f"{row['pe']:.1f}")
        with col2:
            st.metric("Market Cap", f"Rp {row['market_cap']:,.1f}T")
            st.metric("P/B", f"{row['pb']:.2f}")
        with col3:
            st.metric("ROE", f"{row['roe']*100:.1f}%")
            st.metric("ROA", f"{row['roa']*100:.1f}%")
        with col4:
            st.metric("DER", f"{row['der']:.2f}")
            st.metric("Div Yield", f"{row['div_yield']*100:.2f}%")

        # Performance
        st.markdown("#### 📈 Performa Historis")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Return 1Y", f"{row['ret_1y']*100:+.1f}%")
        with col2:
            st.metric("Return 3Y (ann)", f"{row['ret_3y']*100:+.1f}%")
        with col3:
            st.metric("Volatilitas", f"{row['volatility']*100:.1f}%")
        with col4:
            st.metric("Max Drawdown", f"{row['max_dd']*100:.1f}%")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Downside Deviation", f"{row['downside_dev']*100:.1f}%")
        with col2:
            st.metric("Sharpe Ratio", f"{row['sharpe']:.2f}")
        with col3:
            st.metric("Sortino Ratio", f"{row['sortino']:.2f}")

        # Beta factor
        st.markdown("#### 🎯 Beta Factor (Fama-French)")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.metric("β Market", f"{row['beta_mkt']:.2f}")
        with col2:
            st.metric("β SMB", f"{row['beta_smb']:+.2f}")
        with col3:
            st.metric("β HML", f"{row['beta_hml']:+.2f}")
        with col4:
            st.metric("β RMW", f"{row['beta_rmw']:+.2f}")
        with col5:
            st.metric("β CMA", f"{row['beta_cma']:+.2f}")

        # Expected Return Decomposition
        st.markdown("#### 📊 Dekomposisi Expected Return (Fama-French)")
        ff_components = pd.DataFrame({
            'Komponen': ['Risk-Free Rate', 'Market Premium', 'SMB Premium', 'HML Premium',
                         'RMW Premium', 'CMA Premium', 'Total Expected Return'],
            'Kontribusi (%)': [
                st.session_state.rf * 100,
                row['ff_mkt_prem'] * 100,
                row['ff_smb_prem'] * 100,
                row['ff_hml_prem'] * 100,
                row['ff_rmw_prem'] * 100,
                row['ff_cma_prem'] * 100,
                row['ff_expected_return'] * 100,
            ]
        })
        ff_components['Kontribusi (%)'] = ff_components['Kontribusi (%)'].round(3)
        st.dataframe(ff_components, hide_index=True, use_container_width=True)

        # Alpha
        alpha = row['ff_alpha']
        if alpha > 0:
            st.success(f"🟢 **Alpha positif**: +{alpha*100:.2f}% — saham **outperform** FF model (undervalued)")
        else:
            st.warning(f"🔴 **Alpha negatif**: {alpha*100:.2f}% — saham **underperform** FF model (overvalued)")

        # BL view
        st.markdown("#### 🔀 Black-Litterman")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("π Equilibrium (CAPM)", f"{row['bl_pi_eq']*100:+.2f}%")
        with col2:
            st.metric("Investor View", f"{row['bl_view']*100:+.2f}%")
        with col3:
            st.metric("E(R) BL (blended)", f"{row['bl_expected_return']*100:+.2f}%")

        # PMPT scores
        st.markdown("#### 📉 PMPT Metrics")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Sortino", f"{row['sortino']:.2f}")
        with col2:
            st.metric("Up/Down Ratio", f"{row['up_down_ratio']:.2f}")
        with col3:
            st.metric("VaR 95%", f"{row['var_95']*100:+.1f}%")
        with col4:
            st.metric("CVaR 95%", f"{row['cvar_95']*100:+.1f}%")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("PMPT Score", f"{row['pmpt_score']:.2f}")
        with col2:
            grade_color = {'A+': '🟢', 'A': '🟢', 'B': '🟡', 'C': '🟠', 'D': '🔴'}
            grade = row['pmpt_grade']
            st.metric("Grade PMPT", f"{grade_color.get(grade, '⚪')} {grade}")
        with col3:
            st.metric("Composite Score", f"{row['composite_score']:+.2f}")

        # Z-scores
        st.markdown("#### 📐 Z-Score Components (vs universe)")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Z-Score BL", f"{row['z_bl']:+.2f}",
                      help="Standardized Black-Litterman return")
        with col2:
            st.metric("Z-Score FF-Alpha", f"{row['z_ff_alpha']:+.2f}",
                      help="Standardized Fama-French alpha")
        with col3:
            st.metric("Z-Score PMPT", f"{row['z_pmpt']:+.2f}",
                      help="Standardized PMPT score")

        st.caption("Composite Score = 0.4×Z-BL + 0.35×Z-FF-Alpha + 0.25×Z-PMPT")

# === TAB 2: FAMA-FRENCH COMPARISON ===
with tab2:
    st.subheader("📊 Fama-French: Ranking Saham")

    ff_col1, ff_col2 = st.columns([3, 1])
    with ff_col1:
        ff_sort = st.selectbox("Urut berdasarkan",
            ['ff_expected_return', 'ff_alpha', 'beta_mkt'],
            format_func=lambda x: {'ff_expected_return': 'Expected Return',
                                    'ff_alpha': 'Alpha',
                                    'beta_mkt': 'Beta Market'}[x])
    with ff_col2:
        ff_top_n = st.number_input("Top N", 10, 158, 25, key='ff_top_n')

    ff_table = df.nlargest(ff_top_n, ff_sort)[[
        'ticker', 'nama', 'sektor', 'beta_mkt',
        'ff_expected_return', 'ret_3y', 'ff_alpha'
    ]].copy()
    ff_table.columns = ['Kode', 'Nama', 'Sektor', 'β MKT',
                        'E(R) FF', 'Actual 3Y', 'Alpha']

    # Format
    for col in ['E(R) FF', 'Actual 3Y', 'Alpha']:
        ff_table[col] = (ff_table[col] * 100).round(2).astype(str) + '%'
    ff_table['β MKT'] = ff_table['β MKT'].round(2)

    st.dataframe(ff_table, hide_index=True, use_container_width=True)

    # Interpretation
    with st.expander("📚 Cara Membaca"):
        st.markdown("""
        - **β Market** > 1: lebih volatile dari IHSG; β < 1: kurang volatile
        - **E(R) FF**: expected return prediksi Fama-French 5-Factor
        - **Actual 3Y**: return aktual 3 tahun (annualized)
        - **Alpha positif**: saham outperform model → potentially undervalued
        - **Alpha negatif**: saham underperform → potentially overvalued (atau model missing factor)
        """)

# === TAB 3: BLACK-LITTERMAN ===
with tab3:
    st.subheader("🔀 Black-Litterman: Equilibrium vs Views")

    bl_sort = st.selectbox("Urut berdasarkan",
        ['bl_expected_return', 'bl_view_diff', 'bl_pi_eq'],
        format_func=lambda x: {'bl_expected_return': 'E(R) BL',
                                'bl_view_diff': 'View - Equilibrium',
                                'bl_pi_eq': 'π Equilibrium'}[x],
        key='bl_sort')

    bl_top_n = st.slider("Top N", 10, 50, 25, key='bl_top_n')
    bl_table = df.nlargest(bl_top_n, bl_sort)[[
        'ticker', 'nama', 'sektor', 'beta_mkt', 'market_cap',
        'bl_pi_eq', 'bl_view', 'bl_view_diff', 'bl_expected_return'
    ]].copy()
    bl_table.columns = ['Kode', 'Nama', 'Sektor', 'β MKT', 'MCap(T)',
                        'π Equilibrium', 'View', 'Diff', 'E(R) BL']

    for col in ['π Equilibrium', 'View', 'Diff', 'E(R) BL']:
        bl_table[col] = (bl_table[col] * 100).round(2).astype(str) + '%'
    bl_table['β MKT'] = bl_table['β MKT'].round(2)
    bl_table['MCap(T)'] = bl_table['MCap(T)'].round(1)

    st.dataframe(bl_table, hide_index=True, use_container_width=True)

    with st.expander("📚 Cara Membaca"):
        st.markdown("""
        - **π Equilibrium**: return yang implied oleh CAPM (Rf + β × ERP)
        - **View**: ekspektasi investor (default = Fama-French prediction)
        - **Diff = View - Equilibrium**:
          - Positif: investor lebih optimis daripada market
          - Negatif: investor lebih pesimis
        - **E(R) BL**: blended return = (1-confidence)×π + confidence×View
        """)

    st.info(f"💡 Confidence Level saat ini: **{st.session_state.bl_confidence*100:.0f}%**. "
            f"Ubah di halaman **📝 Input Profil**.")

# === TAB 4: PMPT ===
with tab4:
    st.subheader("📉 Post-Modern Portfolio Theory")

    pmpt_sort = st.selectbox("Urut berdasarkan",
        ['pmpt_score', 'sortino', 'up_down_ratio', 'max_dd'],
        format_func=lambda x: {'pmpt_score': 'PMPT Score',
                                'sortino': 'Sortino',
                                'up_down_ratio': 'Up/Down Ratio',
                                'max_dd': 'Max Drawdown'}[x],
        key='pmpt_sort')

    pmpt_ascending = pmpt_sort == 'max_dd'
    pmpt_top_n = st.slider("Top N", 10, 50, 25, key='pmpt_top_n')
    pmpt_table = df.sort_values(pmpt_sort, ascending=pmpt_ascending).head(pmpt_top_n)[[
        'ticker', 'nama', 'sektor', 'ret_3y', 'downside_dev',
        'sortino', 'up_down_ratio', 'max_dd', 'pmpt_score', 'pmpt_grade'
    ]].copy()
    pmpt_table.columns = ['Kode', 'Nama', 'Sektor', 'Ret 3Y', 'DD Dev',
                          'Sortino', 'Up/Down', 'Max DD', 'Score', 'Grade']

    for col in ['Ret 3Y', 'DD Dev', 'Max DD']:
        pmpt_table[col] = (pmpt_table[col] * 100).round(2).astype(str) + '%'
    for col in ['Sortino', 'Up/Down', 'Score']:
        pmpt_table[col] = pmpt_table[col].round(2)

    st.dataframe(pmpt_table, hide_index=True, use_container_width=True)

    with st.expander("📚 Cara Membaca"):
        st.markdown("""
        - **Sortino Ratio** = (Return - MAR) / Downside Deviation → higher is better
        - **Up/Down Ratio**: upside potential / downside risk
        - **Max DD**: puncak ke lembah terdalam
        - **PMPT Score**: 40% Sortino + 30% Up/Down + 30% (1 - MaxDD/tolerance)
        - **Grade**: A+ (>1.5) · A (>1.0) · B (>0.5) · C (>0) · D (≤0)
        """)

st.markdown("---")
st.caption("⚠️ Analisis kuantitatif berbasis model — kombinasikan dengan analisis fundamental & technical untuk keputusan akhir")
