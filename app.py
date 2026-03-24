"""
Economy Compare — Country Economic Dashboard
==============================================
A professional Streamlit dashboard that compares economic data
between two countries using World Bank data.

Run with:  python -m streamlit run app.py

Compatible with Python 3.10 - 3.14+
"""

import streamlit as st
import plotly.graph_objects as go
import requests
import datetime
import io

# ─────────────────────────────────────────────
# PAGE CONFIG — must be the very first st call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Economy Compare — Country Economic Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# CUSTOM CSS — dark-mode safe with !important overrides
# All text forced to readable dark colours on white cards
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* ── Hero header ── */
    .hero {
        background: linear-gradient(135deg, #0a2463 0%, #1e5aa8 60%, #3a86c9 100%);
        padding: 2.5rem 2rem 2rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.8rem;
        text-align: center;
    }
    .hero h1 {
        color: #ffffff !important;
        font-size: 2.3rem !important;
        font-weight: 800 !important;
        margin: 0 0 0.3rem 0 !important;
        letter-spacing: -0.5px;
    }
    .hero p {
        color: #b8d4f0 !important;
        font-size: 1.05rem !important;
        margin: 0 !important;
    }

    /* ── Force all Streamlit body text to dark grey ── */
    .stMarkdown, .stMarkdown p, .stMarkdown li,
    .stMarkdown span,
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] span,
    div[data-testid="stMarkdownContainer"] strong,
    .stSelectbox label, .stCaption, .stCaption p,
    div[data-testid="stCaptionContainer"] p {
        color: #2F2F2F !important;
    }

    /* ── ALL headings globally → white ── */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6,
    div[data-testid="stMarkdownContainer"] h1,
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3,
    div[data-testid="stMarkdownContainer"] h4,
    div[data-testid="stMarkdownContainer"] h5,
    div[data-testid="stMarkdownContainer"] h6,
    [data-testid="stHeading"],
    [data-testid="stHeading"] span {
        color: #FFFFFF !important;
    }

    /* ── Override: Hero text must stay white ── */
    div[data-testid="stMarkdownContainer"] .hero h1,
    .stMarkdown .hero h1,
    .hero h1 {
        color: #FFFFFF !important;
    }
    div[data-testid="stMarkdownContainer"] .hero p,
    .stMarkdown .hero p,
    .hero p {
        color: #FFFFFF !important;
    }

    /* ── Override: Insight box text must stay white ── */
    div[data-testid="stMarkdownContainer"] .insight-box,
    div[data-testid="stMarkdownContainer"] .insight-box h3,
    div[data-testid="stMarkdownContainer"] .insight-box p,
    div[data-testid="stMarkdownContainer"] .insight-box span,
    div[data-testid="stMarkdownContainer"] .insight-box div,
    div[data-testid="stMarkdownContainer"] .insight-box strong,
    .stMarkdown .insight-box,
    .stMarkdown .insight-box h3,
    .stMarkdown .insight-box p,
    .stMarkdown .insight-box span,
    .stMarkdown .insight-box div,
    .stMarkdown .insight-box strong {
        color: #FFFFFF !important;
    }

    /* ── Override: Export section header white ── */
    div[data-testid="stMarkdownContainer"] .section-hdr-light,
    .stMarkdown .section-hdr-light {
        color: #FFFFFF !important;
        border-bottom-color: #5a9fd4;
    }

    /* ── Override: Download button white text ── */
    div[data-testid="stDownloadButton"] button,
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span {
        color: #FFFFFF !important;
    }

    /* ── Metric cards ── */
    .metric-card {
        background: #ffffff !important;
        border: 1px solid #dce4ef;
        border-radius: 12px;
        padding: 1.1rem 1.2rem;
        margin-bottom: 0.7rem;
        box-shadow: 0 1px 4px rgba(10,36,99,0.06);
        transition: transform 0.15s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(10,36,99,0.10);
    }
    .metric-label {
        font-size: 0.78rem;
        color: #5a7a9b !important;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        font-weight: 600;
        margin-bottom: 0.25rem;
    }
    .metric-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #0a2463 !important;
        line-height: 1.2;
    }
    .metric-sub {
        font-size: 0.75rem;
        color: #7a98b5 !important;
        margin-top: 0.15rem;
    }

    /* ── Section headers ── */
    .section-hdr {
        font-size: 1.35rem;
        font-weight: 700;
        color: #FFFFFF !important;
        margin: 2rem 0 0.8rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 3px solid #3a86c9;
        display: inline-block;
    }

    /* ── Score badge ── */
    .score-box {
        text-align: center;
        padding: 1.6rem 1rem;
        background: #ffffff !important;
        border-radius: 14px;
        border: 1px solid #dce4ef;
        box-shadow: 0 2px 8px rgba(10,36,99,0.07);
    }
    .score-number {
        font-size: 3rem;
        font-weight: 800;
        line-height: 1;
    }
    .score-label {
        font-size: 1rem;
        font-weight: 600;
        margin-top: 0.4rem;
    }

    /* ── Insight box — white text on dark bg ── */
    .insight-box {
        background: linear-gradient(135deg, #0a2463, #1e5aa8) !important;
        color: #ffffff !important;
        padding: 2rem 2.2rem;
        border-radius: 14px;
        line-height: 1.75;
        font-size: 0.98rem;
        box-shadow: 0 4px 20px rgba(10,36,99,0.18);
    }
    .insight-box h3 {
        margin-top: 0 !important;
        font-size: 1.25rem !important;
        color: #8ec5fc !important;
    }
    .insight-box p, .insight-box span, .insight-box div {
        color: #ffffff !important;
    }
    .insight-box strong {
        color: #8ec5fc !important;
    }

    /* ── News card ── */
    .news-card {
        background: #ffffff !important;
        border: 1px solid #dce4ef;
        border-radius: 12px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 1px 4px rgba(10,36,99,0.05);
    }
    div[data-testid="stMarkdownContainer"] .news-card h4,
    .news-card h4 {
        margin: 0 0 0.3rem 0 !important;
        font-size: 0.95rem !important;
        color: #0a2463 !important;
    }
    .news-card p {
        margin: 0 !important;
        font-size: 0.82rem !important;
        color: #5a7a9b !important;
        line-height: 1.45;
    }
    .news-source {
        font-size: 0.72rem;
        color: #3a86c9 !important;
        font-weight: 600;
    }

    /* ── Footer ── */
    .footer {
        text-align: center;
        color: #7a98b5 !important;
        font-size: 0.78rem;
        padding: 2.5rem 0 1rem 0;
        border-top: 1px solid #dce4ef;
        margin-top: 3rem;
    }
    .footer strong {
        color: #5a7a9b !important;
    }

    /* ── Hide default Streamlit chrome ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# HEADING COLOR FIX — loaded AFTER main CSS so it always wins
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Global heading override — every heading white, period */
    h1, h2, h3, h4, h5, h6,
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
    .stMarkdown h4, .stMarkdown h5, .stMarkdown h6,
    .stMarkdown div h1, .stMarkdown div h2, .stMarkdown div h3,
    .stMarkdown div h4, .stMarkdown div h5, .stMarkdown div h6,
    div[data-testid="stMarkdownContainer"] h1,
    div[data-testid="stMarkdownContainer"] h2,
    div[data-testid="stMarkdownContainer"] h3,
    div[data-testid="stMarkdownContainer"] h4,
    div[data-testid="stMarkdownContainer"] h5,
    div[data-testid="stMarkdownContainer"] h6,
    div[data-testid="stMarkdownContainer"] div h1,
    div[data-testid="stMarkdownContainer"] div h2,
    div[data-testid="stMarkdownContainer"] div h3,
    div[data-testid="stMarkdownContainer"] div h4,
    div[data-testid="stMarkdownContainer"] div h5,
    div[data-testid="stMarkdownContainer"] div h6,
    [data-testid="stHeading"],
    [data-testid="stHeading"] span,
    [data-testid="stHeading"] div,
    .stApp h1, .stApp h2, .stApp h3,
    .stApp h4, .stApp h5, .stApp h6 {
        color: #FFFFFF !important;
    }

    /* Protect: news card h4 stays dark on its white card */
    .news-card h4,
    div[data-testid="stMarkdownContainer"] .news-card h4,
    .stMarkdown .news-card h4 {
        color: #0a2463 !important;
    }

    /* Protect: metric card text stays dark on its white card */
    .metric-card .metric-value {
        color: #0a2463 !important;
    }
    .metric-card .metric-label {
        color: #5a7a9b !important;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# COUNTRY LIST (ISO-2 codes the World Bank uses)
# ─────────────────────────────────────────────
COUNTRIES = {
    "United States": "US",
    "India": "IN",
    "China": "CN",
    "Japan": "JP",
    "Germany": "DE",
    "United Kingdom": "GB",
    "France": "FR",
    "Brazil": "BR",
    "Canada": "CA",
    "Australia": "AU",
    "South Korea": "KR",
    "Mexico": "MX",
    "Indonesia": "ID",
    "Russia": "RU",
    "Italy": "IT",
    "Spain": "ES",
    "Saudi Arabia": "SA",
    "Turkey": "TR",
    "South Africa": "ZA",
    "Nigeria": "NG",
    "Argentina": "AR",
    "Egypt": "EG",
    "Thailand": "TH",
    "Vietnam": "VN",
    "Bangladesh": "BD",
    "Pakistan": "PK",
    "Kenya": "KE",
    "Ethiopia": "ET",
    "Singapore": "SG",
    "Israel": "IL",
    "United Arab Emirates": "AE",
    "Sweden": "SE",
    "Norway": "NO",
    "Switzerland": "CH",
    "Netherlands": "NL",
    "Poland": "PL",
    "Colombia": "CO",
    "Chile": "CL",
    "Philippines": "PH",
    "Malaysia": "MY",
}

# ─────────────────────────────────────────────
# WORLD BANK API HELPERS
# ─────────────────────────────────────────────

INDICATORS = {
    "GDP": "NY.GDP.MKTP.CD",
    "GDP per Capita": "NY.GDP.PCAP.CD",
    "GDP Growth (%)": "NY.GDP.MKTP.KD.ZG",
    "Inflation (%)": "FP.CPI.TOTL.ZG",
    "Unemployment (%)": "SL.UEM.TOTL.ZS",
    "Agriculture (% of GDP)": "NV.AGR.TOTL.ZS",
    "Industry (% of GDP)": "NV.IND.TOTL.ZS",
    "Services (% of GDP)": "NV.SRV.TOTL.ZS",
}

# GDP expenditure-side component indicators (World Bank)
GDP_COMPONENT_INDICATORS = {
    "Household Consumption (% of GDP)": "NE.CON.PRVT.ZS",
    "Government Expenditure (% of GDP)": "NE.CON.GOVT.ZS",
    "Gross Capital Formation (% of GDP)": "NE.GDI.TOTL.ZS",
    "Exports (% of GDP)": "NE.EXP.GNFS.ZS",
    "Imports (% of GDP)": "NE.IMP.GNFS.ZS",
}


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_wb_indicator(country_code, indicator, start_year=1975, end_year=2024):
    """
    Pull a single indicator from the World Bank API.
    Returns two plain lists: (years, values).
    Returns ([], []) on failure.
    """
    url = (
        f"https://api.worldbank.org/v2/country/{country_code}"
        f"/indicator/{indicator}"
        f"?date={start_year}:{end_year}&format=json&per_page=500"
    )
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        if not data or len(data) < 2 or data[1] is None:
            return [], []
        pairs = []
        for entry in data[1]:
            if entry["value"] is not None:
                pairs.append((int(entry["date"]), float(entry["value"])))
        if not pairs:
            return [], []
        pairs.sort(key=lambda p: p[0])
        years = [p[0] for p in pairs]
        values = [p[1] for p in pairs]
        return years, values
    except Exception:
        return [], []


def get_latest_value(years, values):
    if not years:
        return None, None
    return years[-1], values[-1]


# ─────────────────────────────────────────────
# FALLBACK / DUMMY DATA (used when API fails)
# ─────────────────────────────────────────────

FALLBACK = {
    "US": {
        "GDP": 25.46e12, "GDP per Capita": 76330,
        "GDP Growth (%)": 2.1, "Inflation (%)": 3.4, "Unemployment (%)": 3.7,
        "Agriculture (% of GDP)": 1.1, "Industry (% of GDP)": 18.2,
        "Services (% of GDP)": 80.7,
        "Household Consumption (% of GDP)": 68.2,
        "Government Expenditure (% of GDP)": 14.4,
        "Gross Capital Formation (% of GDP)": 21.3,
        "Exports (% of GDP)": 11.6, "Imports (% of GDP)": 15.5,
    },
    "IN": {
        "GDP": 3.73e12, "GDP per Capita": 2612,
        "GDP Growth (%)": 7.2, "Inflation (%)": 5.4, "Unemployment (%)": 7.7,
        "Agriculture (% of GDP)": 16.8, "Industry (% of GDP)": 25.9,
        "Services (% of GDP)": 57.3,
        "Household Consumption (% of GDP)": 60.5,
        "Government Expenditure (% of GDP)": 10.3,
        "Gross Capital Formation (% of GDP)": 31.7,
        "Exports (% of GDP)": 21.5, "Imports (% of GDP)": 24.0,
    },
    "CN": {
        "GDP": 17.96e12, "GDP per Capita": 12720,
        "GDP Growth (%)": 5.2, "Inflation (%)": 0.2, "Unemployment (%)": 5.2,
        "Agriculture (% of GDP)": 7.1, "Industry (% of GDP)": 38.3,
        "Services (% of GDP)": 54.6,
        "Household Consumption (% of GDP)": 38.5,
        "Government Expenditure (% of GDP)": 16.5,
        "Gross Capital Formation (% of GDP)": 42.9,
        "Exports (% of GDP)": 19.7, "Imports (% of GDP)": 17.6,
    },
    "JP": {
        "GDP": 4.23e12, "GDP per Capita": 33950,
        "GDP Growth (%)": 1.9, "Inflation (%)": 3.3, "Unemployment (%)": 2.6,
        "Agriculture (% of GDP)": 1.0, "Industry (% of GDP)": 28.5,
        "Services (% of GDP)": 70.5,
        "Household Consumption (% of GDP)": 53.6,
        "Government Expenditure (% of GDP)": 20.8,
        "Gross Capital Formation (% of GDP)": 25.5,
        "Exports (% of GDP)": 21.5, "Imports (% of GDP)": 21.4,
    },
    "DE": {
        "GDP": 4.46e12, "GDP per Capita": 52820,
        "GDP Growth (%)": -0.3, "Inflation (%)": 5.9, "Unemployment (%)": 3.0,
        "Agriculture (% of GDP)": 0.9, "Industry (% of GDP)": 26.6,
        "Services (% of GDP)": 72.5,
        "Household Consumption (% of GDP)": 51.5,
        "Government Expenditure (% of GDP)": 21.0,
        "Gross Capital Formation (% of GDP)": 21.8,
        "Exports (% of GDP)": 47.0, "Imports (% of GDP)": 41.3,
    },
    "GB": {
        "GDP": 3.07e12, "GDP per Capita": 46125,
        "GDP Growth (%)": 0.1, "Inflation (%)": 7.3, "Unemployment (%)": 4.0,
        "Agriculture (% of GDP)": 0.7, "Industry (% of GDP)": 17.4,
        "Services (% of GDP)": 81.9,
        "Household Consumption (% of GDP)": 63.0,
        "Government Expenditure (% of GDP)": 20.5,
        "Gross Capital Formation (% of GDP)": 17.8,
        "Exports (% of GDP)": 31.1, "Imports (% of GDP)": 32.4,
    },
}

DEFAULT_FALLBACK = {
    "GDP": 500e9, "GDP per Capita": 10000,
    "GDP Growth (%)": 3.0, "Inflation (%)": 4.0, "Unemployment (%)": 6.0,
    "Agriculture (% of GDP)": 10.0, "Industry (% of GDP)": 30.0,
    "Services (% of GDP)": 60.0,
    "Household Consumption (% of GDP)": 55.0,
    "Government Expenditure (% of GDP)": 15.0,
    "Gross Capital Formation (% of GDP)": 25.0,
    "Exports (% of GDP)": 25.0, "Imports (% of GDP)": 20.0,
}


def get_fallback(code, metric):
    return FALLBACK.get(code, DEFAULT_FALLBACK).get(metric)


# ─────────────────────────────────────────────
# MOCK NEWS DATA
# ─────────────────────────────────────────────

def get_news(country_name):
    today = datetime.date.today()
    templates = [
        {
            "title": f"{country_name}'s Central Bank Signals Steady Policy Amid Global Uncertainty",
            "source": "Reuters",
            "desc": f"Policymakers in {country_name} held rates unchanged, citing balanced risks between growth and inflation.",
        },
        {
            "title": f"{country_name} GDP Forecast Revised Upward by IMF",
            "source": "Bloomberg",
            "desc": f"The International Monetary Fund raised its growth outlook for {country_name}, reflecting stronger-than-expected consumer spending.",
        },
        {
            "title": f"Tech Sector Drives Employment Gains in {country_name}",
            "source": "Financial Times",
            "desc": f"New data shows technology and services employment in {country_name} grew 4.2% year-over-year.",
        },
        {
            "title": f"{country_name} Trade Balance Improves on Strong Exports",
            "source": "CNBC",
            "desc": f"Export growth in {country_name} outpaced imports for the third consecutive quarter, narrowing the trade deficit.",
        },
        {
            "title": f"Infrastructure Spending Bill Passes in {country_name}",
            "source": "The Economist",
            "desc": f"Legislators approved a major infrastructure package expected to boost {country_name}'s long-term productive capacity.",
        },
    ]
    for i, t in enumerate(templates):
        t["date"] = (today - datetime.timedelta(days=i)).strftime("%b %d, %Y")
    return templates


# ─────────────────────────────────────────────
# HEALTH SCORE CALCULATOR
# ─────────────────────────────────────────────

def calc_health_score(growth, inflation, unemployment):
    if growth is None or inflation is None or unemployment is None:
        return None, "N/A"
    g = max(0, min(growth, 10))
    g_score = (g / 10) * 40
    if inflation <= 2:
        i_score = 30
    elif inflation >= 12:
        i_score = 0
    else:
        i_score = max(0, 30 - (inflation - 2) * 3)
    if unemployment <= 3:
        u_score = 30
    elif unemployment >= 15:
        u_score = 0
    else:
        u_score = max(0, 30 - (unemployment - 3) * 2.5)
    score = round(g_score + i_score + u_score)
    score = max(0, min(100, score))
    if score >= 72:
        label = "Strong"
    elif score >= 45:
        label = "Moderate"
    else:
        label = "Weak"
    return score, label


def score_color(score):
    if score is None:
        return "#7a98b5"
    if score >= 72:
        return "#1a9850"
    if score >= 45:
        return "#e6a817"
    return "#d73027"


# ─────────────────────────────────────────────
# AI-STYLE INSIGHT GENERATOR
# ─────────────────────────────────────────────

def generate_insight(name_a, name_b, metrics_a, metrics_b, score_a, score_b):
    lines = []
    lines.append(f"### Comparative Economic Briefing  -  {name_a} vs {name_b}")
    lines.append("")

    ga = metrics_a.get("GDP Growth (%)")
    gb = metrics_b.get("GDP Growth (%)")
    if ga is not None and gb is not None:
        faster = name_a if ga > gb else name_b
        slower = name_b if ga > gb else name_a
        lines.append(
            f"**Growth momentum:** {faster} is currently expanding at a faster pace "
            f"({max(ga,gb):.1f}% vs {min(ga,gb):.1f}%), suggesting stronger near-term "
            f"economic momentum relative to {slower}. Sustained growth differentials of this "
            f"magnitude can influence capital flows and currency dynamics over a 12-24 month horizon."
        )
        lines.append("")

    ia = metrics_a.get("Inflation (%)")
    ib = metrics_b.get("Inflation (%)")
    if ia is not None and ib is not None:
        higher = name_a if ia > ib else name_b
        lower = name_b if ia > ib else name_a
        hi_v, lo_v = max(ia, ib), min(ia, ib)
        risk = "elevated" if hi_v > 5 else "manageable"
        lines.append(
            f"**Inflation risk:** {higher} faces {risk} inflationary pressure at {hi_v:.1f}%, "
            f"compared to {lo_v:.1f}% in {lower}. "
            f"{'Central-bank tightening may weigh on growth if inflation persists.' if hi_v > 5 else 'Both economies show relatively contained price pressures.'}"
        )
        lines.append("")

    ua = metrics_a.get("Unemployment (%)")
    ub = metrics_b.get("Unemployment (%)")
    if ua is not None and ub is not None:
        tighter = name_a if ua < ub else name_b
        lines.append(
            f"**Labor market:** {tighter} exhibits a tighter labor market "
            f"({min(ua,ub):.1f}% unemployment), which can support consumer spending "
            f"but may also contribute to wage-driven inflation."
        )
        lines.append("")

    gdp_a = metrics_a.get("GDP")
    gdp_b = metrics_b.get("GDP")
    if gdp_a and gdp_b:
        ratio = max(gdp_a, gdp_b) / max(min(gdp_a, gdp_b), 1)
        larger = name_a if gdp_a > gdp_b else name_b
        lines.append(
            f"**Economic scale:** {larger}'s economy is roughly {ratio:.1f}x larger in nominal "
            f"GDP terms. Scale advantages include deeper capital markets and greater fiscal "
            f"capacity to absorb external shocks."
        )
        lines.append("")

    if score_a[0] is not None and score_b[0] is not None:
        winner = name_a if score_a[0] > score_b[0] else name_b
        lines.append(
            f"**Overall assessment:** Based on our composite health score, **{winner}** "
            f"presents a marginally stronger macroeconomic profile at this time. "
            f"Investors and analysts should monitor upcoming central-bank decisions and "
            f"fiscal policy shifts in both economies."
        )
    return "\n".join(lines)


# ─────────────────────────────────────────────
# FORMATTING HELPERS
# ─────────────────────────────────────────────

def fmt_gdp(val):
    if val is None:
        return "N/A"
    if val >= 1e12:
        return f"${val/1e12:,.2f} T"
    if val >= 1e9:
        return f"${val/1e9:,.1f} B"
    return f"${val:,.0f}"


def fmt_dollar(val):
    if val is None:
        return "N/A"
    return f"${val:,.0f}"


def fmt_pct(val):
    if val is None:
        return "N/A"
    return f"{val:.1f}%"


def metric_card(label, value, sub=""):
    sub_html = f'<div class="metric-sub">{sub}</div>' if sub else ""
    st.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'{sub_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────
# CHART BUILDERS (Plotly)
# ─────────────────────────────────────────────

COLORS = ["#1e5aa8", "#e6553a"]


def line_chart(years_a, vals_a, years_b, vals_b, name_a, name_b, title, y_fmt="$,.0f"):
    fig = go.Figure()
    if years_a:
        fig.add_trace(go.Scatter(
            x=years_a, y=vals_a,
            mode="lines+markers", name=name_a,
            line=dict(color=COLORS[0], width=2.5),
            marker=dict(size=4),
        ))
    if years_b:
        fig.add_trace(go.Scatter(
            x=years_b, y=vals_b,
            mode="lines+markers", name=name_b,
            line=dict(color=COLORS[1], width=2.5),
            marker=dict(size=4),
        ))
    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#0a2463")),
        template="plotly_white",
        height=380,
        margin=dict(l=50, r=30, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        yaxis_tickformat=y_fmt,
        hovermode="x unified",
    )
    return fig


def pie_chart(agr, ind, srv, country_name):
    labels = ["Agriculture", "Industry", "Services"]
    vals = [agr or 0, ind or 0, srv or 0]
    if sum(vals) == 0:
        vals = [10, 30, 60]
    fig = go.Figure(go.Pie(
        labels=labels, values=vals,
        marker=dict(colors=["#4caf93", "#3a86c9", "#0a2463"]),
        hole=0.45,
        textinfo="label+percent",
        textfont_size=12,
    ))
    fig.update_layout(
        title=dict(text=country_name, font=dict(size=14, color="#0a2463")),
        height=320,
        margin=dict(l=20, r=20, t=45, b=20),
        showlegend=False,
    )
    return fig


def gdp_components_grouped_bar(comp_a, comp_b, name_a, name_b):
    """Grouped bar chart comparing GDP expenditure components."""
    labels = [
        "Household\nConsumption",
        "Govt.\nExpenditure",
        "Capital\nFormation",
        "Exports",
        "Imports",
    ]
    keys = [
        "Household Consumption (% of GDP)",
        "Government Expenditure (% of GDP)",
        "Gross Capital Formation (% of GDP)",
        "Exports (% of GDP)",
        "Imports (% of GDP)",
    ]
    vals_a = [comp_a.get(k) or 0 for k in keys]
    vals_b = [comp_b.get(k) or 0 for k in keys]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name=name_a, x=labels, y=vals_a,
        marker_color=COLORS[0],
        text=[f"{v:.1f}%" for v in vals_a],
        textposition="outside", textfont_size=11,
    ))
    fig.add_trace(go.Bar(
        name=name_b, x=labels, y=vals_b,
        marker_color=COLORS[1],
        text=[f"{v:.1f}%" for v in vals_b],
        textposition="outside", textfont_size=11,
    ))
    fig.update_layout(
        barmode="group",
        title=dict(text="GDP Expenditure Components (% of GDP)",
                   font=dict(size=16, color="#FFFFFF")),
        template="plotly_white",
        height=420,
        margin=dict(l=50, r=30, t=55, b=60),
        legend=dict(orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1),
        yaxis_title="% of GDP",
        yaxis_tickformat=".0f",
    )
    return fig


def gdp_components_pie(comp, country_name):
    """Pie chart for a single country's GDP expenditure breakdown."""
    labels = ["Household Consumption", "Govt. Expenditure",
              "Capital Formation", "Net Exports"]
    keys_pos = [
        "Household Consumption (% of GDP)",
        "Government Expenditure (% of GDP)",
        "Gross Capital Formation (% of GDP)",
    ]
    vals = [comp.get(k) or 0 for k in keys_pos]
    net_exp = (comp.get("Exports (% of GDP)") or 0) - (comp.get("Imports (% of GDP)") or 0)
    vals.append(max(net_exp, 0))
    if sum(vals) == 0:
        vals = [55, 15, 25, 5]
    fig = go.Figure(go.Pie(
        labels=labels, values=vals,
        marker=dict(colors=["#1e5aa8", "#3a86c9", "#4caf93", "#e6a817"]),
        hole=0.45,
        textinfo="label+percent",
        textfont_size=11,
    ))
    fig.update_layout(
        title=dict(text=country_name, font=dict(size=14, color="#0a2463")),
        height=320,
        margin=dict(l=20, r=20, t=45, b=20),
        showlegend=False,
    )
    return fig


# ─────────────────────────────────────────────
# PDF REPORT GENERATOR (reportlab)
# ─────────────────────────────────────────────

def build_pdf_report(name_a, name_b, data_a, data_b, comp_a, comp_b,
                     score_a, score_b, insight_text):
    """
    Generate a professional PDF research report and return bytes.
    Uses reportlab only — no pandas dependency.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        from reportlab.lib import colors as rl_colors
        from reportlab.platypus import (
            SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
    except ImportError:
        return None

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=letter,
        topMargin=0.75 * inch, bottomMargin=0.6 * inch,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "RPTitle", parent=styles["Title"],
        fontSize=22, textColor=rl_colors.HexColor("#0a2463"),
        spaceAfter=6, alignment=TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "RPSub", parent=styles["Normal"],
        fontSize=11, textColor=rl_colors.HexColor("#5a7a9b"),
        alignment=TA_CENTER, spaceAfter=20,
    )
    heading_style = ParagraphStyle(
        "RPHead", parent=styles["Heading2"],
        fontSize=14, textColor=rl_colors.HexColor("#0a2463"),
        spaceBefore=18, spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "RPBody", parent=styles["Normal"],
        fontSize=10, leading=15, textColor=rl_colors.HexColor("#2F2F2F"),
    )
    small_style = ParagraphStyle(
        "RPSmall", parent=styles["Normal"],
        fontSize=8, textColor=rl_colors.HexColor("#7a98b5"),
        alignment=TA_CENTER,
    )

    hdr_bg = rl_colors.HexColor("#0a2463")
    alt_bg = rl_colors.HexColor("#f0f4f8")
    grid_c = rl_colors.HexColor("#dce4ef")
    col_w = [2.2 * inch, 2.2 * inch, 2.2 * inch]

    def styled_table(data):
        t = Table(data, colWidths=col_w)
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), hdr_bg),
            ("TEXTCOLOR", (0, 0), (-1, 0), rl_colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 11),
            ("FONTSIZE", (0, 1), (-1, -1), 10),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("ALIGN", (0, 0), (0, -1), "LEFT"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [alt_bg, rl_colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.5, grid_c),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        return t

    story = []

    # Title
    story.append(Paragraph("Economy Compare", title_style))
    story.append(Paragraph(
        f"Economic Comparison Report: {name_a} vs {name_b}", subtitle_style))
    story.append(Paragraph(
        f"Generated {datetime.date.today().strftime('%B %d, %Y')}  |  Made by Vedant Patil",
        subtitle_style))
    story.append(Spacer(1, 16))

    # Key indicators
    story.append(Paragraph("Key Economic Indicators", heading_style))
    story.append(styled_table([
        ["Indicator", name_a, name_b],
        ["GDP", fmt_gdp(data_a.get("GDP")), fmt_gdp(data_b.get("GDP"))],
        ["GDP per Capita", fmt_dollar(data_a.get("GDP per Capita")),
         fmt_dollar(data_b.get("GDP per Capita"))],
        ["GDP Growth", fmt_pct(data_a.get("GDP Growth (%)")),
         fmt_pct(data_b.get("GDP Growth (%)"))],
        ["Inflation", fmt_pct(data_a.get("Inflation (%)")),
         fmt_pct(data_b.get("Inflation (%)"))],
        ["Unemployment", fmt_pct(data_a.get("Unemployment (%)")),
         fmt_pct(data_b.get("Unemployment (%)"))],
    ]))
    story.append(Spacer(1, 10))

    # Health score
    story.append(Paragraph("Economic Health Score", heading_style))
    sa_txt = f"{score_a[0]}/100 ({score_a[1]})" if score_a[0] is not None else "N/A"
    sb_txt = f"{score_b[0]}/100 ({score_b[1]})" if score_b[0] is not None else "N/A"
    story.append(Paragraph(
        f"<b>{name_a}:</b> {sa_txt} &nbsp;&nbsp;&nbsp;|&nbsp;&nbsp;&nbsp; "
        f"<b>{name_b}:</b> {sb_txt}", body_style))
    story.append(Spacer(1, 6))

    # Economy structure
    story.append(Paragraph("Economic Structure (% of GDP)", heading_style))
    story.append(styled_table([
        ["Sector", name_a, name_b],
        ["Agriculture", fmt_pct(data_a.get("Agriculture (% of GDP)")),
         fmt_pct(data_b.get("Agriculture (% of GDP)"))],
        ["Industry", fmt_pct(data_a.get("Industry (% of GDP)")),
         fmt_pct(data_b.get("Industry (% of GDP)"))],
        ["Services", fmt_pct(data_a.get("Services (% of GDP)")),
         fmt_pct(data_b.get("Services (% of GDP)"))],
    ]))
    story.append(Spacer(1, 10))

    # GDP components
    story.append(Paragraph("GDP Expenditure Components (% of GDP)", heading_style))
    comp_rows = [["Component", name_a, name_b]]
    for lbl, key in [
        ("Household Consumption", "Household Consumption (% of GDP)"),
        ("Govt. Expenditure", "Government Expenditure (% of GDP)"),
        ("Capital Formation", "Gross Capital Formation (% of GDP)"),
        ("Exports", "Exports (% of GDP)"),
        ("Imports", "Imports (% of GDP)"),
    ]:
        comp_rows.append([lbl, fmt_pct(comp_a.get(key)), fmt_pct(comp_b.get(key))])
    story.append(styled_table(comp_rows))
    story.append(Spacer(1, 10))

    # AI insight
    story.append(Paragraph("AI Economic Insight", heading_style))
    plain = insight_text.replace("###", "").replace("**", "")
    for para in plain.split("\n"):
        para = para.strip()
        if para:
            story.append(Paragraph(para, body_style))
            story.append(Spacer(1, 4))

    story.append(Spacer(1, 24))
    story.append(Paragraph(
        "Data Source: World Bank Open Data  |  Report generated by Economy Compare",
        small_style))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()


# ═══════════════════════════════════════════════
#  MAIN APP
# ═══════════════════════════════════════════════

def main():

    # ── Hero ──
    st.markdown(
        '<div class="hero">'
        '<h1>Economy Compare</h1>'
        '<p>Made by Vedant Patil</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Country selectors ──
    country_names = list(COUNTRIES.keys())
    col1, col2 = st.columns(2)
    with col1:
        name_a = st.selectbox("Country A", country_names,
                              index=country_names.index("United States"))
    with col2:
        name_b = st.selectbox("Country B", country_names,
                              index=country_names.index("India"))

    code_a = COUNTRIES[name_a]
    code_b = COUNTRIES[name_b]

    if name_a == name_b:
        st.warning("Please select two different countries for a meaningful comparison.")
        st.stop()

    # ── Fetch data ──
    with st.spinner("Fetching economic data from the World Bank ..."):
        data_a, data_b = {}, {}
        ts_a, ts_b = {}, {}

        for label, indicator in INDICATORS.items():
            yrs_a, vls_a = fetch_wb_indicator(code_a, indicator)
            yrs_b, vls_b = fetch_wb_indicator(code_b, indicator)
            ts_a[label] = (yrs_a, vls_a)
            ts_b[label] = (yrs_b, vls_b)
            _, val_a = get_latest_value(yrs_a, vls_a)
            _, val_b = get_latest_value(yrs_b, vls_b)
            data_a[label] = val_a if val_a is not None else get_fallback(code_a, label)
            data_b[label] = val_b if val_b is not None else get_fallback(code_b, label)

        # GDP expenditure components
        comp_a, comp_b = {}, {}
        for label, indicator in GDP_COMPONENT_INDICATORS.items():
            yrs_a, vls_a = fetch_wb_indicator(code_a, indicator, start_year=2000)
            yrs_b, vls_b = fetch_wb_indicator(code_b, indicator, start_year=2000)
            _, val_a = get_latest_value(yrs_a, vls_a)
            _, val_b = get_latest_value(yrs_b, vls_b)
            comp_a[label] = val_a if val_a is not None else get_fallback(code_a, label)
            comp_b[label] = val_b if val_b is not None else get_fallback(code_b, label)

    api_worked = any(len(ts_a[k][0]) > 0 for k in ts_a)
    if not api_worked:
        st.info("Could not reach the World Bank API. Displaying estimated fallback data.")

    # ─────────────────────────────────────────
    # 1) KEY METRICS CARDS
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">Key Economic Indicators</div>',
                unsafe_allow_html=True)

    left, right = st.columns(2)
    metrics_spec = [
        ("GDP", fmt_gdp, "Nominal GDP (current US$)"),
        ("GDP per Capita", fmt_dollar, "GDP per capita (current US$)"),
        ("GDP Growth (%)", fmt_pct, "Annual real GDP growth"),
        ("Inflation (%)", fmt_pct, "Consumer price inflation"),
        ("Unemployment (%)", fmt_pct, "Unemployment rate"),
    ]
    with left:
        st.markdown(f"#### {name_a}")
        for label, formatter, sub in metrics_spec:
            metric_card(label, formatter(data_a.get(label)), sub)
    with right:
        st.markdown(f"#### {name_b}")
        for label, formatter, sub in metrics_spec:
            metric_card(label, formatter(data_b.get(label)), sub)

    # ─────────────────────────────────────────
    # 2) ECONOMIC HEALTH SCORE
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">Economic Health Score</div>',
                unsafe_allow_html=True)

    score_a = calc_health_score(
        data_a.get("GDP Growth (%)"),
        data_a.get("Inflation (%)"),
        data_a.get("Unemployment (%)"))
    score_b = calc_health_score(
        data_b.get("GDP Growth (%)"),
        data_b.get("Inflation (%)"),
        data_b.get("Unemployment (%)"))

    sc1, sc2 = st.columns(2)
    for col, name, (score, label) in [(sc1, name_a, score_a),
                                       (sc2, name_b, score_b)]:
        with col:
            color = score_color(score)
            display_score = score if score is not None else "-"
            st.markdown(
                f'<div class="score-box">'
                f'<div class="score-number" style="color:{color}">'
                f'{display_score}</div>'
                f'<div class="score-label" style="color:{color}">'
                f'{label}</div>'
                f'<div class="metric-sub" style="margin-top:0.4rem">'
                f'{name}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    st.caption("Score based on growth, inflation and unemployment "
               "(weighted composite 0-100).")

    # ─────────────────────────────────────────
    # 3) TIME-SERIES CHARTS
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">Historical Trends</div>',
                unsafe_allow_html=True)

    chart_specs = [
        ("GDP", "$,.0f"),
        ("GDP per Capita", "$,.0f"),
        ("Inflation (%)", ".1f"),
        ("GDP Growth (%)", ".1f"),
        ("Unemployment (%)", ".1f"),
    ]
    for i in range(0, len(chart_specs), 2):
        cols = st.columns(2)
        for j, col in enumerate(cols):
            idx = i + j
            if idx >= len(chart_specs):
                break
            label, y_fmt = chart_specs[idx]
            with col:
                yrs_a, vls_a = ts_a.get(label, ([], []))
                yrs_b, vls_b = ts_b.get(label, ([], []))
                fig = line_chart(yrs_a, vls_a, yrs_b, vls_b,
                                 name_a, name_b, label, y_fmt)
                st.plotly_chart(fig, use_container_width=True)

    # ─────────────────────────────────────────
    # 4) ECONOMY STRUCTURE (PIE CHARTS)
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">Economic Structure (% of GDP)</div>',
                unsafe_allow_html=True)

    p1, p2 = st.columns(2)
    with p1:
        st.plotly_chart(pie_chart(
            data_a.get("Agriculture (% of GDP)"),
            data_a.get("Industry (% of GDP)"),
            data_a.get("Services (% of GDP)"),
            name_a), use_container_width=True)
    with p2:
        st.plotly_chart(pie_chart(
            data_b.get("Agriculture (% of GDP)"),
            data_b.get("Industry (% of GDP)"),
            data_b.get("Services (% of GDP)"),
            name_b), use_container_width=True)

    # ─────────────────────────────────────────
    # 5) GDP COMPONENTS — NEW
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">GDP Components (Expenditure Side)</div>',
                unsafe_allow_html=True)

    try:
        fig_bar = gdp_components_grouped_bar(comp_a, comp_b, name_a, name_b)
        st.plotly_chart(fig_bar, use_container_width=True)

        gp1, gp2 = st.columns(2)
        with gp1:
            st.plotly_chart(gdp_components_pie(comp_a, name_a),
                            use_container_width=True)
        with gp2:
            st.plotly_chart(gdp_components_pie(comp_b, name_b),
                            use_container_width=True)
    except Exception:
        st.info("GDP component charts could not be rendered. "
                "Data may be incomplete.")

    # ─────────────────────────────────────────
    # 6) NEWS
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">Latest Economic Headlines</div>',
                unsafe_allow_html=True)

    n1, n2 = st.columns(2)
    for col, name in [(n1, name_a), (n2, name_b)]:
        with col:
            st.markdown(f"**{name}**")
            for article in get_news(name)[:4]:
                st.markdown(
                    f'<div class="news-card">'
                    f'<span class="news-source">{article["source"]} '
                    f'&middot; {article["date"]}</span>'
                    f'<h4>{article["title"]}</h4>'
                    f'<p>{article["desc"]}</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    # ─────────────────────────────────────────
    # 7) AI INSIGHT
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr">AI Economic Insight</div>',
                unsafe_allow_html=True)

    insight = generate_insight(name_a, name_b, data_a, data_b,
                               score_a, score_b)
    st.markdown(f'<div class="insight-box">{insight}</div>',
                unsafe_allow_html=True)

    # ─────────────────────────────────────────
    # 8) PDF EXPORT
    # ─────────────────────────────────────────
    st.markdown('<div class="section-hdr section-hdr-light">Export Report</div>',
                unsafe_allow_html=True)

    try:
        pdf_bytes = build_pdf_report(
            name_a, name_b, data_a, data_b,
            comp_a, comp_b, score_a, score_b, insight)
        if pdf_bytes:
            st.download_button(
                label="Download PDF Report",
                data=pdf_bytes,
                file_name=f"Economy_Compare_{name_a}_vs_{name_b}.pdf",
                mime="application/pdf",
            )
        else:
            st.info("PDF export requires 'reportlab'. "
                    "Install with: pip install reportlab")
    except Exception:
        st.info("PDF generation encountered an error. Please try again.")

    # ─────────────────────────────────────────
    # FOOTER
    # ─────────────────────────────────────────
    st.markdown(
        '<div class="footer">'
        'Data Source: <strong>World Bank Open Data</strong> &middot; '
        'News: sample headlines for demonstration &middot; '
        f'Built with Streamlit &middot; {datetime.date.today().year}'
        '</div>',
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
