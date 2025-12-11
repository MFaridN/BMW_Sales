import streamlit as st

def sidebar_filters():
    st.sidebar.header("Filter Tren Penjualan")

    trend_type = st.sidebar.selectbox(
        "Pilih jenis tren",
        [
            "Global",
            "Region",
            "Model",
            "Fuel Type",
            "Transmission",
            "Color",
            "Engine Size"
        ]
    )

    chart_type = st.sidebar.radio(
        "Pilih tipe grafik",
        ["Line", "Bar"]
    )
    st.sidebar.header("Pengaturan Map")

    
    map_type = st.sidebar.selectbox(
        "Pilih jenis map",
        [
            "Model",
            "Fuel Type",
            "Transmission",
            "Color",
            "Engine Size"
        ]
    )
    
    return trend_type, chart_type, map_type,

