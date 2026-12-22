import streamlit as st

st.set_page_config(page_title="SIP Calculator", page_icon="📈")

st.title("SIP Calculator")
st.write("Estimate the future value of your monthly Systematic Investment Plan (SIP).")

# Input widgets
monthly_investment = st.number_input(
    "Monthly Investment Amount (₹)",
    min_value=500,
    max_value=1_000_000,
    value=10_000,
    step=500,
)

years = st.slider(
    "Investment Duration (Years)",
    min_value=1,
    max_value=40,
    value=10,
)

expected_return = st.slider(
    "Expected Annual Return (%)",
    min_value=1.0,
    max_value=30.0,
    value=12.0,
    step=0.5,
)

# SIP Calculation (end-of-month compounding)
months = years * 12
monthly_rate = expected_return / 12 / 100

total_invested = monthly_investment * months
final_value = (
    monthly_investment
    * (((1 + monthly_rate) ** months - 1) / monthly_rate)
    * (1 + monthly_rate)
)
estimated_returns = final_value - total_invested

# Display results
st.subheader("Projected Returns")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="Total Invested", value=f"₹{total_invested:,.0f}")

with col2:
    st.metric(label="Estimated Returns", value=f"₹{estimated_returns:,.0f}")

with col3:
    st.metric(label="Final Value", value=f"₹{final_value:,.0f}")