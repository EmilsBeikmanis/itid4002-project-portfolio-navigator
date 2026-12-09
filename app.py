"""Display layer: shows the key policy rate from Norges Bank."""
import pandas as pd
import requests
import streamlit as st

from data import norges_bank_client as norges_bank

st.set_page_config(page_title="Project Portfolio Navigator", layout="wide")
st.title("Project Portfolio Navigator")


@st.cache_data(ttl=3600)  # ask Norges Bank at most once per hour
def load_policy_rate():
    return norges_bank.get_current_policy_rate(), norges_bank.get_policy_rate_history("2024-01-01")


try:
    (date, rate), history = load_policy_rate()
except requests.RequestException:
    st.error("Could not reach Norges Bank. Check your internet connection and try again.")
    st.stop()

st.header("Key policy rate")
st.metric("Current key policy rate", f"{rate} %", help=f"Source: Norges Bank, {date}")

st.subheader("Development since 2024")
table = pd.DataFrame(history, columns=["date", "rate"]).set_index("date")
st.line_chart(table)