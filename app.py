import streamlit as st
import yfinance as yf

st.title("Portfolio Risk Dashboard")

tickers = ["XIU.TO", "XSP.TO", "XBB.TO", "CGL.TO"]
defaults = [35, 35, 20, 10]
weights = [st.slider(t, 0, 100, d) for t, d in zip(tickers, defaults)]

total = sum(weights)
if total == 0:
    st.stop()
weights = [w / total for w in weights]

prices = yf.download(tickers, start="2020-01-01")["Close"][tickers].dropna()
if prices.empty:
    st.error("Couldn't get prices. Try again later.")
    st.stop()

returns = prices.pct_change().dropna() @ weights
growth = (1 + returns).cumprod()
drawdown = (growth / growth.cummax().clip(lower=1) - 1) * 100

st.metric("Yearly volatility", f"{returns.std() * 252 ** 0.5:.1%}")
st.metric("Max drawdown", f"{drawdown.min():.1f}%")
st.metric("95% one-day VaR", f"{-returns.quantile(0.05):.2%}")

st.subheader("Growth of $1")
st.line_chart(growth)
st.subheader("Drawdown (%)")
st.line_chart(drawdown)
