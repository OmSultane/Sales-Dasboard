"""
E-commerce Sales Analytics Dashboard
====================================
A clean, compact, student-friendly data analytics dashboard built with
Python, Pandas, Streamlit, and Plotly.

Created for college data analytics assignment.
"""

import os
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------------
# 1. Page Configuration & Custom Compact Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="E-commerce Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom scoped CSS to tighten whitespace, reduce excess margins, and style cards
st.markdown(
    """
    <style>
    /* 1. Main container: Remove huge default Streamlit top & bottom padding */
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2rem !important;
        padding-left: 2rem !important;
        padding-right: 2rem !important;
        max-width: 96% !important;
    }

    /* 2. Compact header styling */
    .dashboard-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.6rem;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid #e2e8f0;
    }
    .dashboard-title {
        font-size: 1.55rem;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
        line-height: 1.2;
    }
    .dashboard-subtitle {
        font-size: 0.85rem;
        color: #64748b;
        margin-top: 0.2rem;
        margin-bottom: 0;
    }
    .dashboard-badge {
        font-size: 0.8rem;
        color: #475569;
        background-color: #f1f5f9;
        padding: 4px 10px;
        border-radius: 6px;
        border: 1px solid #cbd5e1;
    }

    /* 3. Section Titles */
    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #1e293b;
        margin-top: 0.7rem;
        margin-bottom: 0.4rem;
    }

    /* 4. Compact Metric Summary Cards */
    [data-testid="stMetric"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 10px 14px !important;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
    }
    [data-testid="stMetricLabel"] p {
        font-size: 0.76rem !important;
        font-weight: 600 !important;
        color: #64748b !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-bottom: 2px !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
        font-weight: 700 !important;
        color: #0f172a !important;
    }

    /* 5. Filter Panel Controls */
    label[data-testid="stWidgetLabel"] p {
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        color: #475569 !important;
        margin-bottom: 3px !important;
    }
    div[data-testid="stTextInput"], div[data-testid="stSelectbox"], 
    div[data-testid="stMultiSelect"], div[data-testid="stDateInput"] {
        margin-bottom: 0 !important;
    }

    /* 6. Reset Button Styling */
    div[data-testid="stButton"] button {
        border-radius: 6px;
        font-size: 0.82rem;
        padding: 0.4rem 0.6rem;
        border: 1px solid #cbd5e1;
        background-color: #f8fafc;
        color: #334155;
        transition: all 0.15s ease;
    }
    div[data-testid="stButton"] button:hover {
        background-color: #e2e8f0;
        border-color: #94a3b8;
        color: #0f172a;
    }

    /* 7. Plotly Chart Containers */
    .js-plotly-plot {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        background-color: #ffffff;
        padding: 4px;
    }

    /* 8. Download Button */
    div[data-testid="stDownloadButton"] button {
        border-radius: 6px;
        font-size: 0.8rem;
        padding: 0.35rem 0.7rem;
    }
    </style>
    """,
    unsafe_allow_html=True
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


# Load the dataset
df, load_error = load_sales_data("sales.csv")

# -----------------------------------------------------------------------------
# 3. Handle File Loading Errors Gracefully
# -----------------------------------------------------------------------------
if load_error is not None:
    st.error(f"⚠️ {load_error}")
    st.info("💡 Place your 'sales.csv' file in the same directory as app.py and refresh the page.")
    st.stop()

# -----------------------------------------------------------------------------
# 4. Header Section (Compact, No Wasted Space)
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="dashboard-header">
        <div>
            <h1 class="dashboard-title">📊 E-commerce Sales Analytics Dashboard</h1>
            <p class="dashboard-subtitle">Product catalog, inventory valuation, and category performance analysis</p>
        </div>
        <div class="dashboard-badge">
            🎓 <b>Assignment Project</b> &nbsp;|&nbsp; 🟢 <b>Data Active</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# 5. Compact Horizontal Filters Panel (Top of Page)
# -----------------------------------------------------------------------------
all_categories = sorted(df['Category'].dropna().unique().tolist()) if 'Category' in df.columns else []
has_valid_dates = 'Release_Date' in df.columns and df['Release_Date'].notna().any()
min_date = df['Release_Date'].min().date() if has_valid_dates else None
max_date = df['Release_Date'].max().date() if has_valid_dates else None

with st.container(border=True):
    col_f1, col_f2, col_f3, col_f4, col_f5 = st.columns([2.4, 1.8, 2.3, 2.3, 1.1])

    with col_f1:
        selected_categories = st.multiselect(
            "Category",
            options=all_categories,
            default=all_categories,
            key="cat_filter",
            help="Filter by product category"
        )

    with col_f2:
        stock_filter_option = st.selectbox(
            "Stock Status",
            options=["All", "In Stock Only", "Out of Stock Only"],
            index=0,
            key="stock_filter",
            help="Filter by inventory availability"
        )

    with col_f3:
        if has_valid_dates:
            selected_date_range = st.date_input(
                "Release Date Window",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="date_filter",
                help="Filter by product launch dates"
            )
        else:
            selected_date_range = None
            st.caption("No date column")

    with col_f4:
        search_query = st.text_input(
            "Search Product",
            placeholder="Search by name...",
            key="search_filter",
            help="Search product name"
        )

    with col_f5:
        # Spacing to align Reset button baseline with inputs
        st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
        if st.button("🔄 Reset", use_container_width=True, help="Reset all filters to defaults"):
            for key in ["cat_filter", "stock_filter", "date_filter", "search_filter"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

# -----------------------------------------------------------------------------
# 6. Apply Filters to Dataset
# -----------------------------------------------------------------------------
filtered_df = df.copy()

# 1. Category Filter
if selected_categories and 'Category' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['Category'].isin(selected_categories)]
elif not selected_categories:
    filtered_df = filtered_df.iloc[0:0]

# 2. Stock Availability Filter
if stock_filter_option == "In Stock Only" and 'In_Stock' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['In_Stock'] == True]
elif stock_filter_option == "Out of Stock Only" and 'In_Stock' in filtered_df.columns:
    filtered_df = filtered_df[filtered_df['In_Stock'] == False]

# 3. Product Search
if search_query.strip() and 'Product_Name' in filtered_df.columns:
    filtered_df = filtered_df[
        filtered_df['Product_Name'].astype(str).str.contains(search_query.strip(), case=False, na=False)
    ]

# 4. Date Range Filter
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
# 7. Summary Cards (Compact, Evenly Aligned Row)
# -----------------------------------------------------------------------------
total_products = len(filtered_df)
total_value = filtered_df['Total_Value'].sum() if 'Total_Value' in filtered_df.columns else 0.0
total_quantity = int(filtered_df['Stock_Quantity'].sum()) if 'Stock_Quantity' in filtered_df.columns else 0
avg_rating = filtered_df['Rating'].mean() if ('Rating' in filtered_df.columns and total_products > 0) else 0.0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    st.metric(
        label="Total Inventory Value",
        value=f"${total_value:,.2f}",
        help="Sum of (Price × Stock Quantity) for currently filtered products."
    )

with kpi2:
    st.metric(
        label="Filtered Products",
        value=f"{total_products}",
        help="Number of distinct products matching selected filters."
    )

with kpi3:
    st.metric(
        label="Total Units in Stock",
        value=f"{total_quantity:,}",
        help="Total inventory quantity available for selected products."
    )

with kpi4:
    st.metric(
        label="Average Rating",
        value=f"{avg_rating:.1f} / 5.0" if total_products > 0 else "N/A",
        help="Average customer review rating out of 5 stars."
    )

# -----------------------------------------------------------------------------
# 8. Empty Filter State Guard
# -----------------------------------------------------------------------------
if filtered_df.empty:
    st.warning("⚠️ No products match your selected filters. Please adjust the filters above or click **'Reset'**.")
    st.stop()

# -----------------------------------------------------------------------------
# 9. Charts Section (Consistent 2-Column Grid Layout)
# -----------------------------------------------------------------------------
st.markdown("<div class='section-title'>📈 Analytics Overview</div>", unsafe_allow_html=True)

# Restrained, professional 3-color palette
PALETTE = ["#1e40af", "#0d9488", "#d97706"]

# Row 1: Category Value (Bar) & Category Share (Donut)
col_c1, col_c2 = st.columns(2)

with col_c1:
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
        title="Inventory Value by Category ($)",
        labels={'Total_Value': 'Value ($)', 'Category': 'Category'},
        color_discrete_sequence=PALETTE,
        height=280
    )
    fig_bar_cat.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title="Value ($)",
        title=dict(font=dict(size=13, color="#1e293b")),
        font=dict(size=11, color="#475569"),
        margin=dict(l=15, r=15, t=35, b=15)
    )
    st.plotly_chart(fig_bar_cat, use_container_width=True)

with col_c2:
    fig_pie_cat = px.pie(
        filtered_df,
        names='Category',
        values='Total_Value',
        title="Category Value Distribution",
        hole=0.45,
        color_discrete_sequence=PALETTE,
        height=280
    )
    fig_pie_cat.update_layout(
        title=dict(font=dict(size=13, color="#1e293b")),
        font=dict(size=11, color="#475569"),
        legend=dict(orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5),
        margin=dict(l=15, r=15, t=35, b=15)
    )
    st.plotly_chart(fig_pie_cat, use_container_width=True)

# Row 2: Top Products (Horizontal Bar) & Release Timeline (Line)
col_c3, col_c4 = st.columns(2)

with col_c3:
    top_products = filtered_df.sort_values(by='Total_Value', ascending=True).tail(6)
    fig_top = px.bar(
        top_products,
        x='Total_Value',
        y='Product_Name',
        orientation='h',
        title="Top Products by Total Value ($)",
        labels={'Total_Value': 'Value ($)', 'Product_Name': 'Product'},
        text_auto='.2s',
        color_discrete_sequence=[PALETTE[0]],
        height=280
    )
    fig_top.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        title=dict(font=dict(size=13, color="#1e293b")),
        font=dict(size=11, color="#475569"),
        margin=dict(l=15, r=15, t=35, b=15)
    )
    st.plotly_chart(fig_top, use_container_width=True)

with col_c4:
    if has_valid_dates and filtered_df['Release_Date'].notna().any():
        timeline_df = filtered_df.dropna(subset=['Release_Date']).sort_values(by='Release_Date')
        fig_line = px.line(
            timeline_df,
            x='Release_Date',
            y='Price_USD',
            markers=True,
            hover_name='Product_Name',
            title="Product Release Timeline & Price ($)",
            labels={'Release_Date': 'Date', 'Price_USD': 'Price ($)'},
            color_discrete_sequence=[PALETTE[1]],
            height=280
        )
        fig_line.update_layout(
            xaxis_title=None,
            yaxis_title="Price ($)",
            title=dict(font=dict(size=13, color="#1e293b")),
            font=dict(size=11, color="#475569"),
            margin=dict(l=15, r=15, t=35, b=15)
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Release date timeline not available for current selection.")

# Row 3: Customer Ratings vs Reviews Count (Scatter Plot)
fig_scatter = px.scatter(
    filtered_df,
    x='Rating',
    y='Reviews_Count',
    size='Price_USD',
    color='Category',
    hover_name='Product_Name',
    title="Customer Ratings vs. Review Count (Bubble Size = Price)",
    labels={'Rating': 'Customer Rating (out of 5)', 'Reviews_Count': 'Number of Reviews'},
    color_discrete_sequence=PALETTE,
    height=290
)
fig_scatter.update_layout(
    xaxis=dict(range=[3.8, 5.0]),
    title=dict(font=dict(size=13, color="#1e293b")),
    font=dict(size=11, color="#475569"),
    legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
    margin=dict(l=15, r=15, t=35, b=20)
)
st.plotly_chart(fig_scatter, use_container_width=True)

# -----------------------------------------------------------------------------
# 10. Data Table & CSV Download Section (Compact Header Row)
# -----------------------------------------------------------------------------
tbl_head_left, tbl_head_right = st.columns([3, 1])

with tbl_head_left:
    st.markdown(
        f"<div class='section-title'>📋 Product Records Explorer "
        f"<span style='font-size:0.8rem; font-weight:normal; color:#64748b;'>({len(filtered_df)} of {len(df)} records)</span></div>",
        unsafe_allow_html=True
    )

with tbl_head_right:
    csv_bytes = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Export CSV",
        data=csv_bytes,
        file_name="filtered_ecommerce_sales.csv",
        mime="text/csv",
        use_container_width=True,
        help="Download currently filtered records as CSV"
    )

# Format columns neatly for presentation
display_df = filtered_df.copy()
if 'Release_Date' in display_df.columns:
    display_df['Release_Date'] = display_df['Release_Date'].dt.strftime('%Y-%m-%d')
if 'Total_Value' in display_df.columns:
    display_df['Total_Value'] = display_df['Total_Value'].apply(lambda x: f"${x:,.2f}")
if 'Price_USD' in display_df.columns:
    display_df['Price_USD'] = display_df['Price_USD'].apply(lambda x: f"${x:,.2f}")

st.dataframe(display_df, use_container_width=True, hide_index=True, height=220)

# -----------------------------------------------------------------------------
# 11. Notes for College Faculty & Presentation
# -----------------------------------------------------------------------------
with st.expander("ℹ️ College Assignment Presentation Notes (Click to expand)"):
    st.markdown(
        """
        - **Project Name:** E-commerce Sales Analytics Dashboard
        - **Course Level:** College / Beginner Data Analytics
        - **Tech Stack:** Python, Pandas (Data Processing), Streamlit (UI Framework), Plotly Express (Interactive Charts)
        - **Dataset Source:** Kaggle E-commerce Product Inventory & Sales Dataset (`sales.csv`)
        - **Key Formula:** $\\text{Total Inventory Value} = \\text{Price\\_USD} \\times \\text{Stock\\_Quantity}$
        - **Data Integrity:** Missing attributes such as *Profit* or *Region* were not fabricated with fake data; the dashboard strictly adheres to the verified columns provided in `sales.csv`.
        """
    )
