from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# ==================================================
# 1. KONFIGURASI DIREKTORI
# ==================================================

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "eksplorasi"
OUTPUT_DIR = ROOT / "grafik" / "grafik_final"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=== PEMBUATAN GRAFIK NETFLIX ===")


# ==================================================
# 2. MEMBACA TABEL HASIL EKSPLORASI
# ==================================================

def baca_data(nama_file):
    path = DATA_DIR / nama_file

    if not path.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {path}. "
            "Jalankan 02_eksplorasi.py terlebih dahulu."
        )

    return pd.read_csv(path)


tipe = baca_data("tabel_ringkasan_tipe.csv")
tahun = baca_data("tabel_jumlah_judul_per_tahun.csv")
negara = baca_data("tabel_top_10_negara.csv")
proporsi = baca_data("tabel_proporsi_tv_show_per_tahun.csv")


# ==================================================
# 3. FUNGSI MENYIMPAN GRAFIK
# ==================================================

def simpan_grafik(fig, nama_file):

    output_path = OUTPUT_DIR / nama_file

    try:
        fig.tight_layout()

        fig.savefig(
            output_path,
            dpi=300,
            bbox_inches="tight",
            format="png"
        )

        if not output_path.exists() or output_path.stat().st_size == 0:
            raise IOError(f"File grafik gagal disimpan: {output_path}")

        print("Grafik tersimpan:", nama_file)

    finally:
        plt.close(fig)


# ==================================================
# GRAFIK 1 - MOVIE VS TV SHOW
# ==================================================

fig, ax = plt.subplots(figsize=(9, 6))

ax.bar(
    tipe["type"],
    tipe["jumlah_judul"]
)

ax.set_title(
    "Perbandingan Jumlah Movie dan TV Show Netflix",
    fontsize=14,
    fontweight="bold"
)

ax.set_xlabel("Jenis Konten")
ax.set_ylabel("Jumlah Judul")
ax.grid(axis="y", alpha=0.25)

simpan_grafik(fig, "grafik_1_perbandingan_tipe.png")


# ==================================================
# GRAFIK 2 - JUMLAH JUDUL BERDASARKAN TAHUN
# ==================================================

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    tahun["year_added"],
    tahun["jumlah_judul"],
    marker="o",
    linewidth=2
)

ax.set_title(
    "Jumlah Judul yang Ditambahkan Netflix per Tahun",
    fontsize=14,
    fontweight="bold"
)

ax.set_xlabel("Tahun Ditambahkan")
ax.set_ylabel("Jumlah Judul")

ax.set_xticks(tahun["year_added"])
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.3)

simpan_grafik(fig, "grafik_2_jumlah_judul_per_tahun.png")


# ==================================================
# GRAFIK 3 - TOP 10 NEGARA
# ==================================================

negara_plot = negara.sort_values(
    "jumlah_judul",
    ascending=True
)

fig, ax = plt.subplots(figsize=(10, 7))

ax.barh(
    negara_plot["negara"],
    negara_plot["jumlah_judul"]
)

ax.set_title(
    "10 Negara dengan Jumlah Judul Netflix Terbanyak",
    fontsize=14,
    fontweight="bold"
)

ax.set_xlabel("Jumlah Judul")
ax.set_ylabel("Negara")
ax.grid(axis="x", alpha=0.25)

simpan_grafik(fig, "grafik_3_top_10_negara.png")


# ==================================================
# GRAFIK 4 - PROPORSI TV SHOW DAN INTERVAL 95%
# ==================================================

fig, ax = plt.subplots(figsize=(12, 6))

x = proporsi["year_added"]

y = proporsi["proporsi_tv_show"] * 100

bawah = (
    proporsi["proporsi_tv_show"]
    - proporsi["batas_bawah_95"]
) * 100

atas = (
    proporsi["batas_atas_95"]
    - proporsi["proporsi_tv_show"]
) * 100

ax.errorbar(
    x,
    y,
    yerr=[bawah, atas],
    fmt="o-",
    capsize=4,
    linewidth=1.8,
    markersize=5
)

ax.set_title(
    "Proporsi TV Show Netflix per Tahun dengan Interval Kepercayaan 95%",
    fontsize=13,
    fontweight="bold"
)

ax.set_xlabel("Tahun Ditambahkan")
ax.set_ylabel("Proporsi TV Show (%)")

ax.set_xticks(x)
ax.tick_params(axis="x", rotation=45)
ax.grid(alpha=0.3)

simpan_grafik(fig, "grafik_4_proporsi_tv_show_ci95.png")


# ==================================================
# GRAFIK 5 - CONTOH GRAFIK BURUK
# SUMBU Y TERPOTONG
# ==================================================

fig, ax = plt.subplots(figsize=(9, 6))

ax.bar(
    tipe["type"],
    tipe["jumlah_judul"],
    color=["#E50914", "#FF9900"],
    edgecolor="black",
    linewidth=2
)

# Sumbu Y sengaja dimulai dari angka yang tidak nol
# untuk menunjukkan bagaimana perbandingan dapat terlihat menyesatkan

ax.set_ylim(2000, max(tipe["jumlah_judul"]) + 500)

ax.set_title(
    "CONTOH GRAFIK BURUK: Sumbu Y Terpotong",
    fontsize=14,
    fontweight="bold",
    color="red"
)

ax.set_xlabel("Jenis Konten")
ax.set_ylabel("Jumlah Judul")

ax.grid(axis="y", linewidth=1.5)

ax.text(
    0.5,
    0.95,
    "Skala dimulai dari 2.000, bukan 0",
    transform=ax.transAxes,
    ha="center",
    color="red",
    fontweight="bold"
)

simpan_grafik(
    fig,
    "grafik_5_contoh_buruk_sumbu_terpotong.png"
)


# ==================================================
# GRAFIK 6 - VERSI PERBAIKAN GRAFIK 5
# SUMBU Y DIMULAI DARI NOL
# ==================================================

fig, ax = plt.subplots(figsize=(9, 6))

ax.bar(
    tipe["type"],
    tipe["jumlah_judul"],
    color=["#E50914", "#555555"],
    edgecolor="white",
    linewidth=1.2
)

ax.set_ylim(0, max(tipe["jumlah_judul"]) * 1.15)

ax.set_title(
    "Perbandingan Jumlah Movie dan TV Show Netflix",
    fontsize=14,
    fontweight="bold"
)

ax.set_xlabel("Jenis Konten")
ax.set_ylabel("Jumlah Judul")

ax.grid(
    axis="y",
    alpha=0.25
)

ax.set_axisbelow(True)

# Menambahkan angka di atas batang

for i, nilai in enumerate(tipe["jumlah_judul"]):
    ax.text(
        i,
        nilai,
        f"{nilai:,}",
        ha="center",
        va="bottom",
        fontweight="bold"
    )

simpan_grafik(
    fig,
    "grafik_6_perbaikan_sumbu_nol.png"
)


# ==================================================
# GRAFIK 7 - CONTOH GRAFIK BURUK
# CLUTTER DAN WARNA BERLEBIHAN
# ==================================================

negara_buruk = negara.sort_values(
    "jumlah_judul",
    ascending=False
)

fig, ax = plt.subplots(figsize=(12, 7))

# Warna dibuat berlebihan untuk demonstrasi visual clutter

warna_berlebihan = [
    "#FF0000",
    "#00FF00",
    "#0000FF",
    "#FFFF00",
    "#FF00FF",
    "#00FFFF",
    "#FFA500",
    "#8000FF",
    "#00AA00",
    "#FF1493"
]

ax.bar(
    negara_buruk["negara"],
    negara_buruk["jumlah_judul"],
    color=warna_berlebihan,
    edgecolor="black",
    linewidth=2,
    hatch="///"
)

ax.set_title(
    "CONTOH GRAFIK BURUK: Warna dan Dekorasi Berlebihan",
    fontsize=14,
    fontweight="bold",
    color="red"
)

ax.set_xlabel("Negara")
ax.set_ylabel("Jumlah Judul")

# Label sengaja dibuat sulit dibaca
ax.tick_params(axis="x", rotation=75)

# Grid berlebihan untuk contoh clutter
ax.grid(
    axis="both",
    linewidth=1.5,
    color="black"
)

simpan_grafik(
    fig,
    "grafik_7_contoh_buruk_clutter.png"
)


# ==================================================
# 5. SELESAI
# ==================================================

print("\nSemua grafik berhasil dibuat.")
print("Lokasi hasil:", OUTPUT_DIR)