import re
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

BASE_DIR = Path(__file__).resolve().parent.parent
DATA = BASE_DIR / "data_bersih" / "netflix_bersih.csv"
CHARTS = BASE_DIR / "grafik" / "grafik_final"

st.set_page_config(
    page_title="Netflix Insights | Data Stories",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------------
# MODE SELECTOR
# ---------------------------------------------------------------
st.markdown("<div class='mode-kicker'>PILIH TAMPILANMU</div>", unsafe_allow_html=True)
c_mode, c_theme = st.columns([1.2, 1])
with c_mode:
    mode = st.radio("Tampilan", ["🎬 SINEMATIK", "📊 STUDIO DATA"], horizontal=True,
                    label_visibility="collapsed", key="dashboard_mode")
with c_theme:
    theme_mode = st.radio("Tema", ["🌙 Gelap", "☀️ Terang"], horizontal=True,
                          label_visibility="collapsed", key="theme_mode")
cinema = mode == "🎬 SINEMATIK"
light = theme_mode == "☀️ Terang"

# ---------------------------------------------------------------
# STYLES  (semua animasi 2D: translate, scale, fade, opacity - tanpa 3D)
# ---------------------------------------------------------------
STREAKS = ("linear-gradient(90deg,#000 0%,#6e0b0b 5%,#ff2a1a 9%,#ff9a00 12%,#1a0000 15%,#e50914 20%,"
           "#ff3d71 26%,#2a0a1a 31%,#c2185b 36%,#120012 42%,#4527a0 48%,#1a1a8c 53%,#0a3cff 58%,"
           "#050520 63%,#00a3ff 69%,#0a1a6a 76%,#3a2bff 84%,#000 90%,#0b4dff 96%,#000 100%)")

if light:
    t = dict(text="#16161f", muted="#55556a", panel="rgba(255,255,255,.88)", panel2="rgba(255,255,255,.96)",
             line="rgba(0,0,0,.13)", nav="rgba(255,255,255,.94)", inp="#ffffff", page="#f4f1f3", streak=.24)
else:
    t = dict(text="#ffffff", muted="#c4c4d0", panel="rgba(16,16,22,.74)", panel2="rgba(30,30,40,.82)",
             line="rgba(255,255,255,.14)", nav="rgba(8,8,12,.78)", inp="#1b1b24", page="#08080b", streak=.60)
if not cinema:
    t["streak"] = t["streak"] * 0.5
title_font = "'Bebas Neue',sans-serif" if cinema else "'DM Sans',sans-serif"
title_size = "40px" if cinema else "27px"
title_weight = "400" if cinema else "800"

root_vars = f""":root{{--text:{t['text']};--muted:{t['muted']};--panel:{t['panel']};--panel2:{t['panel2']};--line:{t['line']};--nav:{t['nav']};--inp:{t['inp']};--page:{t['page']};--streak:{t['streak']};--tfont:{title_font};--tsize:{title_size};--tweight:{title_weight};--red:#e50914}}"""

base_css = """
html{scroll-behavior:smooth}
html,body,[class*='css']{font-family:'DM Sans',sans-serif}
#MainMenu,footer{visibility:hidden}
.stApp{background:var(--page)!important;color:var(--text)!important}
.stApp::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;opacity:var(--streak);background:__STREAKS__;background-size:220% 100%;filter:blur(1.5px);animation:drift 30s ease-in-out infinite alternate;-webkit-mask-image:linear-gradient(180deg,#000 0%,#000 50%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,#000 50%,transparent 100%)}
[data-testid='stAppViewContainer']{position:relative;z-index:1}
[data-testid='stAppViewContainer'],[data-testid='stMain'],[data-testid='stMainBlockContainer'],.block-container{background:transparent!important}
.block-container{max-width:1500px;padding-top:1rem;padding-bottom:4rem}
header[data-testid='stHeader']{background:transparent!important}
header[data-testid='stHeader'] button,header[data-testid='stHeader'] span,header[data-testid='stHeader'] a{color:var(--text)!important}

/* KEYFRAMES (2D only) */
@keyframes drift{0%{background-position:0% 50%}100%{background-position:100% 50%}}
@keyframes shimmer{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes fadeUp{from{opacity:0;transform:translateY(22px)}to{opacity:1;transform:translateY(0)}}
@keyframes imgIn{from{opacity:0;transform:scale(.97)}to{opacity:1;transform:scale(1)}}
@keyframes popIn{0%{transform:scale(.88)}60%{transform:scale(1.07)}100%{transform:scale(1)}}
@keyframes pulseRing{0%{box-shadow:0 0 0 0 rgba(229,9,20,.65)}100%{box-shadow:0 0 0 16px rgba(229,9,20,0)}}
@keyframes sheen{from{left:-45%}to{left:140%}}
@keyframes floatY{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}
@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes glow{0%,100%{text-shadow:0 0 25px rgba(229,9,20,.45)}50%{text-shadow:0 0 55px rgba(255,40,60,.85)}}

/* TEXT COLORS (kontras aman di mode gelap & terang) */
.stApp p,.stApp li,.stApp label,[data-testid='stWidgetLabel'] p,[data-testid='stMarkdownContainer'] p{color:var(--text)}
[data-testid='stCaptionContainer'],[data-testid='stCaptionContainer'] *{color:var(--muted)!important}
.mode-kicker{font-size:11px;letter-spacing:3px;color:var(--muted);font-weight:800;margin:2px 0 8px}

/* RADIO -> PILL */
[data-testid='stHorizontalBlock']{gap:1.4rem}
[data-testid='stRadio'] div[role='radiogroup']{gap:.6rem;flex-wrap:wrap}
[data-testid='stRadio'] label{background:var(--panel2);border:1px solid var(--line);border-radius:999px;padding:8px 18px!important;cursor:pointer;transition:transform .2s,border-color .2s,box-shadow .2s,background .2s}
[data-testid='stRadio'] label>div:first-child{display:none}
[data-testid='stRadio'] label p{color:var(--text)!important;font-weight:700;opacity:1!important;margin:0}
[data-testid='stRadio'] label:hover{border-color:var(--red);transform:translateY(-2px)}
[data-testid='stRadio'] label:active{transform:scale(.93)}
[data-testid='stRadio'] label:has(input:checked){background:linear-gradient(135deg,#e50914,#b20710);border-color:#ff4d5a;box-shadow:0 8px 22px rgba(229,9,20,.4);animation:popIn .35s ease}
[data-testid='stRadio'] label:has(input:checked) p{color:#fff!important}

/* NAVBAR */
.navbar{display:flex;gap:26px;align-items:center;padding:12px 22px;margin:8px 0 18px;border-radius:14px;background:var(--nav);backdrop-filter:blur(14px);border:1px solid var(--line);box-shadow:0 8px 28px rgba(0,0,0,.18);animation:fadeUp .6s both}
.navbar .brand{font-family:'Bebas Neue',sans-serif;font-size:34px;color:#e50914!important;letter-spacing:2px;margin-right:auto;text-shadow:0 0 18px rgba(229,9,20,.35)}
.navbar .navitem{position:relative;color:var(--text)!important;text-decoration:none!important;font-size:13px;font-weight:800;padding:4px 0;transition:transform .2s}
.navbar .navitem:after{content:'';position:absolute;left:0;bottom:-3px;height:2px;width:100%;background:#e50914;transform:scaleX(0);transform-origin:left;transition:transform .3s}
.navbar .navitem:hover:after{transform:scaleX(1)}
.navbar .navitem:active{transform:scale(.92)}

/* HERO (selalu gelap + neon streak supaya teks selalu terbaca, termasuk mode terang) */
.hero{position:relative;overflow:hidden;isolation:isolate;margin-bottom:36px;border-radius:22px;padding:54px 48px;min-height:540px;border:1px solid rgba(255,255,255,.18);box-shadow:0 30px 90px rgba(229,9,20,.28);color:#fff;background:linear-gradient(90deg,rgba(0,0,0,.9) 0%,rgba(0,0,0,.5) 45%,rgba(0,0,0,.12) 100%),linear-gradient(0deg,rgba(0,0,0,.78),transparent 60%),__STREAKS__;background-size:auto,auto,220% 100%;animation:fadeUp .9s both,drift 22s ease-in-out infinite alternate}
.hero:after{content:'';position:absolute;top:0;bottom:0;width:28%;left:-45%;z-index:-1;background:linear-gradient(100deg,transparent,rgba(255,255,255,.15),transparent);animation:sheen 7s ease-in-out infinite}
.hero-n{position:absolute;right:7%;top:3%;font-family:'Bebas Neue',sans-serif;font-size:clamp(220px,26vw,420px);line-height:.85;background:linear-gradient(160deg,#ff4a4a,#e50914 50%,#7d050c);-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;filter:drop-shadow(0 0 40px rgba(229,9,20,.6));opacity:.92;pointer-events:none;animation:floatY 6s ease-in-out infinite}
.hero-tag{color:#ff4d6d;letter-spacing:5px;font-weight:900;font-size:14px;margin-bottom:10px}
.hero-title{font-family:'Bebas Neue',sans-serif;font-size:clamp(56px,8vw,112px);line-height:.92;letter-spacing:3px;background:linear-gradient(90deg,#fff,#ffd0dc,#ff3b52,#fff);background-size:240% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;-webkit-text-fill-color:transparent;animation:shimmer 8s infinite}
.hero-desc{max-width:620px;font-size:17px;line-height:1.7;color:#f0f0f0;margin-top:14px}
.hero-actions{display:flex;gap:12px;margin-top:24px;flex-wrap:wrap}
.btn-play,.btn-info{display:inline-flex;align-items:center;font-weight:800;font-size:15px;padding:12px 26px;border-radius:8px;text-decoration:none!important;transition:transform .2s,background .2s,box-shadow .2s}
.btn-play{background:#fff;color:#000!important}.btn-play:hover{background:rgba(255,255,255,.78);transform:scale(1.05)}
.btn-info{background:rgba(109,109,110,.7);color:#fff!important;backdrop-filter:blur(6px)}.btn-info:hover{background:rgba(109,109,110,.45);transform:scale(1.05)}
.btn-play:active,.btn-info:active{transform:scale(.93)}
.hero-meta{display:inline-block;margin-top:22px;padding:10px 16px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.08);border-radius:99px;backdrop-filter:blur(10px);color:#fff;font-size:13px;letter-spacing:1px}
.hero.studio{min-height:300px;padding:36px 40px}
.hero.studio .hero-title{font-family:'DM Sans',sans-serif;font-size:clamp(36px,5vw,64px);font-weight:900;letter-spacing:0;line-height:1.05}
.hero.studio .hero-tag{letter-spacing:3px}
.hero.studio .hero-desc{font-size:15px}

/* KPI */
.kpi{margin-bottom:10px;position:relative;overflow:hidden;background:var(--panel);backdrop-filter:blur(12px);border:1px solid var(--line);border-left:4px solid #e50914;border-radius:16px;padding:22px;min-height:120px;box-shadow:0 10px 28px rgba(0,0,0,.18);transition:transform .25s,box-shadow .25s;animation:fadeUp .7s both}
.kpi:hover{transform:translateY(-6px) scale(1.02);box-shadow:0 18px 40px rgba(229,9,20,.3)}
.kpi:active{transform:scale(.97)}
.kpi:after{content:'';position:absolute;top:0;bottom:0;width:35%;left:-60%;background:linear-gradient(100deg,transparent,rgba(255,255,255,.14),transparent);transition:left .7s}
.kpi:hover:after{left:130%}
.kpi-label{color:var(--muted);font-size:12px;letter-spacing:1.5px;text-transform:uppercase;font-weight:700}
.kpi-value{color:var(--text);font-size:40px;font-weight:900;margin-top:8px}

/* SECTION + STORY */
.section-title{display:inline-block;font-family:var(--tfont);font-size:var(--tsize);font-weight:var(--tweight);letter-spacing:2px;color:var(--text);margin-top:34px}
.section-title:after{content:'';display:block;height:3px;width:100%;margin-top:2px;background:linear-gradient(90deg,#e50914,#ff6a88,transparent);transform-origin:left;animation:grow 1s .2s both}
.section-sub{color:var(--muted);font-size:13px;margin:6px 0 16px}
.story-panel{background:var(--panel);backdrop-filter:blur(12px);border:1px solid var(--line);border-left:4px solid #e50914;border-radius:16px;padding:24px;margin:15px 0;box-shadow:0 10px 28px rgba(0,0,0,.16);transition:transform .25s,box-shadow .25s;animation:fadeUp .6s both}
.story-panel:hover{transform:translateY(-4px);box-shadow:0 16px 36px rgba(229,9,20,.25)}
.story-heading{font-family:var(--tfont);font-size:34px;font-weight:var(--tweight);letter-spacing:1px;color:var(--text);animation:fadeUp .5s both}
.story-text{color:var(--muted);line-height:1.8}
.footer{margin-top:45px;padding-top:18px;border-top:1px solid var(--line);color:var(--muted);font-size:12px}

/* BUTTONS (animasi klik: hover naik, tekan mengecil, ring merah saat fokus) */
.stButton>button{position:relative;background:var(--panel2)!important;color:var(--text)!important;border:1px solid var(--line)!important;border-radius:12px!important;min-height:48px;font-weight:700;transition:transform .18s,box-shadow .25s,background .25s,border-color .25s!important}
.stButton>button p{color:inherit!important;font-weight:700}
.stButton>button:hover{transform:translateY(-3px);border-color:#e50914!important;box-shadow:0 10px 26px rgba(229,9,20,.35)!important}
.stButton>button:active{transform:scale(.94)!important}
.stButton>button:focus:not(:active){animation:pulseRing .7s ease-out}
.stButton>button[kind='primary'],.stButton>button[data-testid='stBaseButton-primary']{background:linear-gradient(135deg,#e50914,#b20710)!important;color:#fff!important;border-color:#ff4d5a!important;box-shadow:0 8px 22px rgba(229,9,20,.4)!important}
.stButton>button[kind='primary'] p,.stButton>button[data-testid='stBaseButton-primary'] p{color:#fff!important}

/* IMAGES */
[data-testid='stImage'] img{border-radius:12px;border:1px solid var(--line);animation:imgIn .6s ease both;transition:transform .3s,box-shadow .3s}
[data-testid='stImage'] img:hover{transform:scale(1.025);box-shadow:0 16px 38px rgba(0,0,0,.35)}
[data-testid='stImage'] img:active{transform:scale(.985)}

/* SIDEBAR + INPUTS */
[data-testid='stSidebar'],[data-testid='stSidebar']>div:first-child{background:var(--panel2)!important}
[data-testid='stSidebar'] *{color:var(--text)}
[data-baseweb='select']>div,[data-baseweb='input']>div,.stTextInput input{background:var(--inp)!important;color:var(--text)!important;border-color:var(--line)!important;border-radius:12px!important}
[data-baseweb='select'] *,[data-baseweb='popover'] *,[data-baseweb='menu'] *{color:var(--text)!important}
[data-baseweb='popover'] ul,[data-baseweb='popover'] li{background:var(--inp)!important}
[data-baseweb='input']:focus-within{border-color:#e50914!important;box-shadow:0 0 0 3px rgba(229,9,20,.25)!important;transition:box-shadow .2s}
[data-testid='stSlider'] [role='slider']{background:#e50914!important}
[data-testid='stSlider'] p,[data-testid='stSlider'] div{color:var(--text)}
[data-testid='stDataFrame']{border:1px solid var(--line);border-radius:12px;overflow:hidden;animation:fadeUp .6s both}
[data-testid='stSidebar'] hr{border-color:var(--line)!important}

@media(max-width:800px){.hero{padding:34px 24px}.hero-n{opacity:.22}.navbar{gap:14px;flex-wrap:wrap}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
"""
font_import = "@import url(\'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800;900&family=Bebas+Neue&display=swap\');"
css = (font_import + root_vars + base_css).replace("__STREAKS__", STREAKS)
css = re.sub(r"\n\s*\n", "\n", css)  # hindari baris kosong yang merusak render markdown
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Load data
# ---------------------------------------------------------------
if not DATA.exists():
    st.error(f"Dataset tidak ditemukan: {DATA}")
    st.stop()

@st.cache_data
def load_data():
    data = pd.read_csv(DATA)
    if "year_added" not in data.columns:
        data["year_added"] = pd.to_datetime(data.get("date_added"), errors="coerce").dt.year if "date_added" in data.columns else pd.NA
    data["year_added"] = pd.to_numeric(data["year_added"], errors="coerce")
    return data

df = load_data()

# ---------------------------------------------------------------
# Shared filters
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown("<div style='font-family:Bebas Neue;font-size:30px;color:#e50914;letter-spacing:2px'>NETFLIX INSIGHTS</div>", unsafe_allow_html=True)
    st.subheader("Telusuri katalog")
    types = ["All"] + sorted(df["type"].dropna().unique().tolist())
    selected_type = st.selectbox("Jenis konten", types, format_func=lambda x: "Semua" if x == "All" else x)
    available_years = sorted(df["year_added"].dropna().astype(int).unique().tolist())
    selected_years = st.select_slider("Tahun ditambahkan", options=available_years, value=(min(available_years), max(available_years))) if available_years else None
    st.divider()
    st.caption("Kaggle • Netflix Movies and TV Shows")
    st.caption("Data per: September 2021")

filtered = df.copy()
if selected_type != "All":
    filtered = filtered[filtered["type"] == selected_type]
if selected_years:
    filtered = filtered[filtered["year_added"].between(selected_years[0], selected_years[1])]

# ---------------------------------------------------------------
# Navigation + hero
# ---------------------------------------------------------------
st.markdown("<div class='navbar'><span class='brand'>NETFLIX INSIGHTS</span><a class='navitem' target='_self' href='#home'>⌂ Beranda</a><a class='navitem' target='_self' href='#stories'>▣ Kisah Data</a><a class='navitem' target='_self' href='#catalogue'>⌕ Katalog</a></div>", unsafe_allow_html=True)
st.markdown("<div id='home'></div>", unsafe_allow_html=True)

if cinema:
    hero_html = """<div class='hero'><div class='hero-n'>N</div><div class='hero-tag'>✦ &nbsp; NETFLIX DATA ORIGINAL</div><div class='hero-title'>DI BALIK<br>SEMESTA STREAMING</div><div class='hero-desc'>Temukan kisah di balik katalog streaming global. Jelajahi keberagaman konten, pertumbuhan katalog, produksi dari berbagai negara, dan perkembangan konten televisi.</div><div class='hero-actions'><a class='btn-play' target='_self' href='#stories'>▶ &nbsp; Jelajahi Kisah</a><a class='btn-info' target='_self' href='#catalogue'>ⓘ &nbsp; Lihat Katalog</a></div><div class='hero-meta'>KISAH DATA &nbsp; | &nbsp; 8.807 JUDUL &nbsp; | &nbsp; DATA TAHUN 2021</div></div>"""
else:
    hero_html = """<div class='hero studio'><div class='hero-tag'>EKSPLORASI DATA / DATA TAHUN 2021</div><div class='hero-title'>ANALISIS KATALOG<br>NETFLIX</div><div class='hero-desc'>Ringkasan analitis komposisi katalog, penambahan judul dari waktu ke waktu, representasi negara, dan proporsi Acara TV.</div><div class='hero-meta'>Dataset historis · 8.807 judul · Filter akan memperbarui angka di bawah</div></div>"""
st.markdown(hero_html, unsafe_allow_html=True)

# ---------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------
total = len(filtered)
movies = int((filtered["type"] == "Movie").sum())
shows = int((filtered["type"] == "TV Show").sum())
k1, k2, k3 = st.columns(3)
for col, label, value, icon, delay in [(k1, "Judul dalam katalog", f"{total:,}", "✦", 0.1),
                                       (k2, "Film", f"{movies:,}", "🎞️", 0.25),
                                       (k3, "Acara TV", f"{shows:,}", "📺", 0.4)]:
    with col:
        st.markdown(f"<div class='kpi' style='animation-delay:{delay}s'><div class='kpi-label'>{icon} &nbsp; {label}</div><div class='kpi-value'>{value}</div></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------
# STORIES SECTION - LIVE & INTERACTIVE CHARTS
# ---------------------------------------------------------------
st.markdown("<div id='stories'></div>", unsafe_allow_html=True)
st.markdown(
    "<div class='section-title'>" +
    ("✦ Jelajahi kisah data" if cinema else "Ringkasan analisis") +
    "</div><div class='section-sub'>Telusuri pola-pola di balik katalog.</div>",
    unsafe_allow_html=True
)

story_names = [
    "Komposisi Katalog",
    "Linimasa Katalog",
    "Jejak Global",
    "Evolusi Acara TV"
]

story_descriptions = [
    "Film mendominasi katalog, tapi seberapa besar selisihnya?",
    "Telusuri linimasa judul yang ditambahkan ke katalog.",
    "Temukan negara-negara penyumbang judul terbanyak.",
    "Telusuri proporsi Acara TV dari waktu ke waktu."
]

story_texts = [
    "Katalog memuat lebih banyak Film dibandingkan Acara TV. Kisah ini membahas komposisi jenis konten.",
    "Jumlah judul yang ditambahkan berbeda di setiap tahun. Linimasa ini memberi gambaran pola pertumbuhan katalog.",
    "Konten Netflix dalam dataset berasal dari banyak negara. Lihat negara-negara produsen konten terbesar.",
    "Analisis ini menelusuri porsi Acara TV dari waktu ke waktu, lengkap dengan ketidakpastian yang ditunjukkan oleh interval Wilson 95%."
]

if "selected_story" not in st.session_state:
    st.session_state.selected_story = 0

# ---------------------------------------------------------------
# STORY SELECTORS
# ---------------------------------------------------------------
cols = st.columns(4)

for i, col in enumerate(cols):
    with col:
        is_active = i == st.session_state.selected_story

        if st.button(
            story_names[i],
            key=f"story_{i}",
            use_container_width=True,
            type="primary" if is_active else "secondary"
        ):
            st.session_state.selected_story = i
            st.rerun()

selected_story = st.session_state.selected_story

# ---------------------------------------------------------------
# STORY TITLE
# ---------------------------------------------------------------
st.markdown("---")

st.markdown(
    f"<div class='story-heading'>{story_names[selected_story]}</div>"
    f"<div class='section-sub'>{story_descriptions[selected_story]}</div>",
    unsafe_allow_html=True
)

# ---------------------------------------------------------------
# CHART STYLE - MENYESUAIKAN DESIGN DASHBOARD
# ---------------------------------------------------------------
chart_bg = "rgba(0,0,0,0)"
plot_bg = "rgba(30,17,29,0.65)"

font_color = "#F5E9F1" if not light else "#16161f"
accent = "#FF456B"
secondary = "#C77DDB"

def style_plot(fig):

    fig.update_layout(
        template="plotly_dark" if not light else "plotly_white",
        paper_bgcolor=chart_bg,
        plot_bgcolor=plot_bg if not light else "rgba(255,255,255,0.7)",
        font=dict(
            family="DM Sans",
            color=font_color
        ),
        margin=dict(
            l=25,
            r=25,
            t=55,
            b=35
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)"
        )
    )

    fig.update_xaxes(
        gridcolor="rgba(255,255,255,0.10)" if not light else "rgba(0,0,0,0.10)"
    )

    fig.update_yaxes(
        gridcolor="rgba(255,255,255,0.10)" if not light else "rgba(0,0,0,0.10)"
    )

    return fig


# ---------------------------------------------------------------
# STORY 1 - CATALOGUE BREAKDOWN
# ---------------------------------------------------------------
if selected_story == 0:

    counts = (
        filtered["type"]
        .value_counts()
        .reindex(["Movie", "TV Show"], fill_value=0)
        .reset_index()
    )

    counts.columns = ["Content type", "Titles"]

    fig = px.bar(
        counts,
        x="Content type",
        y="Titles",
        color="Content type",
        color_discrete_map={
            "Movie": accent,
            "TV Show": secondary
        },
        text="Titles",
        title="Komposisi Katalog Netflix"
    )

    fig.update_traces(
        textposition="outside",
        marker_line_width=0
    )

    fig.update_layout(
        showlegend=False,
        yaxis_title="Jumlah Judul",
        xaxis_title="Jenis Konten"
    )

    st.plotly_chart(
        style_plot(fig),
        use_container_width=True
    )


# ---------------------------------------------------------------
# STORY 2 - CATALOGUE TIMELINE
# ---------------------------------------------------------------
elif selected_story == 1:

    timeline = filtered.dropna(
        subset=["year_added"]
    ).copy()

    timeline["year_added"] = timeline["year_added"].astype(int)

    timeline = (
        timeline.groupby("year_added")
        .size()
        .reset_index(name="Titles")
        .sort_values("year_added")
    )

    if not timeline.empty:

        fig = px.line(
            timeline,
            x="year_added",
            y="Titles",
            markers=True,
            title="Linimasa Penambahan Katalog",
            color_discrete_sequence=[accent]
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )

        fig.update_layout(
            xaxis_title="Tahun Ditambahkan",
            yaxis_title="Jumlah Judul"
        )

        st.plotly_chart(
            style_plot(fig),
            use_container_width=True
        )

    else:
        st.info("Data tahun tidak tersedia untuk filter ini.")


# ---------------------------------------------------------------
# STORY 3 - GLOBAL FOOTPRINT
# ---------------------------------------------------------------
elif selected_story == 2:

    countries = filtered.dropna(
        subset=["country"]
    ).copy()

    countries["country"] = (
        countries["country"]
        .astype(str)
        .str.split(",")
    )

    countries = countries.explode("country")

    countries["country"] = (
        countries["country"]
        .str.strip()
    )

    countries = countries[
        countries["country"] != ""
    ]

    top_countries = (
        countries["country"]
        .value_counts()
        .head(10)
        .sort_values()
        .reset_index()
    )

    top_countries.columns = ["Country", "Titles"]

    if not top_countries.empty:

        fig = px.bar(
            top_countries,
            x="Titles",
            y="Country",
            orientation="h",
            title="Top 10 Negara Produksi",
            color="Titles",
            color_continuous_scale=[
                "#55244E",
                accent
            ]
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Jumlah Judul",
            yaxis_title="Negara"
        )

        st.plotly_chart(
            style_plot(fig),
            use_container_width=True
        )

    else:
        st.info("Data negara tidak tersedia untuk filter ini.")


# ---------------------------------------------------------------
# STORY 4 - TV SHOW EVOLUTION + WILSON CI 95%
# ---------------------------------------------------------------
elif selected_story == 3:

    # Filter tahun tetap digunakan.
    # Filter tipe sengaja diabaikan agar proporsi tetap valid.

    share_base = df.copy()

    if selected_years:

        share_base = share_base[
            share_base["year_added"].between(
                selected_years[0],
                selected_years[1]
            )
        ]

    share_base = share_base.dropna(
        subset=["year_added", "type"]
    ).copy()

    share_base["year_added"] = (
        share_base["year_added"].astype(int)
    )

    yearly = (
        share_base.groupby("year_added")["type"]
        .agg(
            total="count",
            tv=lambda x: (x == "TV Show").sum()
        )
        .reset_index()
    )

    yearly = yearly[
        yearly["total"] > 0
    ].sort_values("year_added")

    if not yearly.empty:

        z = 1.96

        n = yearly["total"].astype(float)
        p_hat = yearly["tv"] / n

        denom = 1 + z*z/n

        center = (
            p_hat + z*z/(2*n)
        ) / denom

        half = z * (
            (
                p_hat*(1-p_hat)/n
                + z*z/(4*n*n)
            ) ** 0.5
        ) / denom

        yearly["share"] = p_hat * 100

        yearly["lower"] = (
            (center-half).clip(lower=0) * 100
        )

        yearly["upper"] = (
            (center+half).clip(upper=1) * 100
        )

        fig = go.Figure()

        # Upper interval
        fig.add_trace(
            go.Scatter(
                x=yearly["year_added"],
                y=yearly["upper"],
                mode="lines",
                line=dict(width=0),
                showlegend=False,
                hoverinfo="skip"
            )
        )

        # Lower interval + shaded confidence region
        fig.add_trace(
            go.Scatter(
                x=yearly["year_added"],
                y=yearly["lower"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(199,125,219,0.22)",
                name="95% CI",
                hoverinfo="skip"
            )
        )

        # TV Show share
        fig.add_trace(
            go.Scatter(
                x=yearly["year_added"],
                y=yearly["share"],
                mode="lines+markers",
                line=dict(
                    color=accent,
                    width=3
                ),
                marker=dict(size=8),
                name="Proporsi TV Show (%)"
            )
        )

        fig.update_layout(
            title="Proporsi TV Show dengan Wilson CI 95%",
            yaxis_title="Proporsi TV Show (%)",
            xaxis_title="Tahun Ditambahkan"
        )

        st.plotly_chart(
            style_plot(fig),
            use_container_width=True
        )

    else:
        st.info("Data tidak cukup untuk menampilkan proporsi TV Show.")


# ---------------------------------------------------------------
# STORY DESCRIPTION PANEL
# ---------------------------------------------------------------
st.markdown(
    f"""
    <div class='story-panel'>
        <div class='story-heading'>{story_names[selected_story]}</div>
        <div class='story-text'>{story_texts[selected_story]}</div>
    </div>
    """,
    unsafe_allow_html=True
)

# ---------------------------------------------------------------
# Summary panel and note
# ---------------------------------------------------------------
st.markdown("<div class='section-title'>Lebih banyak dari semesta data</div>", unsafe_allow_html=True)
left, right = st.columns([1.1, 1])
with left:
    panel_candidates = [BASE_DIR / "grafik" / "panel_ringkasan" / "panel_ringkasan_netflix.png",
                        BASE_DIR / "grafik" / "panel_ringkasan" / "panel_ringkasan.png",
                        CHARTS / "panel_ringkasan_netflix.png"]
    panel = next((p for p in panel_candidates if p.exists()), None)
    if panel is not None:
        st.image(str(panel), use_container_width=True)
    else:
        st.info("Panel ringkasan belum ditemukan. Periksa folder grafik/panel_ringkasan.")
with right:
    st.markdown("<div class='story-panel'><div class='story-heading'>Di balik angka</div><div class='story-text'>Dashboard ini dibuat dari cuplikan historis katalog Netflix. Isinya temuan eksploratif, bukan ketersediaan streaming secara real-time.<br><br>Analisis ini memperlihatkan pola jenis konten, representasi negara, dan penambahan katalog.</div></div>", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Perbandingan desain
# ---------------------------------------------------------------
st.markdown("<div class='section-title'>Perbandingan desain</div><div class='section-sub'>Contoh grafik buruk dan perbaikannya dari dataset Netflix.</div>", unsafe_allow_html=True)
BAD_CHARTS = BASE_DIR / "grafik" / "grafik_buruk"
bad_files = ["grafik_5_contoh_buruk_sumbu_terpotong.png", "grafik_6_perbaikan_sumbu_nol.png", "grafik_7_contoh_buruk_clutter.png"]
bad_titles = ["Sumbu Y terpotong (demonstrasi)", "Perbaikan: sumbu mulai nol", "Clutter: warna dan dekorasi berlebihan"]
if BAD_CHARTS.exists():
    bc = st.columns(3)
    for i, c in enumerate(bc):
        f = BAD_CHARTS / bad_files[i]
        with c:
            st.caption(bad_titles[i])
            if f.exists():
                st.image(str(f), use_container_width=True)
            else:
                st.caption(f"File belum ditemukan: {f.name}")
else:
    st.info("Folder grafik/grafik_buruk belum ditemukan.")

# ---------------------------------------------------------------
# Catalogue search
# ---------------------------------------------------------------
st.markdown("<div id='catalogue'></div>", unsafe_allow_html=True)
st.markdown("<div class='section-title'>⌕ Jelajahi katalog</div><div class='section-sub'>Cari judul dari dataset.</div>", unsafe_allow_html=True)
search_query = st.text_input("Cari katalog", placeholder="Cari judul, negara, genre, deskripsi...")
catalogue = filtered.copy()
if search_query.strip():
    q = search_query.strip().lower()
    search_columns = [c for c in ["title", "country", "listed_in", "description"] if c in catalogue.columns]
    mask = pd.Series(False, index=catalogue.index)
    for column in search_columns:
        mask |= catalogue[column].fillna("").astype(str).str.lower().str.contains(q, regex=False)
    catalogue = catalogue[mask]
display_columns = [c for c in ["title", "type", "release_year", "country", "rating", "duration", "listed_in"] if c in catalogue.columns]
if display_columns:
    st.dataframe(catalogue[display_columns].sort_values("title"), use_container_width=True, hide_index=True)
st.caption(f"{len(catalogue):,} judul ditampilkan.")
st.markdown("<div class='footer'>NETFLIX INSIGHTS · PROYEK DATA STORYTELLING<br><br>Dataset: Netflix Movies and TV Shows — Kaggle<br>Cuplikan historis katalog. Bukan produk resmi Netflix.</div>", unsafe_allow_html=True)
