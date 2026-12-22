import streamlit as st

st.set_page_config(page_title="Compound Interest / FD Calculator", page_icon="🏦")

st.title("Compound Interest / FD Calculator")
st.write("Calculate the maturity amount and interest earned on a Fixed Deposit.")

# Input widgets
principal = st.number_input(
    "Principal Amount (₹)",
    min_value=1_000,
    max_value=10_000_000,
    value=100_000,
    step=5_000,
)

annual_rate = st.slider(
    "Annual Interest Rate (%)",
    min_value=1.0,
    max_value=15.0,
    value=7.0,
    step=0.1,
)

# Tenure unit choice using st.radio
tenure_unit = st.radio(
    "Select Tenure Unit",
    options=["Years", "Months"],
    horizontal=True,
)

if tenure_unit == "Years":
  tenure = st.slider("Duration (Years)", min_value=1, max_value=30, value=5)
  time_in_years = tenure
else:
  tenure = st.slider(
      "Duration (Months)", min_value=1, max_value=120, value=12
  )
  time_in_years = tenure / 12

# Compounding frequency choice using st.selectbox
frequency_map = {
    "Quarterly (Typical for Indian FDs)": 4,
    "Monthly": 12,
    "Half-Yearly": 2,
    "Annually": 1,
}

compounding_choice = st.selectbox(
    "Compounding Frequency",
    options=list(frequency_map.keys()),
)
n = frequency_map[compounding_choice]

# Compound Interest Formula: A = P * (1 + r/n)^(n*t)
rate = annual_rate / 100
maturity_amount = principal * ((1 + rate / n) ** (n * time_in_years))
interest_earned = maturity_amount - principal

# Display results
st.subheader("Maturity Summary")
col1, col2, col3 = st.columns(3)

with col1:
  st.metric(label="Principal Amount", value=f"₹{principal:,.0f}")

with col2:
  st.metric(label="Total Interest Earned", value=f"₹{interest_earned:,.0f}")

with col3:
  st.metric(label="Maturity Value", value=f"₹{maturity_amount:,.0f}")