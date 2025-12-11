import streamlit as st

@st.cache_data
def load_csv(path):
    import pandas as pd
    return pd.read_csv(path)
