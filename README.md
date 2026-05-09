# 📊 IHSG Correlation Dashboard

Live analysis of Jakarta Composite Index (IHSG) vs global market indicators.

## Indicators Tracked
- **S&P 500** — US / global sentiment
- **Shanghai Composite** — China trade link
- **USD/IDR** — Rupiah exchange rate pressure
- **Brent Crude Oil** — Commodity proxy
- **VIX** — Market fear / risk appetite

## Features
- Normalised performance chart (all on same scale)
- Rolling correlation with adjustable window
- Correlation heatmap matrix
- Daily returns scatter plot with regression line
- Auto-generated key insights
- Real-time data via Yahoo Finance (5-min cache)

## Deploy to Streamlit Cloud (Free)

1. Push this folder to a **GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New app"**
4. Select your repo → branch `main` → file `app.py`
5. Click **Deploy**

Your app will be live at `https://your-app-name.streamlit.app`

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Share on LinkedIn

Once deployed, share the Streamlit Cloud URL directly. It's mobile-friendly and interactive — anyone can open it in their browser, no install needed.

---

*Data sourced from Yahoo Finance. Not financial advice.*
