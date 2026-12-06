-- SIM Bawang Merah Sumatera Utara 2025: skrip Neon. Jalankan tiap bagian pada SQL Editor project yang namanya tertulis.

-- ======== PROJECT 1: db_PRODUKSI_SUMUT ========
CREATE TABLE produksi_bawang_merah (
    tingkat VARCHAR(10) NOT NULL,
    kode_wilayah VARCHAR(10) NOT NULL,
    wilayah VARCHAR(60) NOT NULL,
    kecamatan VARCHAR(60) NOT NULL DEFAULT '-',
    tahun INT NOT NULL,
    produksi_ton DECIMAL(14,2) NOT NULL,
    sumber_id VARCHAR(10) NOT NULL,
    status_verifikasi VARCHAR(30) NOT NULL,
    catatan TEXT,
    updated_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (tingkat, wilayah, kecamatan, tahun)
);

CREATE TABLE produksi_provinsi_nasional (
    provinsi VARCHAR(40) NOT NULL,
    pulau VARCHAR(20) NOT NULL,
    tahun INT NOT NULL,
    produksi_ton DECIMAL(14,2) NOT NULL,
    sumber_id VARCHAR(10) NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (provinsi, tahun)
);

INSERT INTO produksi_bawang_merah
(tingkat, kode_wilayah, wilayah, kecamatan, tahun, produksi_ton, sumber_id, status_verifikasi, catatan)
VALUES
('provinsi', '12', 'Sumatera Utara', '-', 2025, 52095.31, 'S01', 'terverifikasi_resmi', 'BPS: 520.953,05 kuintal (Produksi Tanaman Sayuran Menurut Provinsi dan Jenis Tanaman 2025, diperbarui 25 Feb 2026)'),
('kabupaten', '12.11', 'Karo', '-', 2025, 17833.35, 'S04', 'terverifikasi_resmi', 'BPS Kab. Karo, Karo Dalam Angka 2026 Tabel 5.1.4: 178.333,5 kuintal'),
('kabupaten', '12.09', 'Simalungun', '-', 2025, 13839.2, 'S06', 'belum_diverifikasi', 'Angka dari dokumen Bab I; belum dicocokkan dengan tabel BPS Simalungun/BPS Sumut 2025'),
('kabupaten', '12.15', 'Humbang Hasundutan', '-', 2025, 6590.3, 'S06', 'belum_diverifikasi', 'Angka dari dokumen Bab I; belum dicocokkan dengan tabel BPS Sumut 2025'),
('kabupaten', '12.17', 'Samosir', '-', 2025, 4319.02, 'S06', 'belum_diverifikasi', 'Angka dari dokumen Bab I; belum dicocokkan dengan tabel BPS Sumut 2025'),
('kabupaten', '12.05', 'Tapanuli Utara', '-', 2025, 2814.19, 'S06', 'belum_diverifikasi', 'Angka dari dokumen Bab I; belum dicocokkan dengan tabel BPS Sumut 2025');

INSERT INTO produksi_provinsi_nasional
(provinsi, pulau, tahun, produksi_ton, sumber_id)
VALUES
('Jawa Tengah', 'Jawa', 2025, 584030.0, 'S05'),
('Jawa Timur', 'Jawa', 2025, 499460.0, 'S05'),
('Sulawesi Selatan', 'Sulawesi', 2025, 322720.0, 'S05'),
('Sumatera Barat', 'Sumatera', 2025, 232700.0, 'S05'),
('Jawa Barat', 'Jawa', 2025, 194730.0, 'S05'),
('Nusa Tenggara Barat', 'Nusa Tenggara', 2025, 171470.0, 'S05'),
('Sumatera Utara', 'Sumatera', 2025, 52095.31, 'S01'),
('Bali', 'Bali', 2025, 39832.0, 'S05'),
('DI Yogyakarta', 'Jawa', 2025, 26720.0, 'S05'),
('Jambi', 'Sumatera', 2025, 21860.0, 'S05');

-- ======== PROJECT 2: db_LUAS_PANEN_SUMUT ========
CREATE TABLE luas_panen_bawang_merah (
    tingkat VARCHAR(10) NOT NULL,
    kode_wilayah VARCHAR(10) NOT NULL,
    wilayah VARCHAR(60) NOT NULL,
    kecamatan VARCHAR(60) NOT NULL DEFAULT '-',
    tahun INT NOT NULL,
    luas_panen_ha DECIMAL(12,2) NOT NULL,
    sumber_id VARCHAR(10) NOT NULL,
    status_verifikasi VARCHAR(30) NOT NULL,
    catatan TEXT,
    updated_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (tingkat, wilayah, kecamatan, tahun)
);

INSERT INTO luas_panen_bawang_merah
(tingkat, kode_wilayah, wilayah, kecamatan, tahun, luas_panen_ha, sumber_id, status_verifikasi, catatan)
VALUES
('provinsi', '12', 'Sumatera Utara', '-', 2025, 3447.16, 'S02', 'terverifikasi_resmi', 'BPS Sumut: Luas Panen Tanaman Sayuran Menurut Jenis Tanaman 2025'),
('kabupaten', '12.11', 'Karo', '-', 2025, 1072.0, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025; sama dengan BPS Kab. Karo 2025'),
('kabupaten', '12.15', 'Humbang Hasundutan', '-', 2025, 387.5, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025'),
('kabupaten', '12.10', 'Dairi', '-', 2025, 194.0, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025'),
('kabupaten', '12.06', 'Toba', '-', 2025, 138.9, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025 (tertulis Toba Samosir)'),
('kabupaten', '12.02', 'Mandailing Natal', '-', 2025, 74.4, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025'),
('kabupaten', '12.16', 'Pakpak Bharat', '-', 2025, 10.5, 'S03', 'terverifikasi_resmi', 'BPS Sumut tabel kabupaten/kota 2025');

-- ======== PROJECT 3: db_PUSAT_BAWANG_MERAH_SUMUT (tabel pusat kosong; diisi Colab, kecuali sumber_data) ========
CREATE TABLE sumut_pusat (
    tingkat VARCHAR(10) NOT NULL,
    kode_wilayah VARCHAR(10),
    wilayah VARCHAR(60) NOT NULL,
    kecamatan VARCHAR(60) NOT NULL DEFAULT '-',
    tahun INT NOT NULL,
    produksi_ton DECIMAL(14,2),
    luas_panen_ha DECIMAL(12,2),
    produktivitas_ton_ha DECIMAL(8,2),
    sumber_produksi VARCHAR(10),
    sumber_luas VARCHAR(10),
    status_produksi VARCHAR(30),
    status_luas VARCHAR(30),
    status_data VARCHAR(20),
    pangsa_produksi_persen DECIMAL(6,2),
    peringkat_produksi INT,
    catatan TEXT,
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (tingkat, wilayah, kecamatan, tahun)
);

CREATE TABLE provinsi_pusat (
    provinsi VARCHAR(40) NOT NULL,
    pulau VARCHAR(20) NOT NULL,
    tahun INT NOT NULL,
    produksi_ton DECIMAL(14,2) NOT NULL,
    pangsa_persen DECIMAL(6,2),
    peringkat_nasional INT,
    peringkat_pulau INT,
    sumber_id VARCHAR(10),
    updated_at TIMESTAMPTZ,
    PRIMARY KEY (provinsi, tahun)
);

CREATE TABLE sumber_data (
    sumber_id VARCHAR(10) PRIMARY KEY,
    nama_sumber TEXT NOT NULL,
    jenis_sumber VARCHAR(60),
    url TEXT,
    peringkat INT NOT NULL,
    keterangan TEXT
);

INSERT INTO sumber_data (sumber_id, nama_sumber, jenis_sumber, url, peringkat, keterangan)
VALUES
('S01', 'BPS - Produksi Tanaman Sayuran dan Buah-Buahan Semusim Menurut Provinsi dan Jenis Tanaman, 2025', 'BPS (pusat)', 'https://www.bps.go.id/en/statistics-table/3/ZUhFd1JtZzJWVVpqWTJsV05XTllhVmhRSzFoNFFUMDkjMw==/produksi-tanaman-sayuran-menurut-provinsi-dan-jenis-tanaman--2022.html', 1, 'Produksi bawang merah Sumatera Utara 2025: 520.953,05 kuintal; diperbarui 25 Februari 2026'),
('S02', 'BPS Provinsi Sumatera Utara - Luas Panen Tanaman Sayuran dan Buah-Buahan Semusim Menurut Jenis Tanaman, 2025', 'BPS Provinsi', 'https://sumut.bps.go.id/id/statistics-table/3/VTNWM01VdGhTelZTTTNSS1NFSkVZazkzWjJKcWR6MDkjMw==/harvested-area-of-seasonal-vegetables-and-fruits-by-kind-of-plant-in-sumatera-utara-province--2021.html', 1, 'Luas panen bawang merah Sumatera Utara 2025: 3.447,16 ha'),
('S03', 'BPS Provinsi Sumatera Utara - Luas Panen Tanaman Sayuran dan Buah-Buahan Semusim Menurut Kabupaten/Kota dan Jenis Tanaman, 2025', 'BPS Provinsi', 'https://sumut.bps.go.id/id/statistics-table/3/YlhOVmIxcG1abmRxVURoS1dFbFVTamhaUml0aWR6MDkjMw==/luas-panen-tanaman-sayuran-dan-buah-buahan-semusim-menurut-kabupaten-kota-dan-jenis-tanaman-di-provinsi-sumatera-utara--2023.html', 1, 'Diperbarui 25 Mei 2026; kolom bawang merah dari tabel yang memuat seluruh jenis sayuran'),
('S04', 'BPS Kabupaten Karo - Karo Dalam Angka 2026, Tabel 5.1.4 (portal Kata Sada Pemkab Karo)', 'BPS Kabupaten / Satu Data Pemda', 'https://katasada.karokab.go.id/dataset/produksi-tanaman-sayuran-dan-buah-semusim-2022-2025-karo-dalam-angka-2026', 1, 'Produksi bawang merah Karo 2025: 178.333,5 kuintal; lisensi CC BY 4.0'),
('S05', 'Databoks Katadata - Statistik Produksi Bawang Merah Periode 2013-2025 (berdasarkan data BPS)', 'Media data / BPS', 'https://databoks.katadata.co.id/agroindustri/multiple/a8786599d6447d6/produksi-bawang-merah-menurut-provinsi', 2, 'Daftar 10 provinsi penghasil terbesar 2025 (ribu ton, dibulatkan); terbit 28 September 2026'),
('S06', 'Dokumen Bab I (pengguna) - total produksi kabupaten 2025', 'Dokumen pengguna', '-', 5, 'BELUM diverifikasi ke sumber resmi; gantikan dengan tabel BPS Sumut produksi kabupaten/kota 2025'),
('S07', 'BPS Provinsi Sumatera Utara - Produksi Tanaman Sayuran Menurut Kabupaten/Kota dan Jenis Tanaman (tabel rujukan untuk memverifikasi produksi kabupaten 2025)', 'BPS Provinsi', 'https://sumut.bps.go.id/en/statistics-table/3/ZUhFd1JtZzJWVVpqWTJsV05XTllhVmhRSzFoNFFUMDkjMw==/produksi-tanaman-sayuran-menurut-kabupaten-kota-dan-jenis-tanaman-di-provinsi-sumatera-utara--2023.html', 1, 'Pilih tahun 2025 pada tabel; nilai kabupaten 2025 belum dapat dibaca otomatis sehingga perlu dicek manual'),
('S90', 'Unggahan manual - tabel BPS kabupaten/kecamatan 2025', 'BPS (unggahan)', 'https://www.bps.go.id', 1, 'Diisi lewat sel unggah kecamatan di notebook'),
('S91', 'Unggahan manual - data Dinas Pertanian kabupaten (mis. portal data terbuka Kabupaten Karo)', 'Dinas / Pemda (unggahan)', '-', 2, 'Diisi lewat sel unggah kecamatan di notebook');
