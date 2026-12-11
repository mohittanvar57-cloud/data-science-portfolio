# Real-Time Stock & Crypto Anomaly Detector
[![Launch Live Web App](https://img.shields.io/badge/Launch_Live_Web_App-Streamlit-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)](https://mohittanvar57-cloud-data-s-06-market-anomaly-detectorapp-fm33ly.streamlit.app/)

 <!-- Animated Arcade GIFs Flanking Your Live Game Button -->
  <a href="https://mohittanvar57-cloud.github.io/data-science-portfolio/06-market-anomaly-detector/">
    <img src="https://media.giphy.com/media/13HgwGsXF0aiGY/giphy.gif" width="38" alt="Arcade Left" />
    <img src="https://img.shields.io/badge/▶_PLAY_LIVE_GITHUB_PAGES-2563eb?style=for-the-badge&logo=github&logoColor=white" height="38" alt="Play Live GITHUB Pages " />
    <img src="https://media.giphy.com/media/d9AC9c4k8C2sM/giphy.gif" width="38" alt="Arcade Right" />
  </a>


An end-to-end financial time-series application that ingests live stock, index, and cryptocurrency OHLCV data via **Yahoo Finance (`yfinance`)**, computes rolling quantitative volatility indicators, and applies **Unsupervised Machine Learning (`IsolationForest`)** to flag abnormal price and volume shocks.

## Key Engineering Highlights
- **Live Market Data Pipeline:** Fetches historical and daily OHLCV feeds for US equities (`NVDA`, `AAPL`, `TSLA`), Indian indices/equities (`^NSEI`, `RELIANCE.NS`), and cryptocurrencies (`BTC-USD`, `ETH-USD`) with cached API calls and an automated fallback generator.
- **Quantitative Feature Engineering:** Calculates rolling Simple Moving Averages (SMA), $\pm 2\sigma$ Bollinger Bands, daily return Z-scores, and relative volume surge ratios.
- **Unsupervised Anomaly Detection:** Trains a scikit-learn `IsolationForest` model across multi-dimensional return and volume features without requiring labeled crash data.
- **Interactive Financial Visualization:** Renders multi-panel **Plotly** candlestick charts overlaid with Bollinger bands, diamond anomaly markers, and color-coded volume spikes, plus one-click CSV export.