import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st


# ─────────────────────────── CONFIG ───────────────────────────
st.set_page_config(
    page_title="AURUM · Financial Intelligence Engine",
    page_icon="🜚",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parent
VOLATILITY_PATH = PROJECT_ROOT / "data" / "gold_volatility.csv"
NEWS_PATH = PROJECT_ROOT / "data" / "news_risk_features.csv"
API_URL = "https://aurum-financial-intelligence-engine.onrender.com"


def trigger_news_refresh():
    try:
        response = requests.post(
            f"{API_URL}/news/refresh",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "status": "Failed",
            "message": str(error)
        }

if "news_refresh_triggered" not in st.session_state:
    st.session_state.news_refresh_triggered = True
    st.session_state.news_refresh_result = trigger_news_refresh()

# Palette
GOLD = "#E6B84C"
EMBER = "#FF6B4A"
TEAL = "#3DD6C0"
VIOLET = "#8B7BFF"
INK = "#07070C"
TEXT = "#EDE8DC"
MUTED = "#8A8678"

# ─────────────────────────── STYLE ────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,600;1,9..144,300&family=Space+Grotesk:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --gold:#E6B84C; --ember:#FF6B4A; --teal:#3DD6C0; --violet:#8B7BFF;
  --ink:#07070C; --text:#EDE8DC; --muted:#8A8678;
  --glass:rgba(255,255,255,0.035); --line:rgba(230,184,76,0.18);
}

html, body, [class*="css"], .stApp {
  font-family:'Space Grotesk',sans-serif;
  color:var(--text);
}

.stApp {
  background:
    radial-gradient(900px 500px at 12% -5%, rgba(230,184,76,0.14), transparent 60%),
    radial-gradient(800px 500px at 95% 8%, rgba(139,123,255,0.12), transparent 60%),
    radial-gradient(700px 600px at 50% 105%, rgba(255,107,74,0.10), transparent 60%),
    var(--ink);
}

.stApp::before {
  content:""; position:fixed; inset:0; pointer-events:none;
  z-index:0; opacity:.05;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
}

#MainMenu, footer, header[data-testid="stHeader"] {
  visibility:hidden; height:0;
}

.block-container {
  padding-top:2.2rem; padding-bottom:4rem;
  max-width:1280px; position:relative; z-index:1;
}

/* HERO */
.hero { position:relative; padding:2.6rem 0 1.6rem; }

.eyebrow {
  font-family:'JetBrains Mono',monospace;
  font-size:.72rem; letter-spacing:.38em;
  color:var(--gold); text-transform:uppercase;
  display:flex; align-items:center; gap:.8rem;
}

.eyebrow::before {
  content:""; width:46px; height:1px;
  background:linear-gradient(90deg,transparent,var(--gold));
}

.live-dot {
  width:8px; height:8px; border-radius:50%;
  background:var(--teal);
  box-shadow:0 0 0 0 rgba(61,214,192,.7);
  animation:pulse 2s infinite; display:inline-block;
}

@keyframes pulse {
  70%{box-shadow:0 0 0 10px rgba(61,214,192,0)}
  100%{box-shadow:0 0 0 0 rgba(61,214,192,0)}
}

.hero h1 {
  font-family:'Fraunces',serif; font-weight:300;
  font-size:clamp(2.8rem,7vw,5.6rem);
  line-height:.98; letter-spacing:-.02em;
  margin:.8rem 0 .4rem; color:var(--text);
}

.hero h1 em {
  font-style:italic; font-weight:600;
  background:linear-gradient(100deg,#FFF1C2 0%,#E6B84C 35%,#FF6B4A 70%,#8B7BFF 100%);
  background-size:220% auto;
  -webkit-background-clip:text; background-clip:text;
  -webkit-text-fill-color:transparent;
  animation:shimmer 8s linear infinite;
}

@keyframes shimmer {
  to { background-position:220% center; }
}

.hero p {
  color:var(--muted); font-size:1.02rem;
  max-width:560px; margin:0; font-weight:300;
}

/* TICKER */
.ticker {
  overflow:hidden; border-top:1px solid var(--line);
  border-bottom:1px solid var(--line);
  margin:1.4rem 0 2.2rem; padding:.6rem 0;
  white-space:nowrap;
  mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);
}

.ticker-track {
  display:inline-block; animation:scroll 40s linear infinite;
  font-family:'JetBrains Mono',monospace;
  font-size:.72rem; letter-spacing:.22em;
  color:var(--muted); text-transform:uppercase;
}

.ticker-track span { margin:0 1.6rem; }
.ticker-track b { color:var(--gold); font-weight:500; }

@keyframes scroll {
  to { transform:translateX(-50%); }
}

/* SECTION HEADS */
.sec {
  display:flex; align-items:baseline;
  gap:1rem; margin:3rem 0 1.2rem;
}

.sec .num {
  font-family:'JetBrains Mono',monospace;
  color:var(--gold); font-size:.8rem; letter-spacing:.2em;
}

.sec h2 {
  font-family:'Fraunces',serif; font-weight:300;
  font-size:2rem; margin:0; letter-spacing:-.01em;
}

.sec .rule {
  flex:1; height:1px;
  background:linear-gradient(90deg,var(--line),transparent);
}

/* GLASS CARDS */
.card {
  position:relative; padding:1.5rem 1.6rem;
  border-radius:20px; background:var(--glass);
  border:1px solid rgba(255,255,255,0.07);
  backdrop-filter:blur(14px); overflow:hidden;
  transition:transform .35s ease, border-color .35s ease,
             box-shadow .35s ease;
  min-height:170px;
}

.card::before {
  content:""; position:absolute; inset:0;
  border-radius:20px; padding:1px;
  background:linear-gradient(140deg,var(--accent,#E6B84C),transparent 45%,transparent 60%,var(--accent,#E6B84C));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
  -webkit-mask-composite:xor; mask-composite:exclude;
  opacity:.55; pointer-events:none;
}

.card::after {
  content:""; position:absolute; width:180px; height:180px;
  right:-60px; top:-60px; border-radius:50%;
  background:radial-gradient(circle,var(--accent,#E6B84C),transparent 70%);
  opacity:.16; filter:blur(8px);
}

.card { transform-style:preserve-3d; }

.card:hover {
  transform:perspective(900px) rotateX(5deg) rotateY(-7deg) translateY(-8px) scale(1.02);
  box-shadow:0 30px 60px -24px var(--accent,#E6B84C);
}

/* 3D GOLD COIN */
.coin-wrap {
  position:absolute; right:5%; top:1.5rem;
  width:220px; height:220px;
  perspective:900px; pointer-events:none; z-index:2;
}

.coin {
  position:relative; width:100%; height:100%;
  transform-style:preserve-3d;
  animation:spin 8s linear infinite;
  filter:drop-shadow(0 30px 40px rgba(230,184,76,.28));
}

.coin i {
  position:absolute; inset:0; border-radius:50%;
  box-sizing:border-box;
}

.coin i.face {
  display:flex; align-items:center; justify-content:center;
  font-family:'Fraunces',serif; font-style:italic;
  font-size:5.2rem; color:rgba(70,40,5,.85);
  border:7px double rgba(70,40,5,.45);
  background:radial-gradient(circle at 30% 28%,#FFF1C2,#E6B84C 45%,#8a5a12);
}

@keyframes spin {
  from{transform:rotateX(16deg) rotateY(0deg)}
  to{transform:rotateX(16deg) rotateY(360deg)}
}

@media (max-width:900px) {
  .coin-wrap {display:none}
}

.card .label {
  font-family:'JetBrains Mono',monospace;
  font-size:.68rem; letter-spacing:.3em;
  color:var(--muted); text-transform:uppercase;
}

.card .value {
  font-family:'Fraunces',serif; font-weight:300;
  font-size:3rem; line-height:1.1;
  margin:.9rem 0 .5rem; color:var(--text);
}

.card .value small {
  font-size:1.2rem; color:var(--muted); margin-left:.2rem;
}

.card .sub {
  font-size:.82rem; color:var(--muted); font-weight:300;
}

.card .down { color:var(--teal); }
.card .up { color:var(--ember); }

.card.off .value {
  font-size:1.3rem; color:var(--muted);
  font-style:italic; margin-top:1.4rem;
}

/* CHART PANELS */
div[data-testid="stPlotlyChart"] {
  background:var(--glass);
  border:1px solid rgba(255,255,255,0.07);
  border-radius:20px; padding:.6rem;
  backdrop-filter:blur(14px);
}

/* NEWS FEED */
.feed { display:flex; flex-direction:column; gap:.7rem; }

.item {
  display:grid; grid-template-columns:48px 1fr auto;
  gap:1.1rem; align-items:center;
  padding:1rem 1.3rem; border-radius:16px;
  background:var(--glass);
  border:1px solid rgba(255,255,255,0.06);
  transition:all .3s ease;
}

.item:hover {
  transform:translateX(8px);
  border-color:var(--line);
  background:rgba(230,184,76,0.05);
}

.item .idx {
  font-family:'Fraunces',serif; font-style:italic;
  font-size:1.5rem; color:var(--gold); opacity:.7;
}

.item .t {
  font-size:.98rem; font-weight:400; line-height:1.35;
}

.item .m {
  font-family:'JetBrains Mono',monospace;
  font-size:.66rem; letter-spacing:.14em;
  color:var(--muted); margin-top:.35rem;
  text-transform:uppercase;
}

.pill {
  font-family:'JetBrains Mono',monospace;
  font-size:.66rem; letter-spacing:.18em;
  text-transform:uppercase; padding:.35rem .8rem;
  border-radius:999px; border:1px solid; white-space:nowrap;
}

.pill.positive {
  color:var(--teal); border-color:rgba(61,214,192,.45);
  background:rgba(61,214,192,.08);
}

.pill.negative {
  color:var(--ember); border-color:rgba(255,107,74,.45);
  background:rgba(255,107,74,.08);
}

.pill.neutral {
  color:var(--gold); border-color:rgba(230,184,76,.4);
  background:rgba(230,184,76,.07);
}

/* ALERTS / FOOTER */
.warn {
  padding:.9rem 1.2rem; border-radius:14px;
  border:1px dashed rgba(255,107,74,.4);
  color:#FFB4A3; background:rgba(255,107,74,.06);
  font-size:.9rem;
}

.foot {
  margin-top:4rem; padding-top:1.4rem;
  border-top:1px solid var(--line);
  font-family:'JetBrains Mono',monospace;
  font-size:.7rem; letter-spacing:.12em;
  color:var(--muted); line-height:1.9;
}

.foot b { color:var(--gold); font-weight:500; }
</style>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────── HELPERS ──────────────────────────

@st.cache_data(ttl=60)
def _fetch_api_data(endpoint):
    """Cache successful API responses for 60 seconds."""
    response = requests.get(
        f"{API_URL}/{endpoint}",
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def get_api_data(endpoint):
    """Do not cache failed API requests."""
    try:
        return _fetch_api_data(endpoint)
    except (requests.RequestException, ValueError) as e:
        print(f"API request failed for {endpoint}: {e}")
        return None


def show(fig):
    """Render a Plotly chart; works across Streamlit versions."""
    try:
        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False},
        )
    except TypeError:
        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )


def style_fig(fig, height=380, title=None):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Space Grotesk", color=TEXT, size=13),
        title=dict(
            text=title,
            font=dict(family="Fraunces", size=20, color=TEXT),
            x=0.02,
        ) if title else None,
        margin=dict(l=20, r=20, t=60 if title else 20, b=20),
        hoverlabel=dict(
            bgcolor="#14141C",
            bordercolor=GOLD,
            font=dict(family="JetBrains Mono", color=TEXT),
        ),
        legend=dict(font=dict(color=MUTED)),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        color=MUTED,
        linecolor="rgba(255,255,255,.08)",
    )
    fig.update_yaxes(
        gridcolor="rgba(255,255,255,.05)",
        zeroline=False,
        color=MUTED,
    )
    return fig


def section(num, title):
    st.markdown(
        f'<div class="sec"><span class="num">{num}</span>'
        f'<h2>{title}</h2><span class="rule"></span></div>',
        unsafe_allow_html=True,
    )


def card(label, value, sub="", accent=GOLD, suffix="", off=False):
    cls = "card off" if off else "card"
    suffix_html = f"<small>{suffix}</small>" if suffix else ""
    return (
        f'<div class="{cls}" style="--accent:{accent}">'
        f'<div class="label">{label}</div>'
        f'<div class="value">{value}{suffix_html}</div>'
        f'<div class="sub">{sub}</div></div>'
    )


# ─────────────────────────── HERO ─────────────────────────────

_edge = "".join(
    f'<i style="transform:translateZ({z}px);background:#B8862B"></i>'
    for z in range(-7, 8, 2)
)

st.markdown(
    f'<div class="coin-wrap"><div class="coin">{_edge}'
    '<i class="face" style="transform:translateZ(8px)">Au</i>'
    '<i class="face" style="transform:translateZ(-8px) rotateY(180deg)">Au</i></div></div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero">
  <div class="eyebrow"><span class="live-dot"></span> Live Intelligence · Gold Desk</div>
  <h1>Reading the <em>glint</em><br>before the storm.</h1>
  <p>Gold market analytics, volatility forecasting and news-driven risk signals, in one dark room.</p>
</div>
<div class="ticker"><div class="ticker-track">
  <span><b>AU</b> Gold Analytics</span><span>Ridge Regression</span><span><b>5D</b> Forecast Horizon</span>
  <span>Rolling Volatility</span><span>News Sentiment</span><span><b>Risk</b> Prediction</span>
  <span><b>AU</b> Gold Analytics</span><span>Ridge Regression</span><span><b>5D</b> Forecast Horizon</span>
  <span>Rolling Volatility</span><span>News Sentiment</span><span><b>Risk</b> Prediction</span>
  <span><b>AU</b> Gold Analytics</span><span>Ridge Regression</span><span><b>5D</b> Forecast Horizon</span>
  <span>Rolling Volatility</span><span>News Sentiment</span><span><b>Risk</b> Prediction</span>
</div></div>
""",
    unsafe_allow_html=True,
)

# ─────────────────────────── 01 · OVERVIEW ────────────────────

gold_data = get_api_data("gold/latest")
risk_data = get_api_data("risk/predict")
volatility_api_data = get_api_data("gold/volatility")
news_api_data = get_api_data("news/latest")

section("01", "Market Pulse")
col1, col2, col3 = st.columns(3, gap="large")

# Gold price
if gold_data:
    gold_price = gold_data.get("price") if isinstance(gold_data, dict) else None

    if isinstance(gold_price, (int, float)):
        col1.markdown(
            card(
                "Latest Gold Price",
                f"{gold_price:,.2f}",
                "Spot price from live API",
                GOLD,
            ),
            unsafe_allow_html=True,
        )
    else:
        col1.markdown(
            card(
                "Latest Gold Price",
                "Check API response",
                "Unexpected JSON shape",
                GOLD,
                off=True,
            ),
            unsafe_allow_html=True,
        )
else:
    col1.markdown(
        card(
            "Latest Gold Price",
            "API unavailable",
            "Backend request failed; retry on next rerun",
            GOLD,
            off=True,
        ),
        unsafe_allow_html=True,
    )

# Volatility cards
cur_vol = pred_vol = None

if risk_data and isinstance(risk_data, dict):
    try:
        cur_vol = float(risk_data["current_volatility"])
        pred_vol = float(risk_data["predicted_future_volatility"])
    except (KeyError, TypeError, ValueError):
        cur_vol = pred_vol = None

if cur_vol is not None and pred_vol is not None:
    col2.markdown(
        card(
            "Current Volatility",
            f"{cur_vol:.2f}",
            "Annualized, latest reading",
            TEAL,
            suffix="%",
        ),
        unsafe_allow_html=True,
    )

    diff = pred_vol - cur_vol
    arrow, cls = ("▲", "up") if diff > 0 else ("▼", "down")

    col3.markdown(
        card(
            "Predicted Volatility",
            f"{pred_vol:.2f}",
            f'<span class="{cls}">{arrow} {abs(diff):.2f} pts</span> vs current · 5-day horizon',
            EMBER,
            suffix="%",
        ),
        unsafe_allow_html=True,
    )
else:
    col2.markdown(
        card(
            "Current Volatility",
            "Unavailable",
            "Risk endpoint request failed; retry on next rerun",
            TEAL,
            off=True,
        ),
        unsafe_allow_html=True,
    )

    col3.markdown(
        card(
            "Predicted Volatility",
            "Unavailable",
            "Risk endpoint request failed; retry on next rerun",
            EMBER,
            off=True,
        ),
        unsafe_allow_html=True,
    )

# Gauge
if cur_vol is not None and pred_vol is not None:
    st.write("")
    top = max(10.0, max(cur_vol, pred_vol) * 1.5)

    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number+delta",
            value=pred_vol,
            number=dict(
                suffix="%",
                font=dict(family="Fraunces", size=54, color=TEXT),
            ),
            delta=dict(
                reference=cur_vol,
                valueformat=".2f",
                suffix=" pts",
                increasing=dict(color=EMBER),
                decreasing=dict(color=TEAL),
            ),
            title=dict(
                text="PREDICTED vs CURRENT",
                font=dict(
                    family="JetBrains Mono",
                    size=12,
                    color=MUTED,
                ),
            ),
            gauge=dict(
                axis=dict(
                    range=[0, top],
                    tickcolor=MUTED,
                    tickfont=dict(color=MUTED, size=10),
                ),
                bar=dict(color=GOLD, thickness=0.28),
                bgcolor="rgba(255,255,255,0.03)",
                borderwidth=0,
                steps=[
                    dict(
                        range=[0, top * 0.33],
                        color="rgba(61,214,192,0.14)",
                    ),
                    dict(
                        range=[top * 0.33, top * 0.66],
                        color="rgba(230,184,76,0.14)",
                    ),
                    dict(
                        range=[top * 0.66, top],
                        color="rgba(255,107,74,0.18)",
                    ),
                ],
                threshold=dict(
                    line=dict(color=TEAL, width=3),
                    thickness=0.8,
                    value=cur_vol,
                ),
            ),
        )
    )
    show(style_fig(gauge, height=320))


# ─────────────────────────── 02 · VOLATILITY ──────────────────

section("02", "Volatility Landscape")


section("02", "Volatility Landscape")

# Load volatility data from API first, then use local CSV as fallback
if volatility_api_data and volatility_api_data.get("records"):
    gold_df = pd.DataFrame(volatility_api_data["records"])
elif VOLATILITY_PATH.exists():
    gold_df = pd.read_csv(VOLATILITY_PATH)
else:
    gold_df = pd.DataFrame()

if not gold_df.empty:

    gold_df["date"] = pd.to_datetime(
        gold_df["date"], errors="coerce"
    )
    gold_df["rolling_volatility"] = pd.to_numeric(
        gold_df["rolling_volatility"], errors="coerce"
    )

    gold_df = (
        gold_df.dropna(subset=["date", "rolling_volatility"])
        .sort_values("date")
    )

    recent = gold_df.tail(180)

    if not recent.empty:

        # 1. Main rolling volatility chart
        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=recent["date"],
                y=recent["rolling_volatility"],
                mode="lines",
                line=dict(
                    color=GOLD,
                    width=2.6,
                    shape="spline",
                    smoothing=0.6
                ),
                fill="tozeroy",
                fillgradient=dict(
                    type="vertical",
                    colorscale=[
                        [0, "rgba(230,184,76,0)"],
                        [1, "rgba(230,184,76,0.38)"],
                    ],
                ),
                name="Rolling volatility",
                hovertemplate=(
                    "%{x|%d %b %Y}"
                    "<br><b>%{y:.2f}%</b><extra></extra>"
                ),
            )
        )

        # 2. Identify and mark peak volatility
        peak = recent.loc[
            recent["rolling_volatility"].idxmax()
        ]

        fig.add_trace(
            go.Scatter(
                x=[peak["date"]],
                y=[peak["rolling_volatility"]],
                mode="markers+text",
                marker=dict(
                    color=EMBER,
                    size=11,
                    line=dict(color=INK, width=3)
                ),
                text=["peak"],
                textposition="top center",
                textfont=dict(
                    color=EMBER,
                    family="JetBrains Mono",
                    size=11
                ),
                showlegend=False,
                hoverinfo="skip",
            )
        )

        # 3. Chart layout and styling
        fig.update_layout(showlegend=False)
        fig.update_yaxes(title="Annualized volatility (%)")

        show(
            style_fig(
                fig,
                height=420,
                title="Gold Rolling Volatility · last 180 observations"
            )
        )

        # 4. Prepare data for 3D volatility terrain
        vals = recent["rolling_volatility"].to_numpy()

        cols = 20
        n = len(vals) // cols

        if n >= 2:

            section("3D", "Volatility Terrain")

            z = vals[-n * cols:].reshape(n, cols)

            axis = dict(
                backgroundcolor="rgba(0,0,0,0)",
                gridcolor="rgba(255,255,255,.08)",
                color=MUTED,
                showspikes=False
            )

            # 5. Build 3D surface
            terrain = go.Figure(
                go.Surface(
                    z=z,
                    colorscale=[
                        [0, "#0B0B14"],
                        [0.3, "#4A3A14"],
                        [0.65, GOLD],
                        [1, EMBER],
                    ],
                    showscale=False,
                    lighting=dict(
                        ambient=0.5,
                        diffuse=0.8,
                        specular=0.6,
                        roughness=0.4
                    ),
                    contours=dict(
                        z=dict(
                            show=True,
                            usecolormap=True,
                            project_z=True,
                            width=1
                        )
                    ),
                    hovertemplate=(
                        "Block %{y} · Day %{x}"
                        "<br><b>%{z:.2f}%</b><extra></extra>"
                    ),
                )
            )

            # 6. 3D terrain layout
            terrain.update_layout(
                scene=dict(
                    xaxis=dict(
                        title="Day in block",
                        **axis
                    ),
                    yaxis=dict(
                        title="Time block (old → new)",
                        **axis
                    ),
                    zaxis=dict(
                        title="Volatility %",
                        **axis
                    ),
                    bgcolor="rgba(0,0,0,0)",
                    camera=dict(
                        eye=dict(x=1.6, y=-1.6, z=0.9)
                    ),
                )
            )

            show(
                style_fig(
                    terrain,
                    height=520,
                    title="Drag to rotate · each ridge is a 20-day block"
                )
            )

    else:
        st.info("No valid volatility observations are available.")

else:
    st.markdown(
        '<div class="warn">Gold volatility dataset not found.</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────── 03 · NEWS ────────────────────────

section("03", "News Sentiment")

SENT_COLORS = {
    "positive": TEAL,
    "negative": EMBER,
    "neutral": GOLD,
}

left, right = st.columns(2, gap="large")


# NEWS SENTIMENT

if news_api_data and news_api_data.get("articles"):
    news_df = pd.DataFrame(news_api_data["articles"])

elif NEWS_PATH.exists():
    news_df = pd.read_csv(NEWS_PATH)

else:
    news_df = pd.DataFrame()


if not news_df.empty:

    left, right = st.columns(2, gap="large")

    if "sentiment" in news_df.columns:
        sc = (
            news_df["sentiment"]
            .astype(str)
            .value_counts()
            .rename_axis("Sentiment")
            .reset_index(name="Articles")
        )

        pie = go.Figure(
            go.Pie(
                labels=sc["Sentiment"],
                values=sc["Articles"],
                hole=0.68,
                marker=dict(
                    colors=[
                        SENT_COLORS.get(s.lower(), VIOLET)
                        for s in sc["Sentiment"]
                    ],
                    line=dict(color=INK, width=4),
                ),
                textinfo="percent",
                textfont=dict(
                    family="JetBrains Mono",
                    color=INK,
                    size=12,
                ),
                hovertemplate="%{label}<br><b>%{value}</b> articles<extra></extra>",
                sort=False,
            )
        )

        pie.add_annotation(
            text=f"<b>{int(sc['Articles'].sum())}</b><br><span style='font-size:11px;color:{MUTED}'>ARTICLES</span>",
            showarrow=False,
            font=dict(
                family="Fraunces",
                size=30,
                color=TEXT,
            ),
        )

        with left:
            show(
                style_fig(
                    pie,
                    height=380,
                    title="Sentiment Distribution",
                )
            )

    if "category" in news_df.columns:
        cc = news_df["category"].astype(str).value_counts().reset_index()
        cc.columns = ["Category", "Articles"]

        bar = go.Figure(
            go.Bar(
                x=cc["Articles"],
                y=cc["Category"],
                orientation="h",
                marker=dict(
                    color=cc["Articles"],
                    colorscale=[
                        [0, "#4A3A14"],
                        [0.5, GOLD],
                        [1, EMBER],
                    ],
                    line=dict(width=0),
                ),
                hovertemplate="%{y}<br><b>%{x}</b> articles<extra></extra>",
            )
        )

        bar.update_yaxes(autorange="reversed", showgrid=False)
        bar.update_xaxes(gridcolor="rgba(255,255,255,.05)")

        with right:
            show(
                style_fig(
                    bar,
                    height=380,
                    title="News by Category",
                )
            )

    # 3D sentiment constellation
    if {"category", "sentiment"}.issubset(news_df.columns):
        section("3D", "Sentiment Constellation")

        ct = pd.crosstab(
            news_df["category"].astype(str),
            news_df["sentiment"].astype(str),
        )

        cats = list(ct.index)
        sents = list(ct.columns)

        c3 = go.Figure()

        for yi, s in enumerate(sents):
            xs, ys, zs, sizes = [], [], [], []
            sx, sy, sz = [], [], []

            for xi, cat in enumerate(cats):
                v = int(ct.loc[cat, s])

                if v > 0:
                    xs.append(xi)
                    ys.append(yi)
                    zs.append(v)
                    sizes.append(v)

                    sx += [xi, xi, None]
                    sy += [yi, yi, None]
                    sz += [0, v, None]

            col = SENT_COLORS.get(s.lower(), VIOLET)

            c3.add_trace(
                go.Scatter3d(
                    x=sx,
                    y=sy,
                    z=sz,
                    mode="lines",
                    line=dict(color=col, width=4),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

            mx = max(ct.values.max(), 1)

            c3.add_trace(
                go.Scatter3d(
                    x=xs,
                    y=ys,
                    z=zs,
                    mode="markers",
                    name=s.title(),
                    marker=dict(
                        color=col,
                        size=[8 + 22 * v / mx for v in sizes],
                        opacity=0.9,
                        line=dict(color=INK, width=2),
                    ),
                    hovertemplate=f"{s.title()}<br><b>%{{z}}</b> articles<extra></extra>",
                )
            )

        ax = dict(
            backgroundcolor="rgba(0,0,0,0)",
            gridcolor="rgba(255,255,255,.08)",
            color=MUTED,
        )

        c3.update_layout(
            scene=dict(
                xaxis=dict(
                    title="Category",
                    tickvals=list(range(len(cats))),
                    ticktext=cats,
                    **ax,
                ),
                yaxis=dict(
                    title="Sentiment",
                    tickvals=list(range(len(sents))),
                    ticktext=sents,
                    **ax,
                ),
                zaxis=dict(title="Articles", **ax),
                bgcolor="rgba(0,0,0,0)",
                camera=dict(eye=dict(x=1.7, y=-1.5, z=0.8)),
            )
        )

        show(
            style_fig(
                c3,
                height=520,
                title="Category × Sentiment · bigger orb = more articles",
            )
        )

    # News feed
    section("04", "The Wire")

    if "published" in news_df.columns:
        news_df = news_df.sort_values(
            "published",
            ascending=False,
        )

    if "title" in news_df.columns:
        rows = []

        for i, (_, r) in enumerate(
            news_df.head(15).iterrows(),
            start=1,
        ):
            title = html.escape(str(r["title"]))

            meta_bits = [
                html.escape(str(r[c]))
                for c in ("published", "category")
                if c in news_df.columns
            ]

            meta = " · ".join(meta_bits)

            sent = (
                str(r["sentiment"]).lower()
                if "sentiment" in news_df.columns
                else ""
            )

            pill_cls = sent if sent in SENT_COLORS else "neutral"

            pill = (
                f'<span class="pill {pill_cls}">'
                f'{html.escape(sent)}</span>'
                if sent
                else ""
            )

            rows.append(
                f'<div class="item"><div class="idx">{i:02d}</div>'
                f'<div><div class="t">{title}</div>'
                f'<div class="m">{meta}</div></div>{pill}</div>'
            )

        st.markdown(
            f'<div class="feed">{"".join(rows)}</div>',
            unsafe_allow_html=True,
        )

else:
    st.markdown(
        '<div class="warn">News dataset not found.</div>',
        unsafe_allow_html=True,
    )

# ─────────────────────────── FOOTER ───────────────────────────

st.markdown(
    """
<div class="foot">
  <b>MODEL</b> Ridge Regression &nbsp;·&nbsp;
  <b>HORIZON</b> 5 trading days<br>
  Predictions are experimental and are not calibrated risk scores.
</div>
""",
    unsafe_allow_html=True,
)
