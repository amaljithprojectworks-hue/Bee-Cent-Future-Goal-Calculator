import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Position Size Calculator", page_icon="🎯", layout="wide"
)

st.title("Position Size Calculator")
st.write(
    "Determine how many shares to buy based on your total capital, risk"
    " percentage per trade, and stop-loss."
)

# Side-by-side inputs
col1, col2, col3, col4 = st.columns(4)

with col1:
  capital = st.number_input(
      "Total Capital (₹)",
      min_value=1_000,
      max_value=100_000_000,
      value=100_000,
      step=5_000,
  )

with col2:
  risk_pct = st.slider(
      "Risk per Trade (%)",
      min_value=0.1,
      max_value=10.0,
      value=1.0,
      step=0.1,
  )

with col3:
  entry_price = st.number_input(
      "Entry Price (₹)",
      min_value=0.01,
      value=500.0,
      step=1.0,
      format="%.2f",
  )

with col4:
  stop_loss = st.number_input(
      "Stop-Loss Price (₹)",
      min_value=0.0,
      value=480.0,
      step=1.0,
      format="%.2f",
  )

# Validation for long trade (Entry > Stop-Loss)
risk_per_share = entry_price - stop_loss

if risk_per_share <= 0:
  st.error(
      "For a long trade, the **Stop-Loss Price** must be lower than the **Entry"
      " Price**."
  )
else:
  # Core calculations
  max_risk_amount = capital * (risk_pct / 100)
  shares_to_buy = int(max_risk_amount // risk_per_share)
  position_value = shares_to_buy * entry_price
  actual_risk = shares_to_buy * risk_per_share
  capital_used_pct = (position_value / capital) * 100

  # Warn if the calculated position exceeds available capital
  if position_value > capital:
    max_affordable_shares = int(capital // entry_price)
    st.warning(
        f"Calculated position (₹{position_value:,.2f}) exceeds your total"
        f" capital (₹{capital:,.2f}). Capping at **{max_affordable_shares}"
        " shares**."
    )
    shares_to_buy = max_affordable_shares
    position_value = shares_to_buy * entry_price
    actual_risk = shares_to_buy * risk_per_share
    capital_used_pct = (position_value / capital) * 100

  # Top KPI Metrics
  st.subheader("Position Summary")
  m1, m2, m3, m4 = st.columns(4)

  with m1:
    st.metric("Shares to Buy", f"{shares_to_buy:,}")
  with m2:
    st.metric("Risk per Share", f"₹{risk_per_share:,.2f}")
  with m3:
    st.metric("Total Risk Amount", f"₹{actual_risk:,.2f}")
  with m4:
    st.metric(
        "Capital Deployed",
        f"₹{position_value:,.2f}",
        delta=f"{capital_used_pct:.1f}% of capital",
    )

  # --- DATA & CHARTS SECTION ---
  st.divider()
  chart_col1, chart_col2 = st.columns(2)

  # 1. Data & Chart: Position Size vs. Risk %
  with chart_col1:
    st.subheader("Shares to Buy Across Risk %")
    risk_levels = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]
    risk_rows = []
    for r in risk_levels:
      r_amt = capital * (r / 100)
      qty = int(r_amt // risk_per_share)
      pos_val = qty * entry_price
      risk_rows.append({
          "Risk %": f"{r:.1f}%",
          "Risk Amount (₹)": round(r_amt, 2),
          "Shares": qty,
          "Position Value (₹)": round(pos_val, 2),
      })
    df_risk = pd.DataFrame(risk_rows)
    st.bar_chart(df_risk.set_index("Risk %")["Shares"])

  # 2. Data & Chart: Capital Allocation (Deployed vs. Remaining Cash)
  with chart_col2:
    st.subheader("Capital Allocation")
    remaining_cash = max(0.0, capital - position_value)
    df_alloc = pd.DataFrame(
        {
            "Amount (₹)": [position_value, remaining_cash],
        },
        index=["Deployed in Trade", "Remaining Cash"],
    )
    st.bar_chart(df_alloc)

  # Full Data Table inside an expander
  with st.expander("View Risk Scenario Data Table"):
    st.dataframe(df_risk, use_container_width=True, hide_index=True)