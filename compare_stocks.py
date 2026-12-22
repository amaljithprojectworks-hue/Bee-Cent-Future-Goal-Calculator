import datetime
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="Normalized Returns Comparison", page_icon="📊", layout="wide"
)

st.title("Stock Comparison: Normalized Returns")
st.write(
    "Select multiple tickers to compare their performance on a common scale"
    " (starting at 0% return)."
)

# Pre-defined ticker list (you can add any Yahoo Finance tickers here)
popular_tickers = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
    "ITC.NS",
    "AAPL",
    "MSFT",
    "GOOGL",
]

# Input widgets
selected_tickers = st.multiselect(
    "Select Stock Tickers to Compare",
    options=popular_tickers,
    default=["RELIANCE.NS", "TCS.NS", "INFY.NS"],
)

col1, col2 = st.columns(2)
with col1:
  start_date = st.date_input(
      "Start Date",
      value=datetime.date.today() - datetime.timedelta(days=365),
  )
with col2:
  end_date = st.date_input(
      "End Date",
      value=datetime.date.today(),
  )

# Fetch, normalize, and plot data
if not selected_tickers:
  st.info("Please select at least one ticker above to view the chart.")
elif start_date >= end_date:
  st.error("Start Date must be earlier than End Date.")
else:
  with st.spinner("Fetching historical data..."):
    data = yf.download(
        selected_tickers,
        start=start_date,
        end=end_date,
        auto_adjust=True,
        progress=False,
    )

  if data.empty:
    st.warning("No data found for the selected tickers and date range.")
  else:
    # Handle single vs. multiple tickers cleanly
    close_prices = data["Close"]
    if isinstance(close_prices, pd.Series):
      close_prices = close_prices.to_frame(name=selected_tickers[0])

    # Drop any columns that are completely empty
    close_prices = close_prices.dropna(axis=1, how="all").ffill().dropna()

    # Calculate normalized cumulative return (%) starting from 0%
    normalized_returns = ((close_prices / close_prices.iloc[0]) - 1) * 100

    # Summary metrics for the latest return of each stock
    st.subheader("Total Return Over Selected Period")
    metric_cols = st.columns(len(normalized_returns.columns))
    for i, ticker in enumerate(normalized_returns.columns):
      final_ret = float(normalized_returns[ticker].iloc[-1])
      with metric_cols[i]:
        st.metric(
            label=ticker,
            value=f"{final_ret:+.2f}%",
        )

    # Plot the normalized returns
    st.subheader("Normalized Returns (%)")
    st.line_chart(normalized_returns)

    # Optional table
    with st.expander("View Normalized Return Data (%)"):
      st.dataframe(
          normalized_returns.round(2).sort_index(ascending=False),
          use_container_width=True,
      )