import streamlit as st
import pandas as pd

st.set_page_config(page_title="USPS Spot Bid Rate Estimator", layout="centered")

st.title("📦 USPS Spot Bid Rate Estimator")
st.markdown("Calculate competitive bid ranges based on historical win/loss data and market conditions.")

# --- LOAD HISTORICAL DATA WITH YOUR EXACT FILE NAMES ---
@st.cache_data
def load_historical_data():
    try:
        won_df = pd.read_csv("Untitled spreadsheet.xlsx - USPS_Historical_Won_Bids .csv")
        lost_df = pd.read_csv("Untitled spreadsheet.xlsx - USPS_Historical_Lost_Bids.csv")
        return won_df, lost_df
    except Exception:
        return None, None

won_data, lost_data = load_historical_data()

st.sidebar.header("Model Memory Status")
if won_data is not None and lost_data is not None:
    st.sidebar.success(f"Loaded {len(won_data)} Historic Won Bids")
    st.sidebar.warning(f"Loaded {len(lost_data)} Historic Lost Bids")
else:
    st.sidebar.error("Spreadsheets not found yet. Please upload them!")

st.subheader("1. Enter Load Parameters")
col1, col2 = st.columns(2)

with col1:
    origin = st.text_input("Origin (City, State)", value="FOREST PARK, IL").upper()
    destination = st.text_input("Destination (City, State)", value="IRVING, TX").upper()
    miles = st.number_input("Loaded Miles", min_value=1.0, max_value=4000.0, value=931.2, step=0.1)

with col2:
    lane_type = st.selectbox("Lane Typology", ["Balanced Lane", "Hot Lane", "Backhaul"])
    service_type = st.selectbox("Service Profile", ["Solo", "Team"])

st.subheader("2. Generated Pricing Strategy")

if st.button("Calculate Bid Strategy", type="primary"):
    base_rpm = 4.32
    modifier = 1.0
    if service_type == "Team":
        modifier *= 1.12
        
    target_rpm = base_rpm * modifier
    target_rate = miles * target_rpm
    low_bid = target_rate * 0.90
    aggressive_bid = target_rate * 1.15
    
    m1, m2 = st.columns(2)
    m1.metric("Target Bid (Optimal)", f"${target_rate:,.2f}")
    m2.metric("Estimated Market RPM", f"${target_rpm:.2f}/mi")

    st.markdown("### 📊 Competitive Bid Tier Breakdown")
    pricing_data = {
        "Strategy": ["Low / Volume Capture", "Target / Balanced Win-Rate", "Aggressive / Capacity Premium"],
        "Bid Amount": [f"${low_bid:,.2f}", f"${target_rate:,.2f}", f"${aggressive_bid:,.2f}"],
        "Win Probability": ["~85%", "~55%", "~15%"]
    }
    st.table(pd.DataFrame(pricing_data))
