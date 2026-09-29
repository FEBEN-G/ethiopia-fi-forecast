"""Vercel-inspired black & white theme: CSS, HTML components and Altair chart styling."""
from __future__ import annotations

import altair as alt
import pandas as pd

WHITE = "#ffffff"
GRAY_1 = "#a1a1a1"
GRAY_2 = "#525252"
GRAY_3 = "#262626"
GRAY_4 = "#1a1a1a"

SCENARIO_COLORS = {"Base": WHITE, "Optimistic": GRAY_1, "Pessimistic": "#737373"}
SCENARIO_DASH = {"Base": [6, 4], "Optimistic": [2, 3], "Pessimistic": [2, 3]}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@300;400;500;600;700&family=Geist+Mono:wght@400;500&display=swap');

html, body, .stApp, [class*="st-"], button, input, select, textarea, div {
    font-family: 'Geist', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}
code, pre, .mono { font-family: 'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace !important; }

/* ---- canvas -------------------------------------------------------- */
.stApp, [data-testid="stAppViewContainer"] {
    background-color: #000;
    background-image:
        radial-gradient(ellipse 70% 45% at 50% -10%, rgba(255,255,255,0.10), transparent 70%),
        linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
    background-size: 100% 100%, 48px 48px, 48px 48px;
    background-attachment: fixed;
}
[data-testid="stMain"], [data-testid="stMainBlockContainer"] { background: transparent; }
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { max-width: 1140px; padding: 3.5rem 2rem 4rem; }
[data-testid="stSidebar"] { display: none; }

/* ---- hero ----------------------------------------------------------- */
.eyebrow {
    display: inline-flex; align-items: center; gap: 8px;
    font-family: 'Geist Mono', monospace; font-size: 11px; letter-spacing: .12em; text-transform: uppercase;
    color: #a1a1a1; border: 1px solid #262626; border-radius: 999px; padding: 5px 12px;
    background: rgba(255,255,255,0.02);
}
.eyebrow .dot { width: 6px; height: 6px; border-radius: 50%; background: #fff; box-shadow: 0 0 10px #fff; }
.hero h1 {
    font-size: 54px; font-weight: 600; letter-spacing: -0.045em; line-height: 1.05;
    margin: 22px 0 14px; color: #fff;
}
.hero h1 .grad {
    background: linear-gradient(180deg, #fff 0%, #6b6b6b 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero .sub { color: #a1a1a1; font-size: 17px; line-height: 1.65; max-width: 660px; margin: 0 0 36px; }

/* ---- KPI grid -------------------------------------------------------- */
.kpi-grid {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1px;
    background: #262626; border: 1px solid #262626; border-radius: 10px; overflow: hidden; margin-bottom: 44px;
}
.kpi { background: #000; padding: 22px 24px; transition: background .15s ease; }
.kpi:hover { background: #0a0a0a; }
.kpi-label {
    font-family: 'Geist Mono', monospace; font-size: 11px; letter-spacing: .1em; text-transform: uppercase;
    color: #888; margin-bottom: 14px;
}
.kpi-value { font-size: 36px; font-weight: 600; letter-spacing: -0.03em; color: #fff; line-height: 1; }
.kpi-delta { margin-top: 12px; font-size: 13px; color: #a1a1a1; }
.kpi-delta .pill {
    display: inline-block; font-family: 'Geist Mono', monospace; font-size: 11px; color: #fff;
    border: 1px solid #333; border-radius: 4px; padding: 1px 6px; margin-right: 6px; background: rgba(255,255,255,0.04);
}

/* ---- tabs (react-aria in Streamlit >= 1.60; BaseWeb fallbacks kept) ---- */
[data-testid="stTabs"] [role="tablist"], [data-testid="stTabs"] [data-baseweb="tab-list"] {
    gap: 2px; border-bottom: 1px solid #262626; background: transparent;
}
[data-testid="stTabs"] [data-testid="stTab"], [data-testid="stTabs"] button[data-baseweb="tab"] {
    background: transparent; color: #888; padding: 10px 14px; font-size: 14px; font-weight: 500;
    border-radius: 6px 6px 0 0; cursor: pointer; transition: color .15s ease, background .15s ease;
}
[data-testid="stTabs"] [data-testid="stTab"] p { font-size: 14px; font-weight: 500; }
[data-testid="stTabs"] [data-testid="stTab"]:hover, [data-testid="stTabs"] button[data-baseweb="tab"]:hover {
    color: #fff; background: rgba(255,255,255,0.04);
}
[data-testid="stTabs"] [data-testid="stTab"][aria-selected="true"],
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] { color: #fff; }
[data-testid="stTabs"] .react-aria-SelectionIndicator, [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    background: #fff; height: 2px;
}
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
[data-testid="stTabs"] [role="tabpanel"], [data-testid="stTabs"] [data-baseweb="tab-panel"] { padding-top: 32px; }

/* ---- content blocks -------------------------------------------------- */
.section-title { font-size: 22px; font-weight: 600; letter-spacing: -0.02em; color: #fff; margin: 4px 0 6px; }
.section-sub { color: #888; font-size: 14px; margin-bottom: 22px; line-height: 1.6; }
.card {
    border: 1px solid #262626; border-radius: 10px; padding: 22px 24px; background: rgba(255,255,255,0.012); height: 100%;
    transition: border-color .15s ease;
}
.card:hover { border-color: #3a3a3a; }
.card h3 { margin: 0 0 10px; font-size: 15px; font-weight: 600; color: #fff; letter-spacing: -0.01em; }
.card p { margin: 0; color: #a1a1a1; font-size: 14px; line-height: 1.65; }
.card .big { font-size: 30px; font-weight: 600; color: #fff; letter-spacing: -0.03em; margin: 4px 0 8px; }
.card .kv { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid #1a1a1a; font-size: 13px; }
.card .kv:last-child { border-bottom: none; }
.card .kv span:first-child { color: #888; }
.card .kv span:last-child { color: #fff; font-family: 'Geist Mono', monospace; }

/* ---- timeline -------------------------------------------------------- */
.tl { border-left: 1px solid #262626; margin: 6px 0 0 6px; padding-left: 26px; }
.tl-item { position: relative; padding-bottom: 18px; }
.tl-item::before {
    content: ""; position: absolute; left: -31px; top: 5px; width: 9px; height: 9px; border-radius: 50%;
    background: #000; border: 1px solid #666;
}
.tl-item.major::before { background: #fff; border-color: #fff; box-shadow: 0 0 10px rgba(255,255,255,.55); }
.tl-date { font-family: 'Geist Mono', monospace; font-size: 11px; color: #888; letter-spacing: .04em; }
.tl-name { color: #fff; font-size: 14px; font-weight: 500; margin: 3px 0 5px; }
.tl-cat {
    display: inline-block; font-family: 'Geist Mono', monospace; font-size: 10px; letter-spacing: .06em; text-transform: uppercase;
    color: #a1a1a1; border: 1px solid #333; border-radius: 4px; padding: 1px 6px;
}

/* ---- progress -------------------------------------------------------- */
.progress { margin: 14px 0 18px; }
.progress .row { display: flex; justify-content: space-between; font-size: 13px; color: #a1a1a1; margin-bottom: 8px; }
.progress .row b { color: #fff; font-weight: 500; }
.progress .row .mono { color: #fff; }
.progress .track { position: relative; height: 6px; background: #1a1a1a; border-radius: 999px; overflow: visible; }
.progress .fill { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #555, #fff); }
.progress .target { position: absolute; top: -5px; width: 1px; height: 16px; background: #888; }

/* ---- widgets --------------------------------------------------------- */
[data-testid="stSegmentedControl"] button { border-color: #262626; }
.stDownloadButton button, .stButton button {
    background: #fff; color: #000; border: 1px solid #fff; border-radius: 6px; font-weight: 500;
}
.stDownloadButton button:hover, .stButton button:hover { background: #d4d4d4; border-color: #d4d4d4; color: #000; }
[data-testid="stCaptionContainer"] { color: #666; }
hr { border-color: #262626; }

/* ---- footer ---------------------------------------------------------- */
.footer {
    margin-top: 64px; padding-top: 22px; border-top: 1px solid #262626; display: flex; justify-content: space-between;
    color: #666; font-size: 12px; font-family: 'Geist Mono', monospace; letter-spacing: .02em;
}
</style>
"""


# ---------------------------------------------------------------------------
# HTML building blocks
# ---------------------------------------------------------------------------
def hero(eyebrow: str, title_html: str, subtitle: str) -> str:
    return f"""
    <div class="hero">
      <span class="eyebrow"><span class="dot"></span>{eyebrow}</span>
      <h1>{title_html}</h1>
      <p class="sub">{subtitle}</p>
    </div>"""


def kpi_grid(items: list[dict]) -> str:
    cells = []
    for it in items:
        delta = it.get("delta")
        pill = f'<span class="pill">{it["pill"]}</span>' if it.get("pill") else ""
        delta_html = f'<div class="kpi-delta">{pill}{delta}</div>' if delta or pill else ""
        cells.append(
            f'<div class="kpi"><div class="kpi-label">{it["label"]}</div>'
            f'<div class="kpi-value">{it["value"]}</div>{delta_html}</div>'
        )
    return f'<div class="kpi-grid">{"".join(cells)}</div>'


def section(title: str, sub: str = "") -> str:
    sub_html = f'<div class="section-sub">{sub}</div>' if sub else ""
    return f'<div class="section-title">{title}</div>{sub_html}'


def card(title: str, body_html: str) -> str:
    return f'<div class="card"><h3>{title}</h3>{body_html}</div>'


def kv_rows(pairs: list[tuple[str, str]]) -> str:
    return "".join(f'<div class="kv"><span>{k}</span><span>{v}</span></div>' for k, v in pairs)


def timeline(events: pd.DataFrame, major_categories=("product_launch", "infrastructure", "market_entry")) -> str:
    items = []
    for _, e in events.iterrows():
        cls = "tl-item major" if e["category"] in major_categories else "tl-item"
        items.append(
            f'<div class="{cls}"><div class="tl-date">{e["obs_date"].strftime("%b %Y").upper()}</div>'
            f'<div class="tl-name">{e["indicator"]}</div><span class="tl-cat">{e["category"]}</span></div>'
        )
    return f'<div class="tl">{"".join(items)}</div>'


def progress(label: str, value: float, target: float, note: str = "") -> str:
    pct = max(0.0, min(value / target, 1.0)) * 100
    return f"""
    <div class="progress">
      <div class="row"><span><b>{label}</b> {note}</span><span class="mono">{value:.1f}% / {target:.0f}%</span></div>
      <div class="track"><div class="fill" style="width:{pct:.1f}%"></div><div class="target" style="left:100%"></div></div>
    </div>"""


def footer(left: str, right: str) -> str:
    return f'<div class="footer"><span>{left}</span><span>{right}</span></div>'


# ---------------------------------------------------------------------------
# Altair styling
# ---------------------------------------------------------------------------
def style(chart: alt.Chart, height: int | None = 360) -> alt.Chart:
    props = {"background": "transparent"}
    if height is not None:
        props["height"] = height  # not valid on faceted charts; set inner height before faceting instead
    return (
        chart.properties(**props)
        .configure_view(strokeWidth=0)
        .configure_axis(
            gridColor=GRAY_4, gridDash=[2, 4], domainColor=GRAY_3, tickColor=GRAY_3,
            labelColor="#888", titleColor="#888", labelFont="Geist Mono", titleFont="Geist Mono",
            labelFontSize=11, titleFontSize=11, titlePadding=12,
        )
        .configure_legend(
            labelColor=GRAY_1, titleColor="#888", labelFont="Geist", labelFontSize=12,
            orient="top", direction="horizontal", symbolType="stroke", symbolStrokeWidth=2, padding=0,
        )
        .configure_title(color=WHITE, font="Geist")
    )


def area_gradient() -> alt.Gradient:
    return alt.Gradient(
        gradient="linear",
        stops=[alt.GradientStop(color="rgba(255,255,255,0)", offset=0), alt.GradientStop(color="rgba(255,255,255,0.28)", offset=1)],
        x1=1, x2=1, y1=1, y2=0,
    )
