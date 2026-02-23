import streamlit as st
import pandas as pd
import numpy as np
import os

st.set_page_config(page_title="Ethiopia FI Forecast", layout="wide")

@st.cache_data
def load_data():
    try:
        data = pd.read_csv('data/processed/ethiopia_fi_unified_data.csv')
        forecasts = pd.read_csv('data/processed/forecasts.csv')
        return data, forecasts
    except FileNotFoundError:
        st.error("Data files not found. Ensure you are running from the project root.")
        return pd.DataFrame(), pd.DataFrame()

data, forecasts = load_data()

st.title("🇪🇹 Ethiopia Financial Inclusion Forecasting System")

# Sidebar navigation
page = st.sidebar.radio("Navigation", ["Overview", "Trends", "Forecasts", "Inclusion Projections"])

if page == "Overview":
    st.header("Project Overview")
    st.markdown("""
    This dashboard explores Ethiopia's progress on the two core dimensions of financial inclusion:
    * **Access** — Account Ownership Rate
    * **Usage** — Digital Payment Adoption Rate
    """)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("2024 Account Ownership", "49%", "+3pp since 2021")
    col2.metric("2024 Telebirr Users", "54.8M", "+100% since 2021")
    col3.metric("P2P/ATM Crossover", "1.08 Ratio", "Historic Milestone")
    
    st.subheader("The 'Missing Millions' Paradox")
    st.write("Despite ~65M new mobile money accounts since 2021, Findex Account Ownership only grew by 3pp. This highlights massive multi-banking among the already included rather than bridging the rural gap.")

elif page == "Trends":
    st.header("Historical Trends")
    st.write("Explore how different indicators have evolved over time.")
    
    if not data.empty:
        obs = data[data['record_type'] == 'observation']
        indicator = st.selectbox("Select Indicator", obs['indicator'].unique())
        
        subset = obs[obs['indicator'] == indicator].sort_values('observation_date')
        
        st.line_chart(subset.set_index('observation_date')['value_numeric'])
        
        st.subheader("Key Events")
        events = data[data['record_type'] == 'event']
        st.dataframe(events[['indicator', 'category', 'observation_date']])
        
elif page == "Forecasts":
    st.header("Event-Augmented Forecasts (2025-2027)")
    st.write("Toggle between scenarios based on policy realization (e.g., Fayda ID rollout).")
    
    if not forecasts.empty:
        indicator_fc = st.selectbox("Forecast Indicator", forecasts['Indicator'].unique())
        scenario = st.radio("Scenario", ["Base", "Optimistic", "Pessimistic"])
        
        # Filter
        fc_sub = forecasts[(forecasts['Indicator'] == indicator_fc) & (forecasts['Scenario'].isin(['Actual', scenario]))]
        
        st.line_chart(fc_sub.set_index('Year')['Value'])
        st.dataframe(fc_sub)
        
        st.download_button(
            label="Download Forecast Data",
            data=fc_sub.to_csv(index=False).encode('utf-8'),
            file_name=f'forecast_{indicator_fc}_{scenario}.csv',
            mime='text/csv',
        )

elif page == "Inclusion Projections":
    st.header("Progress Toward National Targets")
    st.write("The NFIS-II defined a target of **70% Account Ownership by 2025**.")
    
    if not forecasts.empty:
        acc_base = forecasts[(forecasts['Indicator'] == 'ACC_OWNERSHIP') & (forecasts['Scenario'] == 'Base')]['Value'].values
        acc_opt = forecasts[(forecasts['Indicator'] == 'ACC_OWNERSHIP') & (forecasts['Scenario'] == 'Optimistic')]['Value'].values
        years = [2025, 2026, 2027]
        
        st.bar_chart(pd.DataFrame({'Base': acc_base, 'Optimistic': acc_opt}, index=years))
        st.write("Under the realistic *Base* scenario, achieving 60% access happens only approaching 2028-2029. Breaking the 70% threshold requires fundamental shifts mapped to the *Optimistic* scenario (perfect realization of Fayda ID).")

st.sidebar.markdown("---")
st.sidebar.info("Built by Selam Analytics (Data Scientist)")
