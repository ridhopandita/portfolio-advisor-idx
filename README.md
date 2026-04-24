# 📈 Portfolio Advisor IDX

**Web app rekomendasi portofolio saham Papan Utama BEI berbasis Fama-French 5-Factor, Black-Litterman, dan Post-Modern Portfolio Theory (PMPT).**

Coverage: **158 saham** · Auto-update via **Yahoo Finance** · Mobile-friendly · Gratis deploy.

## 🎯 Fitur

- 📝 **Input Profil**: Risk profile, modal, parameter pasar, factor premiums
- 📊 **Database 158 Saham**: Auto-fetch harga, fundamental, historical metrics
- 🎯 **Rekomendasi Portofolio**: Top 10 saham optimal dengan Composite Score
- 💼 **Portofolio Saya**: Input holdings + analisis rebalancing
- 📈 **Analisis Detail**: Per-saham breakdown FF/BL/PMPT

## 🚀 Deploy dari HP Android

👉 **Baca [GUIDE_ANDROID.md](GUIDE_ANDROID.md)** untuk panduan step-by-step deploy dari HP tanpa laptop.

Ringkasan cepat:
1. Fork/clone repo ini ke GitHub Anda
2. Daftar di [share.streamlit.io](https://share.streamlit.io) dengan GitHub
3. Tap **Create app** → pilih repo → **Deploy**
4. Akses via URL, install ke homescreen Chrome

## 🖥️ Development Lokal

Jika punya laptop untuk development:

```bash
# Clone repo
git clone https://github.com/USERNAME/portfolio-advisor-idx.git
cd portfolio-advisor-idx

# Setup venv
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install deps
pip install -r requirements.txt

# Run
streamlit run streamlit_app.py
```

App terbuka di `http://localhost:8501`.

## 📁 Struktur Project

```
portfolio-advisor-idx/
├── streamlit_app.py              # Entry point / Home page
├── requirements.txt              # Python dependencies
├── .streamlit/
│   └── config.toml              # Theme & server config
├── utils/
│   ├── __init__.py
│   ├── tickers.py               # Daftar 158 saham Papan Utama
│   ├── data_fetcher.py          # yfinance integration + caching
│   └── models.py                # FF, BL, PMPT calculations
├── pages/
│   ├── 1_📝_Input_Profil.py
│   ├── 2_📊_Database_Saham.py
│   ├── 3_🎯_Rekomendasi.py
│   ├── 4_💼_Portofolio_Saya.py
│   └── 5_📈_Analisis_Detail.py
├── GUIDE_ANDROID.md              # Panduan deploy dari Android
└── README.md                     # File ini
```

## 🔬 Model Kuantitatif

**Fama-French 5-Factor**:
```
E(R) = Rf + βMKT·ERP + βSMB·SMB + βHML·HML + βRMW·RMW + βCMA·CMA
```

**Black-Litterman** (simplified):
```
E(R)_BL = (1 - confidence) · Pi_equilibrium + confidence · View
```

**PMPT Sortino Ratio**:
```
Sortino = (Return - MAR) / Downside_Deviation
```

**Composite Score** (for ranking):
```
Score = 0.4·Z(BL_Return) + 0.35·Z(FF_Alpha) + 0.25·Z(PMPT_Score)
```

## ⚠️ Keterbatasan

- **Beta Market** akurat (regresi OLS vs IHSG)
- **Beta SMB/HML/RMW/CMA adalah proxy** berdasarkan karakteristik fundamental (size, PBV, ROE, EPS growth) — factor portfolio sejati untuk IDX tidak tersedia publik
- Yahoo Finance data bisa delay 15-20 menit
- Free tier Streamlit Cloud ada resource limit (1GB RAM, sleep after 7 days idle)

## ⚖️ Disclaimer

Tools ini adalah **alat bantu analisis kuantitatif**, BUKAN rekomendasi investasi resmi.

- Model kuantitatif punya asumsi dan keterbatasan
- Past performance ≠ future results
- Keputusan investasi tetap tanggung jawab Anda
- Konsultasikan penasihat keuangan bersertifikat

## 📄 License

MIT — bebas dipakai, dimodifikasi, dan dishare.

## 🙋 Dukungan

- Issues: buka di GitHub repo Anda
- Streamlit docs: https://docs.streamlit.io
- yfinance docs: https://ranaroussi.github.io/yfinance/
