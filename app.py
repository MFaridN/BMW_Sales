import streamlit as st
import pandas as pd
from utils.helpers import load_csv
from preprocessing.preprocess import preprocess_bmw
from visualizations.trend_plots import plot_trend
from visualizations.map_plot import plot_region_map
from visualizations.growth_analysis import show_growth_visualizations
from preprocessing.trend_processing import (
    build_filter_options,
    apply_trend_filters,
    aggregate_trend,
    compute_kpis
)

st.set_page_config(
    page_title="BMW Sales Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---- Custom minimal dark CSS ----
st.markdown(
    """
    <style>
    .stApp { background-color: #0e1117; color: #d1d5db; }
    .css-1d391kg { background-color: #0e1117; }
    .stButton>button { border-radius: 8px; }
    .big-title { font-size:28px; font-weight:700; color: #ffffff; margin-bottom:6px; }
    .sub-title { color:#9aa4b2; margin-top:0; margin-bottom:12px; }
    .stMetric { color: #ffffff; }
    </style>
    """,
    unsafe_allow_html=True,
)

# st.markdown("### 📂 Upload Dataset BMW")
# uploaded = st.file_uploader(
#     "Upload CSV BMW Sales",
#     type=["csv"]
# )

# if uploaded is None:
#     st.info("⬆️ Silakan upload file CSV untuk menampilkan dashboard.")
#     st.stop()

# Header
st.markdown('<div class="big-title">BMW Sales Analytics Dashboard</div>', unsafe_allow_html=True)
# st.markdown('<div class="sub-title">Interactive exploration — Trends & Distribution (Dark Theme)</div>', unsafe_allow_html=True)

# Load & preprocess
df = load_csv("Dataset/BMW sales data (2010-2024).csv")
# df = pd.read_csv(uploaded)
processed = preprocess_bmw(df)
df_final = processed["clean_df"]

# Ensure types
df_final["Year"] = pd.to_numeric(df_final["Year"], errors="coerce").astype(int)
df_final["Sales_Volume"] = pd.to_numeric(df_final["Sales_Volume"], errors="coerce").fillna(0)

# Tabs
tab_trend, tab_map, tab_growth = st.tabs(["Trend Penjualan", "Map Distribusi", "Growth Analysis"])

# -------------------
# Tab: Tren Penjualan
# -------------------
with tab_trend:

    # FILTER BAR (atas)
    c1, c2, c3, c4 = st.columns([2.5,2,2,2], gap="small")
    with c1:
        trend_type = st.selectbox(
            "Pilih jenis tren",
            ["Global", "Region", "Model", "Fuel Type", "Transmission", "Color", "Engine Size"]
        )
    with c2:
        chart_type = st.radio("Tipe Grafik", ["Line", "Bar"], horizontal=True)
    with c3:
        year_min, year_max = int(df_final["Year"].min()), int(df_final["Year"].max())
        years_selected = st.slider("Rentang Tahun", year_min, year_max, (year_min, year_max))
    with c4:
        if st.button("Reset Filters"):
            st.rerun()

    # ---------------------
    # OPTIONS (diambil dari fungsi)
    # ---------------------
    opts = build_filter_options(df_final)

    # Menentukan filter spesifik dinamika berdasarkan jenis trend
    f1, _, _, _ = st.columns(4, gap="small")

    selections = {
        "regions": opts["regions"],
        "models": opts["models"],
        "fuels": opts["fuels"],
        "transmissions": opts["transmissions"],
        "colors": opts["colors"],
        "engines": opts["engines"]
    }

    with f1:
        if trend_type == "Region":
            selections["regions"] = st.multiselect("Region", opts["regions"], default=opts["regions"])
        elif trend_type == "Model":
            selections["models"] = st.multiselect("Model", opts["models"], default=opts["models"])
        elif trend_type == "Fuel Type":
            selections["fuels"] = st.multiselect("Fuel Type", opts["fuels"], default=opts["fuels"])
        elif trend_type == "Transmission":
            selections["transmissions"] = st.multiselect("Transmission", opts["transmissions"], default=opts["transmissions"])
        elif trend_type == "Color":
            selections["colors"] = st.multiselect("Color", opts["colors"], default=opts["colors"])
        elif trend_type == "Engine Size":
            selections["engines"] = st.multiselect("Engine Category", opts["engines"], default=opts["engines"])

    # ---------------------
    # APPLY FILTERS (fungsi)
    # ---------------------
    df_filtered = apply_trend_filters(df_final, trend_type, years_selected, selections)

    # ---------------------
    # KPI (fungsi)
    # ---------------------
    kpi = compute_kpis(df_filtered)
    k1, k2, k3, k4, k5 = st.columns(5, gap="small")

    k1.metric("Total Sales", f"{kpi['total_sales']:,}")
    k2.metric("Top Region", kpi["top_region"])
    k3.metric("Lowest Region", kpi["lowest_region"])
    k4.metric("Top Model", kpi["top_model"])
    k5.metric("Latest Year", kpi["latest_year"])
    # ---------------------
    # AGGREGATION (fungsi)
    # ---------------------
    df_plot, group_col = aggregate_trend(df_filtered, trend_type)

    # ---------------------
    # VISUALIZE
    # ---------------------
    fig = plot_trend(
        df_plot,
        x="Year",
        y="Sales_Volume",
        color=group_col,
        chart_type=chart_type
    )

    st.plotly_chart(fig, use_container_width=True)

# -------------------
# Tab: Map Distribusi
# -------------------
with tab_map:
    # Top bar for map filters
    m1, m2, m3 = st.columns([2.5, 2.5, 1], gap="small")
    with m1:
        map_year = st.selectbox("Pilih Tahun", sorted(df_final["Year"].unique()), index=len(sorted(df_final["Year"].unique()))-1)
    with m2:
        map_type = st.selectbox("Pilih Jenis Map", ["Model", "Fuel Type", "Transmission", "Color", "Engine Size"])
    with m3:
        if st.button("Refresh Map"):
            st.rerun()


    # Map aggregation (only year + map_type)
    map_column_dict = {
        "Model": "Model",
        "Fuel Type": "Fuel_Type",
        "Transmission": "Transmission",
        "Color": "Color",
        "Engine Size": "Engine_Category"
    }
    map_column = map_column_dict[map_type]

    df_map = df_final[df_final["Year"] == map_year]
    df_region = (
        df_map.groupby(["Region_Map", map_column])
        .agg(Sales_Volume=("Sales_Volume", "sum"))
        .reset_index()
    )

    # Cari kategori tertinggi per region
    df_top = (
        df_region.sort_values(["Region_Map", "Sales_Volume"], ascending=[True, False])
        .groupby("Region_Map")
        .first()
        .reset_index()[["Region_Map", map_column]]
    )

    df_top = df_top.rename(columns={map_column: "Top_Category"})

    # Gabungkan dengan df_region agregat per region total saja
    df_region_total = (
        df_region.groupby("Region_Map")["Sales_Volume"].sum().reset_index()
    )

    df_region_final = df_region_total.merge(df_top, on="Region_Map", how="left")

    st.subheader(f"Peta Distribusi Penjualan BMW Tahun {map_year} Berdasarkan {map_type}")
    fig_map = plot_region_map(df_region_final, map_type)
    st.plotly_chart(fig_map, use_container_width=True, theme="streamlit")


with tab_growth:
    show_growth_visualizations(df_final)