# 📱 PANDUAN DEPLOY DARI ANDROID

**Panduan step-by-step untuk deploy Portfolio Advisor IDX dari HP Android, dari nol sampai jalan.**

## 🎯 Yang Akan Anda Capai

Di akhir panduan ini:
- ✅ App berjalan di cloud, bisa diakses dari HP Anda 24/7
- ✅ Terpasang sebagai "app" di homescreen HP (PWA)
- ✅ Auto-update data saham real-time via Yahoo Finance
- ✅ Tidak perlu install Python/IDE di HP
- ✅ Semua gratis selamanya

**Arsitektur:**
```
Code di GitHub  →  Streamlit Cloud run  →  Akses dari Chrome HP
```

---

## 📋 Prasyarat

Cuma butuh HP Android + koneksi internet. Tidak butuh laptop.

**Aplikasi yang akan dipakai:**
- Chrome atau Firefox (untuk browsing)
- Tidak perlu install app lain

**Akun yang akan dibuat (gratis):**
- GitHub (untuk simpan code)
- Streamlit Community Cloud (untuk jalankan app)

---

## 🚀 LANGKAH 1: Buat Akun GitHub

1. Buka Chrome, kunjungi **https://github.com/signup**
2. Isi email → Create account
3. Buat password → Continue
4. Pilih username (contoh: `budisaham`) → Continue
5. Ikuti verifikasi email (buka email, klik link)
6. Pilih plan **Free**
7. Selesai sampai dashboard GitHub

**Tips:** Catat username dan password, akan dipakai nanti.

---

## 📁 LANGKAH 2: Buat Repository Baru

1. Di dashboard GitHub, tap ikon **"+"** kanan atas → **New repository**
2. Isi form:
   - **Repository name**: `portfolio-advisor-idx`
   - **Description**: `Portfolio Advisor Saham IDX` (opsional)
   - Pilih **Public** (wajib public untuk Streamlit Cloud gratis)
   - ✅ Centang **Add a README file**
3. Tap **Create repository**

Sekarang Anda punya repo kosong.

---

## 📤 LANGKAH 3: Upload File ke GitHub

File project ada di ZIP yang saya berikan. Anda perlu upload 1 per 1 atau sekaligus.

### Metode A: Upload via Web (Recommended untuk pemula)

1. Extract ZIP `portfolio-app.zip` di HP:
   - Buka aplikasi **File Manager** bawaan HP atau install **Files by Google**
   - Cari file ZIP yang di-download
   - Tap ZIP → **Extract** → pilih folder tujuan

2. Di GitHub repo Anda (di Chrome), tap **Add file** → **Upload files**

3. Upload files. **PENTING**: GitHub web belum support upload folder langsung dari Android. Solusi:

   **Option 1 (Simplest)**: Upload file satu per satu dengan penamaan yang tepat:
   - Upload file root dulu: `streamlit_app.py`, `requirements.txt`, `.gitignore`
   - Untuk file di folder, GitHub akan auto-create folder kalau nama file-nya pakai path
   - Contoh: saat upload `data_fetcher.py`, ganti nama jadi ketik manual `utils/data_fetcher.py` di commit

   **Option 2 (Lebih mudah)**: Pakai GitHub mobile web dengan create file manual:
   - Tap **Add file** → **Create new file**
   - Di field nama file, ketik path lengkap, misal: `utils/data_fetcher.py`
   - GitHub otomatis bikin folder `utils/` saat Anda save
   - Copy-paste isi file dari ZIP ke editor GitHub
   - Scroll bawah → **Commit new file**

4. Ulangi untuk semua file berikut:

**File di root:**
- `streamlit_app.py`
- `requirements.txt`
- `.gitignore`

**Folder `utils/`:**
- `utils/__init__.py`
- `utils/tickers.py`
- `utils/data_fetcher.py`
- `utils/models.py`

**Folder `pages/`:**
- `pages/1_📝_Input_Profil.py`
- `pages/2_📊_Database_Saham.py`
- `pages/3_🎯_Rekomendasi.py`
- `pages/4_💼_Portofolio_Saya.py`
- `pages/5_📈_Analisis_Detail.py`

**Folder `.streamlit/`:**
- `.streamlit/config.toml`

### Metode B: Pakai Termux (untuk yang familiar terminal)

Jika ribet upload satu-satu, install [Termux](https://f-droid.org/en/packages/com.termux/) dari F-Droid (bukan Play Store — versi Play Store outdated), lalu:

```bash
pkg update && pkg install git
cd /sdcard/Download
# Extract ZIP ke folder portfolio-advisor-idx
git clone https://github.com/USERNAME/portfolio-advisor-idx.git
cd portfolio-advisor-idx
# Copy file dari ZIP ke sini
git add .
git commit -m "Initial commit"
git push  # isi username + personal access token
```

**Tips penting untuk Metode A:** Nama file dengan emoji (`1_📝_Input_Profil.py`) mungkin sulit diketik di keyboard HP. Copy-paste dari panduan ini, atau rename tanpa emoji (tapi nanti sidebar di app kurang pretty).

---

## ☁️ LANGKAH 4: Daftar Streamlit Community Cloud

1. Buka **https://share.streamlit.io** di Chrome
2. Tap **Sign up** atau **Continue with GitHub**
3. Pilih **Continue with GitHub**
4. Otorisasi Streamlit akses GitHub Anda (tap Authorize)
5. Lengkapi profil:
   - Full name
   - Accept terms → **Continue**

Selesai akun Streamlit.

---

## 🚀 LANGKAH 5: Deploy App

1. Di Streamlit Cloud dashboard (https://share.streamlit.io), tap **Create app** kanan atas

2. Tap **"Yup, I have an app"** (karena repo sudah ada)

3. Isi form deploy:
   - **Repository**: pilih `USERNAME/portfolio-advisor-idx`
   - **Branch**: `main`
   - **Main file path**: `streamlit_app.py`
   - **App URL** (opsional): bisa custom jadi `budisaham-portfolio` → URL akan `budisaham-portfolio.streamlit.app`

4. Tap **Deploy!**

5. Tunggu 2-5 menit. Streamlit akan:
   - Clone repo Anda
   - Install dependencies (yfinance, pandas, numpy, streamlit)
   - Run `streamlit_app.py`

6. Setelah selesai, app terbuka otomatis di URL seperti:
   `https://budisaham-portfolio.streamlit.app`

**Troubleshooting**: Jika ada error saat deploy, tap **Manage app** → lihat **Logs** → copy error message → search di Google atau kirim ke saya.

---

## 📲 LANGKAH 6: "Install" App ke Homescreen HP

Supaya Streamlit app terasa kayak aplikasi native di HP:

### Chrome Android

1. Buka URL app Anda di Chrome
2. Tap menu **⋮** (3 titik kanan atas)
3. Tap **Install app** atau **Add to Home screen**
4. Beri nama: **Portfolio IDX**
5. Tap **Add**

Sekarang ada ikon di homescreen — tap = buka app full-screen tanpa URL bar.

### Firefox Android

1. Buka URL app
2. Tap menu **⋮** → **Install**
3. Confirm → shortcut muncul di homescreen

---

## ✅ LANGKAH 7: Test Pertama Kali

1. Tap ikon app di homescreen
2. Tap menu hamburger ☰ kiri atas → **📝 Input Profil**
3. Isi profil, modal, risk tolerance → kembali
4. Buka **📊 Database Saham** → tap **▶️ Mulai Update**
5. Tunggu 3-8 menit (saat data fetch dari Yahoo Finance untuk 158 saham)
6. Buka **🎯 Rekomendasi** → lihat top 10 portofolio optimal

**Jika update data error** (timeout atau rate limit):
- Streamlit Cloud free tier ada resource limit
- Refresh halaman, coba lagi
- Atau kurangi jumlah saham di `utils/tickers.py`

---

## 🔄 Cara Update Code (setelah deploy)

Kalau mau edit kode (misal ganti daftar saham atau UI):

1. Buka repo di GitHub via Chrome
2. Navigate ke file yang mau diedit (misal `utils/tickers.py`)
3. Tap ikon **pensil** ✏️ kanan atas
4. Edit di browser
5. Scroll bawah → **Commit changes**
6. Streamlit Cloud otomatis deteksi perubahan dan **auto-redeploy dalam 30-60 detik**

Tanpa perlu laptop. Cukup edit di GitHub mobile web.

---

## ⚙️ Edit via GitHub Codespaces (Power User)

Streamlit punya integrasi GitHub Codespaces — editor VS Code di browser:

1. Di repo GitHub, tap **Code** (tombol hijau) → tab **Codespaces**
2. Tap **Create codespace on main**
3. Tunggu 1-2 menit (provisioning)
4. VS Code muncul di browser Chrome — bisa edit multiple file sekaligus
5. Save (Ctrl+S) → commit via terminal built-in
6. Auto-deploy ke Streamlit Cloud

Codespaces free tier: 60 jam/bulan untuk akun personal.

---

## 💡 Tips Pemakaian Sehari-hari

### Update Data Saham
- Default cache **1 jam**. Setelah 1 jam data akan re-fetch saat halaman dibuka
- Tekan **🔄 Force Update** untuk manual refresh
- Fetch 158 saham ~5-10 menit di Streamlit Cloud free tier

### Simpan Portofolio
- Session state hanya bertahan selama tab terbuka
- Export portofolio → **💾 Export CSV** → simpan di Google Drive
- Import kembali kapan saja via **Upload CSV**

### Performance Tuning
- App free tier Streamlit akan "sleep" setelah 7 hari tidak dipakai
- Cukup buka URL, app auto "wake up" dalam 1-2 menit
- Private repo juga bisa, tapi ganti ke plan berbayar Streamlit

### Troubleshooting Umum

**Error "Out of memory"**
- Streamlit free tier memori 1GB. Kurangi saham di `tickers.py` jadi ~80-100 saham.

**yfinance rate limit**
- Tunggu 15 menit, coba lagi
- Tambah `time.sleep(0.2)` di `data_fetcher.py`

**App tidak load**
- Buka https://share.streamlit.io → **Manage app** → **Reboot**

**Data tidak update**
- Force cache clear: tap **🔄 Force Update** di page Database Saham

---

## 🎨 Customization Ideas

### Ganti Daftar Saham
Edit `utils/tickers.py` di GitHub, tambah/hapus tuple `(kode, nama, sektor)`.

### Ganti Tema Warna
Edit `.streamlit/config.toml`:
```toml
[theme]
primaryColor = "#your-color"
```

### Tambah Grafik
Di halaman mana saja tambah:
```python
import streamlit as st
st.line_chart(df[['ticker', 'ret_3y']])
```

### Tambah Watchlist Sendiri
Bikin page baru di `pages/6_⭐_Watchlist.py` dengan list saham favorit.

---

## 💰 Cost Breakdown

| Item | Cost |
|------|------|
| GitHub account | Gratis |
| Streamlit Community Cloud | Gratis (public repo) |
| Yahoo Finance data | Gratis |
| Koneksi internet HP | Variable (paket Anda) |
| **TOTAL** | **Gratis** |

---

## 🆘 Bantuan Lanjutan

- **Streamlit docs**: https://docs.streamlit.io
- **GitHub mobile guide**: https://docs.github.com/en/get-started
- **Yahoo Finance issues**: https://github.com/ranaroussi/yfinance/issues
- **Community forum**: https://discuss.streamlit.io

---

**Selamat! Anda baru saja deploy aplikasi Python full-stack dari HP Android tanpa laptop.** 🎉
