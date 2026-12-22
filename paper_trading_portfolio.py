import pandas as pd
import streamlit as st
import yfinance as yf

st.set_page_config(
    page_title="Paper Trading Simulator", page_icon="💸", layout="wide"
)

st.title("Paper Trading Simulator")
st.write(
    "Practice buying and selling stocks with virtual cash. "
    "This app combines `st.form`, `st.session_state`, and `st.dataframe`."
)

INITIAL_CASH = 1_000_000.0  # ₹10,00,000 fake starting balance

# 1. Initialize portfolio state in st.session_state
if "cash" not in st.session_state:
  st.session_state.cash = INITIAL_CASH
if "holdings" not in st.session_state:
  # Format: {"RELIANCE.NS": {"qty": 10, "avg_price": 2500.0}}
  st.session_state.holdings = {}
if "trade_history" not in st.session_state:
  st.session_state.trade_history = []


# Helper: Fetch live/latest price with short caching
@st.cache_data(ttl=60)
def get_live_price(ticker: str):
  try:
    info = yf.Ticker(ticker).fast_info
    price = info.last_price
    return float(price) if price is not None else None
  except Exception:
    return None


# Reset portfolio button in the sidebar
with st.sidebar:
  st.header("Account Controls")
  st.metric("Starting Capital", f"₹{INITIAL_CASH:,.2f}")
  if st.button("Reset Portfolio", use_container_width=True):
    st.session_state.cash = INITIAL_CASH
    st.session_state.holdings = {}
    st.session_state.trade_history = []
    st.rerun()

# 2. Trade Order Form using st.form (batches inputs so script only runs on Submit)
st.subheader("Place a Virtual Order")
with st.form("trade_form", clear_on_submit=False):
  c1, c2, c3, c4 = st.columns(4)
  with c1:
    ticker = (
        st.text_input("Ticker Symbol", value="RELIANCE.NS").strip().upper()
    )
  with c2:
    action = st.radio("Action", options=["BUY", "SELL"], horizontal=True)
  with c3:
    qty = st.number_input("Quantity", min_value=1, value=10, step=1)
  with c4:
    st.write("")  # Vertical alignment spacer
    submitted = st.form_submit_button("Execute Trade", use_container_width=True)

if submitted:
  if not ticker:
    st.error("Please enter a valid ticker symbol.")
  else:
    price = get_live_price(ticker)
    if price is None:
      st.error(
          f"Could not fetch price for **{ticker}**. Check the symbol (e.g.,"
          " `TCS.NS`, `INFY.NS`, `AAPL`)."
      )
    else:
      order_value = price * qty

      if action == "BUY":
        if order_value > st.session_state.cash:
          st.error(
              f"Insufficient cash! Order costs **₹{order_value:,.2f}**, but you"
              f" only have **₹{st.session_state.cash:,.2f}**."
          )
        else:
          st.session_state.cash -= order_value
          if ticker in st.session_state.holdings:
            old_qty = st.session_state.holdings[ticker]["qty"]
            old_avg = st.session_state.holdings[ticker]["avg_price"]
            new_qty = old_qty + qty
            new_avg = ((old_qty * old_avg) + order_value) / new_qty
            st.session_state.holdings[ticker] = {
                "qty": new_qty,
                "avg_price": new_avg,
            }
          else:
            st.session_state.holdings[ticker] = {
                "qty": qty,
                "avg_price": price,
            }

          st.session_state.trade_history.insert(
              0,
              {
                  "Action": "BUY",
                  "Ticker": ticker,
                  "Qty": qty,
                  "Price (₹)": round(price, 2),
                  "Total Value (₹)": round(order_value, 2),
              },
          )
          st.success(
              f"Bought **{qty} {ticker}** at **₹{price:,.2f}**"
              f" (Total: ₹{order_value:,.2f})"
          )

      elif action == "SELL":
        held = st.session_state.holdings.get(ticker)
        if not held or held["qty"] < qty:
          available = held["qty"] if held else 0
          st.error(
              f"Not enough shares! You own **{available} {ticker}**, cannot"
              f" sell **{qty}**."
          )
        else:
          st.session_state.cash += order_value
          remaining_qty = held["qty"] - qty
          if remaining_qty == 0:
            del st.session_state.holdings[ticker]
          else:
            st.session_state.holdings[ticker]["qty"] = remaining_qty

          st.session_state.trade_history.insert(
              0,
              {
                  "Action": "SELL",
                  "Ticker": ticker,
                  "Qty": qty,
                  "Price (₹)": round(price, 2),
                  "Total Value (₹)": round(order_value, 2),
              },
          )
          st.success(
              f"Sold **{qty} {ticker}** at **₹{price:,.2f}**"
              f" (Proceeds: ₹{order_value:,.2f})"
          )

st.divider()

# 3. Build Holdings DataFrame & Calculate Live P&L
holdings_rows = []
total_invested = 0.0
total_current_value = 0.0

for sym, pos in st.session_state.holdings.items():
  live_price = get_live_price(sym) or pos["avg_price"]
  invested = pos["qty"] * pos["avg_price"]
  current_val = pos["qty"] * live_price
  pnl = current_val - invested
  pnl_pct = (pnl / invested) * 100 if invested > 0 else 0.0

  total_invested += invested
  total_current_value += current_val

  holdings_rows.append({
      "Ticker": sym,
      "Qty": pos["qty"],
      "Avg Buy (₹)": round(pos["avg_price"], 2),
      "Live Price (₹)": round(live_price, 2),
      "Current Value (₹)": round(current_val, 2),
      "P&L (₹)": round(pnl, 2),
      "P&L (%)": round(pnl_pct, 2),
  })

portfolio_value = st.session_state.cash + total_current_value
total_pnl = portfolio_value - INITIAL_CASH
total_pnl_pct = (total_pnl / INITIAL_CASH) * 100

# Top Portfolio Summary Metrics
st.subheader("Portfolio Summary")
m1, m2, m3, m4 = st.columns(4)
with m1:
  st.metric("Available Cash", f"₹{st.session_state.cash:,.2f}")
with m2:
  st.metric("Holdings Value", f"₹{total_current_value:,.2f}")
with m3:
  st.metric("Total Portfolio Value", f"₹{portfolio_value:,.2f}")
with m4:
  st.metric(
      "Overall P&L",
      f"₹{total_pnl:,.2f}",
      delta=f"{total_pnl_pct:+.2f}%",
  )

# Holdings Table & Allocation Chart side by side
col_table, col_chart = st.columns([3, 2])

with col_table:
  st.subheader("Current Holdings")
  if not holdings_rows:
    st.info("No holdings yet. Place a BUY order above to start trading.")
  else:
    df_holdings = pd.DataFrame(holdings_rows)
    st.dataframe(df_holdings, use_container_width=True, hide_index=True)

with col_chart:
  st.subheader("Portfolio Allocation (₹)")
  alloc_data = {"Cash": round(st.session_state.cash, 2)}
  for row in holdings_rows:
    alloc_data[row["Ticker"]] = row["Current Value (₹)"]

  df_alloc = pd.DataFrame(
      list(alloc_data.items()), columns=["Asset", "Value (₹)"]
  ).set_index("Asset")
  st.bar_chart(df_alloc)

# Trade History Log
with st.expander("View Trade History"):
  if not st.session_state.trade_history:
    st.write("No trades executed yet.")
  else:
    st.dataframe(
        pd.DataFrame(st.session_state.trade_history),
        use_container_width=True,
        hide_index=True,
    )