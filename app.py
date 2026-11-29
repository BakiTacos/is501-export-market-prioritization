import os
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Rekomendasi Ekspor · IS501 Machine Learning",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Country ISO-3 -> Flag Emoji mapping
ISO_FLAGS = {
    "THA": "🇹🇭", "JPN": "🇯🇵", "CHN": "🇨🇳", "SGP": "🇸🇬", "MYS": "🇲🇾",
    "KOR": "🇰🇷", "AUS": "🇦🇺", "USA": "🇺🇸", "IND": "🇮🇳", "VNM": "🇻🇳",
    "PHL": "🇵🇭", "PAK": "🇵🇰", "OMN": "🇴🇲", "SAU": "🇸🇦", "ARE": "🇦🇪",
    "TLS": "🇹🇱", "LKA": "🇱🇰", "DEU": "🇩🇪", "NLD": "🇳🇱", "GBR": "🇬🇧",
    "FRA": "🇫🇷", "ITA": "🇮🇹", "ESP": "🇪🇸", "BEL": "🇧🇪", "CHE": "🇨🇭",
    "RUS": "🇷🇺", "KAZ": "🇰🇿", "JOR": "🇯🇴", "LBN": "🇱🇧", "SWE": "🇸🇪",
    "NOR": "🇳🇴", "PNG": "🇵🇬", "NZL": "🇳🇿", "CAN": "🇨🇦", "BRA": "🇧🇷",
    "BGD": "🇧🇩", "BRN": "🇧🇳", "HKG": "🇭🇰", "KHM": "🇰🇭", "LAO": "🇱🇦",
    "MMR": "🇲🇲", "QAT": "🇶🇦", "POL": "🇵🇱", "PRT": "🇵🇹", "GRC": "🇬🇷",
    "DNK": "🇩🇰", "FIN": "🇫🇮", "CZE": "🇨🇿", "MEX": "🇲🇽", "NGA": "🇳🇬",
    "KEN": "🇰🇪", "GHA": "🇬🇭", "DZA": "🇩🇿", "IRQ": "🇮🇶", "ISR": "🇮🇱",
    "FJI": "🇫🇯", "MDV": "🇲🇻", "NPL": "🇳🇵", "PAN": "🇵🇦", "SEN": "🇸🇳",
}


def get_flag(iso_code: str) -> str:
    return ISO_FLAGS.get(str(iso_code).upper().strip(), "🌐")


def render_html_table(df: pd.DataFrame, badge_cols=None, max_height: int = 440) -> str:
    badge_cols = set(badge_cols or [])
    headers_html = "".join(f"<th>{col}</th>" for col in df.columns)
    rows_html = []
    for _, row in df.iterrows():
        tds = []
        for col in df.columns:
            val = str(row[col])
            if col in badge_cols:
                if "Prioritas" in val:
                    tds.append(f'<td><span class="tbl-badge-prio">{val}</span></td>')
                else:
                    tds.append(f'<td><span class="tbl-badge-std">{val}</span></td>')
            else:
                tds.append(f"<td>{val}</td>")
        rows_html.append("<tr>" + "".join(tds) + "</tr>")
    return (
        f'<div class="custom-tbl-wrap" style="max-height:{max_height}px;">'
        f'<table class="custom-tbl">'
        f"<thead><tr>{headers_html}</tr></thead>"
        f'<tbody>{"".join(rows_html)}</tbody>'
        f"</table></div>"
    )


# ----------------- CUSTOM CSS (WARM CREAM + GOLDEN AMBER + MINT) -----------------
st.markdown(
    """
    <style>
    /* Force Light Mode even when OS/browser is in Dark Mode */
    :root, html, body, .stApp {
        color-scheme: light !important;
        background-color: #FFFBF5 !important;
        color: #18181B !important;
    }
    header[data-testid="stHeader"] {
        background-color: #FFFBF5 !important;
        color: #18181B !important;
    }
    header[data-testid="stHeader"] button,
    header[data-testid="stHeader"] svg {
        color: #18181B !important;
        fill: #18181B !important;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
    }

    /* Native widget light overrides (Selectbox, Input, NumberInput, Radio, Slider, Form, Expander) */
    label, .stRadio label, .stSelectbox label, .stSlider label, .stTextInput label, .stNumberInput label,
    div[data-testid="stWidgetLabel"] p, div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stCaptionContainer"] {
        color: #292524 !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #E2D9C8 !important;
        border-radius: 10px !important;
        color: #18181B !important;
    }
    div[data-baseweb="select"] span, div[data-baseweb="select"] svg {
        color: #18181B !important;
        fill: #18181B !important;
    }
    div[data-baseweb="popover"], ul[role="listbox"], li[role="option"] {
        background-color: #FFFFFF !important;
        color: #18181B !important;
    }
    li[role="option"]:hover, li[role="option"][aria-selected="true"] {
        background-color: #FEF3C7 !important;
        color: #18181B !important;
    }
    div[data-baseweb="input"], div[data-baseweb="base-input"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2D9C8 !important;
        border-radius: 10px !important;
    }
    input[type="text"], input[type="number"] {
        background-color: #FFFFFF !important;
        color: #18181B !important;
        -webkit-text-fill-color: #18181B !important;
    }
    div[data-testid="stNumberInput"] button {
        background-color: #FAF6EE !important;
        color: #18181B !important;
        border-color: #E2D9C8 !important;
    }
    div[data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #EFE7D6 !important;
        border-radius: 16px !important;
        padding: 1.2rem !important;
        box-shadow: 0 3px 10px rgba(24, 24, 27, 0.04);
    }
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #EFE7D6 !important;
        border-radius: 12px !important;
    }
    div[data-testid="stExpander"] summary, div[data-testid="stExpander"] p {
        color: #18181B !important;
    }
    div[data-testid="stSlider"] div[data-testid="stThumbValue"] {
        color: #18181B !important;
        background-color: #FEF3C7 !important;
        padding: 1px 8px;
        border-radius: 999px;
        font-weight: 700;
    }
    div[data-testid="stRadio"] label span, div[data-testid="stRadio"] p {
        color: #18181B !important;
    }
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF !important;
        border: 1px solid #EFE7D6 !important;
        border-radius: 14px !important;
        overflow: hidden;
    }

    /* Custom HTML Table matching warm cream + amber + mint theme */
    .custom-tbl-wrap {
        background: #FFFFFF;
        border: 1px solid #EFE7D6;
        border-radius: 14px;
        overflow-y: auto;
        overflow-x: auto;
        box-shadow: 0 3px 10px rgba(24, 24, 27, 0.04);
        margin-bottom: 0.9rem;
    }
    .custom-tbl {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.88rem;
        color: #18181B;
    }
    .custom-tbl thead th {
        position: sticky;
        top: 0;
        background: #FFF6DC;
        color: #18181B;
        font-weight: 700;
        text-align: left;
        padding: 0.72rem 0.9rem;
        border-bottom: 2px solid #F5D57A;
        white-space: nowrap;
        z-index: 1;
    }
    .custom-tbl tbody td {
        padding: 0.65rem 0.9rem;
        border-bottom: 1px solid #F3ECE0;
        color: #292524;
        background: #FFFFFF;
    }
    .custom-tbl tbody tr:nth-child(even) td {
        background: #FFFDF8;
    }
    .custom-tbl tbody tr:hover td {
        background: #FEF9E7;
    }
    .tbl-badge-prio {
        display: inline-block;
        background: #D9F5E5;
        color: #14532D;
        font-weight: 700;
        font-size: 0.78rem;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        white-space: nowrap;
    }
    .tbl-badge-std {
        display: inline-block;
        background: #F1F5F9;
        color: #475569;
        font-weight: 600;
        font-size: 0.78rem;
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        white-space: nowrap;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #F3ECE0 !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem;
    }
    .sb-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 1.1rem;
    }
    .sb-logo {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        background: #FEF2C7;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .sb-brand-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: #18181B;
        line-height: 1.15;
    }
    .sb-brand-sub {
        font-size: 0.78rem;
        color: #78716C;
        margin-top: 2px;
    }
    .sb-section-hdr {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 0.92rem;
        font-weight: 700;
        color: #18181B;
        margin-top: 0.4rem;
        margin-bottom: 0.5rem;
    }
    .sb-icon-pill {
        width: 28px;
        height: 28px;
        border-radius: 8px;
        background: #FEF3C7;
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    .sb-summary-card {
        background: #F4F9F5;
        border: 1px solid #E3EFE6;
        border-radius: 14px;
        padding: 0.9rem 1rem;
        font-size: 0.83rem;
        color: #334155;
        line-height: 1.5;
    }
    .sb-summary-card b {
        color: #0F172A;
    }

    /* Hero banner */
    .hero-banner {
        position: relative;
        overflow: hidden;
        background: linear-gradient(135deg, #FFF7DF 0%, #FDF5DF 68%, #EEF7EC 100%);
        border: 1px solid #F4E7C5;
        border-radius: 18px;
        padding: 1.45rem 1.85rem;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
    }
    .hero-left {
        max-width: 78%;
        z-index: 2;
    }
    .hero-kicker-row {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.4rem;
    }
    .hero-kicker {
        font-size: 0.76rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        color: #44403C;
        text-transform: uppercase;
    }
    .hero-kicker-bar {
        width: 34px;
        height: 4px;
        border-radius: 999px;
        background: #F5B82E;
        display: inline-block;
    }
    .hero-title {
        font-size: 1.72rem;
        font-weight: 800;
        color: #18181B;
        line-height: 1.22;
        margin-bottom: 0.4rem;
    }
    .hero-sub {
        font-size: 0.93rem;
        color: #57534E;
        margin: 0;
        line-height: 1.45;
    }
    .hero-art {
        flex-shrink: 0;
        z-index: 2;
    }

    /* Pill Tabs styling */
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 0.6rem;
        border-bottom: 2px solid #F6D889;
        padding-bottom: 0.55rem;
        margin-bottom: 1rem;
    }
    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        background: transparent;
        border-radius: 999px;
        padding: 0.45rem 1.1rem;
        font-weight: 600;
        color: #44403C;
        border: none;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        background: #FAD15A !important;
        color: #18181B !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 6px rgba(245, 184, 46, 0.28);
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #F2ECE1;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        box-shadow: 0 4px 14px rgba(24, 24, 27, 0.04);
        height: 100%;
    }
    .kpi-top {
        display: flex;
        align-items: flex-start;
        gap: 0.75rem;
    }
    .kpi-icon {
        width: 42px;
        height: 42px;
        border-radius: 11px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .kpi-label {
        font-size: 0.80rem;
        color: #57534E;
        font-weight: 600;
        margin-bottom: 0.15rem;
    }
    .kpi-val {
        font-size: 1.48rem;
        font-weight: 800;
        color: #18181B;
        line-height: 1.15;
    }
    .kpi-pill {
        display: inline-block;
        margin-top: 0.7rem;
        background: #E6F6EC;
        color: #166534;
        font-size: 0.75rem;
        font-weight: 600;
        padding: 0.22rem 0.7rem;
        border-radius: 999px;
    }

    /* Section title with golden bar */
    .sec-title-wrap {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-top: 0.5rem;
        margin-bottom: 0.2rem;
    }
    .sec-bar {
        width: 6px;
        height: 24px;
        border-radius: 4px;
        background: #F5B82E;
        flex-shrink: 0;
    }
    .sec-title {
        font-size: 1.25rem;
        font-weight: 800;
        color: #18181B;
    }
    .sec-sub {
        font-size: 0.86rem;
        color: #57534E;
        margin-bottom: 0.9rem;
    }

    /* Top Priority Country Cards */
    .country-card {
        background: #FFFFFF;
        border: 1px solid #EAE5DA;
        border-left: 6px solid #7DD3A8;
        border-radius: 16px;
        padding: 1rem 1.15rem;
        box-shadow: 0 4px 12px rgba(24, 24, 27, 0.04);
        margin-bottom: 0.85rem;
    }
    .country-hdr {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        font-size: 1.05rem;
        font-weight: 800;
        color: #18181B;
        margin-bottom: 0.65rem;
    }
    .country-flag {
        font-size: 1.45rem;
        line-height: 1;
    }
    .country-row {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.86rem;
        color: #57534E;
        margin-bottom: 0.4rem;
    }
    .prob-pill {
        background: #D9F5E5;
        color: #14532D;
        font-weight: 800;
        font-size: 0.82rem;
        padding: 0.16rem 0.6rem;
        border-radius: 999px;
    }
    .val-strong {
        font-size: 0.95rem;
        font-weight: 800;
        color: #18181B;
        margin-left: 1.45rem;
    }

    /* Status decision boxes for Tab 2 */
    .status-priority {
        background: #ECFDF5;
        border: 1px solid #86EFAC;
        border-left: 6px solid #16A34A;
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        color: #14532D;
    }
    .status-standard {
        background: #FFFBF0;
        border: 1px solid #FDE68A;
        border-left: 6px solid #D97706;
        border-radius: 14px;
        padding: 1.1rem 1.25rem;
        color: #78350F;
    }

    /* Primary buttons in golden yellow */
    button[kind="primary"] {
        background-color: #F5B82E !important;
        color: #18181B !important;
        border: none !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
    }
    button[kind="primary"]:hover {
        background-color: #EAB026 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

APP_DIR = os.path.dirname(__file__)
BUNDLE_PATH = os.path.join(APP_DIR, "export_market_model_bundle_v3.joblib")
REF_CSV = os.path.join(APP_DIR, "reference_2024.csv")
REKAP_CSV = os.path.join(APP_DIR, "rekap_2024.csv")
METRICS_CSV = os.path.join(APP_DIR, "evaluation_metrics.csv")


@st.cache_resource
def load_bundle(path: str):
    return joblib.load(path)


@st.cache_data
def load_csv(path: str):
    return pd.read_csv(path)


if not os.path.exists(BUNDLE_PATH) or not os.path.exists(REF_CSV):
    st.error(
        "File model atau data 2024 belum tersedia. "
        "Jalankan notebook IS501_CRISP_DM_Export_Market_Prioritization_3.ipynb terlebih dahulu."
    )
    st.stop()

bundle = load_bundle(BUNDLE_PATH)
pipelines = bundle["pipelines"]
default_thresholds = bundle["default_thresholds"]
ref_df = load_csv(REF_CSV)
metrics_df = load_csv(METRICS_CSV)
rekap_df = load_csv(REKAP_CSV)
q75_usd = bundle.get("q75_2024_threshold_usd", 0.0)

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.markdown(
        """
        <div class="sb-brand">
            <div class="sb-logo">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                    <rect x="4" y="13" width="3.5" height="7" rx="1.2" fill="#D97706"/>
                    <rect x="10.2" y="9" width="3.5" height="11" rx="1.2" fill="#F59E0B"/>
                    <rect x="16.5" y="4" width="3.5" height="16" rx="1.2" fill="#D97706"/>
                </svg>
            </div>
            <div>
                <div class="sb-brand-title">Rekomendasi Ekspor</div>
                <div class="sb-brand-sub">IS501 – Machine Learning</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="sb-section-hdr">
            <span class="sb-icon-pill">⚙️</span>
            <span>Pengaturan Penilaian</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    model_names = list(pipelines.keys())
    selected_model = st.selectbox(
        "Model yang Dipakai",
        options=model_names,
        index=0,
        help="CatBoost (Thresh 0.40) dipilih sebagai bawaan karena paling seimbang menangkap negara prioritas.",
    )

    default_th = float(default_thresholds.get(selected_model, 0.50))
    threshold = st.slider(
        "Batas Minimal Peluang (Threshold)",
        min_value=0.10,
        max_value=0.90,
        value=default_th,
        step=0.05,
        help="Negara dengan peluang di atas batas ini akan masuk daftar Prioritas.",
    )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sb-section-hdr">
            <span class="sb-icon-pill">🪙</span>
            <span>Ringkasan Data</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="sb-summary-card">
            <b>Sumber data:</b> UN Comtrade<br>
            (Ekspor Gula &amp; Konfeksioneri HS 17)<br><br>
            <b>Patokan nilai ekspor 25% teratas (2024):</b><br>
            <b>USD {q75_usd:,.0f}</b><br><br>
            <b>Data uji model:</b> 2022–2024<br>
            (terpisah dari data latih 2014–2021)
        </div>
        """,
        unsafe_allow_html=True,
    )

# ----------------- HERO BANNER -----------------
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-left">
            <div class="hero-kicker-row">
                <span class="hero-kicker">IS501 MACHINE LEARNING · KELOMPOK 3</span>
                <span class="hero-kicker-bar"></span>
            </div>
            <div class="hero-title">Rekomendasi Negara Prioritas Ekspor Indonesia 2024</div>
            <p class="hero-sub">
                Bantu tim promosi ekspor menentukan negara tujuan yang paling layak diprioritaskan
                berdasarkan rekam jejak transaksi UN Comtrade.
            </p>
        </div>
        <div class="hero-art">
            <svg width="115" height="72" viewBox="0 0 115 72" fill="none">
                <rect x="8" y="48" width="14" height="18" rx="4" fill="#FDE68A"/>
                <rect x="30" y="36" width="14" height="30" rx="4" fill="#FCD34D"/>
                <rect x="52" y="22" width="14" height="44" rx="4" fill="#FBBF24"/>
                <rect x="74" y="8" width="14" height="58" rx="4" fill="#F59E0B"/>
                <path d="M0 68 C25 54, 50 70, 78 58 C92 52, 105 56, 115 62 L115 72 L0 72 Z" fill="#C7E8D0" opacity="0.75"/>
            </svg>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Compute live probabilities for 2024 using the currently selected model & threshold
X_2024_all = ref_df[["log_prev_val", "log_prev_wgt", "prev_cmd"]].copy()
active_pipe = pipelines[selected_model]
live_df = ref_df.copy()
live_df["proba_active"] = active_pipe.predict_proba(X_2024_all)[:, 1]
live_df["pred_active"] = (live_df["proba_active"] >= threshold).astype(int)
live_df = live_df.sort_values(by="proba_active", ascending=False).reset_index(drop=True)

# ----------------- TABS -----------------
tab_rekom, tab_sim, tab_eval = st.tabs([
    "📊  Rekomendasi Pasar 2024",
    "🔍  Cek Peluang Negara Baru",
    "📈  Kinerja Model",
])

# ----------------- TAB 1 (UTAMA): REKOMENDASI PASAR 2024 -----------------
with tab_rekom:
    total_countries = len(live_df)
    prio_df = live_df[live_df["pred_active"] == 1].copy()
    total_val = float(live_df["primaryValue"].sum())
    prio_val = float(prio_df["primaryValue"].sum())
    prio_share = (prio_val / total_val * 100.0) if total_val > 0 else 0.0

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""<div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#E6F7EE;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#15803D" stroke-width="2">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                        </svg>
                    </div>
                    <div>
                        <div class="kpi-label">Negara Mitra Dievaluasi</div>
                        <div class="kpi-val">{total_countries} Negara</div>
                    </div>
                </div>
                <span class="kpi-pill">Data ekspor tahun 2024</span>
            </div>""",
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""<div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#F1EAFF;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#6D28D9" stroke-width="2">
                            <circle cx="12" cy="5" r="3"/><circle cx="5" cy="19" r="3"/><circle cx="19" cy="19" r="3"/>
                            <line x1="10.5" y1="7.5" x2="6.5" y2="16.5"/><line x1="13.5" y1="7.5" x2="17.5" y2="16.5"/>
                        </svg>
                    </div>
                    <div>
                        <div class="kpi-label">Masuk Daftar Prioritas</div>
                        <div class="kpi-val">{len(prio_df)} Negara</div>
                    </div>
                </div>
                <span class="kpi-pill">{selected_model.split(" (")[0]} (batas {threshold:.2f})</span>
            </div>""",
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""<div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#FEF5D4;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#B45309" stroke-width="2">
                            <ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v6c0 1.66 3.58 3 8 3s8-1.34 8-3V6"/>
                            <path d="M4 12v6c0 1.66 3.58 3 8 3s8-1.34 8-3v-6"/>
                        </svg>
                    </div>
                    <div>
                        <div class="kpi-label">Total Nilai Ekspor 2024</div>
                        <div class="kpi-val">USD {total_val / 1e9:.2f} Miliar</div>
                    </div>
                </div>
                <span class="kpi-pill">Seluruh negara mitra</span>
            </div>""",
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""<div class="kpi-card">
                <div class="kpi-top">
                    <div class="kpi-icon" style="background:#E8F8EC;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#15803D" stroke-width="2">
                            <path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/>
                        </svg>
                    </div>
                    <div>
                        <div class="kpi-label">Porsi Nilai Pasar Prioritas</div>
                        <div class="kpi-val">{prio_share:.1f}%</div>
                    </div>
                </div>
                <span class="kpi-pill">USD {prio_val / 1e9:.2f} Miliar dari total</span>
            </div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Top Priority Section Header
    st.markdown(
        """
        <div class="sec-title-wrap">
            <span class="sec-bar"></span>
            <span class="sec-title">Negara Prioritas Teratas untuk Fokus Promosi 2024</span>
        </div>
        <div class="sec-sub">
            Daftar ini diurutkan dari peluang tertinggi menurut model. Fokuskan anggaran pameran,
            misi dagang, dan pendampingan eksportir ke negara-negara berikut.
        </div>
        """,
        unsafe_allow_html=True,
    )

    top_picks = prio_df.head(6)
    if len(top_picks) == 0:
        st.warning("Tidak ada negara yang melewati batas peluang saat ini. Turunkan threshold di sidebar.")
    else:
        cols_top = st.columns(3)
        for idx, (_, row) in enumerate(top_picks.iterrows()):
            flag = get_flag(row["partnerISO"])
            with cols_top[idx % 3]:
                st.markdown(
                    f"""<div class="country-card">
                        <div class="country-hdr">
                            <span class="country-flag">{flag}</span>
                            <span>{row['partnerDesc']} ({row['partnerISO']})</span>
                        </div>
                        <div class="country-row">
                            <span>📊</span>
                            <span>Peluang Prioritas:</span>
                            <span class="prob-pill">{row['proba_active']:.1%}</span>
                        </div>
                        <div class="country-row" style="margin-bottom:0.15rem;">
                            <span>🪙</span>
                            <span>Nilai Ekspor 2024:</span>
                        </div>
                        <div class="val-strong">USD {row['primaryValue']:,.0f}</div>
                    </div>""",
                    unsafe_allow_html=True,
                )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div class="sec-title-wrap">
            <span class="sec-bar"></span>
            <span class="sec-title">Daftar Lengkap Negara Tujuan Ekspor 2024</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    f1, f2 = st.columns([1.15, 1.85])
    with f1:
        status_filter = st.radio(
            "Tampilkan Negara",
            ["Semua Negara", "Hanya Prioritas", "Hanya Standar"],
            horizontal=True,
        )
    with f2:
        search_q = st.text_input(
            "Cari Negara",
            placeholder="Ketik nama atau kode negara, misalnya Thailand, CHN, Japan",
        )

    view_df = live_df.copy()
    if status_filter == "Hanya Prioritas":
        view_df = view_df[view_df["pred_active"] == 1]
    elif status_filter == "Hanya Standar":
        view_df = view_df[view_df["pred_active"] == 0]

    if search_q.strip():
        q = search_q.strip().lower()
        view_df = view_df[
            view_df["partnerDesc"].str.lower().str.contains(q, na=False)
            | view_df["partnerISO"].str.lower().str.contains(q, na=False)
        ]

    display_df = pd.DataFrame({
        "Negara": view_df.apply(lambda r: f"{get_flag(r['partnerISO'])} {r['partnerDesc']} ({r['partnerISO']})", axis=1),
        "Nilai Ekspor 2024 (USD)": view_df["primaryValue"].map(lambda x: f"USD {x:,.0f}"),
        f"Peluang ({selected_model.split(' (')[0]})": view_df["proba_active"].map(lambda x: f"{x:.1%}"),
        "Rekomendasi": view_df["pred_active"].map(lambda x: "Prioritas" if x == 1 else "Standar"),
        "Status Aktual 2024": view_df["is_priority"].map(lambda x: "Prioritas (Top 25%)" if x == 1 else "Standar"),
    })
    st.markdown(
        render_html_table(
            display_df,
            badge_cols=["Rekomendasi", "Status Aktual 2024"],
            max_height=460,
        ),
        unsafe_allow_html=True,
    )

    csv_bytes = view_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh Tabel Rekomendasi 2024 (CSV)",
        data=csv_bytes,
        file_name="rekomendasi_pasar_prioritas_2024.csv",
        mime="text/csv",
        type="primary",
    )

# ----------------- TAB 2: CEK PELUANG NEGARA BARU -----------------
with tab_sim:
    st.markdown(
        """
        <div class="sec-title-wrap">
            <span class="sec-bar"></span>
            <span class="sec-title">Cek Peluang untuk Negara atau Skenario Baru</span>
        </div>
        <div class="sec-sub">
            Pilih salah satu negara 2024 untuk mengisi angka secara otomatis, atau pilih Isi Manual Sendiri lalu masukkan data transaksi tahun sebelumnya.
        </div>
        """,
        unsafe_allow_html=True,
    )

    country_options = ["Isi Manual Sendiri"] + [
        f"{get_flag(row['partnerISO'])} {row['partnerDesc']} ({row['partnerISO']})"
        for _, row in ref_df.iterrows()
    ]
    selected_preset = st.selectbox(
        "Pilih Contoh Negara (Opsional)",
        options=country_options,
        index=1 if len(country_options) > 1 else 0,
    )

    if selected_preset == "Isi Manual Sendiri":
        init_val = 10_000_000.0
        init_wgt = 5_000_000.0
        init_cmd = 3
        preset_info = None
    else:
        iso_code = selected_preset.split("(")[-1].replace(")", "").strip()
        row_match = ref_df[ref_df["partnerISO"] == iso_code].iloc[0]
        init_val = float(row_match["prev_val"])
        init_wgt = float(row_match["prev_wgt"])
        init_cmd = int(row_match["prev_cmd"])
        preset_info = row_match

    with st.form("prediction_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            prev_val_usd = st.number_input(
                "Nilai Ekspor Tahun Lalu (USD)",
                min_value=0.0,
                value=init_val,
                step=100_000.0,
                format="%.2f",
            )
            st.caption(f"Terbaca: **USD {prev_val_usd:,.0f}**")
        with c2:
            prev_wgt_kg = st.number_input(
                "Berat Bersih Tahun Lalu (kg)",
                min_value=0.0,
                value=init_wgt,
                step=50_000.0,
                format="%.2f",
            )
            st.caption(f"Setara: **{prev_wgt_kg / 1000:,.1f} ton**")
        with c3:
            prev_cmd_cnt = st.number_input(
                "Jumlah Jenis Komoditas (HS 6-Digit)",
                min_value=1,
                max_value=50,
                value=max(1, init_cmd),
                step=1,
            )
            st.caption("Umumnya berkisar antara 1 hingga 12 jenis")

        st.form_submit_button("Hitung Peluang Pasar", type="primary", use_container_width=True)

    log_val = float(np.log1p(prev_val_usd))
    log_wgt = float(np.log1p(prev_wgt_kg))
    X_input = pd.DataFrame([{
        "log_prev_val": log_val,
        "log_prev_wgt": log_wgt,
        "prev_cmd": int(prev_cmd_cnt),
    }])

    proba = float(active_pipe.predict_proba(X_input)[:, 1][0])
    pred_label = int(proba >= threshold)

    st.markdown("<br>", unsafe_allow_html=True)
    res_l, res_r = st.columns([1.15, 1])

    with res_l:
        if pred_label == 1:
            st.markdown(
                f"""<div class="status-priority">
                    <div style="font-size:0.82rem;font-weight:700;text-transform:uppercase;">Keputusan Model ({selected_model})</div>
                    <div style="font-size:1.45rem;font-weight:800;margin:0.2rem 0;">Masuk Pasar Prioritas</div>
                    <div style="font-size:0.94rem;">
                        Peluang negara ini berada di kelompok 25% ekspor teratas adalah <b>{proba:.1%}</b>
                        (melewati batas {threshold:.2f}). Layak mendapat alokasi promosi utama.
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f"""<div class="status-standard">
                    <div style="font-size:0.82rem;font-weight:700;text-transform:uppercase;">Keputusan Model ({selected_model})</div>
                    <div style="font-size:1.45rem;font-weight:800;margin:0.2rem 0;">Masuk Pasar Standar</div>
                    <div style="font-size:0.94rem;">
                        Peluang negara ini masuk kelompok prioritas adalah <b>{proba:.1%}</b>
                        (di bawah batas {threshold:.2f}). Pertahankan layanan rutin sambil memantau pertumbuhan tahun depan.
                    </div>
                </div>""",
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.progress(min(max(proba, 0.0), 1.0))

        if preset_info is not None:
            actual_txt = "Prioritas" if int(preset_info["is_priority"]) == 1 else "Standar"
            st.caption(
                f"Catatan data nyata 2024 untuk **{preset_info['partnerDesc']}**: "
                f"Nilai ekspor 2024 tercatat **USD {preset_info['primaryValue']:,.0f}** (Status aktual: **{actual_txt}**)."
            )

        with st.expander("Lihat angka yang dihitung otomatis untuk model"):
            st.write(
                f"- `log_prev_val` = `{log_val:.4f}`\n"
                f"- `log_prev_wgt` = `{log_wgt:.4f}`\n"
                f"- `prev_cmd` = `{int(prev_cmd_cnt)}`"
            )

    with res_r:
        st.markdown("**Perbandingan Penilaian 5 Model**")
        comp_rows = []
        for m_name, pipe in pipelines.items():
            p_m = float(pipe.predict_proba(X_input)[:, 1][0])
            th_m = float(default_thresholds.get(m_name, 0.50))
            lbl_m = "Prioritas" if p_m >= th_m else "Standar"
            comp_rows.append({
                "Model": m_name,
                "Peluang": f"{p_m:.1%}",
                "Batas": f"{th_m:.2f}",
                "Hasil": lbl_m,
            })
        st.markdown(
            render_html_table(pd.DataFrame(comp_rows), badge_cols=["Hasil"], max_height=320),
            unsafe_allow_html=True,
        )

# ----------------- TAB 3: KINERJA MODEL -----------------
with tab_eval:
    st.markdown(
        """
        <div class="sec-title-wrap">
            <span class="sec-bar"></span>
            <span class="sec-title">Kinerja Model pada Data Uji 2022–2024</span>
        </div>
        <div class="sec-sub">
            Semua model dilatih memakai data 2014–2021 (160 pengamatan) lalu diuji pada tahun 2022–2024 (69 pengamatan) yang belum pernah dilihat sebelumnya.
        </div>
        """,
        unsafe_allow_html=True,
    )

    pretty_metrics = metrics_df.copy()
    for col in ["Accuracy", "Precision (Prioritas)", "Recall (Prioritas)", "F1-Score (Prioritas)", "ROC-AUC"]:
        if col in pretty_metrics.columns:
            pretty_metrics[col] = pretty_metrics[col].map(lambda x: f"{x:.4f}")
    st.markdown(
        render_html_table(pretty_metrics, max_height=400),
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        **Poin Penting untuk Pembacaan Hasil:**
        - **Batas 0.40 pada CatBoost** menaikkan ketepatan menangkap negara prioritas (Recall) dari **69,6%** menjadi **82,6%** dengan Akurasi **88,4%**.
        - **Logistic Regression** dengan penyeimbang kelas (`balanced`) mencapai ROC-AUC **0,9310** dan F1-Score **0,8511** pada data uji 2022–2024.
        - Pengguna cukup memasukkan angka USD, berat kg, dan jumlah komoditas; transformasi logaritma berjalan otomatis.
        """
    )
