
from pathlib import Path
import pandas as pd

# ==================================================
# 1. PENGATURAN LOKASI
# ==================================================

ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT / "data_bersih"
OUTPUT_DIR = ROOT / "eksplorasi"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

FILE_DATA = DATA_DIR / "netflix_bersih.csv"
FILE_NEGARA = DATA_DIR / "netflix_negara.csv"

print("=== EKSPLORASI DATA NETFLIX ===")

# ==================================================
# 2. MEMBACA DATA
# ==================================================

if not FILE_DATA.exists():
    raise FileNotFoundError(f"Dataset tidak ditemukan: {FILE_DATA}")

if not FILE_NEGARA.exists():
    raise FileNotFoundError(f"Data negara tidak ditemukan: {FILE_NEGARA}")

df = pd.read_csv(FILE_DATA)
negara = pd.read_csv(FILE_NEGARA)

kolom_wajib = ["show_id", "type", "year_added", "release_year"]

for kolom in kolom_wajib:
    if kolom not in df.columns:
        raise ValueError(f"Kolom {kolom} tidak ditemukan!")

df["year_added"] = pd.to_numeric(
    df["year_added"], errors="coerce"
)

print("Jumlah data:", len(df))
print("Jumlah negara:", len(negara))
print("Kolom:", list(df.columns))

# ==================================================
# 3. RINGKASAN MOVIE DAN TV SHOW
# ==================================================

tipe = (
    df.groupby("type")["show_id"]
    .nunique()
    .reset_index(name="jumlah_judul")
)

tipe.to_csv(
    OUTPUT_DIR / "tabel_ringkasan_tipe.csv",
    index=False
)

# ==================================================
# 4. JUMLAH JUDUL BERDASARKAN TAHUN DITAMBAHKAN
# ==================================================

data_tahun = df.dropna(subset=["year_added"]).copy()

tahun = (
    data_tahun.groupby("year_added")["show_id"]
    .nunique()
    .reset_index(name="jumlah_judul")
    .sort_values("year_added")
)

tahun["year_added"] = tahun["year_added"].astype(int)

tahun.to_csv(
    OUTPUT_DIR / "tabel_jumlah_judul_per_tahun.csv",
    index=False
)

# ==================================================
# 5. TOP 10 NEGARA
# ==================================================

negara_valid = negara[
    negara["negara"].notna()
    & (negara["negara"] != "Tidak diketahui")
].copy()

top_negara = (
    negara_valid.groupby("negara")["show_id"]
    .nunique()
    .reset_index(name="jumlah_judul")
    .sort_values("jumlah_judul", ascending=False)
    .head(10)
)

top_negara.to_csv(
    OUTPUT_DIR / "tabel_top_10_negara.csv",
    index=False
)



# ==================================================
# 6. PROPORSI TV SHOW PER TAHUN + INTERVAL 95%
#    Menggunakan metode Wilson
# ==================================================

# Menghitung jumlah judul berdasarkan tahun dan tipe
data_proporsi = (
    data_tahun.groupby(["year_added", "type"])["show_id"]
    .nunique()
    .unstack(fill_value=0)
)

# Memastikan kedua kolom tipe tersedia
for tipe_konten in ["Movie", "TV Show"]:
    if tipe_konten not in data_proporsi.columns:
        data_proporsi[tipe_konten] = 0

ringkasan = pd.DataFrame({
    "year_added": data_proporsi.index,
    "total_judul": data_proporsi["Movie"] + data_proporsi["TV Show"],
    "jumlah_tv_show": data_proporsi["TV Show"]
}).reset_index(drop=True)

# Menghitung proporsi TV Show
n = ringkasan["total_judul"]
x = ringkasan["jumlah_tv_show"]
p = x / n

# Interval kepercayaan 95% metode Wilson
z = 1.96
denominator = 1 + (z**2 / n)

pusat = (p + z**2 / (2 * n)) / denominator
margin = (
    z * ((p * (1 - p) / n + z**2 / (4 * n**2)) ** 0.5)
) / denominator

ringkasan["proporsi_tv_show"] = p
ringkasan["batas_bawah_95"] = pusat - margin
ringkasan["batas_atas_95"] = pusat + margin

ringkasan["year_added"] = ringkasan["year_added"].astype(int)

ringkasan.to_csv(
    OUTPUT_DIR / "tabel_proporsi_tv_show_per_tahun.csv",
    index=False
)

# ==================================================
# 7. INFORMASI HASIL
# ==================================================

print("\n=== HASIL EKSPLORASI ===")
print("\nJumlah Movie dan TV Show:")
print(tipe.to_string(index=False))

print("\nTop 10 Negara:")
print(top_negara.to_string(index=False))

print("\nRingkasan proporsi TV Show:")
print(ringkasan.to_string(index=False))

print("\nEksplorasi selesai.")
print("Hasil disimpan di:", OUTPUT_DIR)