# 🧅 Bawang Merah Sumatera Utara 2025

Dashboard Streamlit yang menyajikan produksi, luas panen, dan produktivitas bawang merah Sumatera Utara tahun 2025 beserta posisinya secara nasional. Dirancang sebagai rujukan bagi pemerintah, pelaku usaha, dan masyarakat.

**Mengapa dibuat?** Tabel BPS Sumatera Utara menyajikan produksi seluruh jenis sayuran dalam satu tabel sehingga angka bawang merah perlu diekstrak dan dicek silang. Dashboard ini menampilkan khusus bawang merah, lengkap dengan sumber dan status verifikasi setiap angka.

**Alur data:** 2 project Neon sumber (produksi, luas panen) → notebook Colab (pemeriksaan, sinkronisasi, kolom turunan) → project Neon pusat → dashboard Streamlit.

## Sumber data
BPS (produksi provinsi 2025, luas panen provinsi dan kabupaten/kota 2025), BPS Kabupaten Karo (Karo Dalam Angka 2026), dan Databoks Katadata (10 provinsi penghasil terbesar 2025, berdasarkan BPS). Daftar lengkap dengan URL ada pada tab *Sumber & Metodologi* dan tabel `sumber_data`.
Angka kabupaten selain Karo berstatus **belum diverifikasi** dan ditandai pada dashboard. Tidak ada data simulasi.

## Struktur repo
```
app.py
requirements.txt
.streamlit/config.toml           tema
.streamlit/secrets.toml.example  contoh kredensial (secrets.toml asli tidak di-commit)
notebooks/Praktikum_SIM_BAWANG_MERAH_SUMUT_2025_Sinkronisasi.ipynb
sql/neon_setup.sql               DDL + INSERT semua project Neon
```

## 1. Akun read-only untuk dashboard (disarankan)
Di Neon Console project `db_PUSAT_BAWANG_MERAH_SUMUT`: *Roles & Databases → Add role* (`dashboard_ro`). Lalu di SQL Editor:
```sql
GRANT USAGE ON SCHEMA public TO dashboard_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO dashboard_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO dashboard_ro;
```

## 2. Jalankan lokal
```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # isi pusat_url
streamlit run app.py
```

## 3. Upload ke GitHub
```bash
git init
git add .
git status                      # pastikan secrets.toml TIDAK tampil
git commit -m "Dashboard Bawang Merah Sumatera Utara 2025"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```
Folder `.streamlit` wajib berada di folder utama repo (bukan di dalam subfolder) agar tema terbaca.

## 4. Deploy di Streamlit Community Cloud
1. share.streamlit.io → login GitHub → **Create app** → pilih repo, branch `main`, file `app.py`.
2. **Advanced settings → Secrets**:
```toml
[neon]
pusat_url = "postgresql://dashboard_ro:PASSWORD@HOST.neon.tech/neondb?sslmode=require"
```
3. **Deploy**.

## 5. Menambah data kecamatan 2025
Unduh tabel BPS kabupaten (Produksi/Luas Panen Menurut Kecamatan 2025) atau data dinas, beri nama `1211_karo_2025_produksi.xlsx` / `1211_karo_2025_luas.xlsx`, unggah ke Colab (sel 11 notebook), lalu jalankan ulang sel 7–10. Tab Kecamatan muncul otomatis. Jumlah kecamatan dicocokkan dengan total kabupaten (toleransi 10%) sebelum dimuat.

Bukan publikasi resmi BPS atau pemerintah.
