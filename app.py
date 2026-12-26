import streamlit as st
import yfinance as yf

st.title("Portfolio Risk Dashboard")

text = st.text_input("Enter 1 to 4 tickers, separated by commas",
                     "XIU.TO, XSP.TO, XBB.TO, CGL.TO")
tickers = list(dict.fromkeys(t.strip().upper() for t in text.split(",") if t.strip()))

if not 1 <= len(tickers) <= 4:
    st.warning("Please enter between 1 and 4 tickers.")
    st.stop()

prices = yf.download(tickers, start="2020-01-01")["Close"].reindex(columns=tickers)

missing = [t for t in tickers if prices[t].isna().all()]
if missing:
    st.error(f"Couldn't get prices for: {', '.join(missing)}")
    st.stop()

prices = prices.dropna()
if len(prices) < 30:
    st.error("Not enough shared price history for these tickers.")
    st.stop()

weights = [st.slider(t, 0, 100, 100 // len(tickers), key=t) for t in tickers]
total = sum(weights)
if total == 0:
    st.stop()
weights = [w / total for w in weights]

returns = prices.pct_change().dropna() @ weights
growth = (1 + returns).cumprod()
drawdown = (growth / growth.cummax().clip(lower=1) - 1) * 100

st.caption(f"Data from {prices.index[0]:%b %d, %Y} to {prices.index[-1]:%b %d, %Y}")
st.metric("Yearly volatility", f"{returns.std() * 252 ** 0.5:.1%}")
st.metric("Max drawdown", f"{drawdown.min():.1f}%")
st.metric("95% one-day VaR", f"{-returns.quantile(0.05):.2%}")

st.subheader("Growth of $1")
st.line_chart(growth)
st.subheader("Drawdown (%)")
st.line_chart(drawdown)
