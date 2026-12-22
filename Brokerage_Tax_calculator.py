import streamlit as st

st.set_page_config(page_title="Intraday vs Delivery Calculator", page_icon="⚖️")

st.title("Intraday vs Delivery Calculator")
st.write(
    "Compare charges (STT, GST) and net profit for Indian equity trades. "
    "Note: Rates used below are illustrative standard estimates and may vary "
    "by broker and regulatory updates."
)

# Toggle between Intraday and Delivery
is_intraday = st.toggle("Intraday Trade (OFF = Delivery)", value=True)
trade_type = "Intraday" if is_intraday else "Delivery"
st.caption(f"Selected mode: **{trade_type}**")

# Side-by-side inputs using st.columns
col_buy, col_sell, col_qty = st.columns(3)

with col_buy:
  buy_price = st.number_input(
      "Buy Price (₹)",
      min_value=0.0,
      value=100.0,
      step=1.0,
      format="%.2f",
  )

with col_sell:
  sell_price = st.number_input(
      "Sell Price (₹)",
      min_value=0.0,
      value=110.0,
      step=1.0,
      format="%.2f",
  )

with col_qty:
  quantity = st.number_input(
      "Quantity",
      min_value=1,
      value=100,
      step=1,
  )

# Basic trade values
buy_value = buy_price * quantity
sell_value = sell_price * quantity
turnover = buy_value + sell_value
gross_profit = sell_value - buy_value

# Illustrative charges (typical NSE equity rates; verify with your broker)
if is_intraday:
  # Intraday: Brokerage typically 0.03% or ₹20 per order (whichever is lower)
  buy_brokerage = min(20.0, 0.0003 * buy_value)
  sell_brokerage = min(20.0, 0.0003 * sell_value)
  brokerage = buy_brokerage + sell_brokerage
  # STT: typically 0.025% on sell side only
  stt = 0.00025 * sell_value
else:
  # Delivery: Many discount brokers charge ₹0 brokerage
  brokerage = 0.0
  # STT: typically 0.1% on both buy and sell sides
  stt = 0.001 * turnover

# Exchange transaction charges (illustrative ~0.00297% on turnover)
exchange_txn = 0.0000297 * turnover
# SEBI turnover charges (~₹10 per crore)
sebi_charges = (10 / 10_000_000) * turnover
# Stamp duty (buy side only: ~0.003% intraday, ~0.015% delivery)
stamp_duty = (0.00003 if is_intraday else 0.00015) * buy_value

# GST: 18% on (Brokerage + Exchange Txn Charges + SEBI Charges)
gst = 0.18 * (brokerage + exchange_txn + sebi_charges)

total_charges = brokerage + stt + exchange_txn + sebi_charges + stamp_duty + gst
net_profit = gross_profit - total_charges
roi_pct = (net_profit / buy_value) * 100 if buy_value > 0 else 0.0

# Summary metrics
st.subheader(f"{trade_type} Trade Summary")
m1, m2, m3, m4 = st.columns(4)

with m1:
  st.metric("Gross P&L", f"₹{gross_profit:,.2f}")
with m2:
  st.metric("STT", f"₹{stt:,.2f}")
with m3:
  st.metric("GST (18%)", f"₹{gst:,.2f}")
with m4:
  st.metric(
      "Net Profit / Loss",
      f"₹{net_profit:,.2f}",
      delta=f"{roi_pct:+.2f}%",
  )

# Detailed breakdown inside st.expander
with st.expander("View Full Charges Breakdown"):
  st.write(f"**Turnover:** ₹{turnover:,.2f}")
  st.write(f"**Brokerage:** ₹{brokerage:,.2f}")
  st.write(f"**STT (Securities Transaction Tax):** ₹{stt:,.2f}")
  st.write(f"**Exchange Transaction Charges:** ₹{exchange_txn:,.2f}")
  st.write(f"**SEBI Turnover Charges:** ₹{sebi_charges:,.2f}")
  st.write(f"**Stamp Duty:** ₹{stamp_duty:,.2f}")
  st.write(f"**GST (18%):** ₹{gst:,.2f}")
  st.divider()
  st.write(f"**Total Charges:** ₹{total_charges:,.2f}")
  st.write(f"**Net Profit / Loss:** ₹{net_profit:,.2f}")