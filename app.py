
# pyrefly: ignore[missing-import]
import streamlit as st
import pandas as pd
import plotly.express as px

# Configure the dashboard page
st.set_page_config(
    page_title="E-commerce Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# Dashboard heading
st.title("📊 E-commerce Sales Analytics Dashboard")
st.write("Analyze sales data using interactive charts and filters.")

# Load the dataset
@st.cache_data
def load_data():
    return pd.read_csv("sales.csv")

try:
    df = load_data()

    # Display the dataset
    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    # Display basic information
    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Records", len(df))

    with col2:
        st.metric("Total Columns", len(df.columns))

    st.success("Dataset loaded successfully!")

except Exception as e:
    st.error(f"Unable to load the dataset: {e}")
    st.info("Check that sales.csv is in the same folder as app.py.")

