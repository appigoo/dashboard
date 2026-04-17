import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pytz
import numpy as np

st.set_page_config(
    page_title="環球市場監控儀表板",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ─── CSS STYLING ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+HK:wght@300;400;500;700&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --bg: #f5f5f5;
    --card-bg: #ffffff;
    --border: #e0e0e0;
    --text-primary: #333333;
    --text-secondary: #999999;
    --green: #2e9e5a;
    --red: #dd4444;
    --orange: #e67e22;
    --blue-header: #6b9bcf;
    --purple-header: #9b8ec4;
    --font-main: 'Noto Sans HK', 'Inter', sans-serif;
}

html, body, [class*="css"] {
    font-family: var(--font-main) !important;
    background-color: var(--bg) !important;
    color: var(--text-primary) !important;
}

.stApp {
    background-color: var(--bg) !important;
}

/* Hide default streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Main header */
.main-header {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 24px;
    margin-bottom: 16px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.main-title {
    font-family: 'Noto Sans HK', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.3px;
}

.main-subtitle {
    font-size: 12px;
    color: var(--text-secondary);
    margin-top: 2px;
}

.update-time {
    font-size: 12px;
    color: var(--text-secondary);
    text-align: right;
}

/* Section label */
.section-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: var(--text-secondary);
    margin: 20px 0 10px 2px;
}

/* Data table card */
.table-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    overflow: hidden;
    margin-bottom: 16px;
}

.table-header-row {
    display: grid;
    grid-template-columns: 130px 80px 70px 70px 70px 80px 70px 70px;
    background: #f0f0f0;
    border-bottom: 2px solid var(--border);
    padding: 8px 12px;
    gap: 4px;
}

.table-header-cell {
    font-size: 11px;
    font-weight: 600;
    color: var(--text-secondary);
    text-align: right;
}
.table-header-cell:first-child { text-align: left; }

.table-row {
    display: grid;
    grid-template-columns: 130px 80px 70px 70px 70px 80px 70px 70px;
    padding: 7px 12px;
    gap: 4px;
    border-bottom: 1px solid #f0f0f0;
    align-items: center;
    transition: background 0.15s;
}
.table-row:hover { background: #fafafa; }
.table-row:last-child { border-bottom: none; }

.cell-name {
    font-size: 13px;
    font-weight: 500;
    color: var(--text-primary);
}

.cell-price {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-primary);
    text-align: right;
    font-family: 'Inter', monospace;
}

.cell-change {
    font-size: 12px;
    font-weight: 500;
    text-align: right;
    border-radius: 4px;
    padding: 2px 6px;
    font-family: 'Inter', sans-serif;
}
.cell-green { background: #e8f5ee; color: var(--green); }
.cell-red   { background: #fdeaea; color: var(--red); }
.cell-neutral { color: var(--text-secondary); }

/* Sector group title bar */
.group-bar {
    padding: 6px 12px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: #fff;
}
.group-bar-macro { background: #6b9bcf; }
.group-bar-sector { background: #9b8ec4; }
.group-bar-factor { background: #5aaa8e; }

/* Mini stat card */
.stat-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    padding: 16px 18px;
    margin-bottom: 12px;
}
.stat-card-label {
    font-size: 11px;
    color: var(--text-secondary);
    font-weight: 500;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    margin-bottom: 6px;
}
.stat-card-value {
    font-size: 28px;
    font-weight: 700;
    font-family: 'Inter', sans-serif;
    line-height: 1;
}
.stat-card-sub {
    font-size: 12px;
    margin-top: 4px;
    font-family: 'Inter', sans-serif;
}

/* Highlighted box */
.highlight-box {
    background: linear-gradient(135deg, #f0faf5 0%, #e8f5ee 100%);
    border: 1px solid #b8ddc8;
    border-radius: 8px;
    padding: 10px 14px;
    margin: 4px 0;
}
.highlight-box-red {
    background: linear-gradient(135deg, #fff5f5 0%, #fdeaea 100%);
    border-color: #f0b8b8;
}
</style>
""", unsafe_allow_html=True)


# ─── DATA FETCHING ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)  # 5-minute cache
def fetch_market_data():
    """Fetch all market data via yfinance"""
    
    tickers_map = {
        # Macro
        "美元指數": "DX-Y.NYB",
        "2年美債": "^IRX",
        "10年美債": "^TNX",
        "TLT": "TLT",
        "PUT/CALL": None,  # manual
        "垃圾債券利差": None,  # proxy HYG
        # Indices
        "標普500": "^GSPC",
        "納指": "^IXIC",
        "道指": "^DJI",
        "黃金": "GC=F",
        "WTI原油": "CL=F",
        "VIX": "^VIX",
        "IGV": "IGV",
        "羅素2000": "^RUT",
        "比特幣": "BTC-USD",
        # Sectors
        "通訊服務": "XLC",
        "非必需品消費": "XLY",
        "必需品消費": "XLP",
        "能源": "XLE",
        "銀行": "XLF",
        "公共事業": "XLU",
        "REITS": "IYR",
        "科技": "XLK",
        "醫療": "XLV",
        "國防": "ITA",
        "保險板塊": "KIE",
        # Factors
        "芯片": "SOXX",
        "羅素1000價值": "IWD",
        "羅素1000成長": "IWF",
        "前7大科技": "MAGS",
        "標普等權指數": "RSP",
    }
    
    valid_tickers = {k: v for k, v in tickers_map.items() if v}
    symbols = list(valid_tickers.values())
    
    results = {}
    
    try:
        data = yf.download(symbols, period="1y", interval="1d", group_by="ticker", auto_adjust=True, progress=False)
        
        for name, sym in valid_tickers.items():
            try:
                if len(symbols) > 1:
                    df = data[sym].dropna()
                else:
                    df = data.dropna()
                
                if df.empty or len(df) < 2:
                    results[name] = None
                    continue
                
                close = df["Close"]
                latest = float(close.iloc[-1])
                prev   = float(close.iloc[-2])
                
                # 1D
                d1 = (latest - prev) / prev * 100
                
                # 1W
                w1_idx = max(0, len(close) - 6)
                w1 = (latest / float(close.iloc[w1_idx]) - 1) * 100
                
                # 1M
                m1_idx = max(0, len(close) - 22)
                m1 = (latest / float(close.iloc[m1_idx]) - 1) * 100
                
                # 1Y
                y1_idx = max(0, len(close) - 252)
                y1 = (latest / float(close.iloc[y1_idx]) - 1) * 100
                
                # QTD (approximate: 63 trading days)
                qtd_idx = max(0, len(close) - 63)
                qtd = (latest / float(close.iloc[qtd_idx]) - 1) * 100
                
                # YTD (approximate: from Jan 1)
                ytd_idx = max(0, len(close) - 75)
                ytd = (latest / float(close.iloc[ytd_idx]) - 1) * 100
                
                results[name] = {
                    "price": latest,
                    "1d": d1,
                    "1w": w1,
                    "1m": m1,
                    "1y": y1,
                    "qtd": qtd,
                    "ytd": ytd,
                    "history": close.tail(252).tolist(),
                    "dates": [str(d.date()) for d in close.tail(252).index],
                }
            except Exception:
                results[name] = None
    except Exception as e:
        st.error(f"數據加載失敗: {e}")
    
    return results, datetime.now(pytz.timezone("Europe/London"))


@st.cache_data(ttl=300)
def fetch_ohlcv(symbol, period="3mo"):
    try:
        df = yf.download(symbol, period=period, interval="1d", auto_adjust=True, progress=False)
        df.dropna(inplace=True)
        return df
    except:
        return pd.DataFrame()


# ─── HELPER FUNCTIONS ──────────────────────────────────────────────────────────

def fmt_pct(val, decimals=1):
    if val is None:
        return "—"
    return f"{val:+.{decimals}f}%"

def fmt_price(val, name=""):
    if val is None:
        return "—"
    if val > 10000:
        return f"{val:,.0f}"
    elif val > 100:
        return f"{val:.1f}"
    elif val > 10:
        return f"{val:.2f}"
    else:
        return f"{val:.2f}"

def color_class(val):
    if val is None:
        return "cell-neutral"
    if val > 0:
        return "cell-green"
    if val < 0:
        return "cell-red"
    return "cell-neutral"

def render_row(name, data):
    if data is None:
        row_html = f"""
        <div class="table-row">
            <div class="cell-name">{name}</div>
            <div class="cell-price">—</div>
            <div class="cell-change cell-neutral">—</div>
            <div class="cell-change cell-neutral">—</div>
            <div class="cell-change cell-neutral">—</div>
            <div class="cell-change cell-neutral">—</div>
            <div class="cell-change cell-neutral">—</div>
            <div class="cell-change cell-neutral">—</div>
        </div>"""
        return row_html
    
    p = fmt_price(data["price"])
    d1  = fmt_pct(data["1d"])
    w1  = fmt_pct(data["1w"])
    m1  = fmt_pct(data["1m"])
    y1  = fmt_pct(data["1y"])
    qtd = fmt_pct(data["qtd"])
    ytd = fmt_pct(data["ytd"])
    
    return f"""
    <div class="table-row">
        <div class="cell-name">{name}</div>
        <div class="cell-price">{p}</div>
        <div class="cell-change {color_class(data['1d'])}">{d1}</div>
        <div class="cell-change {color_class(data['1w'])}">{w1}</div>
        <div class="cell-change {color_class(data['1m'])}">{m1}</div>
        <div class="cell-change {color_class(data['1y'])}">{y1}</div>
        <div class="cell-change {color_class(data['qtd'])}">{qtd}</div>
        <div class="cell-change {color_class(data['ytd'])}">{ytd}</div>
    </div>"""


def build_table(title, group_class, rows_data):
    header = """
    <div class="table-card">
    """
    if title:
        header += f'<div class="group-bar {group_class}">{title}</div>'
    
    header += """
    <div class="table-header-row">
        <div class="table-header-cell" style="text-align:left">資產</div>
        <div class="table-header-cell">收盤</div>
        <div class="table-header-cell">1天</div>
        <div class="table-header-cell">1星期</div>
        <div class="table-header-cell">1個月</div>
        <div class="table-header-cell">1年</div>
        <div class="table-header-cell">QTD</div>
        <div class="table-header-cell">YTD</div>
    </div>
    """
    
    rows_html = "".join(render_row(name, data) for name, data in rows_data)
    return header + rows_html + "</div>"


def make_candlestick(df, title, height=320):
    if df.empty:
        return go.Figure()
    
    # Flatten MultiIndex columns if needed
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    fig = go.Figure(data=[go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"],   close=df["Close"],
        increasing_line_color="#2e9e5a",
        increasing_fillcolor="#2e9e5a",
        decreasing_line_color="#dd4444",
        decreasing_fillcolor="#dd4444",
        name=title
    )])
    
    # Add 20-day EMA
    if len(df) >= 20:
        ema20 = df["Close"].ewm(span=20).mean()
        fig.add_trace(go.Scatter(
            x=df.index, y=ema20,
            line=dict(color="#e67e22", width=1.5),
            name="EMA20"
        ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#333", family="Noto Sans HK")),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis=dict(
            showgrid=True, gridcolor="#e8e8e8",
            showline=False, rangeslider_visible=False,
            tickfont=dict(size=10, color="#999")
        ),
        yaxis=dict(
            showgrid=True, gridcolor="#e8e8e8",
            showline=False,
            tickfont=dict(size=10, color="#999")
        ),
        legend=dict(
            font=dict(size=10), bgcolor="rgba(255,255,255,0.8)",
            bordercolor="#e0e0e0", borderwidth=1
        ),
        font=dict(family="Inter, sans-serif")
    )
    return fig


def make_perf_bar(data_dict, keys, label, height=280):
    vals, colors, names = [], [], []
    for k in keys:
        if k in data_dict and data_dict[k]:
            v = data_dict[k].get(label)
            if v is not None:
                vals.append(round(v, 2))
                colors.append("#2e9e5a" if v >= 0 else "#dd4444")
                names.append(k)
    
    if not vals:
        return go.Figure()
    
    fig = go.Figure(go.Bar(
        x=names, y=vals,
        marker_color=colors,
        text=[f"{v:+.1f}%" for v in vals],
        textposition="outside",
        textfont=dict(size=10, color="#333")
    ))
    fig.update_layout(
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        height=height,
        margin=dict(l=10, r=10, t=10, b=60),
        xaxis=dict(
            showgrid=False, tickangle=-30,
            tickfont=dict(size=10, color="#999")
        ),
        yaxis=dict(
            showgrid=True, gridcolor="#e8e8e8",
            zeroline=True, zerolinecolor="#ccc",
            ticksuffix="%",
            tickfont=dict(size=10, color="#999")
        ),
        font=dict(family="Inter, sans-serif"),
        showlegend=False
    )
    return fig


def make_sparkline(prices, color="#2e9e5a"):
    if not prices or len(prices) < 2:
        return go.Figure()
    fig = go.Figure(go.Scatter(
        y=prices, mode="lines",
        line=dict(color=color, width=1.5),
        fill="tozeroy",
        fillcolor=f"{'rgba(46,158,90,0.1)' if color=='#2e9e5a' else 'rgba(221,68,68,0.1)'}"
    ))
    fig.update_layout(
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        margin=dict(l=0, r=0, t=0, b=0), height=60,
        showlegend=False,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False)
    )
    return fig


# ─── MAIN APP ─────────────────────────────────────────────────────────────────

def main():
    # Load data
    with st.spinner("載入市場數據…"):
        market_data, update_time = fetch_market_data()
    
    # ── Header ──
    update_str = update_time.strftime("%Y/%m/%d %H:%M") + " London"
    st.markdown(f"""
    <div class="main-header">
        <div>
            <div class="main-title">📊 環球市場監控儀表板</div>
            <div class="main-subtitle">數據來源：Yahoo Finance · 自動刷新每5分鐘</div>
        </div>
        <div class="update-time">最後更新<br><b>{update_str}</b></div>
    </div>
    """, unsafe_allow_html=True)
    
    # ── Top KPI row ──
    macro_keys = ["標普500", "納指", "黃金", "VIX", "比特幣", "WTI原油"]
    cols = st.columns(len(macro_keys))
    
    for col, key in zip(cols, macro_keys):
        d = market_data.get(key)
        with col:
            if d:
                val = d["price"]
                chg = d["1d"]
                clr = "#2e9e5a" if chg >= 0 else "#dd4444"
                arrow = "▲" if chg >= 0 else "▼"
                
                spark_color = "#2e9e5a" if chg >= 0 else "#dd4444"
                spark_fig = make_sparkline(d["history"][-30:], spark_color)
                
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-card-label">{key}</div>
                    <div class="stat-card-value" style="color:{clr}; font-size:22px">{fmt_price(val)}</div>
                    <div class="stat-card-sub" style="color:{clr}">{arrow} {fmt_pct(chg)}</div>
                </div>
                """, unsafe_allow_html=True)
                st.plotly_chart(spark_fig, use_container_width=True, config={"displayModeBar": False}, key=f"spark_{key}")
            else:
                st.markdown(f"""
                <div class="stat-card">
                    <div class="stat-card-label">{key}</div>
                    <div class="stat-card-value" style="color:#999">—</div>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ── Two-column layout: Tables + Charts ──
    col_left, col_right = st.columns([1.15, 1], gap="medium")
    
    with col_left:
        st.markdown('<div class="section-label">宏觀指標 / 主要指數</div>', unsafe_allow_html=True)
        
        macro_rows = [
            ("美元指數", market_data.get("美元指數")),
            ("2年美債 (%)", market_data.get("2年美債")),
            ("10年美債 (%)", market_data.get("10年美債")),
            ("TLT", market_data.get("TLT")),
            ("垃圾債券利差", market_data.get("垃圾債券利差")),
        ]
        
        index_rows = [
            ("標普500", market_data.get("標普500")),
            ("納指", market_data.get("納指")),
            ("道指", market_data.get("道指")),
            ("黃金", market_data.get("黃金")),
            ("WTI原油", market_data.get("WTI原油")),
            ("VIX", market_data.get("VIX")),
            ("IGV", market_data.get("IGV")),
            ("羅素2000", market_data.get("羅素2000")),
            ("比特幣", market_data.get("比特幣")),
        ]
        
        st.markdown(build_table("宏觀 MACRO", "group-bar-macro", macro_rows), unsafe_allow_html=True)
        st.markdown(build_table("主要指數 INDICES", "group-bar-macro", index_rows), unsafe_allow_html=True)
        
        st.markdown('<div class="section-label">板塊表現 SECTORS</div>', unsafe_allow_html=True)
        
        sector_rows = [
            ("通訊服務", market_data.get("通訊服務")),
            ("非必需品消費", market_data.get("非必需品消費")),
            ("必需品消費", market_data.get("必需品消費")),
            ("能源", market_data.get("能源")),
            ("銀行", market_data.get("銀行")),
            ("公共事業", market_data.get("公共事業")),
            ("REITS", market_data.get("REITS")),
            ("科技", market_data.get("科技")),
            ("醫療", market_data.get("醫療")),
            ("國防", market_data.get("國防")),
            ("保險板塊", market_data.get("保險板塊")),
        ]
        st.markdown(build_table("板塊 SECTORS", "group-bar-sector", sector_rows), unsafe_allow_html=True)
        
        st.markdown('<div class="section-label">因子 / 主題 FACTORS</div>', unsafe_allow_html=True)
        
        factor_rows = [
            ("芯片 SOXX", market_data.get("芯片")),
            ("羅素1000價值", market_data.get("羅素1000價值")),
            ("羅素1000成長", market_data.get("羅素1000成長")),
            ("前7大科技 MAGS", market_data.get("前7大科技")),
            ("標普等權指數 RSP", market_data.get("標普等權指數")),
        ]
        st.markdown(build_table("因子 FACTORS", "group-bar-factor", factor_rows), unsafe_allow_html=True)
    
    with col_right:
        st.markdown('<div class="section-label">K線圖表</div>', unsafe_allow_html=True)
        
        chart_choice = st.selectbox(
            "選擇資產",
            ["^GSPC (標普500)", "^IXIC (納指)", "^DJI (道指)", "GC=F (黃金)", "BTC-USD (比特幣)",
             "^VIX (恐慌指數)", "SOXX (芯片)", "XLK (科技板塊)", "CL=F (WTI原油)", "TLT (長債)",
             "MAGS (前7大科技)", "IWF (羅素成長)", "RSP (等權指數)"],
            key="chart_select"
        )
        sym = chart_choice.split(" ")[0]
        label = chart_choice.split("(")[1].rstrip(")")
        
        period_choice = st.radio("週期", ["1個月", "3個月", "6個月", "1年"], horizontal=True, index=1, key="period_sel")
        period_map = {"1個月": "1mo", "3個月": "3mo", "6個月": "6mo", "1年": "1y"}
        
        ohlcv = fetch_ohlcv(sym, period_map[period_choice])
        kline_fig = make_candlestick(ohlcv, label, height=340)
        st.plotly_chart(kline_fig, use_container_width=True, config={"displayModeBar": False}, key="kline")
        
        # ─ Sector Bar Chart ─
        st.markdown('<div class="section-label">板塊表現對比</div>', unsafe_allow_html=True)
        
        perf_period = st.radio("表現週期", ["1天", "1星期", "1個月", "YTD"], horizontal=True, index=2, key="perf_period")
        period_key_map = {"1天": "1d", "1星期": "1w", "1個月": "1m", "YTD": "ytd"}
        
        sector_keys = ["通訊服務","非必需品消費","必需品消費","能源","銀行","公共事業","REITS","科技","醫療","國防","保險板塊"]
        bar_fig = make_perf_bar(market_data, sector_keys, period_key_map[perf_period], height=300)
        st.plotly_chart(bar_fig, use_container_width=True, config={"displayModeBar": False}, key="sector_bar")
        
        # ─ Factor spotlight ─
        st.markdown('<div class="section-label">因子表現對比</div>', unsafe_allow_html=True)
        factor_keys = ["芯片","羅素1000價值","羅素1000成長","前7大科技","標普等權指數","標普500","納指"]
        fbar_fig = make_perf_bar(market_data, factor_keys, period_key_map[perf_period], height=260)
        st.plotly_chart(fbar_fig, use_container_width=True, config={"displayModeBar": False}, key="factor_bar")
    
    # ── Bottom: Heatmap ──
    st.markdown('<div class="section-label">板塊熱力圖（1個月表現）</div>', unsafe_allow_html=True)
    
    all_assets = {
        **{k: market_data.get(k) for k in ["標普500","納指","道指","黃金","WTI原油","VIX","比特幣","羅素2000"]},
        **{k: market_data.get(k) for k in sector_keys},
        **{k: market_data.get(k) for k in ["芯片","羅素1000價值","羅素1000成長","前7大科技","標普等權指數"]}
    }
    
    heat_names, heat_vals = [], []
    for name, d in all_assets.items():
        if d and d.get("1m") is not None:
            heat_names.append(name)
            heat_vals.append(round(d["1m"], 2))
    
    if heat_names:
        n = len(heat_names)
        ncols = 8
        nrows = (n + ncols - 1) // ncols
        
        # Pad to rectangle
        while len(heat_names) < nrows * ncols:
            heat_names.append("")
            heat_vals.append(0)
        
        z = np.array(heat_vals).reshape(nrows, ncols)
        labels = np.array(heat_names).reshape(nrows, ncols)
        
        text_matrix = [[f"{labels[r][c]}<br>{heat_vals[r*ncols+c]:+.1f}%" if labels[r][c] else "" 
                        for c in range(ncols)] for r in range(nrows)]
        
        heat_fig = go.Figure(go.Heatmap(
            z=z,
            text=text_matrix,
            texttemplate="%{text}",
            colorscale=[
                [0.0, "#dd4444"],
                [0.5, "#f5f5f5"],
                [1.0, "#2e9e5a"]
            ],
            zmid=0,
            showscale=True,
            colorbar=dict(
                thickness=12,
                ticksuffix="%",
                tickfont=dict(size=10)
            ),
            textfont=dict(size=11, color="#333", family="Noto Sans HK")
        ))
        heat_fig.update_layout(
            paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
            height=200,
            margin=dict(l=10, r=60, t=10, b=10),
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            font=dict(family="Noto Sans HK, Inter")
        )
        st.plotly_chart(heat_fig, use_container_width=True, config={"displayModeBar": False}, key="heatmap")
    
    # ── Auto-refresh ──
    st.markdown("""
    <div style="text-align:center; color:#bbb; font-size:11px; margin-top:24px; padding-bottom:20px">
        數據每5分鐘自動緩存刷新 · 來源 Yahoo Finance · 僅供參考，不構成投資建議
    </div>
    """, unsafe_allow_html=True)
    
    # Streamlit auto-rerun every 5 min
    import time
    if st.button("🔄 手動刷新數據", key="refresh_btn"):
        st.cache_data.clear()
        st.rerun()


if __name__ == "__main__":
    main()
