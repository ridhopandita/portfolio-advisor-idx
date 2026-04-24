"""
Page 1: Input Profil Investor & Parameter Model
"""
import streamlit as st

st.set_page_config(page_title="Input Profil", page_icon="📝", layout="wide")

st.title("📝 Input Profil & Parameter")

# Guide
with st.expander("ℹ️ Panduan"):
    st.markdown("""
    Isi profil investor & parameter pasar di halaman ini. Semua perubahan tersimpan
    otomatis selama session browser aktif.

    - **Cell profil risiko**: akan auto-set parameter seperti risk aversion & max drawdown
    - **Parameter pasar**: update berdasarkan kondisi terkini (SUN 10Y, expected IHSG return)
    - **Factor premium**: default values untuk IDX — adjust jika Anda punya data terbaru
    """)

# === PROFIL INVESTOR ===
st.subheader("👤 Profil Investor")

col1, col2 = st.columns(2)
with col1:
    st.session_state.profile_name = st.text_input(
        "Nama Investor",
        value=st.session_state.profile_name
    )
    st.session_state.horizon_years = st.number_input(
        "Horizon Investasi (tahun)",
        min_value=1, max_value=30,
        value=int(st.session_state.horizon_years)
    )

with col2:
    st.session_state.capital = st.number_input(
        "Total Modal Tersedia (IDR)",
        min_value=1_000_000,
        value=int(st.session_state.capital),
        step=1_000_000,
        format="%d"
    )
    st.caption(f"Rp {st.session_state.capital:,.0f}")

# === PROFIL RISIKO ===
st.subheader("⚖️ Profil Risiko")

risk_profile = st.radio(
    "Tipe Profil Risiko",
    ['Conservative', 'Moderate', 'Aggressive'],
    index=['Conservative', 'Moderate', 'Aggressive'].index(st.session_state.risk_profile),
    horizontal=True,
    help="Conservative=konservatif, Moderate=seimbang, Aggressive=agresif"
)
st.session_state.risk_profile = risk_profile

# Tampilkan auto-computed params
risk_params = st.session_state['_get_risk_params']()
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Risk Aversion (λ)", f"{risk_params['risk_aversion']:.1f}")
with col2:
    st.metric("Max DD Tolerance", f"{risk_params['max_dd_tolerance']*100:.0f}%")
with col3:
    target_return = {'Conservative': '8-10%', 'Moderate': '10-14%', 'Aggressive': '15%+'}
    st.metric("Target Return", target_return[risk_profile])

st.markdown("#### Parameter Konstrain Portofolio")
col1, col2, col3 = st.columns(3)
with col1:
    st.session_state.mar = st.number_input(
        "Min. Acceptable Return (MAR)",
        min_value=0.0, max_value=0.30,
        value=float(st.session_state.mar),
        step=0.005,
        format="%.3f",
        help="Target minimum return tahunan untuk Sortino Ratio"
    )
    st.caption(f"= {st.session_state.mar*100:.1f}%")

with col2:
    st.session_state.max_stocks = st.number_input(
        "Max Jumlah Saham",
        min_value=3, max_value=25,
        value=int(st.session_state.max_stocks),
        help="Maksimum saham dalam portofolio optimal"
    )

with col3:
    st.session_state.max_weight = st.number_input(
        "Max Bobot per Saham",
        min_value=0.05, max_value=0.50,
        value=float(st.session_state.max_weight),
        step=0.01,
        format="%.2f",
        help="Bobot maksimum tiap saham untuk diversifikasi"
    )
    st.caption(f"= {st.session_state.max_weight*100:.1f}%")

# === PARAMETER PASAR ===
st.subheader("📊 Parameter Pasar Indonesia")

col1, col2 = st.columns(2)
with col1:
    st.session_state.rf = st.number_input(
        "Risk-Free Rate (SUN 10Y)",
        min_value=0.0, max_value=0.20,
        value=float(st.session_state.rf),
        step=0.0025,
        format="%.4f",
        help="Yield Surat Utang Negara 10 tahun (cek website Kemenkeu/BI)"
    )
    st.caption(f"= {st.session_state.rf*100:.2f}%")

with col2:
    st.session_state.expected_market_return = st.number_input(
        "Expected Market Return (IHSG)",
        min_value=0.0, max_value=0.30,
        value=float(st.session_state.expected_market_return),
        step=0.005,
        format="%.4f",
        help="Ekspektasi return IHSG tahunan (historis ~10-12%)"
    )
    st.caption(f"= {st.session_state.expected_market_return*100:.2f}%")

erp = st.session_state.expected_market_return - st.session_state.rf
st.info(f"📈 **Equity Risk Premium (ERP)** = {erp*100:.2f}%")

# === FAMA-FRENCH PREMIUMS ===
st.subheader("🎯 Fama-French Factor Premiums")
st.caption("Default values untuk IDX. Adjust jika punya research terkini.")

col1, col2 = st.columns(2)
with col1:
    st.session_state.smb_premium = st.number_input(
        "SMB Premium (Size)",
        min_value=-0.05, max_value=0.10,
        value=float(st.session_state.smb_premium),
        step=0.005,
        format="%.4f",
        help="Small Minus Big: premium untuk saham kecil"
    )
    st.caption(f"= {st.session_state.smb_premium*100:.2f}%")

    st.session_state.rmw_premium = st.number_input(
        "RMW Premium (Profitability)",
        min_value=-0.05, max_value=0.10,
        value=float(st.session_state.rmw_premium),
        step=0.005,
        format="%.4f",
        help="Robust Minus Weak: premium untuk saham profitable"
    )
    st.caption(f"= {st.session_state.rmw_premium*100:.2f}%")

with col2:
    st.session_state.hml_premium = st.number_input(
        "HML Premium (Value)",
        min_value=-0.05, max_value=0.10,
        value=float(st.session_state.hml_premium),
        step=0.005,
        format="%.4f",
        help="High Minus Low: premium untuk saham value (PBV rendah)"
    )
    st.caption(f"= {st.session_state.hml_premium*100:.2f}%")

    st.session_state.cma_premium = st.number_input(
        "CMA Premium (Investment)",
        min_value=-0.05, max_value=0.10,
        value=float(st.session_state.cma_premium),
        step=0.005,
        format="%.4f",
        help="Conservative Minus Aggressive: premium untuk saham konservatif"
    )
    st.caption(f"= {st.session_state.cma_premium*100:.2f}%")

# === BLACK-LITTERMAN ===
st.subheader("🔀 Parameter Black-Litterman")

col1, col2 = st.columns(2)
with col1:
    st.session_state.bl_tau = st.number_input(
        "Tau (Uncertainty Scalar)",
        min_value=0.01, max_value=1.0,
        value=float(st.session_state.bl_tau),
        step=0.01,
        format="%.3f",
        help="Skalar ketidakpastian prior distribution (tipikal 0.025-0.1)"
    )

with col2:
    st.session_state.bl_confidence = st.slider(
        "Confidence Level (Views)",
        min_value=0.0, max_value=1.0,
        value=float(st.session_state.bl_confidence),
        step=0.05,
        format="%.2f",
        help="Keyakinan terhadap views Anda vs equilibrium market"
    )
    st.caption(f"= {st.session_state.bl_confidence*100:.0f}%")
    if st.session_state.bl_confidence == 0:
        st.caption("🔹 Full equilibrium (ikuti CAPM)")
    elif st.session_state.bl_confidence == 1:
        st.caption("🔹 Full view (ikuti views investor)")
    else:
        st.caption("🔹 Blend equilibrium + views")

st.markdown("---")

# Save status
col1, col2 = st.columns([3, 1])
with col1:
    st.success("✅ Semua parameter tersimpan otomatis")
with col2:
    if st.button("🔄 Reset Default", use_container_width=True):
        for key in ['rf', 'expected_market_return', 'smb_premium', 'hml_premium',
                    'rmw_premium', 'cma_premium', 'bl_tau', 'bl_confidence', 'mar']:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()

# Summary table
with st.expander("📋 Ringkasan Parameter Saat Ini"):
    params = st.session_state['_get_analysis_params']()
    import pandas as pd
    summary = pd.DataFrame([
        ('Modal', f"Rp {st.session_state.capital:,.0f}"),
        ('Horizon', f"{st.session_state.horizon_years} tahun"),
        ('Profil Risiko', st.session_state.risk_profile),
        ('Risk Aversion (λ)', f"{params['risk_aversion']:.1f}"),
        ('Max DD Tolerance', f"{params['max_dd_tolerance']*100:.0f}%"),
        ('MAR', f"{params['mar']*100:.1f}%"),
        ('Max Saham', str(params['max_stocks'])),
        ('Max Bobot/Saham', f"{params['max_weight']*100:.1f}%"),
        ('Risk-Free Rate', f"{params['rf']*100:.2f}%"),
        ('ERP', f"{params['erp']*100:.2f}%"),
        ('SMB / HML / RMW / CMA',
         f"{params['smb_premium']*100:.1f}% / {params['hml_premium']*100:.1f}% / "
         f"{params['rmw_premium']*100:.1f}% / {params['cma_premium']*100:.1f}%"),
        ('BL Confidence', f"{params['bl_confidence']*100:.0f}%"),
    ], columns=['Parameter', 'Nilai'])
    st.dataframe(summary, hide_index=True, use_container_width=True)

st.info("👉 Lanjut ke halaman **Database Saham** untuk update data dari Yahoo Finance.")
