
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.image as mpimg
import numpy as np
from pathlib import Path

# ==========================================
# 1. KONFIGURASI FOLDER
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
GRAFIK_DIR = BASE_DIR / "grafik" / "grafik_final"

OUTPUT_FILE = GRAFIK_DIR / "panel_ringkasan_netflix.png"

# ==========================================
# 2. PALET WARNA CINEMATIC
# ==========================================

BG_TOP = "#18213D"
BG_BOTTOM = "#0E152A"
CARD = "#252746"
GOLD = "#DDBB83"
TEAL = "#78C9C1"
WHITE = "#F4F1EA"
MUTED = "#B5BED2"
CHART_BG = "#F2F0EA"

# ==========================================
# 3. DATA KPI
# ==========================================

kpis = [
    ("8,807", "TOTAL TITLES", GOLD),
    ("6,131", "MOVIES", TEAL),
    ("2,676", "TV SHOWS", GOLD),
    ("USA", "TOP COUNTRY", TEAL),
]

# ==========================================
# 4. DAFTAR GRAFIK
# ==========================================

charts = [
    (
        "01",
        "CONTENT BREAKDOWN",
        "grafik_1_perbandingan_tipe.png"
    ),
    (
        "02",
        "CONTENT TIMELINE",
        "grafik_2_jumlah_judul_per_tahun.png"
    ),
    (
        "03",
        "GLOBAL CONTENT DISTRIBUTION",
        "grafik_3_top_10_negara.png"
    ),
    (
        "04",
        "TV SHOW PROPORTION | CI 95%",
        "grafik_4_proporsi_tv_show_ci95.png"
    ),
]

# ==========================================
# 5. MEMBUAT FIGURE
# ==========================================

fig = plt.figure(figsize=(18, 10.125), dpi=200)
fig.patch.set_facecolor(BG_BOTTOM)

# Background gradient
gradient = np.linspace(0, 1, 600)
gradient = np.vstack((gradient, gradient))

ax_bg = fig.add_axes([0, 0, 1, 1], zorder=0)
ax_bg.imshow(
    gradient.T,
    aspect="auto",
    extent=[0, 1, 0, 1],
    cmap=plt.cm.viridis,
    alpha=0.0
)

# Gradient dibuat manual
from matplotlib.colors import to_rgb

top = np.array(to_rgb(BG_TOP))
bottom = np.array(to_rgb(BG_BOTTOM))

gradient_rgb = np.zeros((600, 1000, 3))

for i in range(600):
    ratio = i / 599
    color = bottom * (1 - ratio) + top * ratio
    gradient_rgb[i, :, :] = color

ax_bg.imshow(
    gradient_rgb,
    extent=[0, 1, 0, 1],
    aspect="auto",
    origin="lower"
)

ax_bg.axis("off")

# ==========================================
# 6. HEADER
# ==========================================

fig.text(
    0.045, 0.945,
    "NETFLIX",
    fontsize=15,
    fontweight="bold",
    color=GOLD,
    family="DejaVu Sans"
)

fig.text(
    0.955, 0.945,
    "DATA ANALYTICS  /  2026",
    fontsize=9,
    color=MUTED,
    ha="right"
)

fig.text(
    0.045, 0.885,
    "THE WORLD OF NETFLIX",
    fontsize=29,
    fontweight="bold",
    color=WHITE
)

fig.text(
    0.047, 0.850,
    "A visual exploration of Netflix's content library",
    fontsize=11,
    color=MUTED
)

# Garis dekoratif
fig.add_artist(
    plt.Line2D(
        [0.045, 0.955],
        [0.825, 0.825],
        color=GOLD,
        linewidth=0.8,
        alpha=0.65
    )
)

# ==========================================
# 7. KPI CARDS
# ==========================================

kpi_positions = [
    0.045, 0.277, 0.509, 0.741
]

for i, (value, label, accent) in enumerate(kpis):

    x = kpi_positions[i]
    y = 0.700
    w = 0.214
    h = 0.095

    card = patches.FancyBboxPatch(
        (x, y),
        w, h,
        boxstyle="round,pad=0.008,rounding_size=0.012",
        transform=fig.transFigure,
        facecolor=CARD,
        edgecolor="#414969",
        linewidth=0.8
    )

    fig.add_artist(card)

    fig.text(
        x + 0.018,
        y + 0.047,
        value,
        fontsize=22,
        fontweight="bold",
        color=accent
    )

    fig.text(
        x + 0.018,
        y + 0.018,
        label,
        fontsize=8,
        color=MUTED
    )

# ==========================================
# 8. CHART CARDS
# ==========================================

chart_positions = [
    (0.045, 0.390),
    (0.515, 0.390),
    (0.045, 0.075),
    (0.515, 0.075),
]

chart_width = 0.44
chart_height = 0.285

for i, chart in enumerate(charts):

    number, title, filename = chart
    x, y = chart_positions[i]

    image_path = GRAFIK_DIR / filename

    if not image_path.exists():
        raise FileNotFoundError(
            f"Grafik tidak ditemukan: {image_path}"
        )

    # Card background
    card = patches.FancyBboxPatch(
        (x, y),
        chart_width,
        chart_height,
        boxstyle="round,pad=0.008,rounding_size=0.012",
        transform=fig.transFigure,
        facecolor=CHART_BG,
        edgecolor="#B9B5A9",
        linewidth=0.7,
        zorder=2
    )

    fig.add_artist(card)

    # Judul grafik
    fig.text(
        x + 0.018,
        y + chart_height - 0.035,
        f"{number}  /  {title}",
        fontsize=9,
        fontweight="bold",
        color="#252746",
        zorder=4
    )

    # Memuat gambar grafik
    img = mpimg.imread(image_path)

    ax = fig.add_axes([
        x + 0.012,
        y + 0.012,
        chart_width - 0.024,
        chart_height - 0.060
    ])

    ax.imshow(img)
    ax.axis("off")
    ax.set_zorder(3)

# ==========================================
# 9. FOOTER
# ==========================================

fig.add_artist(
    plt.Line2D(
        [0.045, 0.955],
        [0.050, 0.050],
        color="#414969",
        linewidth=0.8
    )
)

fig.text(
    0.045, 0.027,
    "VISUALISASI DAN INTERPRETASI DATA",
    fontsize=7,
    color=MUTED
)

fig.text(
    0.955, 0.027,
    "NETFLIX TITLES DATASET",
    fontsize=7,
    color=GOLD,
    ha="right"
)

# ==========================================
# 10. SIMPAN PANEL
# ==========================================

fig.savefig(
    OUTPUT_FILE,
    dpi=200,
    bbox_inches="tight",
    facecolor=BG_BOTTOM
)

plt.close(fig)

print("\nPanel ringkasan berhasil dibuat!")
print(f"Lokasi: {OUTPUT_FILE}")
