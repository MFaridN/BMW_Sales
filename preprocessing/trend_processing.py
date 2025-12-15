import pandas as pd

def build_filter_options(df):
    return {
        "regions": sorted(df['Region'].dropna().unique()),
        "models": sorted(df['Model'].dropna().unique()),
        "fuels": sorted(df['Fuel_Type'].dropna().unique()),
        "transmissions": sorted(df['Transmission'].dropna().unique()),
        "colors": sorted(df['Color'].dropna().unique()),
        "engines": sorted(df['Engine_Category'].dropna().unique())
    }


def apply_trend_filters(df, trend_type, year_range, selections):
    df_filtered = df[
        (df["Year"] >= year_range[0]) &
        (df["Year"] <= year_range[1]) &
        (df['Region'].isin(selections["regions"])) &
        (df['Model'].isin(selections["models"])) &
        (df['Fuel_Type'].isin(selections["fuels"])) &
        (df['Transmission'].isin(selections["transmissions"])) &
        (df['Color'].isin(selections["colors"])) &
        (df['Engine_Category'].isin(selections["engines"]))
    ].copy()

    return df_filtered


def aggregate_trend(df_filtered, trend_type):
    if trend_type == "Global":
        df_plot = df_filtered.groupby("Year")["Sales_Volume"].sum().reset_index()
        group_col = None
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

        df_plot = (
            df_filtered.groupby(["Year", group_col])["Sales_Volume"]
            .sum()
            .reset_index()
        )

    return df_plot, group_col


def compute_kpis(df_filtered):
    return {
        "total_sales": int(df_filtered["Sales_Volume"].sum()),

        "top_region": (
            df_filtered.groupby("Region")["Sales_Volume"].sum().idxmax()
            if not df_filtered.empty else "N/A"
        ),

        "lowest_region": (
            df_filtered.groupby("Region")["Sales_Volume"].sum().idxmin()
            if not df_filtered.empty else "N/A"
        ),

        "top_model": (
            df_filtered.groupby("Model")["Sales_Volume"].sum().idxmax()
            if not df_filtered.empty else "N/A"
        ),

        "latest_year": df_filtered["Year"].max() if not df_filtered.empty else "N/A"
    }

def compute_region_extremes(df_year):
    region_sales = (
        df_year.groupby("Region")["Sales_Volume"]
        .sum()
        .reset_index()
    )

    top_region = region_sales.loc[region_sales["Sales_Volume"].idxmax()]
    low_region = region_sales.loc[region_sales["Sales_Volume"].idxmin()]

    def extract_details(region_name):
        df_r = df_year[df_year["Region"] == region_name]
        return {
            "region": region_name,
            "total_sales": int(df_r["Sales_Volume"].sum()),
            "top_model": df_r.groupby("Model")["Sales_Volume"].sum().idxmax(),
            "top_fuel": df_r.groupby("Fuel_Type")["Sales_Volume"].sum().idxmax(),
            "top_trans": df_r.groupby("Transmission")["Sales_Volume"].sum().idxmax(),
        }

    return {
        "top": extract_details(top_region["Region"]),
        "low": extract_details(low_region["Region"])
    }
