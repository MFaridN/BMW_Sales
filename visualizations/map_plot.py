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

def plot_region_map(df, highlight_region=None, low_mode=False):

    rows = []

    for _, r in df.iterrows():
        region = r["Region_Map"]
        total_sales = r["Sales_Volume"]

        countries = REGION_TO_COUNTRIES.get(region, [])
        if not countries:
            continue

        for c in countries:
            rows.append({
                "Region_Map": region,
                "country": c,
                "Sales_Volume": total_sales,
                "Highlight": region == highlight_region
            })

    if not rows:
        return px.choropleth(title="No data to display")

    df_expanded = pd.DataFrame(rows)

    color_scale = "Reds" if low_mode else "Blues"

    fig = px.choropleth(
        df_expanded,
        locations="country",
        locationmode="country names",
        color="Sales_Volume",                    
        hover_name="Region_Map",
        custom_data=[
            "country",
            "Sales_Volume"
        ],
        color_continuous_scale=color_scale,
        labels={"Sales_Volume": "Total Sales Region"},
    )

    fig.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>"
            "Country: %{customdata[0]}<br>"
            "Total Region Sales: %{customdata[1]:,.0f} unit"
        )
    )

    fig.update_geos(
        showcountries=True,
        showcoastlines=True,
        projection_type="natural earth",

        countrycolor="#3D4552",
        coastlinecolor="#3D4552",
        landcolor="#E6F1FC",
        showland=True,
        bgcolor="rgba(0,0,0,0)",
        showocean=False,         
        showlakes=False,

    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=30, b=0),
        height=540,
        template="plotly_dark",

        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#d1d5db"),

        # template="plotly_white",
        coloraxis_colorbar=dict(
            title="Total Sales",
            thickness=12
        )
    )

    return fig
