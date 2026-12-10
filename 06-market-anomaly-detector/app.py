import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.ensemble import IsolationForest
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="Real-Time Stock & Crypto Anomaly Detector",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Real-Time Stock & Crypto Anomaly Detector")
st.markdown(
    "Live market time-series pipeline combining **Yahoo Finance API (`yfinance`)**, "
    "**Rolling Bollinger Z-Scores**, and **Unsupervised `IsolationForest` ML** to flag unusual price and volume shocks."
)

# Sidebar Controls
st.sidebar.header("Market & Model Settings")
preset_assets = {
    "Bitcoin (BTC-USD)": "BTC-USD",
    "Ethereum (ETH-USD)": "ETH-USD",
    "NVIDIA Corp. (NVDA)": "NVDA",
    "Apple Inc. (AAPL)": "AAPL",
    "Tesla Inc. (TSLA)": "TSLA",
    "NIFTY 50 Index (^NSEI)": "^NSEI",
    "Reliance Industries (RELIANCE.NS)": "RELIANCE.NS",
}

selected_label = st.sidebar.selectbox("Select Asset", list(preset_assets.keys()))
custom_ticker = st.sidebar.text_input("Or Enter Custom Ticker (Optional)", "").strip().upper()
ticker = custom_ticker if custom_ticker else preset_assets[selected_label]

period = st.sidebar.selectbox("Historical Window", ["3mo", "6mo", "1y", "2y"], index=2)
window = st.sidebar.slider("Rolling Volatility Window (Days)", min_value=10, max_value=40, value=20)
contamination = st.sidebar.slider(
    "Isolation Forest Sensitivity (Anomaly Rate)", min_value=0.01, max_value=0.10, value=0.04, step=0.01
)


@st.cache_data(ttl=900)
def fetch_market_data(symbol: str, lookback: str) -> tuple[pd.DataFrame, bool]:
    """Fetch OHLCV data via yfinance with resilient fallback if rate-limited."""
    try:
        df = yf.Ticker(symbol).history(period=lookback)
        if df is not None and not df.empty and len(df) >= 25:
            df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
            df.index = pd.to_datetime(df.index).tz_localize(None)
            return df, True
    except Exception:
        pass

    # Deterministic synthetic fallback so live demos never crash
    rng = np.random.default_rng(abs(hash(symbol)) % 10_000)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=180, freq="B")
    returns = rng.normal(0.0008, 0.02, size=len(dates))
    spike_idx = rng.choice(range(25, len(dates)), size=6, replace=False)
    returns[spike_idx] += rng.choice([-0.085, 0.09], size=len(spike_idx))
    close = 100 * np.exp(np.cumsum(returns))
    open_p = close * (1 + rng.normal(0, 0.006, size=len(dates)))
    high = np.maximum(open_p, close) * (1 + rng.uniform(0.002, 0.018, size=len(dates)))
    low = np.minimum(open_p, close) * (1 - rng.uniform(0.002, 0.018, size=len(dates)))
    volume = rng.integers(1_000_000, 6_000_000, size=len(dates)).astype(float)
    volume[spike_idx] *= 3.2
    fallback_df = pd.DataFrame(
        {"Open": open_p, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=dates,
    )
    return fallback_df, False


df, is_live = fetch_market_data(ticker, period)

if is_live:
    st.success(f"Connected to live Yahoo Finance feed for **{ticker}** ({len(df)} trading sessions loaded).")
else:
    st.warning(f"Live API rate-limited or ticker unavailable — displaying simulated market feed for **{ticker}**.")

# Quantitative Feature Engineering
df["Return_Pct"] = df["Close"].pct_change() * 100
df["SMA"] = df["Close"].rolling(window=window).mean()
df["STD"] = df["Close"].rolling(window=window).std()
df["Upper_Band"] = df["SMA"] + (2 * df["STD"])
df["Lower_Band"] = df["SMA"] - (2 * df["STD"])
df["Return_ZScore"] = (
    (df["Return_Pct"] - df["Return_Pct"].rolling(window).mean())
    / df["Return_Pct"].rolling(window).std()
)
df["Vol_Ratio"] = df["Volume"] / df["Volume"].rolling(window).mean()

model_df = df.dropna().copy()
features = model_df[["Return_Pct", "Return_ZScore", "Vol_Ratio"]]

# Unsupervised Isolation Forest Model
iso_forest = IsolationForest(contamination=contamination, random_state=42)
model_df["Anomaly_Flag"] = iso_forest.fit_predict(features)
model_df["Anomaly_Score"] = iso_forest.decision_function(features)
anomalies = model_df[model_df["Anomaly_Flag"] == -1]

# KPI Row
latest_close = model_df["Close"].iloc[-1]
latest_ret = model_df["Return_Pct"].iloc[-1]
latest_z = model_df["Return_ZScore"].iloc[-1]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest Close", f"{latest_close:,.2f}", f"{latest_ret:+.2f}%")
c2.metric("Detected Anomalies", f"{len(anomalies)}", f"Out of {len(model_df)} days")
c3.metric("Latest Return Z-Score", f"{latest_z:+.2f} σ")
c4.metric("Latest Volume Spike", f"{model_df['Vol_Ratio'].iloc[-1]:.2f}x avg")

# Interactive Plotly Candlestick + Bollinger Bands + Volume Chart
fig = make_subplots(
    rows=2,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.06,
    row_heights=[0.72, 0.28],
    subplot_titles=(f"{ticker} Price Action, Bollinger Bands & Detected ML Anomalies", "Trading Volume"),
)

fig.add_trace(
    go.Candlestick(
        x=model_df.index,
        open=model_df["Open"],
        high=model_df["High"],
        low=model_df["Low"],
        close=model_df["Close"],
        name="OHLC",
    ),
    row=1,
    col=1,
)

fig.add_trace(
    go.Scatter(
        x=model_df.index,
        y=model_df["Upper_Band"],
        line=dict(color="rgba(56, 189, 248, 0.5)", width=1, dash="dot"),
        name="Upper Bollinger (+2σ)",
    ),
    row=1,
    col=1,
)

fig.add_trace(
    go.Scatter(
        x=model_df.index,
        y=model_df["Lower_Band"],
        line=dict(color="rgba(56, 189, 248, 0.5)", width=1, dash="dot"),
        fill="tonexty",
        fillcolor="rgba(56, 189, 248, 0.06)",
        name="Lower Bollinger (-2σ)",
    ),
    row=1,
    col=1,
)

fig.add_trace(
    go.Scatter(
        x=anomalies.index,
        y=anomalies["Close"],
        mode="markers",
        marker=dict(color="#ef4444", size=11, symbol="diamond", line=dict(color="#ffffff", width=1.2)),
        name="ML Anomaly Shock",
    ),
    row=1,
    col=1,
)

vol_colors = ["#ef4444" if flag == -1 else "#3b82f6" for flag in model_df["Anomaly_Flag"]]
fig.add_trace(
    go.Bar(x=model_df.index, y=model_df["Volume"], marker_color=vol_colors, name="Volume"),
    row=2,
    col=1,
)

fig.update_layout(
    height=620,
    xaxis_rangeslider_visible=False,
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)

st.plotly_chart(fig, width="stretch")

# Anomaly Log Table & CSV Export
st.subheader("Flagged Market Anomaly Events")
display_cols = anomalies[["Close", "Return_Pct", "Return_ZScore", "Vol_Ratio", "Anomaly_Score"]].sort_index(
    ascending=False
)
display_cols.columns = ["Close Price", "Daily Return (%)", "Z-Score (σ)", "Volume Ratio", "Isolation Score"]
st.dataframe(display_cols.style.format("{:.2f}"), width="stretch")

csv_bytes = display_cols.to_csv().encode("utf-8")
st.download_button(
    label="Download Flagged Anomalies (CSV)",
    data=csv_bytes,
    file_name=f"{ticker}_anomalies.csv",
    mime="text/csv",
)