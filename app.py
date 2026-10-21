"""
E-commerce Sales Analytics Dashboard
====================================
A clean, interactive, student-friendly data analytics dashboard built with
Python, Pandas, Streamlit, and Plotly.

Created for college data analytics assignment.
"""

import os
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="E-commerce Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 2. Data Loading and Preprocessing
# -----------------------------------------------------------------------------
@st.cache_data
def load_sales_data(filepath="sales.csv"):
    """
    Loads the sales dataset from CSV, performs safe type conversions,
    and calculates essential derived metrics.
    """
    if not os.path.exists(filepath):
        return None, f"Dataset file '{filepath}' was not found. Please ensure it is in the project folder."

    try:
        data = pd.read_csv(filepath)
    except Exception as err:
        return None, f"Could not read dataset: {err}"

    # Clean whitespace from column names
    data.columns = [col.strip() for col in data.columns]

    # Convert numeric fields safely
    numeric_columns = ['Price_USD', 'Stock_Quantity', 'Rating', 'Reviews_Count', 'Discount_Percent']
    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors='coerce').fillna(0)

    # Convert date column if present
    if 'Release_Date' in data.columns:
        data['Release_Date'] = pd.to_datetime(data['Release_Date'], errors='coerce')

    # Convert In_Stock to standard boolean
    if 'In_Stock' in data.columns:
        data['In_Stock'] = data['In_Stock'].astype(bool)

    # Calculate Total Inventory / Potential Sales Value = Price * Quantity
    if 'Price_USD' in data.columns and 'Stock_Quantity' in data.columns:
        data['Total_Value'] = data['Price_USD'] * data['Stock_Quantity']
    else:
        data['Total_Value'] = 0.0

    return data, None


# Load the data
df, load_error = load_sales_data("sales.csv")

# -----------------------------------------------------------------------------
# 3. Handle File Loading Errors Gracefully
# -----------------------------------------------------------------------------
if load_error is not None:
    st.error(f"⚠️ {load_error}")
    st.info("💡 Place your 'sales.csv' file in the same directory as app.py and refresh the page.")
    st.stop()

# -----------------------------------------------------------------------------
# 4. Sidebar Controls & Filters
# -----------------------------------------------------------------------------
st.sidebar.header("🔍 Dashboard Filters")
st.sidebar.write("Use the controls below to filter the dataset in real-time.")

# Category Filter
all_categories = sorted(df['Category'].dropna().unique().tolist()) if 'Category' in df.columns else []
selected_categories = st.sidebar.multiselect(
    "Select Category:",
    options=all_categories,
    default=all_categories,
    help="Filter data by product category"
)

# Stock Availability Filter
stock_filter_option = st.sidebar.selectbox(
    "Stock Availability:",
    options=["All", "In Stock Only", "Out of Stock Only"],
    index=0,
    help="Filter products based on inventory availability"
)

# Product Search Filter
search_query = st.sidebar.text_input(
    "Search Product:",
    placeholder="e.g., Laptop, Mouse...",
    help="Search by product name"
)

# Date Range Filter (based on Release_Date)
has_valid_dates = 'Release_Date' in df.columns and df['Release_Date'].notna().any()
selected_date_range = None

if has_valid_dates:
    min_date = df['Release_Date'].min().date()
    max_date = df['Release_Date'].max().date()
    selected_date_range = st.sidebar.date_input(
        "Release Date Range:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        help="Filter products released within a specific date window"
    )
else:
    st.sidebar.caption("ℹ️ Release date filtering unavailable (no valid dates).")

# Reset Filters Button
if st.sidebar.button("🔄 Reset All Filters", use_container_width=True):
    # Rerunning without query parameters restores default selections
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.caption("🎓 **Project**: E-commerce Sales Analytics  \n🛠️ **Tech**: Streamlit & Plotly")

# -----------------------------------------------------------------------------
# 5. Filter Data
# -----------------------------------------------------------------------------
filtered_df = df.copy()

# Apply Category filter
if selected_categories and 'Category' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]
elif not selected_categories:
    # If user clears all categories, show empty
    filtered_df = filtered_df.iloc[0:0]

# Apply Stock Availability filter
if stock_filter_option == "In Stock Only" and 'In_Stock' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['In_Stock'] == True]
elif stock_filter_option == "Out of Stock Only" and 'In_Stock' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['In_Stock'] == False]

# Apply Product Search filter
if search_query.strip() and 'Product_Name' in filtered_df.columns:
    filtered_df = filtered_df[
        filtered_df['Product_Name'].astype(str).str.contains(search_query.strip(), case=False, na=False)
    ]

# Apply Date Range filter
if has_valid_dates and selected_date_range:
    if isinstance(selected_date_range, (tuple, list)):
        if len(selected_date_range) == 2:
            start_date, end_date = selected_date_range
            filtered_df = filtered_df[
                (filtered_df['Release_Date'].dt.date >= start_date) &
                (filtered_df['Release_Date'].dt.date <= end_date)
            ]
        elif len(selected_date_range) == 1:
            start_date = selected_date_range[0]
            filtered_df = filtered_df[filtered_df['Release_Date'].dt.date >= start_date]

# -----------------------------------------------------------------------------
# 6. Main Header
# -----------------------------------------------------------------------------
st.title("📊 E-commerce Sales Analytics Dashboard")
st.markdown(
    "Welcome to the **E-commerce Sales Analytics Dashboard**. "
    "Explore product catalog metrics, inventory values, category distributions, "
    "and release timelines using interactive charts."
)
st.markdown("---")

# -----------------------------------------------------------------------------
# 7. Summary Cards (KPI Metrics)
# -----------------------------------------------------------------------------
st.subheader("📌 Key Performance Indicators")

total_products = len(filtered_df)
total_value = filtered_df['Total_Value'].sum() if 'Total_Value' in filtered_df.columns else 0.0
total_quantity = int(filtered_df['Stock_Quantity'].sum()) if 'Stock_Quantity' in filtered_df.columns else 0
avg_rating = filtered_df['Rating'].mean() if ('Rating' in filtered_df.columns and total_products > 0) else 0.0
avg_price = filtered_df['Price_USD'].mean() if ('Price_USD' in filtered_df.columns and total_products > 0) else 0.0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        label="💰 Total Inventory Value",
        value=f"${total_value:,.2f}",
        help="Sum of (Price × Stock Quantity) for currently filtered products."
    )

with kpi2:
    st.metric(
        label="📦 Filtered Products",
        value=f"{total_products}",
        help="Total number of distinct products matching selected filters."
    )

with kpi3:
    st.metric(
        label="🔢 Total Units in Stock",
        value=f"{total_quantity:,}",
        help="Total units available across filtered products."
    )

with kpi4:
    st.metric(
        label="⭐ Average Rating",
        value=f"{avg_rating:.1f} / 5.0" if total_products > 0 else "N/A",
        help="Average customer review rating out of 5 stars."
    )

st.markdown("---")

# -----------------------------------------------------------------------------
# 8. Empty Filter State Guard
# -----------------------------------------------------------------------------
if filtered_df.empty:
    st.warning("⚠️ No products match your selected filters. Please adjust your filters or click **'Reset All Filters'** in the sidebar.")
    st.stop()

# -----------------------------------------------------------------------------
# 9. Charts Section (Grid Layout)
# -----------------------------------------------------------------------------
st.subheader("📈 Interactive Visualizations")

# Define a consistent, professional 3-color palette
PALETTE = ["#2b5c8f", "#2a9d8f", "#e76f51"]

# Row 1: Category Bar Chart & Category Share Pie Chart
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    # Bar Chart: Total Value by Category
    category_summary = (
        filtered_df.groupby('Category')['Total_Value']
        .sum()
        .reset_index()
        .sort_values(by='Total_Value', ascending=False)
    )
    fig_bar_cat = px.bar(
        category_summary,
        x='Category',
        y='Total_Value',
        color='Category',
        text_auto='.2s',
        title="Total Inventory Value by Category ($)",
        labels={'Total_Value': 'Total Value ($)', 'Category': 'Category'},
        color_discrete_sequence=PALETTE
    )
    fig_bar_cat.update_layout(
        showlegend=False,
        xaxis_title="Category",
        yaxis_title="Total Value (USD)",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_bar_cat, use_container_width=True)

with col_chart2:
    # Donut Chart: Inventory Value Distribution by Category
    fig_pie_cat = px.pie(
        filtered_df,
        names='Category',
        values='Total_Value',
        title="Inventory Value Share by Category",
        hole=0.4,
        color_discrete_sequence=PALETTE
    )
    fig_pie_cat.update_layout(
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_pie_cat, use_container_width=True)

# Row 2: Top Products & Release Timeline
col_chart3, col_chart4 = st.columns(2)

with col_chart3:
    # Horizontal Bar Chart: Top Products by Value
    top_products = filtered_df.sort_values(by='Total_Value', ascending=True).tail(8)
    fig_top = px.bar(
        top_products,
        x='Total_Value',
        y='Product_Name',
        orientation='h',
        title="Top Products by Total Inventory Value ($)",
        labels={'Total_Value': 'Value (USD)', 'Product_Name': 'Product'},
        text_auto='.2s',
        color_discrete_sequence=[PALETTE[0]]
    )
    fig_top.update_layout(
        xaxis_title="Total Value (USD)",
        yaxis_title="Product Name",
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_top, use_container_width=True)

with col_chart4:
    # Line Chart: Product Release Timeline & Price
    if has_valid_dates and filtered_df['Release_Date'].notna().any():
        timeline_df = filtered_df.dropna(subset=['Release_Date']).sort_values(by='Release_Date')
        fig_line = px.line(
            timeline_df,
            x='Release_Date',
            y='Price_USD',
            markers=True,
            hover_name='Product_Name',
            title="Product Release Timeline & Price ($)",
            labels={'Release_Date': 'Release Date', 'Price_USD': 'Price ($)'},
            color_discrete_sequence=[PALETTE[1]]
        )
        fig_line.update_layout(
            xaxis_title="Release Date",
            yaxis_title="Unit Price (USD)",
            margin=dict(l=20, r=20, t=40, b=20)
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Release date trend chart is not available with the current filter selection.")

# Row 3: Ratings vs Reviews (Scatter Plot)
st.markdown("#### 🎯 Customer Sentiment: Ratings vs. Review Count")
fig_scatter = px.scatter(
    filtered_df,
    x='Rating',
    y='Reviews_Count',
    size='Price_USD',
    color='Category',
    hover_name='Product_Name',
    title="Product Ratings vs. Reviews Count (Bubble Size = Price)",
    labels={'Rating': 'Customer Rating (out of 5)', 'Reviews_Count': 'Number of Reviews'},
    color_discrete_sequence=PALETTE
)
fig_scatter.update_layout(
    xaxis=dict(range=[3.5, 5.0]),
    margin=dict(l=20, r=20, t=40, b=20)
)
st.plotly_chart(fig_scatter, use_container_width=True)

st.markdown("---")

# -----------------------------------------------------------------------------
# 10. Data Table & CSV Download Section
# -----------------------------------------------------------------------------
st.subheader("📋 Dataset Explorer")
st.write(f"Showing **{len(filtered_df)}** of **{len(df)}** records matching the filter criteria.")

# Format columns for display
display_df = filtered_df.copy()
if 'Release_Date' in display_df.columns:
    display_df['Release_Date'] = display_df['Release_Date'].dt.strftime('%Y-%m-%d')
if 'Total_Value' in display_df.columns:
    display_df['Total_Value'] = display_df['Total_Value'].apply(lambda x: f"${x:,.2f}")
if 'Price_USD' in display_df.columns:
    display_df['Price_USD'] = display_df['Price_USD'].apply(lambda x: f"${x:,.2f}")

st.dataframe(display_df, use_container_width=True, hide_index=True)

# CSV Download button for filtered data
csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=csv_bytes,
    file_name="filtered_ecommerce_sales.csv",
    mime="text/csv",
    help="Click to download the current filtered dataset as a CSV file"
)

# -----------------------------------------------------------------------------
# 11. Notes for College Faculty & Presentation
# -----------------------------------------------------------------------------
with st.expander("ℹ️ College Assignment Presentation Notes (Click to expand)"):
    st.markdown(
        """
        ### Project Overview
        - **Project Name:** E-commerce Sales Analytics Dashboard
        - **Course Level:** College / Beginner Data Analytics
        - **Technologies Used:** Python, Pandas, Streamlit, Plotly Express
        
        ### Dataset Details
        - **Source:** Kaggle E-commerce Product Inventory & Sales Dataset (`sales.csv`)
        - **Records:** 10 product items across 3 categories (*Electronics*, *Accessories*, *Home Office*)
        - **Key Columns:** `Product_ID`, `Product_Name`, `Category`, `Price_USD`, `Stock_Quantity`, `Rating`, `Reviews_Count`, `In_Stock`, `Release_Date`, `Discount_Percent`
        
        ### Derived Metrics & Formulas
        - **Total Inventory Value:** `Price_USD × Stock_Quantity`
        - **Average Rating:** `Mean of Rating column`
        - **Total Quantity:** `Sum of Stock_Quantity column`
        
        ### Handling of Missing Columns
        - In accordance with academic honesty and real data analytics practices, missing attributes like `Profit` or `Region/Country` were **not fabricated** with fake data. Instead, the dashboard focuses on the verified fields provided in the dataset.
        """
    )
