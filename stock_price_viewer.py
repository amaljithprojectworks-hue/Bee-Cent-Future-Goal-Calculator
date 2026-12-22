import datetime
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock Price Tracker", page_icon="📈", layout="wide")

st.title("Stock Price Line Chart")
st.write(
    "Enter a Yahoo Finance ticker (e.g., `RELIANCE.NS`, `TCS.NS`, `AAPL`) and"
    " select a date range."
)

# Side-by-side inputs
col1, col2, col3 = st.columns(3)

with col1:
  ticker = (
      st.text_input("Stock Ticker", value="RELIANCE.NS").strip().upper()
  )

with col2:
  start_date = st.date_input(
      "Start Date",
      value=datetime.date.today() - datetime.timedelta(days=365),
  )

with col3:
  end_date = st.date_input(
      "End Date",
      value=datetime.date.today(),
  )

# Fetch and display data
if ticker:
  if start_date >= end_date:
    st.error("Start Date must be earlier than End Date.")
  else:
    with st.spinner(f"Fetching data for {ticker}..."):
      # multi_level_index=False keeps columns flat (Open, High, Low, Close, Volume)
      df = yf.download(
          ticker,
          start=start_date,
          end=end_date,
          auto_adjust=True,
          progress=False,
          multi_level_index=False,
      )

    if df.empty:
      st.warning(
          f"No data found for **{ticker}**. Check the ticker symbol (for NSE"
          " stocks, add `.NS` at the end) or try a wider date range."
      )
    else:
      # Show basic summary metrics
      latest_close = float(df["Close"].iloc[-1])
      first_close = float(df["Close"].iloc[0])
      change = latest_close - first_close
      pct_change = (change / first_close) * 100 if first_close != 0 else 0.0

      m1, m2, m3 = st.columns(3)
      with m1:
        st.metric("Latest Close", f"{latest_close:,.2f}")
      with m2:
        st.metric(
            "Period Change",
            f"{change:+,.2f}",
            delta=f"{pct_change:+.2f}%",
        )
      with m3:
        st.metric("Trading Days", f"{len(df)}")

      # Line chart of closing prices
      st.subheader(f"{ticker} Closing Price")
      st.line_chart(df["Close"])

      # Optional raw data table
      with st.expander("View Raw Historical Data"):
        st.dataframe(df.sort_index(ascending=False), use_container_width=True)