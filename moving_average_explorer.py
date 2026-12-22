import datetime
import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="Moving Average Crossover", page_icon="🔀", layout="wide"
)

st.title("Moving Average Crossover Scanner")
st.write(
    "Adjust the short and long moving average sliders to spot **Golden Cross**"
    " (bullish) and **Death Cross** (bearish) signals. Data is cached with"
    " `@st.cache_data` so moving sliders is instant."
)


# Cache the data download so moving the MA sliders won't re-fetch from Yahoo Finance
@st.cache_data(ttl=3600)
def load_stock_data(ticker: str, start: datetime.date, end: datetime.date) -> pd.DataFrame:
  df = yf.download(
      ticker,
      start=start,
      end=end,
      auto_adjust=True,
      progress=False,
      multi_level_index=False,
  )
  return df


# Top inputs: Ticker and Date Range
col1, col2, col3 = st.columns(3)

with col1:
  ticker = st.text_input("Stock Ticker", value="RELIANCE.NS").strip().upper()
with col2:
  start_date = st.date_input(
      "Start Date",
      value=datetime.date.today() - datetime.timedelta(days=365 * 2),
  )
with col3:
  end_date = st.date_input(
      "End Date",
      value=datetime.date.today(),
  )

# Sliders for Moving Averages
s_col1, s_col2 = st.columns(2)

with s_col1:
  short_window = st.slider(
      "Short Moving Average (Days)",
      min_value=5,
      max_value=100,
      value=20,
      step=1,
  )

with s_col2:
  long_window = st.slider(
      "Long Moving Average (Days)",
      min_value=10,
      max_value=200,
      value=50,
      step=1,
  )

if short_window >= long_window:
  st.warning(
      "The **Short MA** window should typically be smaller than the **Long MA**"
      " window."
  )
elif start_date >= end_date:
  st.error("Start Date must be earlier than End Date.")
elif ticker:
  # Calling the cached function
  df = load_stock_data(ticker, start_date, end_date)

  if df.empty:
    st.warning(f"No data found for **{ticker}**. Check the ticker symbol.")
  elif len(df) < long_window:
    st.warning(
        f"Not enough data ({len(df)} trading days) to calculate a"
        f" {long_window}-day moving average. Choose an earlier Start Date."
    )
  else:
    data = df[["Close"]].copy()
    short_col = f"MA {short_window}"
    long_col = f"MA {long_window}"

    # Calculate Moving Averages
    data[short_col] = data["Close"].rolling(window=short_window).mean()
    data[long_col] = data["Close"].rolling(window=long_window).mean()

    # Spot Crossovers
    prev_diff = (data[short_col] - data[long_col]).shift(1)
    curr_diff = data[short_col] - data[long_col]

    golden_cross = data[(prev_diff <= 0) & (curr_diff > 0)].copy()
    golden_cross["Signal"] = "Golden Cross (Bullish)"

    death_cross = data[(prev_diff >= 0) & (curr_diff < 0)].copy()
    death_cross["Signal"] = "Death Cross (Bearish)"

    crossovers = pd.concat([golden_cross, death_cross]).sort_index(
        ascending=False
    )

    # Metrics
    m1, m2, m3 = st.columns(3)
    with m1:
      st.metric("Total Crossovers", len(crossovers))
    with m2:
      st.metric("Golden Crosses (Bullish)", len(golden_cross))
    with m3:
      st.metric("Death Crosses (Bearish)", len(death_cross))

    # Chart
    st.subheader(f"{ticker}: Close vs. {short_col} & {long_col}")
    st.line_chart(data[["Close", short_col, long_col]])

    # Crossover Log Table
    with st.expander("View Crossover Dates & Prices"):
      if crossovers.empty:
        st.info("No crossovers occurred in this date range with these settings.")
      else:
        st.dataframe(
            crossovers[["Signal", "Close", short_col, long_col]].round(2),
            use_container_width=True,
        )