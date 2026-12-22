import streamlit as st

st.set_page_config(page_title="Profit / Loss Calculator", page_icon="📊")

st.title("Profit / Loss Calculator")
st.write(
    "Enter your buy price, sell price, and quantity to calculate net profit or"
    " loss (before brokerage and taxes)."
)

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
      value=120.0,
      step=1.0,
      format="%.2f",
  )

with col_qty:
  quantity = st.number_input(
      "Quantity",
      min_value=1,
      value=50,
      step=1,
  )

# Calculations
total_buy_value = buy_price * quantity
total_sell_value = sell_price * quantity
profit_loss = total_sell_value - total_buy_value
percentage_change = (
    (profit_loss / total_buy_value) * 100 if total_buy_value > 0 else 0.0
)

# Display results side-by-side
st.subheader("Trade Summary")
res_col1, res_col2, res_col3 = st.columns(3)

with res_col1:
  st.metric(label="Total Buy Value", value=f"₹{total_buy_value:,.2f}")

with res_col2:
  st.metric(label="Total Sell Value", value=f"₹{total_sell_value:,.2f}")

with res_col3:
  # st.metric automatically colors positive deltas green and negative deltas red
  st.metric(
      label="Net Profit / Loss",
      value=f"₹{profit_loss:,.2f}",
      delta=f"{percentage_change:+.2f}%",
  )