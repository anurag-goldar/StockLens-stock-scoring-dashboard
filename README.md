# 📈 AI Stock Scoring Dashboard

An equity research tool that scores Indian stocks using **Fundamental Analysis (60%)** and **Technical Analysis (40%)**, with backtesting capabilities.

Built as a demonstration for equity research internship applications.

---

## 🚀 Live Demo

👉 **[Open Dashboard](https://your-app.streamlit.app)** *(replace with your Streamlit Cloud URL after deployment)*

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 **Composite Scoring** | Ranks stocks 0–100 combining technicals + fundamentals |
| 🔬 **Technical Analysis** | RSI, MACD, SMA 50/200, Bollinger Bands |
| 📋 **Fundamental Analysis** | P/E, ROE, Debt/Equity, Revenue Growth, Profit Margin |
| 📈 **Candlestick Charts** | Price + Volume with moving averages |
| 🫧 **Screener Mode** | Screen multiple Nifty 50 stocks simultaneously |
| ⏳ **Backtesting** | Strategy returns vs Buy & Hold benchmark |
| 🏆 **Top Picks** | Auto-ranked leaderboard with Buy/Sell signals |

---

## 🧠 Scoring Methodology

```
Composite Score = 0.60 × Fundamental Score + 0.40 × Technical Score
```

### Fundamental Factors
| Factor | Weight | Logic |
|---|---|---|
| P/E Ratio | Equal | Lower → Higher Score (value) |
| ROE | Equal | Higher → Higher Score |
| Debt/Equity | Equal | Lower → Higher Score |
| Revenue Growth | Equal | Higher → Higher Score |
| Profit Margin | Equal | Higher → Higher Score |

### Technical Factors
| Indicator | Weight | Logic |
|---|---|---|
| RSI | Equal | < 30 = Oversold (Bullish) |
| MACD | Equal | Positive Histogram = Bullish |
| SMA 50 | Equal | Price above = Bullish |
| SMA 200 | Equal | Price above = Bullish |
| Bollinger Band | Equal | Lower band = Oversold |

### Signal Classification
| Score | Signal |
|---|---|
| ≥ 70 | 🟢 Strong Buy |
| 55–70 | 🟡 Buy |
| 45–55 | 🟡 Hold |
| 30–45 | 🔴 Sell |
| < 30 | 🔴 Strong Sell |

---

## ⚙️ Local Setup

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/stock-scoring-dashboard.git
cd stock-scoring-dashboard

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

---

## ☁️ Deploy to Streamlit Cloud (Free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New App"** → Select your repo → `app.py`
4. Click **Deploy** → Live in ~2 minutes ✅

---

## 📁 Project Structure

```
stock-scoring-dashboard/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🛠 Tech Stack

- **[Streamlit](https://streamlit.io)** — Web UI framework
- **[yfinance](https://pypi.org/project/yfinance/)** — Stock data (Yahoo Finance)
- **[Plotly](https://plotly.com/python/)** — Interactive charts
- **[ta](https://technical-analysis-library-in-python.readthedocs.io/)** — Technical indicators
- **[Pandas / NumPy](https://pandas.pydata.org/)** — Data processing

---

## ⚠️ Disclaimer

This tool is for **educational and research purposes only**. It does not constitute financial advice. Always do your own due diligence before investing.

---

## 👨‍💻 Author

Built by [Your Name] | [LinkedIn](https://linkedin.com/in/yourprofile) | [GitHub](https://github.com/YOUR_USERNAME)
