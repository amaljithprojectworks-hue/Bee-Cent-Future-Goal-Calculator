import streamlit as st
import yfinance as yf

st.set_page_config(page_title="Stock Watchlist", page_icon="📋", layout="wide")

st.title("Stock Watchlist")
st.write(
    "Add or remove stock tickers (e.g., `RELIANCE.NS`, `TCS.NS`, `AAPL`). "
    "Your list is stored in `st.session_state` so it persists across reruns."
)

# 1. Initialize the watchlist in st.session_state once
if "watchlist" not in st.session_state:
  st.session_state.watchlist = ["RELIANCE.NS", "TCS.NS", "INFY.NS"]


# Helper: Fetch latest price and daily change using yfinance fast_info
@st.cache_data(ttl=60)
def get_latest_quote(ticker: str):
  try:
    info = yf.Ticker(ticker).fast_info
    last_price = info.last_price
    prev_close = info.previous_close
    if last_price is None:
      return None
    change = last_price - prev_close if prev_close else 0.0
    pct_change = (change / prev_close) * 100 if prev_close else 0.0
    return last_price, change, pct_change
  except Exception:
    return None


# 2. Callback functions to modify st.session_state cleanly
def add_ticker():
  symbol = st.session_state.new_ticker.strip().upper()
  if symbol and symbol not in st.session_state.watchlist:
    st.session_state.watchlist.append(symbol)
  st.session_state.new_ticker = ""  # Clear input box after adding


def remove_ticker(symbol: str):
  if symbol in st.session_state.watchlist:
    st.session_state.watchlist.remove(symbol)


# Input bar to add a new ticker
col_input, col_btn = st.columns([4, 1])
with col_input:
  st.text_input(
      "Add Ticker Symbol",
      placeholder="e.g., HDFCBANK.NS or MSFT",
      key="new_ticker",
      label_visibility="collapsed",
  )
with col_btn:
  st.button("Add Stock", on_click=add_ticker, use_container_width=True)

st.divider()

# 3. Display watchlist items with latest price and a Remove button
if not st.session_state.watchlist:
  st.info("Your watchlist is empty. Add a ticker above to get started.")
else:
  for symbol in st.session_state.watchlist:
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])

    quote = get_latest_quote(symbol)
    with c1:
      st.subheader(symbol)

    if quote:
      last_price, change, pct_change = quote
      with c2:
        st.metric(
            label="Latest Price",
            value=f"{last_price:,.2f}",
            delta=f"{change:+,.2f} ({pct_change:+.2f}%)",
        )
      with c3:
        st.caption("Cached for 60 seconds")
    else:
      with c2:
        st.warning("Price unavailable")
      with c3:
        st.caption("Check ticker symbol")

    with c4:
      st.button(
          "Remove",
          key=f"remove_{symbol}",
          on_click=remove_ticker,
          args=(symbol,),
          use_container_width=True,
      )

# Refresh button to clear price cache and fetch fresh quotes
st.divider()
if st.button("Refresh Prices"):
  get_latest_quote.clear()
  st.rerun()