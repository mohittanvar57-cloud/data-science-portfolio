# Real-Time Stock & Crypto Anomaly Detector
[![Launch Live Web App](https://img.shields.io/badge/Launch_Live_Web_App-Streamlit-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)](https://mohittanvar57-cloud-data-s-06-market-anomaly-detectorapp-fm33ly.streamlit.app/)

An end-to-end financial time-series application that ingests live stock, index, and cryptocurrency OHLCV data via **Yahoo Finance (`yfinance`)**, computes rolling quantitative volatility indicators, and applies **Unsupervised Machine Learning (`IsolationForest`)** to flag abnormal price and volume shocks.

## Key Engineering Highlights
- **Live Market Data Pipeline:** Fetches historical and daily OHLCV feeds for US equities (`NVDA`, `AAPL`, `TSLA`), Indian indices/equities (`^NSEI`, `RELIANCE.NS`), and cryptocurrencies (`BTC-USD`, `ETH-USD`) with cached API calls and an automated fallback generator.
- **Quantitative Feature Engineering:** Calculates rolling Simple Moving Averages (SMA), $\pm 2\sigma$ Bollinger Bands, daily return Z-scores, and relative volume surge ratios.
- **Unsupervised Anomaly Detection:** Trains a scikit-learn `IsolationForest` model across multi-dimensional return and volume features without requiring labeled crash data.
- **Interactive Financial Visualization:** Renders multi-panel **Plotly** candlestick charts overlaid with Bollinger bands, diamond anomaly markers, and color-coded volume spikes, plus one-click CSV export.