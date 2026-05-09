import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# ─── Page Config ───
st.set_page_config(
    page_title="IHSG Correlation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }

    .main-title {
        font-size: 2.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #1B6B93, #4FC0D0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
        letter-spacing: -0.5px;
    }
    .subtitle {
        color: #888;
        font-size: 1rem;
        margin-top: -8px;
        margin-bottom: 24px;
    }
    .metric-card {
        background: linear-gradient(135deg, #0E1117, #1a1d24);
        border: 1px solid #2a2d35;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }
    .metric-label { color: #888; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; }
    .metric-value { font-size: 1.6rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; }
    .metric-delta { font-size: 0.85rem; font-weight: 500; }
    .positive { color: #4FC0D0; }
    .negative { color: #FF6B6B; }
    .section-header {
        font-size: 1.2rem;
        font-weight: 700;
        color: #eee;
        margin: 32px 0 16px;
        padding-bottom: 8px;
        border-bottom: 2px solid #4FC0D0;
        display: inline-block;
    }
    .footer {
        text-align: center;
        color: #555;
        font-size: 0.75rem;
        margin-top: 48px;
        padding: 16px;
        border-top: 1px solid #222;
    }
    div[data-testid="stMetricValue"] { font-family: 'JetBrains Mono', monospace; }
</style>
""", unsafe_allow_html=True)


# ─── Sidebar ───
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    period = st.selectbox("Time Period", ["3mo", "6mo", "1y", "2y", "5y"], index=2)
    rolling_window = st.slider("Rolling Correlation Window (days)", 10, 120, 30, step=5)
    st.markdown("---")
    st.markdown("### 📌 Tickers Used")
    st.code("""
^JKSE   → IHSG (IDX Composite)
^GSPC   → S&P 500
000001.SS → Shanghai Composite
USDIDR=X  → USD/IDR Exchange Rate
BZ=F    → Brent Crude Oil
^VIX    → CBOE Volatility Index
    """, language="text")
    st.markdown("---")
    st.markdown(
        "<div style='color:#666;font-size:0.75rem;'>"
        "Data: Yahoo Finance<br>"
        "Built with Streamlit + Plotly<br>"
        f"Updated: {datetime.now().strftime('%d %b %Y %H:%M')} UTC"
        "</div>",
        unsafe_allow_html=True,
    )


# ─── Data Loading ───
TICKERS = {
    "IHSG": "^JKSE",
    "S&P 500": "^GSPC",
    "Shanghai": "000001.SS",
    "USD/IDR": "USDIDR=X",
    "Brent Crude": "BZ=F",
    "VIX": "^VIX",
}

COLORS = {
    "IHSG": "#4FC0D0",
    "S&P 500": "#FF6B6B",
    "Shanghai": "#FFD93D",
    "USD/IDR": "#6BCB77",
    "Brent Crude": "#C3ACD0",
    "VIX": "#FF8C32",
}


@st.cache_data(ttl=300)  # cache 5 min
def load_data(period: str) -> pd.DataFrame:
    """Download close prices for all tickers."""
    frames = {}
    for name, ticker in TICKERS.items():
        try:
            df = yf.download(ticker, period=period, progress=False)
            if not df.empty:
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = df.columns.get_level_values(0)
                frames[name] = df["Close"]
        except Exception:
            pass
    data = pd.DataFrame(frames).dropna()
    return data


with st.spinner("Fetching market data from Yahoo Finance…"):
    data = load_data(period)

if data.empty or len(data) < 5:
    st.error("❌ Could not fetch enough data. Please try again later.")
    st.stop()


# ─── Header ───
st.markdown('<p class="main-title">IHSG Correlation Dashboard</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="subtitle">Live analysis of Jakarta Composite (IHSG) vs global indicators</p>',
    unsafe_allow_html=True,
)


# ─── Top Metrics Row ───
latest = data.iloc[-1]
prev = data.iloc[-2] if len(data) > 1 else latest
cols = st.columns(len(TICKERS))

for i, name in enumerate(TICKERS):
    if name not in data.columns:
        continue
    val = latest[name]
    change_pct = ((latest[name] - prev[name]) / prev[name]) * 100
    delta_class = "positive" if change_pct >= 0 else "negative"
    sign = "+" if change_pct >= 0 else ""

    if name == "USD/IDR":
        formatted = f"{val:,.0f}"
    elif name == "VIX":
        formatted = f"{val:.2f}"
    else:
        formatted = f"{val:,.2f}"

    with cols[i]:
        st.markdown(
            f"""<div class="metric-card">
                <div class="metric-label">{name}</div>
                <div class="metric-value">{formatted}</div>
                <div class="metric-delta {delta_class}">{sign}{change_pct:.2f}%</div>
            </div>""",
            unsafe_allow_html=True,
        )

st.markdown("")


# ─── 1) Normalised Price Chart ───
st.markdown('<div class="section-header">Normalised Performance (Base = 100)</div>', unsafe_allow_html=True)

norm = data / data.iloc[0] * 100
fig_norm = go.Figure()
for name in norm.columns:
    fig_norm.add_trace(go.Scatter(
        x=norm.index, y=norm[name],
        name=name,
        line=dict(color=COLORS.get(name, "#aaa"), width=2),
        hovertemplate=f"<b>{name}</b><br>%{{x|%d %b %Y}}<br>Value: %{{y:.1f}}<extra></extra>",
    ))
fig_norm.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    height=420,
    margin=dict(l=0, r=0, t=10, b=0),
    legend=dict(orientation="h", y=-0.15, x=0.5, xanchor="center"),
    hovermode="x unified",
    yaxis=dict(gridcolor="#1a1d24"),
    xaxis=dict(gridcolor="#1a1d24"),
)
st.plotly_chart(fig_norm, use_container_width=True)


# ─── 2) Rolling Correlation ───
st.markdown(
    f'<div class="section-header">Rolling {rolling_window}-Day Correlation with IHSG</div>',
    unsafe_allow_html=True,
)

returns = data.pct_change().dropna()
comparisons = [c for c in returns.columns if c != "IHSG"]

fig_corr = go.Figure()
for name in comparisons:
    rolling_corr = returns["IHSG"].rolling(rolling_window).corr(returns[name]).dropna()
    fig_corr.add_trace(go.Scatter(
        x=rolling_corr.index, y=rolling_corr,
        name=name,
        line=dict(color=COLORS.get(name, "#aaa"), width=2),
        hovertemplate=f"<b>{name}</b><br>%{{x|%d %b %Y}}<br>ρ = %{{y:.3f}}<extra></extra>",
    ))

fig_corr.add_hline(y=0, line_dash="dash", line_color="#555", line_width=1)
fig_corr.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    height=350,
    margin=dict(l=0, r=0, t=10, b=0),
    legend=dict(orientation="h", y=-0.2, x=0.5, xanchor="center"),
    hovermode="x unified",
    yaxis=dict(title="Correlation (ρ)", range=[-1, 1], gridcolor="#1a1d24"),
    xaxis=dict(gridcolor="#1a1d24"),
)
st.plotly_chart(fig_corr, use_container_width=True)


# ─── 3) Correlation Matrix (Heatmap) ───
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-header">Correlation Matrix</div>', unsafe_allow_html=True)
    corr_matrix = returns.corr()

    fig_heat = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.columns,
        colorscale=[
            [0, "#FF6B6B"],
            [0.5, "#0E1117"],
            [1, "#4FC0D0"],
        ],
        zmin=-1, zmax=1,
        text=np.round(corr_matrix.values, 3),
        texttemplate="%{text}",
        textfont=dict(size=12, family="JetBrains Mono"),
        hovertemplate="%{x} vs %{y}<br>ρ = %{z:.3f}<extra></extra>",
    ))
    fig_heat.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        margin=dict(l=0, r=0, t=10, b=0),
    )
    st.plotly_chart(fig_heat, use_container_width=True)


# ─── 4) Daily Returns Scatter vs IHSG ───
with col_b:
    st.markdown('<div class="section-header">Daily Returns vs IHSG</div>', unsafe_allow_html=True)
    scatter_vs = st.selectbox("Compare with:", comparisons, index=0, label_visibility="collapsed")

    fig_scatter = go.Figure()
    fig_scatter.add_trace(go.Scatter(
        x=returns["IHSG"] * 100,
        y=returns[scatter_vs] * 100,
        mode="markers",
        marker=dict(
            color=COLORS.get(scatter_vs, "#aaa"),
            size=5,
            opacity=0.5,
        ),
        hovertemplate=(
            f"IHSG: %{{x:.2f}}%<br>{scatter_vs}: %{{y:.2f}}%<extra></extra>"
        ),
    ))

    # Add regression line
    mask = returns[["IHSG", scatter_vs]].dropna()
    if len(mask) > 2:
        z = np.polyfit(mask["IHSG"], mask[scatter_vs], 1)
        p = np.poly1d(z)
        x_line = np.linspace(mask["IHSG"].min(), mask["IHSG"].max(), 50)
        fig_scatter.add_trace(go.Scatter(
            x=x_line * 100, y=p(x_line) * 100,
            mode="lines",
            line=dict(color="#fff", width=1, dash="dash"),
            showlegend=False,
        ))

    r = returns["IHSG"].corr(returns[scatter_vs])
    fig_scatter.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=400,
        margin=dict(l=0, r=0, t=30, b=0),
        title=dict(text=f"ρ = {r:.3f}", font=dict(size=14, color="#888")),
        xaxis=dict(title="IHSG daily return (%)", gridcolor="#1a1d24"),
        yaxis=dict(title=f"{scatter_vs} daily return (%)", gridcolor="#1a1d24"),
    )
    st.plotly_chart(fig_scatter, use_container_width=True)


# ─── 5) Key Insights (auto-generated) ───
st.markdown('<div class="section-header">Key Insights</div>', unsafe_allow_html=True)

ihsg_corrs = corr_matrix["IHSG"].drop("IHSG").sort_values(ascending=False)
strongest = ihsg_corrs.index[0]
weakest = ihsg_corrs.index[-1]

insight_cols = st.columns(3)
with insight_cols[0]:
    st.info(f"📈 **Strongest correlation:** IHSG ↔ {strongest} (ρ = {ihsg_corrs[strongest]:.3f})")
with insight_cols[1]:
    st.warning(f"📉 **Weakest correlation:** IHSG ↔ {weakest} (ρ = {ihsg_corrs[weakest]:.3f})")
with insight_cols[2]:
    vol = returns["IHSG"].std() * np.sqrt(252) * 100
    st.success(f"⚡ **IHSG annualised volatility:** {vol:.1f}%")


# ─── Footer ───
st.markdown(
    '<div class="footer">'
    'IHSG Correlation Dashboard · Data sourced from Yahoo Finance · '
    'Not financial advice · Built with Streamlit + Plotly'
    '</div>',
    unsafe_allow_html=True,
)
