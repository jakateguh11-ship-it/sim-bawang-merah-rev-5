"""
Bawang Merah Sumatera Utara 2025: dashboard informasi produksi bawang merah.
Data: database pusat Neon (hasil sinkronisasi notebook Colab). Setiap angka memiliki sumber dan status verifikasi.
"""
import os

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import psycopg2
import streamlit as st

st.set_page_config(page_title="Bawang Merah Sumatera Utara 2025", page_icon="🧅", layout="wide")

BURGUNDY, ROSE, GOLD, GREEN, SAND, INK = "#6B1F3A", "#B5385A", "#D9A441", "#2F6B4F", "#FBF3EA", "#2B2226"
PALET = ["#6B1F3A", "#D9A441", "#2F6B4F", "#B5385A", "#4B6FA5", "#8C6D46", "#7A9E7E", "#C2703D", "#5B5F97", "#A3A3A3"]
STATUS_LABEL = {"terverifikasi_resmi": "Terverifikasi resmi", "belum_diverifikasi": "Belum diverifikasi"}
STATUS_WARNA = {"Terverifikasi resmi": BURGUNDY, "Belum diverifikasi": GOLD}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Source+Sans+3:wght@400;600&display=swap');
html, body, [class*="css"] {{ font-family: 'Source Sans 3', sans-serif; }}
h1, h2, h3, .serif {{ font-family: 'Fraunces', Georgia, serif !important; color: {BURGUNDY}; }}
.hero {{ background: linear-gradient(120deg, #4E1230 0%, {BURGUNDY} 45%, #A8742B 100%); color: #fff; padding: 26px 32px; border-radius: 22px; margin-bottom: 18px; }}
.hero h1 {{ color: #fff !important; font-size: 2.3rem; margin: 0 0 6px 0; }}
.hero p {{ font-size: 1.05rem; margin: 0 0 14px 0; opacity: .95; }}
.chip {{ display: inline-block; background: rgba(255,255,255,.16); border-radius: 999px; padding: 6px 16px; margin: 0 8px 6px 0; font-size: .9rem; }}
.kpi {{ background: #fff; border: 1px solid #EADFD2; border-radius: 18px; padding: 16px 18px 14px; border-top: 6px solid {BURGUNDY}; min-height: 160px; }}
.kpi .lbl {{ font-size: .78rem; letter-spacing: .08em; text-transform: uppercase; color: #6d6168; }}
.kpi .val {{ font-family: 'Fraunces', Georgia, serif; font-size: 2.0rem; font-weight: 700; color: {BURGUNDY}; line-height: 1.15; }}
.kpi .unit {{ font-size: .95rem; color: #6d6168; margin-left: 4px; }}
.kpi .sub {{ font-size: .88rem; margin-top: 4px; color: #4b4046; }}
.insight {{ background: {SAND}; border-left: 6px solid {GOLD}; border-radius: 12px; padding: 14px 18px; margin: 14px 0; font-size: 1.02rem; }}
.note {{ background: #F4F1F6; border-left: 6px solid {ROSE}; border-radius: 12px; padding: 10px 16px; margin: 8px 0; font-size: .95rem; }}
.badge-ok {{ color: {GREEN}; font-weight: 600; }} .badge-warn {{ color: #B26A00; font-weight: 600; }}
[data-testid="stVerticalBlockBorderWrapper"] {{ border-radius: 18px; }}
</style>
""", unsafe_allow_html=True)


def fmt(x, d=0):
    if x is None or pd.isna(x):
        return "-"
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def tema(fig, h=400, legend=True):
    fig.update_layout(height=h, margin=dict(l=10, r=10, t=50, b=10), plot_bgcolor="#fff", paper_bgcolor="#fff",
                      font=dict(family="Source Sans 3, sans-serif", size=13, color=INK), colorway=PALET,
                      title_font=dict(family="Fraunces, Georgia, serif", size=18, color=BURGUNDY),
                      legend=dict(orientation="h", y=-0.2) if legend else dict(), showlegend=legend)
    fig.update_xaxes(gridcolor="#EFE7DD", zeroline=False)
    fig.update_yaxes(gridcolor="#EFE7DD", zeroline=False)
    return fig


def kpi(label, value, unit="", sub="", color=BURGUNDY):
    return (f'<div class="kpi" style="border-top-color:{color}"><div class="lbl">{label}</div>'
            f'<div class="val">{value}<span class="unit">{unit}</span></div><div class="sub">{sub}</div></div>')


def get_dsn():
    try:
        return st.secrets["neon"]["pusat_url"]
    except Exception:
        return os.environ.get("PUSAT_URL")


@st.cache_data(ttl=600, show_spinner="Mengambil data dari Neon...")
def muat(_dsn):
    conn = psycopg2.connect(_dsn, connect_timeout=15)
    out = {}
    try:
        for nama, sql in {"sumut": "SELECT * FROM sumut_pusat", "provinsi": "SELECT * FROM provinsi_pusat",
                          "sumber": "SELECT * FROM sumber_data ORDER BY peringkat, sumber_id"}.items():
            with conn.cursor() as cur:
                cur.execute(sql)
                out[nama] = pd.DataFrame(cur.fetchall(), columns=[d[0] for d in cur.description])
    finally:
        conn.close()
    teks = {"tingkat", "kode_wilayah", "wilayah", "kecamatan", "sumber_produksi", "sumber_luas", "status_produksi", "status_luas", "status_data",
            "catatan", "updated_at", "provinsi", "pulau", "sumber_id", "nama_sumber", "jenis_sumber", "url", "keterangan"}
    for df in out.values():
        for c in df.columns:
            if c not in teks:
                df[c] = pd.to_numeric(df[c], errors="coerce")
    return out


dsn = get_dsn()
if not dsn:
    st.error("Connection string belum diatur. Isi `[neon] pusat_url` di Streamlit Secrets (lihat README).")
    st.stop()
try:
    D = muat(dsn)
except Exception as e:
    st.error(f"Gagal terhubung ke database ({type(e).__name__}). Periksa Secrets dan pastikan notebook sinkronisasi sudah dijalankan.")
    st.stop()
SM, PV, SRC = D["sumut"], D["provinsi"], D["sumber"]
if SM.empty or PV.empty:
    st.warning("Tabel pusat masih kosong. Jalankan notebook sinkronisasi terlebih dahulu.")
    st.stop()
SM["status_label"] = SM["status_produksi"].map(STATUS_LABEL).fillna("Tidak ada data produksi")

prov = SM[SM.tingkat == "provinsi"].iloc[0]
kab_all = SM[SM.tingkat == "kabupaten"].copy()
kec_all = SM[SM.tingkat == "kecamatan"].copy()
sumut_nas = PV[PV.provinsi == "Sumatera Utara"].iloc[0]
tahun = int(prov.tahun)
tgl = pd.to_datetime(SM["updated_at"]).max()

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown('<h2 class="serif">🧅 Bawang Merah Sumut</h2>', unsafe_allow_html=True)
    st.caption("Filter berlaku untuk halaman Ringkasan dan Kabupaten/Kota.")
    sertakan = st.checkbox("Sertakan angka belum diverifikasi", value=True,
                           help="Angka ini belum ditemukan pada tabel resmi BPS dan perlu dicek. Ditandai warna emas pada grafik.")
    daftar = sorted(kab_all.wilayah.unique())
    pilih = st.multiselect("Kabupaten/Kota", daftar, default=daftar)
    if st.button("Muat ulang data"):
        st.cache_data.clear()
        st.rerun()
    st.divider()
    st.caption("Sumber data: Neon PostgreSQL (tabel sumut_pusat, provinsi_pusat, sumber_data).")

kab = kab_all[kab_all.wilayah.isin(pilih)]
if not sertakan:
    kab = kab[~kab.status_produksi.eq("belum_diverifikasi")]
kab_p = kab[kab.produksi_ton.notna()].sort_values("produksi_ton", ascending=False)
n_kec = kec_all.kecamatan.nunique()

# ------------------------------------------------------------------ hero
chips = [f"Tahun data {tahun}", f"{kab_all.wilayah.nunique()} kabupaten/kota tercatat"]
if n_kec:
    chips.append(f"{n_kec} kecamatan")
chips.append(f"Diperbarui {tgl:%d/%m/%Y}")
st.markdown(f"""
<div class="hero"><h1>Bawang Merah Sumatera Utara</h1>
<p>Pusat informasi produksi bawang merah Sumatera Utara tahun {tahun}: rujukan data terpadu bagi pemerintah, pelaku usaha, dan masyarakat.</p>
{''.join(f'<span class="chip">{c}</span>' for c in chips)}</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ KPI
karo = kab_all[kab_all.status_produksi.eq("terverifikasi_resmi")].sort_values("produksi_ton", ascending=False)
sentra = karo.iloc[0] if len(karo) else None
c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(kpi(f"Produksi {tahun}", fmt(prov.produksi_ton), " ton", "BPS, seluruh Sumatera Utara"), unsafe_allow_html=True)
c2.markdown(kpi("Luas panen", fmt(prov.luas_panen_ha), " ha", "BPS Sumatera Utara", GREEN), unsafe_allow_html=True)
c3.markdown(kpi("Produktivitas", fmt(prov.produktivitas_ton_ha, 2), " ton/ha", "produksi ÷ luas panen", GOLD), unsafe_allow_html=True)
c4.markdown(kpi("Peringkat nasional", f"ke-{int(sumut_nas.peringkat_nasional)}", f" dari {len(PV)}", f"ke-{int(sumut_nas.peringkat_pulau)} di Pulau {sumut_nas.pulau}", ROSE), unsafe_allow_html=True)
if sentra is not None:
    c5.markdown(kpi("Sentra utama terverifikasi", sentra.wilayah, "", f"{fmt(sentra.produksi_ton)} ton ({fmt(sentra.pangsa_produksi_persen, 1)}% provinsi)", "#4B6FA5"), unsafe_allow_html=True)

terinci = float(kab_all.produksi_ton.sum())
cakupan = 100 * terinci / float(prov.produksi_ton)
ins = (f"Pada {tahun}, Sumatera Utara memproduksi {fmt(prov.produksi_ton)} ton bawang merah dari luas panen {fmt(prov.luas_panen_ha)} hektare "
       f"(produktivitas {fmt(prov.produktivitas_ton_ha, 2)} ton/ha), menempati peringkat ke-{int(sumut_nas.peringkat_nasional)} nasional dan peringkat ke-{int(sumut_nas.peringkat_pulau)} di Pulau {sumut_nas.pulau} "
       f"di antara {len(PV)} provinsi penghasil terbesar. ")
if sentra is not None:
    ins += f"Kabupaten {sentra.wilayah} menjadi penyumbang terbesar dengan angka terverifikasi ({fmt(sentra.pangsa_produksi_persen, 1)}% produksi provinsi). "
ins += f"Lima kabupaten yang angka produksinya tersedia mencakup {fmt(cakupan, 1)}% produksi provinsi; sisanya berasal dari kabupaten/kota lain yang belum dirinci."
st.markdown(f'<div class="insight">{ins}</div>', unsafe_allow_html=True)

tabs = ["📊 Ringkasan", "🧭 Posisi Nasional", "🏘️ Kabupaten/Kota"]
if n_kec:
    tabs.append("📍 Kecamatan")
tabs += ["✅ Cek Silang Data", "📚 Sumber & Metodologi", "🗂️ Data"]
TI = dict(zip(tabs, st.tabs(tabs)))

# ------------------------------------------------------------------ Ringkasan
with TI["📊 Ringkasan"]:
    if kab_p.empty:
        st.warning("Tidak ada data produksi kabupaten pada kombinasi filter ini.")
    else:
        a, b = st.columns([3, 2])
        with a:
            with st.container(border=True):
                top = kab_p.iloc[::-1]
                fig = px.bar(top, x="produksi_ton", y="wilayah", orientation="h", color="status_label", color_discrete_map=STATUS_WARNA,
                             text=top.produksi_ton.map(lambda v: fmt(v)), labels={"produksi_ton": "Produksi (ton)", "wilayah": "", "status_label": "Status"},
                             title=f"Produksi kabupaten/kota {tahun} (warna = status verifikasi)")
                st.plotly_chart(tema(fig, 420), use_container_width=True)
        with b:
            with st.container(border=True):
                bagian = pd.DataFrame({"Kelompok": ["Kabupaten yang dirinci", "Kabupaten/kota lain (belum dirinci)"],
                                       "Ton": [terinci, max(float(prov.produksi_ton) - terinci, 0)]})
                fig = px.pie(bagian, names="Kelompok", values="Ton", hole=0.55, color_discrete_sequence=[BURGUNDY, "#D9CFC4"], title="Cakupan data kabupaten terhadap provinsi")
                fig.add_annotation(text=f"{fmt(cakupan, 1)}%<br>terinci", showarrow=False, font=dict(size=18, family="Fraunces"))
                st.plotly_chart(tema(fig, 420), use_container_width=True)
        a, b = st.columns(2)
        with a:
            with st.container(border=True):
                fig = px.treemap(kab_p, path=["wilayah"], values="produksi_ton", color="status_label", color_discrete_map=STATUS_WARNA,
                                 title="Peta pohon kontribusi produksi")
                fig.update_traces(texttemplate="%{label}<br>%{value:,.0f} ton")
                st.plotly_chart(tema(fig, 400, False), use_container_width=True)
        with b:
            with st.container(border=True):
                pr = kab_p.dropna(subset=["produktivitas_ton_ha"]).sort_values("produktivitas_ton_ha")
                if pr.empty:
                    st.info("Produktivitas dihitung bila produksi dan luas panen tersedia.")
                else:
                    fig = px.bar(pr, x="produktivitas_ton_ha", y="wilayah", orientation="h", color="status_label", color_discrete_map=STATUS_WARNA,
                                 text=pr.produktivitas_ton_ha.map(lambda v: fmt(v, 2)), labels={"produktivitas_ton_ha": "ton/ha", "wilayah": "", "status_label": "Status"},
                                 title="Produktivitas kabupaten (produksi ÷ luas panen)")
                    fig.add_vline(x=float(prov.produktivitas_ton_ha), line_dash="dash", line_color=GREEN,
                                  annotation_text=f"Sumut {fmt(prov.produktivitas_ton_ha, 2)}", annotation_position="top")
                    st.plotly_chart(tema(fig, 400), use_container_width=True)

# ------------------------------------------------------------------ Posisi Nasional
with TI["🧭 Posisi Nasional"]:
    pn = PV.sort_values("produksi_ton", ascending=False).copy()
    pn["Sorotan"] = np.where(pn.provinsi == "Sumatera Utara", "Sumatera Utara", "Provinsi lain")
    a, b = st.columns([3, 2])
    with a:
        with st.container(border=True):
            fig = px.bar(pn.iloc[::-1], x="produksi_ton", y="provinsi", orientation="h", color="Sorotan",
                         color_discrete_map={"Sumatera Utara": BURGUNDY, "Provinsi lain": "#CFC3B8"}, text=pn.iloc[::-1].produksi_ton.map(lambda v: fmt(v)),
                         labels={"produksi_ton": "Produksi (ton)", "provinsi": ""}, title=f"10 provinsi penghasil bawang merah terbesar {tahun}")
            st.plotly_chart(tema(fig, 480), use_container_width=True)
    with b:
        with st.container(border=True):
            sp = PV[PV.pulau == sumut_nas.pulau].sort_values("produksi_ton", ascending=False)
            fig = px.bar(sp, x="provinsi", y="produksi_ton", text=sp.produksi_ton.map(lambda v: fmt(v)), color="provinsi",
                         color_discrete_map={"Sumatera Utara": BURGUNDY}, labels={"produksi_ton": "Produksi (ton)", "provinsi": ""},
                         title=f"Provinsi penghasil di Pulau {sumut_nas.pulau}")
            st.plotly_chart(tema(fig, 480, False), use_container_width=True)
    pertama = pn.iloc[0]
    st.markdown(f'<div class="insight">Sumatera Utara menyumbang <b>{fmt(sumut_nas.pangsa_persen, 1)}%</b> dari total {len(PV)} provinsi penghasil terbesar. '
                f'Di Pulau {sumut_nas.pulau}, Sumatera Utara berada pada peringkat <b>ke-{int(sumut_nas.peringkat_pulau)}</b> dengan {fmt(sumut_nas.produksi_ton)} ton, '
                f'sedangkan produsen terbesar nasional, {pertama.provinsi}, mencatat {fmt(pertama.produksi_ton)} ton.</div>', unsafe_allow_html=True)
    st.caption("Angka provinsi lain berasal dari BPS yang dihimpun Databoks Katadata (dibulatkan dalam ribu ton). Angka Sumatera Utara memakai data BPS secara langsung.")

# ------------------------------------------------------------------ Kabupaten
with TI["🏘️ Kabupaten/Kota"]:
    tb = kab.copy()
    tb["Status data"] = tb.status_data
    tampil = tb[["wilayah", "produksi_ton", "luas_panen_ha", "produktivitas_ton_ha", "pangsa_produksi_persen", "peringkat_produksi", "status_label", "Status data"]].rename(columns={
        "wilayah": "Kabupaten/Kota", "produksi_ton": "Produksi (ton)", "luas_panen_ha": "Luas panen (ha)", "produktivitas_ton_ha": "Produktivitas (ton/ha)",
        "pangsa_produksi_persen": "Pangsa provinsi (%)", "peringkat_produksi": "Peringkat", "status_label": "Status produksi"}).sort_values("Produksi (ton)", ascending=False, na_position="last")
    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            lp = kab.dropna(subset=["luas_panen_ha"]).sort_values("luas_panen_ha")
            fig = px.bar(lp, x="luas_panen_ha", y="wilayah", orientation="h", text=lp.luas_panen_ha.map(lambda v: fmt(v, 1)), color_discrete_sequence=[GREEN],
                         labels={"luas_panen_ha": "Luas panen (ha)", "wilayah": ""}, title="Luas panen bawang merah per kabupaten/kota (BPS)")
            st.plotly_chart(tema(fig, 420, False), use_container_width=True)
    with b:
        with st.container(border=True):
            sc = kab.dropna(subset=["luas_panen_ha", "produksi_ton"])
            if len(sc) >= 1:
                fig = px.scatter(sc, x="luas_panen_ha", y="produksi_ton", size="produksi_ton", color="status_label", color_discrete_map=STATUS_WARNA,
                                 hover_name="wilayah", text="wilayah", labels={"luas_panen_ha": "Luas panen (ha)", "produksi_ton": "Produksi (ton)", "status_label": "Status"},
                                 title="Luas panen vs produksi")
                fig.update_traces(textposition="top center")
                st.plotly_chart(tema(fig, 420), use_container_width=True)
    st.dataframe(tampil.style.format({"Produksi (ton)": lambda v: fmt(v, 2), "Luas panen (ha)": lambda v: fmt(v, 2), "Produktivitas (ton/ha)": lambda v: fmt(v, 2),
                                      "Pangsa provinsi (%)": lambda v: fmt(v, 1)}), hide_index=True)
    st.caption("Sel kosong berarti angka belum tersedia pada sumber yang dihimpun. Produktivitas hanya dihitung bila produksi dan luas panen sama-sama ada.")

# ------------------------------------------------------------------ Kecamatan
if n_kec:
    with TI["📍 Kecamatan"]:
        kabs = sorted(kec_all.wilayah.unique())
        pk = st.selectbox("Kabupaten", kabs)
        kk = kec_all[kec_all.wilayah == pk].sort_values("produksi_ton", ascending=False)
        a, b = st.columns(2)
        with a:
            with st.container(border=True):
                kp = kk.dropna(subset=["produksi_ton"]).iloc[::-1]
                fig = px.bar(kp, x="produksi_ton", y="kecamatan", orientation="h", text=kp.produksi_ton.map(lambda v: fmt(v)), color_discrete_sequence=[BURGUNDY],
                             labels={"produksi_ton": "Produksi (ton)", "kecamatan": ""}, title=f"Produksi per kecamatan, Kabupaten {pk}")
                st.plotly_chart(tema(fig, 430, False), use_container_width=True)
        with b:
            with st.container(border=True):
                fig = px.pie(kp, names="kecamatan", values="produksi_ton", hole=0.5, title="Kontribusi kecamatan (%)", color_discrete_sequence=PALET)
                st.plotly_chart(tema(fig, 430), use_container_width=True)
        st.dataframe(kk[["peringkat_produksi", "kecamatan", "produksi_ton", "luas_panen_ha", "produktivitas_ton_ha", "pangsa_produksi_persen", "status_label"]], hide_index=True)

# ------------------------------------------------------------------ Cek silang
with TI["✅ Cek Silang Data"]:
    st.markdown('<div class="note">Tabel BPS Provinsi Sumatera Utara menyajikan produksi <b>seluruh jenis sayuran</b> dalam satu tabel. Dashboard ini hanya mengambil kolom bawang merah, '
                'lalu memeriksa setiap angka terhadap total provinsi dan sumber lain. Hasil pemeriksaan ditampilkan di bawah.</div>', unsafe_allow_html=True)
    luas_kab = float(kab_all.luas_panen_ha.sum())
    cek = [("Jumlah produksi kabupaten ≤ total provinsi", f"{fmt(terinci, 2)} ton", f"{fmt(prov.produksi_ton, 2)} ton", "OK" if terinci <= float(prov.produksi_ton) else "PERIKSA"),
           ("Jumlah luas panen kabupaten ≤ luas provinsi", f"{fmt(luas_kab, 2)} ha", f"{fmt(prov.luas_panen_ha, 2)} ha", "OK" if luas_kab <= float(prov.luas_panen_ha) else "PERIKSA"),
           ("Cakupan produksi kabupaten terhadap provinsi", f"{fmt(cakupan, 1)}%", "≤ 100%", "OK" if cakupan <= 100 else "PERIKSA")]
    for r in kab_all.dropna(subset=["produktivitas_ton_ha"]).itertuples():
        cek.append((f"Produktivitas {r.wilayah} wajar (1–40 ton/ha)", f"{fmt(r.produktivitas_ton_ha, 2)} ton/ha", "1–40", "OK" if 1 <= r.produktivitas_ton_ha <= 40 else "PERIKSA"))
    st.dataframe(pd.DataFrame(cek, columns=["Pemeriksaan", "Nilai", "Pembanding", "Status"]), hide_index=True)
    belum = kab_all[kab_all.status_produksi.eq("belum_diverifikasi")]
    tanpa = kab_all[kab_all.produksi_ton.isna()]
    st.subheader("Daftar tugas verifikasi")
    if len(belum):
        st.markdown(f"- **{len(belum)} angka produksi kabupaten belum terverifikasi** ({', '.join(belum.wilayah)}). Cocokkan dengan tabel BPS Sumut *Produksi Tanaman Sayuran menurut Kabupaten/Kota* tahun 2025 (lihat tab Sumber).")
    if len(tanpa):
        st.markdown(f"- **{len(tanpa)} kabupaten/kota baru memiliki luas panen** tanpa angka produksi ({', '.join(tanpa.wilayah)}).")
    if not n_kec:
        st.markdown("- **Data kecamatan 2025 belum dimuat.** Unggah tabel BPS kabupaten atau data dinas melalui notebook sinkronisasi (sel 11); tab Kecamatan akan muncul otomatis.")
    st.markdown(f"- Produksi kabupaten yang dirinci hanya **{fmt(cakupan, 1)}%** dari total provinsi; **{fmt(float(prov.produksi_ton) - terinci, 2)} ton** berasal dari kabupaten/kota lain.")

# ------------------------------------------------------------------ Sumber
with TI["📚 Sumber & Metodologi"]:
    st.subheader("Sumber data")
    st.dataframe(SRC[["sumber_id", "nama_sumber", "jenis_sumber", "url", "peringkat", "keterangan"]], hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("URL"), "nama_sumber": "Sumber", "jenis_sumber": "Jenis", "peringkat": "Prioritas"})
    st.subheader("Definisi dan metode")
    st.markdown("""
- **Produksi** dinyatakan dalam ton; sumber BPS dalam kuintal (1 ton = 10 kuintal).
- **Produktivitas** = produksi ÷ luas panen (ton/ha).
- **Pangsa** kabupaten = produksi kabupaten ÷ produksi provinsi; pangsa kecamatan = produksi kecamatan ÷ jumlah kecamatan yang tercatat pada kabupaten tersebut.
- **Peringkat nasional** disusun dari 10 provinsi penghasil terbesar 2025 (BPS melalui Databoks); **pangsa nasional** dihitung terhadap jumlah 10 provinsi tersebut, bukan terhadap total Indonesia.
- **Status verifikasi:** *terverifikasi resmi* = tercantum pada tabel BPS atau pemerintah daerah; *belum diverifikasi* = belum ditemukan pada tabel resmi dan perlu dicek.
- Data hanya tahun **2025**; dashboard ini tidak menampilkan tren antartahun.
""")
    st.subheader("Keterbatasan")
    st.markdown("""
- Produksi kabupaten 2025 yang terverifikasi baru Kabupaten Karo; angka kabupaten lain menunggu pencocokan dengan tabel BPS Sumatera Utara.
- Luas panen tersedia untuk enam kabupaten/kota; produksi dan luas panen belum tersedia lengkap pada semua kabupaten/kota.
- Data tingkat kecamatan 2025 belum tersedia pada sumber yang dihimpun.
- Dashboard ini bukan publikasi resmi BPS atau pemerintah.
""")

# ------------------------------------------------------------------ Data
with TI["🗂️ Data"]:
    for nama, df in [("sumut_pusat", SM.drop(columns=["status_label"])), ("provinsi_pusat", PV)]:
        with st.expander(f"Tabel {nama} ({len(df)} baris)", expanded=(nama == "sumut_pusat")):
            st.dataframe(df, hide_index=True)
            st.download_button(f"⬇️ Unduh {nama}.csv", df.to_csv(index=False).encode("utf-8"), f"{nama}.csv", "text/csv", key=f"dl_{nama}")

st.divider()
st.caption(f"Bawang Merah Sumatera Utara {tahun} | Data dari basis data Neon. Sumber: BPS, Pemerintah Kabupaten Karo, dan Databoks Katadata. Bukan publikasi resmi.")
