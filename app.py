import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import ta
import json
import requests
import warnings
warnings.filterwarnings('ignore')

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="StockLens — Equity Research",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Finology-style CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --bg:       #f8f9fa;
    --surface:  #ffffff;
    --surface2: #f1f3f4;
    --border:   #e8eaed;
    --border2:  #d1d5db;
    --text:     #1a1a2e;
    --text2:    #4b5563;
    --muted:    #9ca3af;
    --green:    #16a34a;
    --green-bg: #f0fdf4;
    --green-bd: #bbf7d0;
    --red:      #dc2626;
    --red-bg:   #fef2f2;
    --red-bd:   #fecaca;
    --yellow:   #d97706;
    --yellow-bg:#fffbeb;
    --accent:   #0ea5e9;
    --accent-bg:#f0f9ff;
    --shadow:   0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
    --shadow-md:0 4px 12px rgba(0,0,0,0.08), 0 2px 4px rgba(0,0,0,0.04);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}

.stApp {
    background-color: var(--bg) !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 4px; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { font-family: 'Inter', sans-serif !important; color: var(--text2) !important; }
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stCheckbox label {
    color: var(--muted) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
}

/* ── Input Fields ── */
[data-testid="stTextInput"] input {
    background: var(--surface) !important;
    border: 1.5px solid var(--border2) !important;
    border-radius: 8px !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    padding: 10px 14px !important;
    box-shadow: var(--shadow) !important;
    transition: border-color 0.2s ease !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(14,165,233,0.1) !important;
    outline: none !important;
}

/* ── Selectbox ── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: var(--surface) !important;
    border: 1.5px solid var(--border2) !important;
    border-radius: 8px !important;
    box-shadow: var(--shadow) !important;
}

/* ── Tabs ── */
[data-baseweb="tab-list"] {
    background: transparent !important;
    border-bottom: 1.5px solid var(--border) !important;
    gap: 0 !important;
    padding: 0 !important;
}
[data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    color: var(--muted) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 10px 18px !important;
    margin-bottom: -1.5px !important;
    transition: color 0.15s ease !important;
}
[data-baseweb="tab"]:hover { color: var(--text) !important; }
[aria-selected="true"][data-baseweb="tab"] {
    color: var(--accent) !important;
    border-bottom: 2px solid var(--accent) !important;
    font-weight: 600 !important;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 16px !important;
    box-shadow: var(--shadow) !important;
}
[data-testid="metric-container"] label {
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    color: var(--muted) !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-family: 'Manrope', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1.5rem !important;
    color: var(--text) !important;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--surface) !important;
    border: 1.5px solid var(--border2) !important;
    border-radius: 8px !important;
    color: var(--text2) !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 500 !important;
    font-size: 13px !important;
    box-shadow: var(--shadow) !important;
    transition: all 0.15s ease !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    box-shadow: var(--shadow-md) !important;
}

/* ── Progress Bar ── */
[data-testid="stProgress"] > div > div {
    background: var(--accent) !important;
    border-radius: 4px !important;
}
[data-testid="stProgress"] > div {
    background: var(--border) !important;
    border-radius: 4px !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    box-shadow: var(--shadow) !important;
}
[data-testid="stDataFrame"] th {
    background: var(--surface2) !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    color: var(--muted) !important;
    border-bottom: 1px solid var(--border) !important;
    padding: 10px 14px !important;
}
[data-testid="stDataFrame"] td {
    font-size: 13px !important;
    color: var(--text2) !important;
    border-bottom: 1px solid var(--border) !important;
    padding: 9px 14px !important;
}
[data-testid="stDataFrame"] tr:hover td { background: var(--surface2) !important; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    box-shadow: var(--shadow) !important;
}
[data-testid="stExpander"] summary {
    font-size: 13px !important;
    font-weight: 500 !important;
    color: var(--text2) !important;
}

/* ── Info/Warning boxes ── */
[data-testid="stInfo"] {
    background: var(--accent-bg) !important;
    border: 1px solid #bae6fd !important;
    border-radius: 8px !important;
    color: var(--accent) !important;
    font-size: 13px !important;
}

/* ── Radio ── */
[data-testid="stRadio"] label { color: var(--text2) !important; font-size:13px !important; }

/* ── Divider ── */
hr { border-color: var(--border) !important; }

/* ── Caption ── */
[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
    font-size: 12px !important;
}

/* ── Headings ── */
h1 {
    font-family: 'Manrope', sans-serif !important;
    font-weight: 800 !important;
    font-size: 1.8rem !important;
    color: var(--text) !important;
    letter-spacing: -0.02em !important;
}
h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    font-weight: 700 !important;
    color: var(--text) !important;
}

/* ── Custom Components ── */
.fn-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 24px;
    box-shadow: var(--shadow);
    transition: box-shadow 0.2s ease, border-color 0.2s ease;
}
.fn-card:hover {
    box-shadow: var(--shadow-md);
    border-color: var(--border2);
}
.fn-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 4px;
}
.fn-value {
    font-family: 'Manrope', sans-serif;
    font-weight: 700;
    color: var(--text);
}
.fn-score {
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    font-size: 3rem;
    line-height: 1;
}
.green  { color: var(--green)  !important; }
.red    { color: var(--red)    !important; }
.yellow { color: var(--yellow) !important; }
.chip {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.chip-buy  { background: var(--green-bg);  color: var(--green);  border: 1px solid var(--green-bd); }
.chip-sell { background: var(--red-bg);    color: var(--red);    border: 1px solid var(--red-bd); }
.chip-hold { background: var(--yellow-bg); color: var(--yellow); border: 1px solid #fde68a; }
.section-title {
    font-family: 'Manrope', sans-serif;
    font-size: 13px;
    font-weight: 700;
    color: var(--text2);
    letter-spacing: 0.04em;
    text-transform: uppercase;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    gap: 8px;
}
.ticker-hero {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 24px 28px;
    box-shadow: var(--shadow);
    margin-bottom: 20px;
}
.stat-pill {
    display: inline-block;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 3px 10px;
    font-size: 12px;
    font-weight: 500;
    color: var(--text2);
    margin-right: 6px;
    margin-bottom: 6px;
}
.top-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    box-shadow: var(--shadow);
    transition: box-shadow 0.2s ease;
    position: relative;
}
.top-card:hover { box-shadow: var(--shadow-md); }
.top-card.rank1 { border-top: 3px solid #f59e0b; }
.top-card.rank2 { border-top: 3px solid #94a3b8; }
.top-card.rank3 { border-top: 3px solid #cd7c3a; }
.fn-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
}
.fn-row:last-child { border-bottom: none; }
.live-dot {
    display: inline-block;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: var(--red);
    animation: pulse 1.5s ease-in-out infinite;
    margin-right: 5px;
}
@keyframes pulse {
    0%,100% { opacity:1; transform:scale(1); }
    50%      { opacity:0.4; transform:scale(0.75); }
}
.sidebar-brand {
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    font-size: 19px;
    color: var(--text);
    letter-spacing: -0.02em;
    margin-bottom: 2px;
}
.sidebar-tagline {
    font-size: 11px;
    color: var(--muted);
    margin-bottom: 24px;
    letter-spacing: 0.03em;
}

/* Fundamentals rows */
.fn-row { display:flex; justify-content:space-between; align-items:center; padding:11px 0; border-bottom:1px solid var(--border); }
.fn-row:last-child { border-bottom:none; }
.fn-metric-label { font-size:13px; color:var(--text2); }
.fn-metric-value { font-size:13px; font-weight:600; color:var(--text); }

/* Plotly chart border */
[data-testid="stPlotlyChart"] { border:1px solid var(--border); border-radius:12px; overflow:hidden; background:#ffffff; box-shadow:var(--shadow); }

/* Alerts */
[data-testid="stWarning"] { background:#fffbeb !important; border:1px solid #fde68a !important; border-radius:8px !important; color:#92400e !important; }
[data-testid="stError"]   { background:#fef2f2 !important; border:1px solid #fecaca !important; border-radius:8px !important; color:#991b1b !important; }

/* Metric delta */
[data-testid="stMetricDelta"][data-direction="up"]   { color:var(--green) !important; }
[data-testid="stMetricDelta"][data-direction="down"] { color:var(--red)   !important; }

/* Slider */
[data-testid="stSlider"] label { font-size:12px !important; color:var(--text2) !important; font-weight:500 !important; }

/* Checkbox */
[data-testid="stCheckbox"] label span { color:var(--text2) !important; font-size:13px !important; }

/* Markdown */
.stMarkdown p      { color:var(--text2) !important; font-size:14px !important; line-height:1.7 !important; }
.stMarkdown strong { color:var(--text)  !important; }
.stMarkdown a      { color:var(--accent) !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 { color:var(--text) !important; }
.stMarkdown table   { width:100%; border-collapse:collapse; font-size:13px; }
.stMarkdown table th { background:var(--surface2); color:var(--text2); padding:8px 12px; border:1px solid var(--border); font-weight:600; }
.stMarkdown table td { padding:8px 12px; border:1px solid var(--border); color:var(--text2); }
.stMarkdown table tr:hover td { background:var(--surface2); }

/* Caption / Spinner / Tags */
[data-testid="stCaptionContainer"] p { color:var(--muted) !important; font-size:12px !important; }
[data-testid="stSpinner"] p { color:var(--text2) !important; }
[data-baseweb="tag"] { background:var(--accent-bg) !important; border:1px solid #bae6fd !important; }
[data-baseweb="tag"] span { color:var(--accent) !important; }
</style>
""", unsafe_allow_html=True)

# ── Helper Functions ──────────────────────────────────────────────────────────

NIFTY50 = [
    # Financial Services
    "HDFCBANK.NS","ICICIBANK.NS","KOTAKBANK.NS","SBIN.NS","AXISBANK.NS",
    "BAJFINANCE.NS","BAJAJFINSV.NS","HDFCLIFE.NS","SBILIFE.NS","ICICIPRULI.NS",
    # IT
    "TCS.NS","INFY.NS","WIPRO.NS","HCLTECH.NS","TECHM.NS",
    # Oil & Gas / Energy
    "RELIANCE.NS","ONGC.NS","BPCL.NS","POWERGRID.NS","NTPC.NS",
    # Consumer
    "HINDUNILVR.NS","ITC.NS","NESTLEIND.NS","BRITANNIA.NS","TATACONSUM.NS",
    # Auto
    "MARUTI.NS","TATAMOTORS.NS","M&M.NS","BAJAJ-AUTO.NS","HEROMOTOCO.NS","EICHERMOT.NS",
    # Pharma
    "SUNPHARMA.NS","DRREDDY.NS","CIPLA.NS","DIVISLAB.NS","APOLLOHOSP.NS",
    # Metals & Mining
    "TATASTEEL.NS","HINDALCO.NS","JSWSTEEL.NS","COALINDIA.NS","VEDL.NS",
    # Infrastructure / Cement
    "LT.NS","ULTRACEMCO.NS","GRASIM.NS","SHREECEM.NS",
    # Others
    "ASIANPAINT.NS","TITAN.NS","BHARTIARTL.NS","ADANIENT.NS","ADANIPORTS.NS",
]

@st.cache_data(ttl=3600)
def fetch_stock_data(ticker: str, period: str = "1y"):
    try:
        stock = yf.Ticker(ticker)
        hist  = stock.history(period=period)
        info  = stock.info
        return hist, info
    except Exception as e:
        return None, {}

def compute_technical_score(hist: pd.DataFrame) -> dict:
    scores = {}
    close = hist["Close"]

    # RSI
    rsi = ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]
    if rsi < 30:
        scores["RSI"] = 100
    elif rsi < 50:
        scores["RSI"] = 70
    elif rsi < 70:
        scores["RSI"] = 50
    else:
        scores["RSI"] = 20

    # MACD
    macd_ind = ta.trend.MACD(close)
    macd_diff = macd_ind.macd_diff().iloc[-1]
    scores["MACD"] = 80 if macd_diff > 0 else 30

    # Price vs SMA 50 / 200
    sma50  = close.rolling(50).mean().iloc[-1]
    sma200 = close.rolling(200).mean().iloc[-1]
    price  = close.iloc[-1]
    scores["SMA50"]  = 80 if price > sma50  else 30
    scores["SMA200"] = 80 if price > sma200 else 30

    # Bollinger Band position
    bb = ta.volatility.BollingerBands(close)
    bb_low  = bb.bollinger_lband().iloc[-1]
    bb_high = bb.bollinger_hband().iloc[-1]
    bb_pos  = (price - bb_low) / (bb_high - bb_low) if bb_high != bb_low else 0.5
    scores["Bollinger"] = int(bb_pos * 100)

    return scores

def compute_fundamental_score(info: dict) -> dict:
    scores = {}

    # P/E Ratio (lower = better for value)
    pe = info.get("trailingPE", None)
    if pe:
        if pe < 15:   scores["PE_Ratio"] = 90
        elif pe < 25: scores["PE_Ratio"] = 65
        elif pe < 40: scores["PE_Ratio"] = 40
        else:         scores["PE_Ratio"] = 15
    else:
        scores["PE_Ratio"] = 50

    # ROE
    roe = info.get("returnOnEquity", None)
    if roe:
        roe_pct = roe * 100
        if roe_pct > 20:   scores["ROE"] = 90
        elif roe_pct > 12: scores["ROE"] = 65
        elif roe_pct > 5:  scores["ROE"] = 40
        else:              scores["ROE"] = 15
    else:
        scores["ROE"] = 50

    # Debt to Equity
    de = info.get("debtToEquity", None)
    if de:
        if de < 30:   scores["Debt_Equity"] = 90
        elif de < 60: scores["Debt_Equity"] = 65
        elif de < 100:scores["Debt_Equity"] = 40
        else:         scores["Debt_Equity"] = 15
    else:
        scores["Debt_Equity"] = 50

    # Revenue Growth
    rg = info.get("revenueGrowth", None)
    if rg:
        rg_pct = rg * 100
        if rg_pct > 20:   scores["Revenue_Growth"] = 90
        elif rg_pct > 10: scores["Revenue_Growth"] = 70
        elif rg_pct > 0:  scores["Revenue_Growth"] = 45
        else:             scores["Revenue_Growth"] = 15
    else:
        scores["Revenue_Growth"] = 50

    # Profit Margin
    pm = info.get("profitMargins", None)
    if pm:
        pm_pct = pm * 100
        if pm_pct > 20:   scores["Profit_Margin"] = 90
        elif pm_pct > 10: scores["Profit_Margin"] = 65
        elif pm_pct > 3:  scores["Profit_Margin"] = 40
        else:             scores["Profit_Margin"] = 15
    else:
        scores["Profit_Margin"] = 50

    return scores

def composite_score(tech: dict, fund: dict) -> float:
    tech_avg = np.mean(list(tech.values()))
    fund_avg = np.mean(list(fund.values()))
    return round(0.4 * tech_avg + 0.6 * fund_avg, 1)

def score_color(score):
    if score >= 70: return "green"
    elif score >= 45: return "yellow"
    else: return "red"

def score_label(score):
    if score >= 70: return "🟢 Strong Buy"
    elif score >= 55: return "🟡 Buy"
    elif score >= 45: return "🟡 Hold"
    elif score >= 30: return "🔴 Sell"
    else: return "🔴 Strong Sell"

def backtest_all_strategies(hist: pd.DataFrame):
    """
    4 strategies vs Buy & Hold benchmark.
    Returns cumulative return DataFrame + stats per strategy.
    """
    close   = hist["Close"].copy()
    returns = close.pct_change().fillna(0)

    rsi_series = ta.momentum.RSIIndicator(close, window=14).rsi()
    macd_diff  = ta.trend.MACD(close).macd_diff()
    sma50      = close.rolling(50).mean()
    sma200     = close.rolling(200).mean()

    # Strategy 1: RSI Mean Reversion — Buy <35, Sell >65
    s1 = pd.Series(0, index=close.index)
    in_trade = False
    for i in range(len(close)):
        r = rsi_series.iloc[i]
        if pd.isna(r): continue
        if not in_trade and r < 35: in_trade = True
        elif in_trade and r > 65:   in_trade = False
        s1.iloc[i] = 1 if in_trade else 0

    # Strategy 2: MACD + SMA Trend Following
    s2 = pd.Series(0, index=close.index)
    for i in range(len(close)):
        m = macd_diff.iloc[i]; s = sma50.iloc[i]; p = close.iloc[i]
        if pd.isna(m) or pd.isna(s): continue
        if m > 0 and p > s: s2.iloc[i] = 1

    # Strategy 3: Stop Loss 8% / Target 20%
    s3 = pd.Series(0, index=close.index)
    entry_price = None; in_trade = False
    for i in range(len(close)):
        p = close.iloc[i]; r = rsi_series.iloc[i]
        if pd.isna(r): continue
        if not in_trade and r < 40:
            in_trade = True; entry_price = p
        elif in_trade:
            chg = (p - entry_price) / entry_price
            if chg <= -0.08 or chg >= 0.20:
                in_trade = False; entry_price = None
        s3.iloc[i] = 1 if in_trade else 0

    # Strategy 4: Golden Cross SMA50 > SMA200
    s4 = pd.Series(0, index=close.index)
    for i in range(len(close)):
        s_50 = sma50.iloc[i]; s_200 = sma200.iloc[i]
        if pd.isna(s_50) or pd.isna(s_200): continue
        if s_50 > s_200: s4.iloc[i] = 1

    def cum_ret(pos):
        r = returns * pos.shift(1).fillna(0)
        return (1 + r).cumprod()

    df = pd.DataFrame({
        "Buy & Hold":               (1 + returns).cumprod(),
        "RSI Mean Reversion":       cum_ret(s1),
        "MACD + SMA Trend":         cum_ret(s2),
        "Stop Loss / Target":       cum_ret(s3),
        "Golden Cross SMA50/200":   cum_ret(s4),
    })

    stats = {}
    for col in df.columns:
        final   = df[col].iloc[-1]
        daily_r = df[col].pct_change().dropna()
        sharpe  = round(daily_r.mean() / daily_r.std() * np.sqrt(252), 2) if daily_r.std() > 0 else 0
        max_dd  = round(((df[col] / df[col].cummax()) - 1).min() * 100, 1)
        stats[col] = {"Return %": round((final-1)*100, 1), "Sharpe": sharpe, "Max DD %": max_dd}

    return df, stats


# ── DCF Valuation ─────────────────────────────────────────────────────────────
def dcf_valuation(info: dict, growth_rate: float, terminal_growth: float, discount_rate: float, years: int = 10):
    eps        = info.get("trailingEps", None)
    free_cf    = info.get("freeCashflow", None)
    shares     = info.get("sharesOutstanding", None)
    if not eps or not shares: return None, None, []
    fcf_per_share = (free_cf / shares) if free_cf else eps * 0.8
    cash_flows, pv_flows = [], []
    for yr in range(1, years + 1):
        cf  = fcf_per_share * ((1 + growth_rate) ** yr)
        pv  = cf / ((1 + discount_rate) ** yr)
        cash_flows.append(round(cf, 2))
        pv_flows.append(round(pv, 2))
    terminal_val = (cash_flows[-1] * (1 + terminal_growth)) / (discount_rate - terminal_growth)
    pv_terminal  = terminal_val / ((1 + discount_rate) ** years)
    intrinsic    = sum(pv_flows) + pv_terminal
    current      = info.get("currentPrice", info.get("regularMarketPrice", 0))
    margin       = ((intrinsic - current) / current * 100) if current else 0
    return round(intrinsic, 2), round(margin, 1), pv_flows

# ── Peer Comparison ───────────────────────────────────────────────────────────
SECTOR_PEERS = {
    "Technology":           ["TCS.NS","INFY.NS","WIPRO.NS","HCLTECH.NS","TECHM.NS"],
    "Financial Services":   ["HDFCBANK.NS","ICICIBANK.NS","KOTAKBANK.NS","SBIN.NS","AXISBANK.NS"],
    "Consumer Defensive":   ["HINDUNILVR.NS","ITC.NS","NESTLEIND.NS","BRITANNIA.NS","TATACONSUM.NS"],
    "Consumer Cyclical":    ["MARUTI.NS","TATAMOTORS.NS","M&M.NS","BAJAJ-AUTO.NS","TITAN.NS"],
    "Healthcare":           ["SUNPHARMA.NS","DRREDDY.NS","CIPLA.NS","DIVISLAB.NS","APOLLOHOSP.NS"],
    "Basic Materials":      ["TATASTEEL.NS","HINDALCO.NS","JSWSTEEL.NS","COALINDIA.NS","VEDL.NS"],
    "Energy":               ["RELIANCE.NS","ONGC.NS","BPCL.NS","POWERGRID.NS","NTPC.NS"],
    "Industrials":          ["LT.NS","ULTRACEMCO.NS","GRASIM.NS","ADANIPORTS.NS","BHARTIARTL.NS"],
}

@st.cache_data(ttl=3600)
def fetch_peer_data(peers: list):
    rows = []
    for t in peers:
        try:
            info = yf.Ticker(t).info
            rows.append({
                "Ticker":     t.replace(".NS",""),
                "Name":       info.get("shortName", t)[:18],
                "Price":      round(info.get("currentPrice", info.get("regularMarketPrice", 0)), 2),
                "Mkt Cap Cr": round(info.get("marketCap", 0)/1e7, 0) if info.get("marketCap") else None,
                "P/E":        round(info.get("trailingPE", 0), 1) if info.get("trailingPE") else None,
                "P/B":        round(info.get("priceToBook", 0), 2) if info.get("priceToBook") else None,
                "ROE %":      round(info.get("returnOnEquity", 0)*100, 1) if info.get("returnOnEquity") else None,
                "Rev Growth %": round(info.get("revenueGrowth", 0)*100, 1) if info.get("revenueGrowth") else None,
                "Profit Margin %": round(info.get("profitMargins", 0)*100, 1) if info.get("profitMargins") else None,
                "Debt/Eq":    round(info.get("debtToEquity", 0), 1) if info.get("debtToEquity") else None,
                "Div Yield %": round(info.get("dividendYield", 0)*100, 2) if info.get("dividendYield") else None,
            })
        except: pass
    return pd.DataFrame(rows)

# ── News Sentiment ────────────────────────────────────────────────────────────
@st.cache_data(ttl=1800)
def fetch_news_sentiment(ticker: str, company_name: str):
    try:
        stock  = yf.Ticker(ticker)
        news   = stock.news or []
        return news[:12]
    except: return []

def score_headline(title: str) -> tuple:
    title_lower = title.lower()
    pos = ["surge","gain","rise","profit","growth","strong","beat","record","high","bullish",
           "upgrade","buy","outperform","expand","boost","rally","positive","revenue","dividend"]
    neg = ["fall","drop","loss","decline","weak","miss","low","bearish","downgrade","sell",
           "underperform","cut","concern","risk","slump","crash","debt","delay","fraud","probe"]
    pos_score = sum(1 for w in pos if w in title_lower)
    neg_score = sum(1 for w in neg if w in title_lower)
    if pos_score > neg_score:   return "Positive", pos_score - neg_score, "#16a34a", "#f0fdf4", "#bbf7d0"
    elif neg_score > pos_score: return "Negative", neg_score - pos_score, "#dc2626", "#fef2f2", "#fecaca"
    else:                       return "Neutral",   0,                    "#d97706", "#fffbeb", "#fde68a"

# ── AI Summary via Anthropic API ──────────────────────────────────────────────
def get_ai_summary(ticker: str, info: dict, tech_scores: dict, fund_scores: dict, total_score: float, news_items: list):
    name       = info.get("longName", ticker)
    sector     = info.get("sector", "N/A")
    pe         = info.get("trailingPE", "N/A")
    roe        = round(info.get("returnOnEquity", 0)*100, 1) if info.get("returnOnEquity") else "N/A"
    rev_growth = round(info.get("revenueGrowth", 0)*100, 1) if info.get("revenueGrowth") else "N/A"
    debt_eq    = info.get("debtToEquity", "N/A")
    profit_m   = round(info.get("profitMargins", 0)*100, 1) if info.get("profitMargins") else "N/A"
    price      = info.get("currentPrice", info.get("regularMarketPrice", "N/A"))
    high52     = info.get("fiftyTwoWeekHigh", "N/A")
    low52      = info.get("fiftyTwoWeekLow", "N/A")
    rsi_score  = tech_scores.get("RSI", "N/A")
    headlines  = [n.get("title","") for n in news_items[:5]]
    headlines_text = "\n".join(f"- {h}" for h in headlines) if headlines else "No recent news."

    prompt = f"""You are a senior equity research analyst at a top Indian family office. 
Analyze this stock and give a concise, insightful research summary.

STOCK: {name} ({ticker}) | Sector: {sector}
PRICE: ₹{price} | 52W Range: ₹{low52} – ₹{high52}

FUNDAMENTALS:
- P/E Ratio: {pe} | ROE: {roe}% | Revenue Growth: {rev_growth}%
- Profit Margin: {profit_m}% | Debt/Equity: {debt_eq}
- Fundamental Score: {round(np.mean(list(fund_scores.values())),1)}/100

TECHNICALS:
- RSI Score: {rsi_score} | Technical Score: {round(np.mean(list(tech_scores.values())),1)}/100
- Composite AI Score: {total_score}/100

RECENT HEADLINES:
{headlines_text}

Write a 3-paragraph analyst note:
1. Business quality & fundamental health (2-3 sentences)
2. Technical picture & price action (1-2 sentences)  
3. Key risks and final recommendation with price outlook (2-3 sentences)

Be specific, use numbers, sound like a real analyst. Do NOT use bullet points."""

    try:
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 600,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=30
        )
        data = resp.json()
        return data["content"][0]["text"]
    except Exception as e:
        return f"AI summary unavailable: {e}"

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:16px 0 20px 0;'>
        <div class='sidebar-brand'>📊 StockLens</div>
        <div class='sidebar-tagline'>AI-powered Equity Research</div>
    </div>
    """, unsafe_allow_html=True)

    mode = st.radio("Mode", ["Single Stock Analysis", "Screen Multiple Stocks"])
    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

    if mode == "Single Stock Analysis":
        ticker_input = st.text_input("Ticker Symbol", value="RELIANCE.NS", placeholder="e.g. TCS.NS")
        period = st.selectbox("Period", ["6mo","1y","2y","5y"], index=1)
    else:
        select_all = st.checkbox("Select All 50 Stocks", value=True)
        if select_all:
            selected_stocks = NIFTY50
        else:
            selected_stocks = st.multiselect("Select Stocks", NIFTY50, default=NIFTY50[:8])

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("""
    <div style='font-size:12px;color:#9ca3af;line-height:2;'>
        <div style='font-weight:600;color:#6b7280;margin-bottom:4px;font-size:11px;text-transform:uppercase;letter-spacing:0.05em;'>Scoring Weights</div>
        Fundamentals &nbsp;&nbsp; <b style='color:#374151;'>60%</b><br>
        Technicals &nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <b style='color:#374151;'>40%</b>
    </div>
    <div style='margin-top:16px;font-size:11px;color:#d1d5db;line-height:1.6;'>
        Data via Yahoo Finance.<br>Not financial advice.
    </div>
    """, unsafe_allow_html=True)

# ── Main App ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style='padding:16px 0 20px 0;display:flex;align-items:center;justify-content:space-between;'>
    <div>
        <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.5rem;color:#1a1a2e;letter-spacing:-0.01em;'>
            Equity Research Dashboard
        </div>
        <div style='font-size:12px;color:#9ca3af;margin-top:3px;'>
            Fundamental · Technical · Backtesting · Live Data
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── SINGLE STOCK MODE ────────────────────────────────────────────────────────
if mode == "Single Stock Analysis":
    ticker = ticker_input.strip().upper()
    if not ticker:
        st.warning("Enter a ticker symbol in the sidebar.")
        st.stop()

    with st.spinner(f"Fetching data for {ticker}..."):
        hist, info = fetch_stock_data(ticker, period)

    if hist is None or hist.empty:
        st.error("Could not fetch data. Check ticker symbol.")
        st.stop()

    # Compute scores
    tech_scores = compute_technical_score(hist)
    fund_scores = compute_fundamental_score(info)
    total_score = composite_score(tech_scores, fund_scores)
    tech_avg    = round(np.mean(list(tech_scores.values())), 1)
    fund_avg    = round(np.mean(list(fund_scores.values())), 1)

    # ── Hero Header ───────────────────────────────────────────────────────────
    name     = info.get("longName", ticker)
    sector   = info.get("sector", "N/A")
    industry = info.get("industry", "")
    price    = hist["Close"].iloc[-1]
    prev     = hist["Close"].iloc[-2]
    chg      = ((price - prev) / prev) * 100
    high52   = info.get("fiftyTwoWeekHigh", 0)
    low52    = info.get("fiftyTwoWeekLow", 0)
    mktcap   = info.get("marketCap", 0)
    pe       = info.get("trailingPE", None)
    roe      = info.get("returnOnEquity", None)
    chg_color = "green" if chg >= 0 else "red"
    chg_arrow = "▲" if chg >= 0 else "▼"
    mktcap_str = f"₹{mktcap/1e7:,.0f} Cr" if mktcap else "—"
    pe_str     = f"{pe:.1f}x" if pe else "—"
    roe_str    = f"{roe*100:.1f}%" if roe else "—"
    score_col  = score_color(total_score)
    score_hex  = {"green":"#16a34a","yellow":"#d97706","red":"#dc2626"}.get(score_col,"#6b7280")
    score_bg   = {"green":"#f0fdf4","yellow":"#fffbeb","red":"#fef2f2"}.get(score_col,"#f9fafb")
    sig        = score_label(total_score)
    chip_cls   = "chip-buy" if "Buy" in sig else "chip-sell" if "Sell" in sig else "chip-hold"

    st.markdown(f"""
    <div class='ticker-hero'>
        <div style='display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:20px;'>
            <div style='flex:1;min-width:220px;'>
                <div style='font-size:11px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;'>{sector} · {industry}</div>
                <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.6rem;color:#1a1a2e;letter-spacing:-0.01em;margin-bottom:8px;'>{name}</div>
                <div style='margin-bottom:14px;'>
                    <span class='stat-pill'>{ticker}</span>
                    <span class='stat-pill'>Mkt Cap: {mktcap_str}</span>
                    <span class='stat-pill'>P/E: {pe_str}</span>
                    <span class='stat-pill'>ROE: {roe_str}</span>
                    <span class='stat-pill'>52W H: ₹{high52:,.0f}</span>
                    <span class='stat-pill'>52W L: ₹{low52:,.0f}</span>
                </div>
                <div style='display:flex;align-items:baseline;gap:10px;'>
                    <span style='font-family:Manrope,sans-serif;font-weight:800;font-size:2rem;color:#1a1a2e;'>₹{price:,.2f}</span>
                    <span style='font-size:14px;font-weight:600;color:{"#16a34a" if chg>=0 else "#dc2626"};'>{chg_arrow} {abs(chg):.2f}%</span>
                    <span style='font-size:12px;color:#9ca3af;'>today</span>
                </div>
            </div>
            <div style='display:flex;gap:12px;flex-wrap:wrap;'>
                <div style='background:{score_bg};border:1px solid {"#bbf7d0" if score_col=="green" else "#fecaca" if score_col=="red" else "#fde68a"};border-radius:12px;padding:16px 22px;text-align:center;min-width:110px;'>
                    <div style='font-size:11px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:6px;'>Score</div>
                    <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:2.6rem;color:{score_hex};line-height:1;margin-bottom:6px;'>{total_score}</div>
                    <div class='chip {chip_cls}'>{sig}</div>
                </div>
                <div style='display:flex;flex-direction:column;gap:8px;'>
                    <div style='background:#f8f9fa;border:1px solid #e8eaed;border-radius:10px;padding:12px 18px;text-align:center;'>
                        <div style='font-size:10px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;'>Technical</div>
                        <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.4rem;color:{"#16a34a" if tech_avg>=55 else "#d97706" if tech_avg>=40 else "#dc2626"};'>{tech_avg}</div>
                        <div style='font-size:10px;color:#9ca3af;'>40% weight</div>
                    </div>
                    <div style='background:#f8f9fa;border:1px solid #e8eaed;border-radius:10px;padding:12px 18px;text-align:center;'>
                        <div style='font-size:10px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;'>Fundamental</div>
                        <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.4rem;color:{"#16a34a" if fund_avg>=55 else "#d97706" if fund_avg>=40 else "#dc2626"};'>{fund_avg}</div>
                        <div style='font-size:10px;color:#9ca3af;'>60% weight</div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    tab0, tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(["🔴 Live Today", "📊 Price Chart", "🔬 Score Breakdown", "📋 Fundamentals", "⏳ Backtest", "🏢 Peer Compare", "📐 DCF Valuation", "📰 News & Sentiment", "🤖 AI Summary"])

    with tab0:
        st.markdown(f"<div class='section-title'><span class='live-dot'></span> &nbsp;Live Intraday — {ticker}</div>", unsafe_allow_html=True)

        interval = st.radio("Candle Interval", ["1m","5m","15m","30m","1h"], index=1, horizontal=True)

        @st.cache_data(ttl=60)
        def fetch_intraday(t, iv):
            try:
                stock = yf.Ticker(t)
                df = stock.history(period="1d", interval=iv)
                return df
            except:
                return pd.DataFrame()

        with st.spinner("Fetching live data..."):
            intraday = fetch_intraday(ticker, interval)

        if intraday is None or intraday.empty:
            st.warning("No intraday data available. Market may be closed or ticker invalid.")
        else:
            # Live price metrics
            live_price  = intraday["Close"].iloc[-1]
            day_open    = intraday["Open"].iloc[0]
            day_high    = intraday["High"].max()
            day_low     = intraday["Low"].min()
            day_chg     = ((live_price - day_open) / day_open) * 100
            day_vol     = int(intraday["Volume"].sum())
            chg_color   = "green" if day_chg >= 0 else "red"

            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Live Price",  f"₹{live_price:,.2f}", f"{day_chg:+.2f}%")
            m2.metric("Day Open",    f"₹{day_open:,.2f}")
            m3.metric("Day High",    f"₹{day_high:,.2f}")
            m4.metric("Day Low",     f"₹{day_low:,.2f}")
            m5.metric("Volume",      f"{day_vol:,}")

            st.markdown(f"<div style='color:#9ca3af;font-size:12px;margin-bottom:8px;'>Last updated: {intraday.index[-1].strftime('%Y-%m-%d %H:%M:%S')} &nbsp;·&nbsp; Auto-refreshes every 60 seconds</div>", unsafe_allow_html=True)

            # Intraday candlestick
            fig_id = go.Figure()
            fig_id.add_trace(go.Candlestick(
                x=intraday.index,
                open=intraday["Open"], high=intraday["High"],
                low=intraday["Low"],   close=intraday["Close"],
                name="Price",
                increasing_line_color="#16a34a",
                decreasing_line_color="#dc2626"
            ))

            # VWAP line
            intraday["VWAP"] = (intraday["Close"] * intraday["Volume"]).cumsum() / intraday["Volume"].cumsum()
            fig_id.add_trace(go.Scatter(
                x=intraday.index, y=intraday["VWAP"],
                name="VWAP", line=dict(color="#f59e0b", width=1.5, dash="dot")
            ))

            fig_id.update_layout(
                template="plotly_white", height=420,
                xaxis_rangeslider_visible=False,
                title=dict(text=f"{ticker} — Intraday ({interval} candles)", font=dict(color="#374151", size=14, family="Manrope"), x=0),
                margin=dict(l=0,r=0,t=44,b=0),
                paper_bgcolor="#ffffff",
                plot_bgcolor="#fafafa",
                xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10)),
                yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10)),
                legend=dict(bgcolor="rgba(255,255,255,0.9)", bordercolor="#e8eaed", borderwidth=1, font=dict(color="#374151", size=11)),
                font=dict(family="Inter", color="#374151"),
            )
            st.plotly_chart(fig_id, use_container_width=True)

            # Volume bar chart
            vol_colors = ["#16a34a" if c >= o else "#dc2626"
                          for c, o in zip(intraday["Close"], intraday["Open"])]
            fig_vol = go.Figure(go.Bar(
                x=intraday.index, y=intraday["Volume"],
                marker_color=vol_colors, name="Volume"
            ))
            fig_vol.update_layout(
                template="plotly_white", height=140,
                margin=dict(l=0,r=0,t=5,b=0),
                paper_bgcolor="#ffffff",
                plot_bgcolor="#fafafa",
                xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10)),
                yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10), title="Volume", title_font=dict(color="#9ca3af", size=11)),
                font=dict(family="Inter", color="#374151"),
            )
            st.plotly_chart(fig_vol, use_container_width=True)

            # Price table
            with st.expander("📄 Raw Intraday Data Table"):
                display_df = intraday[["Open","High","Low","Close","Volume"]].copy()
                display_df.index = display_df.index.strftime("%H:%M:%S")
                display_df = display_df.round(2)
                st.dataframe(display_df[::-1], use_container_width=True)

            st.info("💡 Data refreshes every 60 seconds automatically. Press **R** or re-run to force refresh.")

    with tab1:
        close = hist["Close"]
        sma20  = close.rolling(20).mean()
        sma50  = close.rolling(50).mean()
        sma200 = close.rolling(200).mean()

        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=hist.index, open=hist["Open"], high=hist["High"],
            low=hist["Low"], close=hist["Close"], name="Price"
        ))
        fig.add_trace(go.Scatter(x=hist.index, y=sma20,  name="SMA 20",  line=dict(color="#0ea5e9", width=1.2)))
        fig.add_trace(go.Scatter(x=hist.index, y=sma50,  name="SMA 50",  line=dict(color="#f59e0b", width=1.2)))
        fig.add_trace(go.Scatter(x=hist.index, y=sma200, name="SMA 200", line=dict(color="#8b5cf6", width=1.2)))
        fig.update_layout(
            template="plotly_white", height=460,
            xaxis_rangeslider_visible=False,
            margin=dict(l=0,r=0,t=20,b=0),
            paper_bgcolor="#ffffff",
            plot_bgcolor="#fafafa",
            xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", showgrid=True, tickfont=dict(color="#6b7280", size=11)),
            yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", showgrid=True, tickfont=dict(color="#6b7280", size=11)),
            font=dict(family="Inter", color="#374151"),
            legend=dict(bgcolor="rgba(255,255,255,0.9)", bordercolor="#e8eaed", borderwidth=1, font=dict(color="#374151", size=12)),
        )
        st.plotly_chart(fig, use_container_width=True)

        # Volume
        vol_fig = go.Figure(go.Bar(x=hist.index, y=hist["Volume"], name="Volume",
                                    marker_color=["#16a34a" if c >= o else "#dc2626"
                                                  for c, o in zip(hist["Close"], hist["Open"])]))
        vol_fig.update_layout(
            template="plotly_white", height=130,
            margin=dict(l=0,r=0,t=5,b=0),
            paper_bgcolor="#ffffff",
            plot_bgcolor="#fafafa",
            xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10)),
            yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=10), title="Volume", title_font=dict(color="#9ca3af", size=11)),
            font=dict(family="Inter", color="#374151"),
        )
        st.plotly_chart(vol_fig, use_container_width=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<div class='section-title'>Technical Indicators</div>", unsafe_allow_html=True)
            tech_df = pd.DataFrame({
                "Indicator": list(tech_scores.keys()),
                "Score": list(tech_scores.values())
            })
            fig_t = px.bar(tech_df, x="Score", y="Indicator", orientation="h",
                           color="Score", color_continuous_scale=["#dc2626","#f59e0b","#16a34a"],
                           range_color=[0,100], template="plotly_white")
            fig_t.update_layout(
                height=300, margin=dict(l=0,r=0,t=5,b=0), coloraxis_showscale=False,
                paper_bgcolor="#ffffff", plot_bgcolor="#fafafa",
                xaxis=dict(gridcolor="#f0f0f0", tickfont=dict(color="#6b7280", size=11), range=[0,100]),
                yaxis=dict(tickfont=dict(color="#374151", size=12)),
                font=dict(family="Inter", color="#374151"),
            )
            st.plotly_chart(fig_t, use_container_width=True)

        with c2:
            st.markdown("<div class='section-title'>Fundamental Factors</div>", unsafe_allow_html=True)
            fund_df = pd.DataFrame({
                "Factor": list(fund_scores.keys()),
                "Score": list(fund_scores.values())
            })
            fig_f = px.bar(fund_df, x="Score", y="Factor", orientation="h",
                           color="Score", color_continuous_scale=["#dc2626","#f59e0b","#16a34a"],
                           range_color=[0,100], template="plotly_white")
            fig_f.update_layout(
                height=300, margin=dict(l=0,r=0,t=5,b=0), coloraxis_showscale=False,
                paper_bgcolor="#ffffff", plot_bgcolor="#fafafa",
                xaxis=dict(gridcolor="#f0f0f0", tickfont=dict(color="#6b7280", size=11), range=[0,100]),
                yaxis=dict(tickfont=dict(color="#374151", size=12)),
                font=dict(family="Inter", color="#374151"),
            )
            st.plotly_chart(fig_f, use_container_width=True)

        # Radar chart
        all_labels = list(tech_scores.keys()) + list(fund_scores.keys())
        all_values = list(tech_scores.values()) + list(fund_scores.values())
        fig_r = go.Figure(go.Scatterpolar(
            r=all_values + [all_values[0]],
            theta=all_labels + [all_labels[0]],
            fill="toself", fillcolor="rgba(14,165,233,0.12)",
            line=dict(color="#0ea5e9", width=2)
        ))
        fig_r.update_layout(
            polar=dict(
                bgcolor="#fafafa",
                radialaxis=dict(visible=True, range=[0,100], gridcolor="#e8eaed", tickfont=dict(color="#9ca3af", size=10), tickcolor="#e8eaed"),
                angularaxis=dict(tickfont=dict(color="#374151", size=12), gridcolor="#e8eaed", linecolor="#e8eaed"),
            ),
            template="plotly_white", height=380,
            margin=dict(l=40,r=40,t=20,b=20),
            paper_bgcolor="#ffffff",
            font=dict(family="Inter", color="#374151"),
        )
        st.plotly_chart(fig_r, use_container_width=True)

    with tab3:
        def fmt(val, suffix="", multiplier=1, decimals=2):
            if val is None: return "N/A"
            return f"{round(val*multiplier, decimals)}{suffix}"

        metrics = {
            "Market Cap":    fmt(info.get("marketCap"), suffix=" Cr", multiplier=1/1e7),
            "P/E Ratio":     fmt(info.get("trailingPE")),
            "P/B Ratio":     fmt(info.get("priceToBook")),
            "EPS (TTM)":     fmt(info.get("trailingEps")),
            "ROE":           fmt(info.get("returnOnEquity"), suffix="%", multiplier=100),
            "ROA":           fmt(info.get("returnOnAssets"), suffix="%", multiplier=100),
            "Debt/Equity":   fmt(info.get("debtToEquity")),
            "Current Ratio": fmt(info.get("currentRatio")),
            "Revenue Growth":fmt(info.get("revenueGrowth"), suffix="%", multiplier=100),
            "Earnings Growth":fmt(info.get("earningsGrowth"), suffix="%", multiplier=100),
            "Profit Margin": fmt(info.get("profitMargins"), suffix="%", multiplier=100),
            "Dividend Yield":fmt(info.get("dividendYield"), suffix="%", multiplier=100),
            "52W High":      fmt(info.get("fiftyTwoWeekHigh"), suffix=""),
            "52W Low":       fmt(info.get("fiftyTwoWeekLow"), suffix=""),
            "Beta":          fmt(info.get("beta")),
        }
        mdf = pd.DataFrame(metrics.items(), columns=["Metric","Value"])
        col_a, col_b = st.columns(2)
        half = len(mdf) // 2
        with col_a:
            rows_html = "".join([
                f"<div class='fn-row'><span class='fn-metric-label'>{r['Metric']}</span><span class='fn-metric-value'>{r['Value']}</span></div>"
                for _, r in mdf.iloc[:half].iterrows()
            ])
            st.markdown(f"<div class='fn-card' style='padding:4px 20px;'>{rows_html}</div>", unsafe_allow_html=True)
        with col_b:
            rows_html = "".join([
                f"<div class='fn-row'><span class='fn-metric-label'>{r['Metric']}</span><span class='fn-metric-value'>{r['Value']}</span></div>"
                for _, r in mdf.iloc[half:].iterrows()
            ])
            st.markdown(f"<div class='fn-card' style='padding:4px 20px;'>{rows_html}</div>", unsafe_allow_html=True)

        # Business Summary
        summary = info.get("longBusinessSummary", "")
        if summary:
            with st.expander("📄 Business Summary"):
                st.write(summary)

    with tab4:
        st.markdown("<div class='section-title'>Advanced Backtest — 4 Strategies vs Buy &amp; Hold</div>", unsafe_allow_html=True)
        st.caption("Each strategy dynamically enters/exits based on signals. Includes Sharpe Ratio & Max Drawdown.")

        bt_df, bt_stats = backtest_all_strategies(hist)

        # Stats Table
        stats_df = pd.DataFrame(bt_stats).T.reset_index().rename(columns={"index":"Strategy"})

        def highlight_best(col):
            styles = [""] * len(col)
            if col.name in ["Return %", "Sharpe"]:
                best = col.max()
                styles = ["color:#16a34a;font-weight:bold" if v == best else "" for v in col]
            elif col.name == "Max DD %":
                best = col.max()
                styles = ["color:#16a34a;font-weight:bold" if v == best else "" for v in col]
            return styles

        st.dataframe(stats_df.style.apply(highlight_best, axis=0), use_container_width=True, hide_index=True)

        # Cumulative Return Chart
        colors = {
            "Buy & Hold":             "#94a3b8",
            "RSI Mean Reversion":     "#16a34a",
            "MACD + SMA Trend":       "#0ea5e9",
            "Stop Loss / Target":     "#f59e0b",
            "Golden Cross SMA50/200": "#8b5cf6",
        }
        fig_bt = go.Figure()
        for col in bt_df.columns:
            dash  = "dash" if col == "Buy & Hold" else "solid"
            width = 1.5   if col == "Buy & Hold" else 2.2
            fig_bt.add_trace(go.Scatter(
                x=bt_df.index, y=bt_df[col], name=col,
                line=dict(color=colors.get(col, "#fff"), width=width, dash=dash)
            ))
        fig_bt.update_layout(
            template="plotly_white", height=420,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#fafafa",
            xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11)),
            yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title="Cumulative Return", title_font=dict(color="#9ca3af", size=11)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, bgcolor="rgba(255,255,255,0.95)", bordercolor="#e8eaed", borderwidth=1, font=dict(color="#374151", size=11)),
            margin=dict(l=0,r=0,t=50,b=0),
            font=dict(family="Inter", color="#374151"),
        )
        st.plotly_chart(fig_bt, use_container_width=True)

        # Best Strategy Callout
        best_strat = max(
            [s for s in bt_stats if s != "Buy & Hold"],
            key=lambda s: bt_stats[s]["Return %"]
        )
        best_ret = bt_stats[best_strat]["Return %"]
        bh_ret   = bt_stats["Buy & Hold"]["Return %"]
        alpha    = round(best_ret - bh_ret, 1)
        alpha_color = "#16a34a" if alpha > 0 else "#dc2626"

        st.markdown(f"""
        <div class='fn-card' style='display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;'>
            <div>
                <div style='font-size:11px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:4px;'>Best Performing Strategy</div>
                <div style='font-family:Manrope,sans-serif;font-weight:700;font-size:15px;color:#1a1a2e;'>{best_strat}</div>
            </div>
            <div style='display:flex;gap:24px;flex-wrap:wrap;'>
                <div style='text-align:center;'>
                    <div style='font-size:11px;color:#9ca3af;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:3px;'>Return</div>
                    <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.4rem;color:{alpha_color};'>{best_ret}%</div>
                </div>
                <div style='text-align:center;'>
                    <div style='font-size:11px;color:#9ca3af;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:3px;'>Buy & Hold</div>
                    <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.4rem;color:#4b5563;'>{bh_ret}%</div>
                </div>
                <div style='text-align:center;'>
                    <div style='font-size:11px;color:#9ca3af;text-transform:uppercase;letter-spacing:0.05em;margin-bottom:3px;'>Alpha</div>
                    <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.4rem;color:{alpha_color};'>{'+' if alpha>0 else ''}{alpha}%</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("📖 How Each Strategy Works"):
            st.markdown("""
| Strategy | Entry Signal | Exit Signal | Best For |
|---|---|---|---|
| **RSI Mean Reversion** | RSI < 35 (oversold) | RSI > 65 (overbought) | Sideways/range-bound markets |
| **MACD + SMA Trend** | MACD positive AND price > SMA50 | Either signal flips | Trending markets |
| **Stop Loss / Target** | RSI < 40 (dip entry) | -8% stop loss OR +20% target hit | Capital protection |
| **Golden Cross SMA50/200** | SMA50 crosses above SMA200 | SMA50 drops below SMA200 | Long-term bull markets |
| **Buy & Hold** | Buy on day 1 | Never exit | Passive benchmark |
            """)


    # ── Tab 5: Peer Comparison ────────────────────────────────────────────────
    with tab5:
        st.markdown("<div class='section-title'>🏢 &nbsp;Peer Comparison</div>", unsafe_allow_html=True)
        sector_key = info.get("sector", "Technology")
        auto_peers = SECTOR_PEERS.get(sector_key, SECTOR_PEERS["Technology"])
        # Make sure current ticker is in the peer list
        if ticker not in auto_peers:
            auto_peers = [ticker] + [p for p in auto_peers if p != ticker][:4]

        st.caption(f"Auto-detected sector: **{sector_key}** · Comparing {len(auto_peers)} peers")

        with st.spinner("Fetching peer data..."):
            peer_df = fetch_peer_data(auto_peers)

        if peer_df.empty:
            st.warning("Could not fetch peer data.")
        else:
            # Highlight current stock row
            def highlight_current(row):
                if row["Ticker"] == ticker.replace(".NS",""):
                    return ["background-color:#f0f9ff;font-weight:600;border-left:3px solid #0ea5e9"] * len(row)
                return [""] * len(row)

            def color_metric(val):
                if not isinstance(val, (int, float)): return ""
                return "color:#16a34a;font-weight:600"

            st.dataframe(
                peer_df.style
                    .apply(highlight_current, axis=1)
                    .format({"Price":"₹{:,.2f}","Mkt Cap Cr":"₹{:,.0f}","P/E":"{:.1f}x",
                             "P/B":"{:.2f}x","ROE %":"{:.1f}%","Rev Growth %":"{:.1f}%",
                             "Profit Margin %":"{:.1f}%","Debt/Eq":"{:.1f}","Div Yield %":"{:.2f}%"},
                            na_rep="—"),
                use_container_width=True, hide_index=True
            )

            st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

            # Visual comparison charts
            st.markdown("<div class='section-title'>Visual Comparison</div>", unsafe_allow_html=True)
            metric_choice = st.selectbox("Compare metric", ["P/E","ROE %","Rev Growth %","Profit Margin %","Debt/Eq"], key="peer_metric")

            chart_df = peer_df[["Ticker", metric_choice]].dropna()
            if not chart_df.empty:
                colors = ["#0ea5e9" if t == ticker.replace(".NS","") else "#e2e8f0" for t in chart_df["Ticker"]]
                fig_peer = go.Figure(go.Bar(
                    x=chart_df["Ticker"], y=chart_df[metric_choice],
                    marker_color=colors,
                    text=chart_df[metric_choice].round(1),
                    textposition="outside"
                ))
                fig_peer.update_layout(
                    template="plotly_white", height=320,
                    margin=dict(l=0,r=0,t=36,b=0),
                    paper_bgcolor="#ffffff",
                    plot_bgcolor="#fafafa",
                    xaxis=dict(tickfont=dict(color="#374151", size=12, family="Inter"), linecolor="#e8eaed"),
                    yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11)),
                    font=dict(family="Inter", color="#374151"),
                    showlegend=False,
                )
                fig_peer.update_traces(textfont=dict(color="#374151", size=11))
                fig_peer.add_annotation(
                    text=f"↑ {ticker.replace('.NS','')} highlighted in blue",
                    xref="paper", yref="paper", x=0, y=1.1,
                    showarrow=False, font=dict(size=11, color="#9ca3af", family="Inter")
                )
                st.plotly_chart(fig_peer, use_container_width=True)

            # Radar multi-stock
            st.markdown("<div class='section-title'>Multi-Factor Radar</div>", unsafe_allow_html=True)
            radar_metrics = ["P/E","ROE %","Rev Growth %","Profit Margin %"]
            fig_radar = go.Figure()
            palette = ["#0ea5e9","#16a34a","#f59e0b","#8b5cf6","#ec4899"]
            for idx, (_, row) in enumerate(peer_df.iterrows()):
                vals = []
                for m in radar_metrics:
                    v = row.get(m, 0)
                    vals.append(float(v) if v and not pd.isna(v) else 0)
                vals_norm = [min(max(v/max(abs(v)+0.001, 50)*100, 0), 100) for v in vals]
                fig_radar.add_trace(go.Scatterpolar(
                    r=vals_norm + [vals_norm[0]],
                    theta=radar_metrics + [radar_metrics[0]],
                    name=row["Ticker"],
                    line=dict(color=palette[idx % len(palette)], width=2),
                    fill="toself",
                    fillcolor=palette[idx % len(palette)].replace("#","rgba(") + ",0.05)" if False else "rgba(0,0,0,0)"
                ))
            fig_radar.update_layout(
                polar=dict(
                    bgcolor="#fafafa",
                    radialaxis=dict(visible=True, range=[0,100], gridcolor="#e8eaed", tickfont=dict(color="#9ca3af", size=10)),
                    angularaxis=dict(gridcolor="#e8eaed", tickfont=dict(color="#374151", size=12, family="Inter"), linecolor="#e8eaed"),
                ),
                template="plotly_white", height=400,
                paper_bgcolor="#ffffff",
                margin=dict(l=40,r=40,t=20,b=50),
                legend=dict(orientation="h", yanchor="bottom", y=-0.18, font=dict(color="#374151", size=12, family="Inter"), bgcolor="rgba(255,255,255,0.9)", bordercolor="#e8eaed", borderwidth=1),
                font=dict(family="Inter", color="#374151"),
            )
            st.plotly_chart(fig_radar, use_container_width=True)

    # ── Tab 6: DCF Valuation ──────────────────────────────────────────────────
    with tab6:
        st.markdown("<div class='section-title'>📐 &nbsp;DCF Intrinsic Value Calculator</div>", unsafe_allow_html=True)
        st.caption("Discounted Cash Flow model using Free Cash Flow per share. Adjust assumptions to see fair value.")

        current_price = info.get("currentPrice", info.get("regularMarketPrice", 0))
        rev_growth_default = min(max(round(info.get("revenueGrowth", 0.12)*100, 0), 5), 35) if info.get("revenueGrowth") else 12

        col_l, col_r = st.columns([1, 1])
        with col_l:
            st.markdown("<div class='fn-card'>", unsafe_allow_html=True)
            st.markdown("**📥 Assumptions**")
            growth_rate    = st.slider("Revenue / FCF Growth Rate (Yr 1–10) %", 1, 40, int(rev_growth_default), 1) / 100
            terminal_growth= st.slider("Terminal Growth Rate %", 1, 8, 4, 1) / 100
            discount_rate  = st.slider("Discount Rate (WACC) %", 8, 20, 12, 1) / 100
            years          = st.slider("Projection Years", 5, 15, 10, 1)
            st.markdown("</div>", unsafe_allow_html=True)

        intrinsic, margin_of_safety, pv_flows = dcf_valuation(
            info, growth_rate, terminal_growth, discount_rate, years
        )

        with col_r:
            if intrinsic:
                if margin_of_safety > 20:
                    verdict = "Undervalued 🟢"; v_color="#16a34a"; v_bg="#f0fdf4"; v_bd="#bbf7d0"
                elif margin_of_safety < -20:
                    verdict = "Overvalued 🔴";  v_color="#dc2626"; v_bg="#fef2f2"; v_bd="#fecaca"
                else:
                    verdict = "Fairly Valued 🟡"; v_color="#d97706"; v_bg="#fffbeb"; v_bd="#fde68a"

                upside_str = f"+{margin_of_safety:.1f}%" if margin_of_safety > 0 else f"{margin_of_safety:.1f}%"

                st.markdown(f"""
                <div style='background:{v_bg};border:1px solid {v_bd};border-radius:14px;padding:24px;text-align:center;'>
                    <div style='font-size:11px;font-weight:600;color:#9ca3af;text-transform:uppercase;letter-spacing:0.07em;margin-bottom:10px;'>DCF Intrinsic Value</div>
                    <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:2.6rem;color:{v_color};line-height:1;margin-bottom:6px;'>₹{intrinsic:,.0f}</div>
                    <div style='font-size:13px;color:#6b7280;margin-bottom:16px;'>Current Market Price: ₹{current_price:,.2f}</div>
                    <div style='font-size:22px;font-weight:700;color:{v_color};margin-bottom:6px;'>{upside_str} vs CMP</div>
                    <div style='font-size:13px;font-weight:600;color:{v_color};'>{verdict}</div>
                </div>
                """, unsafe_allow_html=True)

                st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

                # Key metrics used
                eps = info.get("trailingEps", "N/A")
                fcf = info.get("freeCashflow", None)
                shares = info.get("sharesOutstanding", None)
                fcf_ps = round(fcf/shares, 2) if fcf and shares else "N/A"
                st.markdown(f"""
                <div class='fn-card' style='display:flex;gap:20px;flex-wrap:wrap;'>
                    <div><div style='font-size:11px;color:#9ca3af;'>EPS (TTM)</div><div style='font-weight:700;color:#1a1a2e;'>₹{eps}</div></div>
                    <div><div style='font-size:11px;color:#9ca3af;'>FCF/Share</div><div style='font-weight:700;color:#1a1a2e;'>₹{fcf_ps}</div></div>
                    <div><div style='font-size:11px;color:#9ca3af;'>WACC</div><div style='font-weight:700;color:#1a1a2e;'>{discount_rate*100:.0f}%</div></div>
                    <div><div style='font-size:11px;color:#9ca3af;'>Terminal Growth</div><div style='font-weight:700;color:#1a1a2e;'>{terminal_growth*100:.0f}%</div></div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning("Insufficient data for DCF. EPS or share count missing.")

        # PV cash flow waterfall chart
        if intrinsic and pv_flows:
            st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>Present Value of Cash Flows by Year</div>", unsafe_allow_html=True)
            fig_dcf = go.Figure(go.Bar(
                x=[f"Yr {i+1}" for i in range(len(pv_flows))],
                y=pv_flows,
                marker_color=["#0ea5e9"]*len(pv_flows),
                text=[f"₹{v:.1f}" for v in pv_flows],
                textposition="outside"
            ))
            fig_dcf.update_layout(
                template="plotly_white", height=300,
                paper_bgcolor="#ffffff",
                plot_bgcolor="#fafafa",
                margin=dict(l=0,r=0,t=30,b=0),
                xaxis=dict(tickfont=dict(color="#374151", size=12, family="Inter"), linecolor="#e8eaed"),
                yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title="PV (₹)", title_font=dict(color="#9ca3af", size=11)),
                font=dict(family="Inter", color="#374151"),
            )
            fig_dcf.update_traces(textfont=dict(color="#374151", size=11))
            st.plotly_chart(fig_dcf, use_container_width=True)

        with st.expander("📖 How DCF Works"):
            st.markdown("""
**Discounted Cash Flow (DCF)** estimates what a stock is *actually worth* based on future earnings.

1. **Project FCF** — Estimate free cash flow per share growing at your chosen rate for 10 years
2. **Discount back** — Each year's cash flow is worth less today (time value of money = WACC)
3. **Terminal Value** — The business continues beyond year 10 at a slower terminal growth rate
4. **Sum it all** — Intrinsic Value = PV of all cash flows + PV of terminal value

**Margin of Safety > 20%** → Stock is undervalued (good buy opportunity)
**Margin of Safety < -20%** → Stock is overvalued (priced for perfection)
            """)

    # ── Tab 7: News & Sentiment ───────────────────────────────────────────────
    with tab7:
        st.markdown("<div class='section-title'>📰 &nbsp;News & Sentiment Analyzer</div>", unsafe_allow_html=True)

        with st.spinner("Fetching latest news..."):
            news_items = fetch_news_sentiment(ticker, name)

        if not news_items:
            st.info("No recent news found for this ticker.")
        else:
            # Overall sentiment score
            sentiments = [score_headline(n.get("title",""))[0] for n in news_items]
            pos_count  = sentiments.count("Positive")
            neg_count  = sentiments.count("Negative")
            neu_count  = sentiments.count("Neutral")
            total_news = len(sentiments)
            overall    = "Positive" if pos_count > neg_count else "Negative" if neg_count > pos_count else "Neutral"
            ov_color   = "#16a34a" if overall=="Positive" else "#dc2626" if overall=="Negative" else "#d97706"
            ov_bg      = "#f0fdf4" if overall=="Positive" else "#fef2f2" if overall=="Negative" else "#fffbeb"

            s1, s2, s3, s4 = st.columns(4)
            s1.metric("Overall Sentiment", overall)
            s2.metric("🟢 Positive",  f"{pos_count} / {total_news}")
            s3.metric("🔴 Negative",  f"{neg_count} / {total_news}")
            s4.metric("🟡 Neutral",   f"{neu_count} / {total_news}")

            # Sentiment donut
            fig_sent = go.Figure(go.Pie(
                labels=["Positive","Negative","Neutral"],
                values=[pos_count, neg_count, neu_count],
                hole=0.65,
                marker_colors=["#16a34a","#dc2626","#f59e0b"],
                textinfo="percent+label"
            ))
            fig_sent.add_annotation(text=f"<b>{overall}</b>", x=0.5, y=0.5,
                                     font=dict(size=14, color=ov_color), showarrow=False)
            fig_sent.update_layout(
                template="plotly_white", height=280,
                paper_bgcolor="#ffffff",
                margin=dict(l=0,r=0,t=10,b=0),
                showlegend=False,
                font=dict(family="Inter", color="#374151", size=12),
            )

            c1, c2 = st.columns([1,2])
            with c1: st.plotly_chart(fig_sent, use_container_width=True)
            with c2:
                st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
                st.markdown("<div class='section-title'>Sentiment Breakdown</div>", unsafe_allow_html=True)
                for label, count, color in [("Positive",pos_count,"#16a34a"),("Negative",neg_count,"#dc2626"),("Neutral",neu_count,"#f59e0b")]:
                    pct = int(count/total_news*100) if total_news else 0
                    st.markdown(f"""
                    <div style='margin-bottom:10px;'>
                        <div style='display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;'>
                            <span style='color:#6b7280;font-weight:500;'>{label}</span>
                            <span style='color:{color};font-weight:600;'>{count} articles ({pct}%)</span>
                        </div>
                        <div style='background:#f1f3f4;border-radius:4px;height:6px;'>
                            <div style='background:{color};width:{pct}%;height:6px;border-radius:4px;'></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>Latest Headlines</div>", unsafe_allow_html=True)

            for item in news_items:
                title     = item.get("title", "")
                link      = item.get("link", "#")
                pub_time  = item.get("providerPublishTime", 0)
                publisher = item.get("publisher", "")
                sentiment, strength, s_color, s_bg, s_bd = score_headline(title)
                try:
                    pub_dt = datetime.fromtimestamp(pub_time).strftime("%d %b %Y, %I:%M %p") if pub_time else ""
                except: pub_dt = ""

                st.markdown(f"""
                <div class='fn-card' style='margin-bottom:10px;padding:14px 18px;'>
                    <div style='display:flex;justify-content:space-between;align-items:flex-start;gap:12px;'>
                        <div style='flex:1;'>
                            <a href='{link}' target='_blank' style='font-size:13px;font-weight:600;color:#1a1a2e;text-decoration:none;line-height:1.5;'>{title}</a>
                            <div style='margin-top:6px;font-size:11px;color:#9ca3af;'>{publisher} &nbsp;·&nbsp; {pub_dt}</div>
                        </div>
                        <div style='flex-shrink:0;'>
                            <span style='background:{s_bg};border:1px solid {s_bd};color:{s_color};padding:3px 10px;border-radius:20px;font-size:11px;font-weight:600;'>{sentiment}</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Tab 8: AI Summary ─────────────────────────────────────────────────────
    with tab8:
        st.markdown("<div class='section-title'>🤖 &nbsp;AI Analyst Summary</div>", unsafe_allow_html=True)
        st.caption("Powered by Claude · Generates a professional equity research note based on all available data.")

        # Quick stats row before generating
        q1, q2, q3, q4, q5 = st.columns(5)
        q1.metric("Composite Score", f"{total_score}/100")
        q2.metric("Signal", score_label(total_score).split(" ",1)[-1])
        q3.metric("P/E", f"{info.get('trailingPE','—'):.1f}x" if info.get('trailingPE') else "—")
        q4.metric("ROE", f"{info.get('returnOnEquity',0)*100:.1f}%" if info.get('returnOnEquity') else "—")
        q5.metric("Rev Growth", f"{info.get('revenueGrowth',0)*100:.1f}%" if info.get('revenueGrowth') else "—")

        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        if st.button("🤖 Generate AI Analyst Note", use_container_width=False):
            with st.spinner("Claude is writing your analyst note..."):
                news_for_ai = fetch_news_sentiment(ticker, info.get("longName", ticker))
                summary     = get_ai_summary(ticker, info, tech_scores, fund_scores, total_score, news_for_ai)

            sig      = score_label(total_score)
            sig_cls  = "chip-buy" if "Buy" in sig else "chip-sell" if "Sell" in sig else "chip-hold"
            sc_hex   = {"green":"#16a34a","yellow":"#d97706","red":"#dc2626"}.get(score_color(total_score),"#6b7280")

            st.markdown(f"""
            <div class='fn-card' style='border-left: 4px solid {sc_hex};'>
                <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;flex-wrap:wrap;gap:8px;'>
                    <div>
                        <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:15px;color:#1a1a2e;'>{info.get("longName", ticker)}</div>
                        <div style='font-size:11px;color:#9ca3af;'>{info.get("sector","N/A")} · AI Research Note · {datetime.now().strftime("%d %b %Y")}</div>
                    </div>
                    <div style='display:flex;align-items:center;gap:10px;'>
                        <span style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.5rem;color:{sc_hex};'>{total_score}</span>
                        <span class='chip {sig_cls}'>{sig}</span>
                    </div>
                </div>
                <div style='font-size:14px;color:#374151;line-height:1.8;white-space:pre-wrap;'>{summary}</div>
                <div style='margin-top:14px;padding-top:12px;border-top:1px solid #e8eaed;font-size:11px;color:#9ca3af;'>
                    ⚠️ AI-generated research note. For informational purposes only. Not financial advice.
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='background:#f8f9fa;border:1px dashed #d1d5db;border-radius:12px;padding:40px;text-align:center;'>
                <div style='font-size:32px;margin-bottom:12px;'>🤖</div>
                <div style='font-family:Manrope,sans-serif;font-weight:700;font-size:15px;color:#374151;margin-bottom:6px;'>Generate AI Analyst Note</div>
                <div style='font-size:13px;color:#9ca3af;max-width:360px;margin:0 auto;'>
                    Click the button above to get a professional equity research summary for <b>{info.get("shortName", ticker)}</b> powered by Claude AI.
                </div>
            </div>
            """, unsafe_allow_html=True)


# ─── SCREENER MODE ────────────────────────────────────────────────────────────
else:
    if not selected_stocks:
        st.warning("Select at least one stock from the sidebar.")
        st.stop()

    st.markdown(f"""
    <div class='section-title'>Screening {len(selected_stocks)} Nifty Stocks</div>
    """, unsafe_allow_html=True)
    results = []
    prog = st.progress(0)
    for i, t in enumerate(selected_stocks):
        hist, info = fetch_stock_data(t, "1y")
        prog.progress((i+1)/len(selected_stocks))
        if hist is None or hist.empty:
            continue
        tech = compute_technical_score(hist)
        fund = compute_fundamental_score(info)
        total = composite_score(tech, fund)
        price = hist["Close"].iloc[-1]
        prev  = hist["Close"].iloc[-2]
        chg   = ((price-prev)/prev)*100
        results.append({
            "Ticker":        t.replace(".NS",""),
            "Name":          info.get("shortName", t),
            "Price (₹)":     round(price,2),
            "Day Chg %":     round(chg,2),
            "Tech Score":    round(np.mean(list(tech.values())),1),
            "Fund Score":    round(np.mean(list(fund.values())),1),
            "Total Score":   total,
            "Signal":        score_label(total),
            "Sector":        info.get("sector","N/A"),
            "P/E":           round(info.get("trailingPE",0),1) if info.get("trailingPE") else "N/A",
            "ROE %":         round(info.get("returnOnEquity",0)*100,1) if info.get("returnOnEquity") else "N/A",
        })

    prog.empty()

    if not results:
        st.error("No data fetched.")
        st.stop()

    df = pd.DataFrame(results).sort_values("Total Score", ascending=False)

    # ── Top picks ────────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>🏆 &nbsp;Top Picks</div>", unsafe_allow_html=True)
    top3 = df.head(3)
    rank_class = ["rank1","rank2","rank3"]
    cols = st.columns(3)
    for i, (_, row) in enumerate(top3.iterrows()):
        with cols[i]:
            sc  = score_color(row["Total Score"])
            hex_c = {"green":"#16a34a","yellow":"#d97706","red":"#dc2626"}.get(sc,"#94a3b8")
            sig = row["Signal"]
            chip_cls = "chip-buy" if "Buy" in sig else "chip-sell" if "Sell" in sig else "chip-hold"
            st.markdown(f"""
            <div class='top-card {rank_class[i]}'>
                <div style='font-size:11px;font-weight:600;color:#9ca3af;letter-spacing:0.05em;margin-bottom:6px;text-transform:uppercase;'>{row["Sector"]}</div>
                <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:1.25rem;color:#1a1a2e;margin-bottom:2px;'>{row["Ticker"]}</div>
                <div style='font-size:11px;color:#9ca3af;margin-bottom:14px;'>{row["Name"][:22]}</div>
                <div style='font-family:Manrope,sans-serif;font-weight:800;font-size:2.6rem;color:{hex_c};line-height:1;margin-bottom:10px;'>{row["Total Score"]}</div>
                <div class='chip {chip_cls}'>{sig}</div>
                <div style='margin-top:12px;font-size:12px;color:#9ca3af;'>
                    ₹{row["Price (₹)"]:.0f} &nbsp;·&nbsp; <span style='color:{"#16a34a" if row["Day Chg %"]>=0 else "#dc2626"};font-weight:600;'>{row["Day Chg %"]:+.1f}%</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    # ── Full table ────────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>📊 Full Ranking</div>", unsafe_allow_html=True)

    def color_score(val):
        if isinstance(val, (int, float)):
            if val >= 70: return "color:#16a34a; font-weight:700"
            elif val >= 45: return "color:#d97706; font-weight:600"
            else: return "color:#dc2626; font-weight:600"
        return ""

    styled = df.style.applymap(color_score, subset=["Total Score","Tech Score","Fund Score"])
    st.dataframe(styled, use_container_width=True, hide_index=True)

    # ── Bubble chart: PE vs ROE, size=Score ───────────────────────────────────
    plot_df = df[df["P/E"] != "N/A"].copy()
    plot_df["P/E"] = pd.to_numeric(plot_df["P/E"], errors="coerce")
    plot_df["ROE %"] = pd.to_numeric(plot_df["ROE %"], errors="coerce")
    plot_df = plot_df.dropna(subset=["P/E","ROE %"])

    if not plot_df.empty:
        st.markdown("<div class='section-title'>🫧 Fundamental Scatter: P/E vs ROE</div>", unsafe_allow_html=True)
        fig_b = px.scatter(
            plot_df, x="P/E", y="ROE %",
            size="Total Score", color="Total Score",
            text="Ticker", hover_name="Name",
            color_continuous_scale=["#dc2626","#f59e0b","#16a34a"],
            range_color=[0,100], template="plotly_white", height=400
        )
        fig_b.update_traces(textposition="top center", textfont=dict(color="#374151", size=11, family="Inter"))
        fig_b.update_layout(
            margin=dict(l=0,r=0,t=20,b=0),
            paper_bgcolor="#ffffff",
            plot_bgcolor="#fafafa",
            xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title_font=dict(color="#6b7280")),
            yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title_font=dict(color="#6b7280")),
            font=dict(family="Inter", color="#374151"),
            coloraxis_colorbar=dict(tickfont=dict(color="#374151"), title=dict(font=dict(color="#6b7280"))),
        )
        st.plotly_chart(fig_b, use_container_width=True)

    # ── Score distribution ────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>📈 Score Distribution</div>", unsafe_allow_html=True)
    fig_hist = px.histogram(df, x="Total Score", nbins=10,
                             color_discrete_sequence=["#0ea5e9"],
                             template="plotly_white", height=280)
    fig_hist.update_layout(
        margin=dict(l=0,r=0,t=20,b=0),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#fafafa",
        xaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title_font=dict(color="#6b7280")),
        yaxis=dict(gridcolor="#f0f0f0", linecolor="#e8eaed", tickfont=dict(color="#6b7280", size=11), title_font=dict(color="#6b7280")),
        font=dict(family="Inter", color="#374151"),
        bargap=0.08,
    )
    st.plotly_chart(fig_hist, use_container_width=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:40px;padding:20px 0;border-top:1px solid #e8eaed;
     display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;'>
    <div style='font-size:12px;color:#9ca3af;'>
        📊 <b style='color:#6b7280;'>StockLens</b> &nbsp;·&nbsp; Built with yfinance, Streamlit, Plotly, ta
    </div>
    <div style='font-size:12px;color:#9ca3af;'>
        For research purposes only. Not financial advice.
    </div>
</div>
""", unsafe_allow_html=True)
