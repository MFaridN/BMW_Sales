import streamlit as st
import pandas as pd
from utils.helpers import load_csv
from preprocessing.preprocess import preprocess_bmw
from visualizations.trend_plots import plot_trend
from visualizations.map_plot import plot_region_map
from visualizations.growth_analysis import show_growth_visualizations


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
st.markdown('<div class="sub-title">Interactive exploration — Trends & Distribution (Dark Theme)</div>', unsafe_allow_html=True)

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
    # Top horizontal filters
    c1, c2, c3, c4 = st.columns([2.5, 2, 2, 2], gap="small")
    with c1:
        trend_type = st.selectbox(
            "Pilih jenis tren",
            ["Global", "Region", "Model", "Fuel Type", "Transmission", "Color", "Engine Size"],
            index=0
        )
    with c2:
        chart_type = st.radio("Tipe Grafik", ["Line", "Bar"], horizontal=True)
    with c3:
        year_min, year_max = int(df_final["Year"].min()), int(df_final["Year"].max())
        years_selected = st.slider("Rentang Tahun", year_min, year_max, (year_min, year_max))
    with c4:
        if st.button("Reset Filters"):
            st.rerun()


    # Build filter widgets (one-row compact)
    # Prepare options
    regions = sorted(df_final['Region'].dropna().unique())
    models = sorted(df_final['Model'].dropna().unique())
    fuels = sorted(df_final['Fuel_Type'].dropna().unique())
    transmissions = sorted(df_final['Transmission'].dropna().unique())
    colors = sorted(df_final['Color'].dropna().unique())
    engines = sorted(df_final['Engine_Category'].dropna().unique())

    f1, f2, f3, f4 = st.columns([2,2,2,2], gap="small")
    # dynamic visible control
    if trend_type == "Region":
        with f1:
            sel_regions = st.multiselect("Region", regions, default=regions)
        # keep other filters full by default
        sel_models = models; sel_fuels = fuels; sel_trans = transmissions; sel_colors = colors; sel_engines = engines

    elif trend_type == "Model":
        with f1:
            sel_models = st.multiselect("Model", models, default=models)
        sel_regions = regions; sel_fuels = fuels; sel_trans = transmissions; sel_colors = colors; sel_engines = engines

    elif trend_type == "Fuel Type":
        with f1:
            sel_fuels = st.multiselect("Fuel Type", fuels, default=fuels)
        sel_regions = regions; sel_models = models; sel_trans = transmissions; sel_colors = colors; sel_engines = engines

    elif trend_type == "Transmission":
        with f1:
            sel_trans = st.multiselect("Transmission", transmissions, default=transmissions)
        sel_regions = regions; sel_models = models; sel_fuels = fuels; sel_colors = colors; sel_engines = engines

    elif trend_type == "Color":
        with f1:
            sel_colors = st.multiselect("Color", colors, default=colors)
        sel_regions = regions; sel_models = models; sel_fuels = fuels; sel_trans = transmissions; sel_engines = engines

    elif trend_type == "Engine Size":
        with f1:
            sel_engines = st.multiselect("Engine Category", engines, default=engines)
        sel_regions = regions; sel_models = models; sel_fuels = fuels; sel_trans = transmissions; sel_colors = colors

    else:  # Global
        sel_regions = regions; sel_models = models; sel_fuels = fuels; sel_trans = transmissions; sel_colors = colors; sel_engines = engines

    # Year range filter applied
    df_filtered = df_final[
        (df_final["Year"] >= years_selected[0]) &
        (df_final["Year"] <= years_selected[1]) &
        (df_final['Region'].isin(sel_regions)) &
        (df_final['Model'].isin(sel_models)) &
        (df_final['Fuel_Type'].isin(sel_fuels)) &
        (df_final['Transmission'].isin(sel_trans)) &
        (df_final['Color'].isin(sel_colors)) &
        (df_final['Engine_Category'].isin(sel_engines))
    ].copy()

    # KPIs row
    k1, k2, k3, k4 = st.columns(4, gap="small")
    total_sales = int(df_filtered["Sales_Volume"].sum())
    top_region = df_filtered.groupby("Region")["Sales_Volume"].sum().idxmax() if not df_filtered.empty else "N/A"
    top_model = df_filtered.groupby("Model")["Sales_Volume"].sum().idxmax() if not df_filtered.empty else "N/A"
    latest_year = df_filtered["Year"].max() if not df_filtered.empty else "N/A"

    k1.metric("Total Sales (selected)", f"{total_sales:,}")
    k2.metric("Top Region", top_region)
    k3.metric("Top Model", top_model)
    k4.metric("Latest Year in Selection", latest_year)

    # Prepare aggregation & plot
    if trend_type == "Global":
        df_plot = df_filtered.groupby("Year")["Sales_Volume"].sum().reset_index()
        fig = plot_trend(df_plot, "Year", "Sales_Volume", chart_type=chart_type)

    else:
        col_map = {
            "Region": "Region",
            "Model": "Model",
            "Fuel Type": "Fuel_Type",
            "Transmission": "Transmission",
            "Color": "Color",
            "Engine Size": "Engine_Category"
        }
        group_col = col_map[trend_type]
        df_plot = df_filtered.groupby(["Year", group_col])["Sales_Volume"].sum().reset_index()
        fig = plot_trend(df_plot, "Year", "Sales_Volume", color=group_col, chart_type=chart_type)

    st.plotly_chart(fig, use_container_width=True, theme="streamlit")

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