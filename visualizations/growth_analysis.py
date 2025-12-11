import plotly.express as px
import pandas as pd
import streamlit as st

# ============================================================
# Function: Hitung Growth (%)
# Growth = (sales_akhir - sales_awal) / sales_awal * 100
# ============================================================
def calculate_growth(df, group_col, year_start, year_end):
    df_start = (
        df[df["Year"] == year_start]
        .groupby(group_col)
        .agg(Start_Sales=("Sales_Volume", "sum"))
        .reset_index()
    )

    df_end = (
        df[df["Year"] == year_end]
        .groupby(group_col)
        .agg(End_Sales=("Sales_Volume", "sum"))
        .reset_index()
    )

    df_growth = df_start.merge(df_end, on=group_col, how="outer").fillna(0)
    df_growth["Growth_Percent"] = (
        (df_growth["End_Sales"] - df_growth["Start_Sales"])
        / df_growth["Start_Sales"]
        .replace({0: None}) * 100
    )

    df_growth["Growth_Percent"] = df_growth["Growth_Percent"].fillna(0)
    return df_growth


# ============================================================
# Function: Generate bar chart (positive)
# ============================================================
def plot_top_growth(df, title, group_label):
    fig = px.bar(
        df,
        x="Growth_Percent",
        y=group_label,
        orientation="h",
        color="Growth_Percent",
        color_continuous_scale="Greens",
        title=title,
        hover_data=["Start_Sales", "End_Sales"]
    )

    fig.update_layout(
        xaxis_title="Growth (%)",
        yaxis_title=group_label,
    )
    return fig


# ============================================================
# Function: Generate bar chart for decline (negative)
# ============================================================
def plot_bottom_growth(df, title, group_label):
    fig = px.bar(
        df,
        x="Growth_Percent",
        y=group_label,
        orientation="h",
        color="Growth_Percent",
        color_continuous_scale="Reds",
        title=title,
        hover_data=["Start_Sales", "End_Sales"]
    )

    fig.update_layout(
        xaxis_title="Growth (%)",
        yaxis_title=group_label
    )
    return fig


# ============================================================
# STREAMLIT MAIN FUNCTION
# ============================================================
def show_growth_visualizations(df_final):
    st.header("📈 Analisis Pertumbuhan Penjualan BMW (2010–2024)")

    col1, col2, col3 = st.columns([2, 2, 2])

    with col1:
        year_start = st.selectbox(
            "Pilih Tahun Awal",
            sorted(df_final["Year"].unique()),
            index=0
        )

    with col2:
        year_end = st.selectbox(
            "Pilih Tahun Akhir",
            sorted(df_final["Year"].unique()),
            index=len(sorted(df_final["Year"].unique())) - 1
        )

    with col3:
        top_n = st.selectbox("Tampilkan Top-N", [5, 10, 15], index=0)

    st.write("---")
    st.subheader("Analisis Berdasarkan Model")

    # ============================================================
    # Growth per Model
    # ============================================================
    df_growth_model = calculate_growth(df_final, "Model", year_start, year_end)

    # Top Growth
    top_model = df_growth_model.sort_values("Growth_Percent", ascending=False).head(top_n)

    # Bottom Growth
    bottom_model = df_growth_model.sort_values("Growth_Percent", ascending=True).head(top_n)

    c1, c2 = st.columns(2)

    with c1:
        st.plotly_chart(
            plot_top_growth(top_model, f"Top {top_n} Model Pertumbuhan Penjualan Tertinggi", "Model"),
            use_container_width=True
        )

    with c2:
        st.plotly_chart(
            plot_bottom_growth(bottom_model, f"Top {top_n} Model Penurunan Terbesar", "Model"),
            use_container_width=True
        )

    st.write("---")
    st.subheader("Analisis Berdasarkan Region")

    # ============================================================
    # Growth per Region
    # ============================================================
    df_growth_region = calculate_growth(df_final, "Region_Map", year_start, year_end)

    top_region = df_growth_region.sort_values("Growth_Percent", ascending=False).head(top_n)
    bottom_region = df_growth_region.sort_values("Growth_Percent", ascending=True).head(top_n)

    c3, c4 = st.columns(2)

    with c3:
        st.plotly_chart(
            plot_top_growth(top_region, f"Top {top_n} Region Pertumbuhan Tertinggi", "Region_Map"),
            use_container_width=True
        )

    with c4:
        st.plotly_chart(
            plot_bottom_growth(bottom_region, f"Top {top_n} Region Penurunan Terbesar", "Region_Map"),
            use_container_width=True
        )

    st.write("---")

    st.info("""
    **Cara membaca grafik:**
    - Growth (%) dihitung dari perubahan penjualan antara tahun awal dan akhir.
    - Grafik kiri menunjukkan pertumbuhan positif terbesar.
    - Grafik kanan menunjukkan penurunan terbesar.
    - Hover pada bar chart untuk melihat detail: penjualan awal, penjualan akhir, dan besar pertumbuhan.
    """)

