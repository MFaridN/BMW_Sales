import pandas as pd

def preprocess_bmw(df):
    # 1. Lowercase categorical columns
    lowercase_cols = ["Model", "Region", "Color", "Fuel_Type", "Transmission"]
    for col in lowercase_cols:
        df[col] = df[col].str.lower().str.strip()

    # 3. Ensure numeric engine size
    df["Engine_Size_L"] = df["Engine_Size_L"].astype(float)

    # ENGINE SIZE CATEGORY
    if "Engine_Size_L" in df.columns:
        df["Engine_Category"] = pd.cut(
            df["Engine_Size_L"],
            bins=[0, 2.0, 3.0, 10],
            labels=[
                "Small (<2.0L)",
                "Medium (2.0–3.0L)",
                "Large (>3.0L)"
            ],
            include_lowest=True
        )

    REGION_MAP = {
        "asia": "Asia",
        "europe": "Europe",
        "north america": "North America",
        "south america": "South America",
        "africa": "Africa",
        "middle east": "Middle East" 
    }

    df["Region_Map"] = df["Region"].str.lower().map(REGION_MAP)


    # 4. Create aggregated datasets
    df_trend_global = df.groupby("Year")["Sales_Volume"].sum().reset_index()

    df_trend_region = df.groupby(["Year", "Region"])["Sales_Volume"].sum().reset_index()
    df_trend_model = df.groupby(["Year", "Model"])["Sales_Volume"].sum().reset_index()
    df_trend_fuel = df.groupby(["Year", "Fuel_Type"])["Sales_Volume"].sum().reset_index()
    df_trend_trans = df.groupby(["Year", "Transmission"])["Sales_Volume"].sum().reset_index()
    df_trend_color = df.groupby(["Year", "Color"])["Sales_Volume"].sum().reset_index()
    # df_trend_engine = df.groupby(["Year", "Engine_Size_L"])["Sales_Volume"].sum().reset_index()
    df_trend_engine_category = (
        df.groupby(["Year", "Engine_Category"])["Sales_Volume"]
        .sum()
        .reset_index()
    )
    df_region_sales = df.groupby("Region_Map")["Sales_Volume"].sum().reset_index()

    return {
        "clean_df": df,
        "trend_global": df_trend_global,
        "trend_region": df_trend_region,
        "trend_model": df_trend_model,
        "trend_fuel": df_trend_fuel,
        "trend_trans": df_trend_trans,
        "trend_color": df_trend_color,
        # "trend_engine": df_trend_engine,
        "trend_engine_category": df_trend_engine_category,
        "region_distribution": df_region_sales

    }
