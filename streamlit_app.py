"""
Portfolio Advisor IDX - Streamlit Web App
Rekomendasi portofolio saham Papan Utama BEI berbasis
Fama-French 5F + Black-Litterman + PMPT
"""
import streamlit as st
import pandas as pd

# Page config
st.set_page_config(
    page_title="Portfolio Advisor IDX",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Mobile-friendly CSS
st.markdown("""
<style>
    /* Better mobile spacing */
    .main > div {
        padding-top: 1rem;
        padding-bottom: 1rem;
    }
    /* Metric card styling */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e3a5f 0%, #2b5278 100%);
        padding: 10px;
        border-radius: 8px;
        color: white;
    }
    div[data-testid="stMetric"] label {
        color: #bbd5f0 !important;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: white !important;
        font-size: 1.3rem !important;
    }
    /* Tighter tables on mobile */
    [data-testid="stDataFrame"] {
        font-size: 0.85rem;
    }
    /* Warning styling */
    .warning-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 12px;
        border-radius: 4px;
        margin: 10px 0;
    }
    /* Info box */
    .info-box {
        background: #d1ecf1;
        border-left: 4px solid #17a2b8;
        padding: 12px;
        border-radius: 4px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Set default values di session state"""
    defaults = {
        # Data
        'stock_data': None,
        'last_update': None,
        'update_message': '',

        # User profile
        'profile_name': 'Investor',
        'horizon_years': 5,
        'capital': 100_000_000,
        'risk_profile': 'Moderate',

        # Risk params (auto-computed from profile tapi bisa override)
        'mar': 0.08,
        'max_stocks': 10,
        'max_weight': 0.20,

        # Market params
        'rf': 0.0675,
        'expected_market_return': 0.12,

        # FF premiums
        'smb_premium': 0.025,
        'hml_premium': 0.035,
        'rmw_premium': 0.030,
        'cma_premium': 0.020,

        # BL params
        'bl_tau': 0.05,
        'bl_confidence': 0.50,

        # Portfolio holdings
        'holdings': pd.DataFrame(columns=['ticker', 'lots', 'avg_buy_price']),

        # Investor views (optional override)
        'custom_views': {},

        # Analysis results cache
        'analysis_df': None,
        'selected_portfolio': None,
        'portfolio_stats': None,
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


# Helper functions used across pages
def get_risk_params():
    """Derive risk params dari profile"""
    profile = st.session_state.risk_profile
    mapping = {
        'Conservative': {'risk_aversion': 5.0, 'max_dd_tolerance': 0.10},
        'Moderate':     {'risk_aversion': 2.5, 'max_dd_tolerance': 0.20},
        'Aggressive':   {'risk_aversion': 1.5, 'max_dd_tolerance': 0.35},
    }
    return mapping.get(profile, mapping['Moderate'])


def get_analysis_params():
    """Kumpulkan semua parameter untuk analisis"""
    risk = get_risk_params()
    return {
        'rf': st.session_state.rf,
        'erp': st.session_state.expected_market_return - st.session_state.rf,
        'smb_premium': st.session_state.smb_premium,
        'hml_premium': st.session_state.hml_premium,
        'rmw_premium': st.session_state.rmw_premium,
        'cma_premium': st.session_state.cma_premium,
        'bl_confidence': st.session_state.bl_confidence,
        'bl_tau': st.session_state.bl_tau,
        'risk_aversion': risk['risk_aversion'],
        'max_dd_tolerance': risk['max_dd_tolerance'],
        'mar': st.session_state.mar,
        'max_stocks': st.session_state.max_stocks,
        'max_weight': st.session_state.max_weight,
        'capital': st.session_state.capital,
    }


# Make these available to all pages
st.session_state['_get_analysis_params'] = get_analysis_params
st.session_state['_get_risk_params'] = get_risk_params


# ============ HOME PAGE ============
st.title("📈 Portfolio Advisor IDX")
st.caption("Saham Papan Utama BEI · Fama-French 5-Factor · Black-Litterman · PMPT")

# Status indicator
col1, col2 = st.columns(2)

with col1:
    if st.session_state.stock_data is not None:
        st.success(f"✅ Data: {len(st.session_state.stock_data)} saham")
    else:
        st.warning("⚠️ Data belum ter-update")

with col2:
    if st.session_state.last_update:
        st.info(f"🕐 Update: {st.session_state.last_update.strftime('%d %b %H:%M')}")
    else:
        st.info("🕐 Belum ada data")

st.markdown("---")

# Quick start
st.subheader("🚀 Mulai Di Sini")

st.markdown("""
**Langkah penggunaan:**

1. 📝 **Input Profil** → Isi profil risiko, modal, dan parameter pasar
2. 📊 **Database Saham** → Update data dari Yahoo Finance (sekali klik)
3. 🎯 **Rekomendasi** → Lihat top 10 saham optimal
4. 💼 **Portofolio Saya** → Input saham yang sudah dimiliki
5. 📈 **Analisis Detail** → Deep dive per saham (FF, BL, PMPT)

👈 Buka menu di **sidebar kiri atas** (ikon ☰) untuk navigasi.
""")

# Expandable sections
with st.expander("📚 Apa itu Model Kuantitatif Ini?"):
    st.markdown("""
    **Fama-French 5-Factor Model** — Expected return dihitung dari 5 faktor:
    - Market (beta × equity risk premium)
    - Size (SMB: Small Minus Big)
    - Value (HML: High Minus Low P/B)
    - Profitability (RMW: Robust Minus Weak)
    - Investment (CMA: Conservative Minus Aggressive)

    **Black-Litterman** — Blend equilibrium market (CAPM) dengan views investor
    menggunakan Bayesian update. Hasilnya lebih stabil daripada Markowitz murni.

    **Post-Modern Portfolio Theory (PMPT)** — Fokus pada downside risk (Sortino ratio,
    downside deviation, max drawdown) bukan standard deviation. Lebih sesuai dengan
    psikologi investor yang tidak suka loss.

    **Composite Score** — 40% BL-Return + 35% FF-Alpha + 25% PMPT-Score (Z-standardized).
    """)

with st.expander("⚠️ Keterbatasan & Disclaimer"):
    st.markdown("""
    - **Beta Market** dihitung akurat via regresi OLS vs IHSG
    - **Beta SMB/HML/RMW/CMA adalah proxy** berdasarkan karakteristik fundamental
      (size, PBV, ROE, EPS growth) — factor portfolio sejati untuk IDX tidak tersedia publik
    - Data Yahoo Finance bisa delay 15-20 menit
    - Model kuantitatif punya asumsi dan keterbatasan
    - Past performance ≠ future results
    - **BUKAN rekomendasi investasi resmi**
    - Konsultasikan penasihat keuangan bersertifikat sebelum ambil keputusan
    """)

with st.expander("💡 Tips Penggunaan di Android"):
    st.markdown("""
    **Install seperti app native:**
    1. Buka aplikasi ini di Chrome
    2. Tap menu ⋮ (3 titik kanan atas)
    3. Pilih **"Install app"** atau **"Tambah ke layar utama"**
    4. App muncul di homescreen seperti native

    **Performa:**
    - Update data pertama kali butuh 5-10 menit (158 saham)
    - Data di-cache 1 jam, update ulang akan lebih cepat
    - Bisa tap "Force Update" kalau perlu refresh
    """)

st.markdown("---")
st.caption("⚙️ Versi 1.0 · 158 Saham Papan Utama BEI · Data: Yahoo Finance")
