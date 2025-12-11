import plotly.express as px
import pandas as pd

# Representative countries per region (extend as needed)
REGION_TO_COUNTRIES = {
    "Asia": [
        "Afghanistan", "Bangladesh", "Bhutan", "Brunei", "Cambodia", 
        "China", "East Timor (Timor-Leste)", "India", "Indonesia", "Japan", 
        "Kazakhstan", "Kyrgyzstan", "Laos", "Malaysia", "Maldives", 
        "Mongolia", "Myanmar", "Nepal", "North Korea", "Pakistan", 
        "Philippines", "Singapore", "South Korea", "Sri Lanka", "Taiwan", 
        "Tajikistan", "Thailand", "Turkmenistan", "Uzbekistan", "Vietnam"
    ],
    "Middle East": [
        "Bahrain", "Cyprus", "Iran", "Iraq", "Israel", "Jordan", 
        "Kuwait", "Lebanon", "Oman", "Palestine", "Qatar", 
        "Saudi Arabia", "Syria", "Turkey", "United Arab Emirates", "Yemen"
    ],
    "Europe": [
        "Albania", "Andorra", "Armenia", "Austria", "Azerbaijan", 
        "Belarus", "Belgium", "Bosnia and Herzegovina", "Bulgaria", 
        "Croatia", "Czech Republic", "Denmark", "Estonia", "Finland", 
        "France", "Georgia", "Germany", "Greece", "Hungary", 
        "Iceland", "Ireland", "Italy", "Kosovo", "Latvia", 
        "Liechtenstein", "Lithuania", "Luxembourg", "Malta", "Moldova", 
        "Monaco", "Montenegro", "Netherlands", "North Macedonia", 
        "Norway", "Poland", "Portugal", "Romania", "Russia", 
        "San Marino", "Serbia", "Slovakia", "Slovenia", "Spain", 
        "Sweden", "Switzerland", "Ukraine", "United Kingdom", "Vatican City"
    ],
    "North America": [
        "Antigua and Barbuda", "Bahamas", "Barbados", "Belize", "Canada", 
        "Costa Rica", "Cuba", "Dominica", "Dominican Republic", "El Salvador", 
        "Grenada", "Guatemala", "Haiti", "Honduras", "Jamaica", 
        "Mexico", "Nicaragua", "Panama", "Saint Kitts and Nevis", 
        "Saint Lucia", "Saint Vincent and the Grenadines", 
        "Trinidad and Tobago", "United States"
    ],
    "South America": [
        "Argentina", "Bolivia", "Brazil", "Chile", "Colombia", 
        "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", 
        "Uruguay", "Venezuela"
    ],
    "Africa": [
        "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", 
        "Burundi", "Cabo Verde", "Cameroon", "Central African Republic", 
        "Chad", "Comoros", "Democratic Republic of the Congo", "Republic of the Congo", 
        "Djibouti", "Egypt", "Equatorial Guinea", "Eritrea", "Eswatini", 
        "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", 
        "Guinea-Bissau", "Ivory Coast", "Kenya", "Lesotho", "Liberia", 
        "Libya", "Madagascar", "Malawi", "Mali", "Mauritania", 
        "Mauritius", "Morocco", "Mozambique", "Namibia", "Niger", 
        "Nigeria", "Rwanda", "Sao Tome and Principe", "Senegal", 
        "Seychelles", "Sierra Leone", "Somalia", "South Africa", 
        "South Sudan", "Sudan", "Tanzania", "Togo", "Tunisia", 
        "Uganda", "Zambia", "Zimbabwe"
    ]
}

def plot_region_map(df, map_type):
    # df expected columns: Region_Map, Sales_Volume, Top_Category
    rows = []
    for _, r in df.iterrows():
        region = r.get("Region_Map")
        sales = r.get("Sales_Volume", 0)
        top_cat = r.get("Top_Category")

        countries = REGION_TO_COUNTRIES.get(region, [])
        if not countries:
            continue

        per_country = sales / len(countries) if len(countries) > 0 else 0
        for c in countries:
            rows.append({
                "country": c,
                "Region_Map": region,
                "Sales_Volume": per_country,
                "Top_Category": top_cat
            })

    if len(rows) == 0:
        return px.choropleth(title="No data to display")

    df_expanded = pd.DataFrame(rows)

    # fig = px.choropleth(
    #     df_expanded,
    #     locations="country",
    #     locationmode="country names",
    #     color="Sales_Volume",
    #     hover_name="Region_Map",
    #     color_continuous_scale="Blues",
    #     custom_data=["Top_Category", "Sales_Volume"]
    # )

    fig = px.choropleth(
        df_expanded,
        locations="country",
        locationmode="country names",
        color="Sales_Volume",
        hover_name="country",
        color_continuous_scale="Blues",
        custom_data=["Top_Category", "Sales_Volume", "country", "Region_Map"],
        labels={"Sales_Volume": "Sales Volume"},
        title="Distribusi Penjualan BMW per Negara (Representatif Region)"
    )

    hover_lines = [
        "<b>%{customdata[2]}</b>",             # country
        "Region: %{customdata[3]}",            # region name
        "Total Sales: %{customdata[1]:,.0f}",  # sales formatted
        f"Top {map_type}: %{{customdata[0]}}"  # top category
    ]
    fig.update_traces(hovertemplate="<br>".join(hover_lines))

    fig.update_geos(
        showcountries=True,
        showcoastlines=True,
        projection_type="natural earth"
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=30, b=0),
        height=560,
        template="plotly_dark",
        coloraxis_colorbar=dict(title="Sales")
    )

    return fig
