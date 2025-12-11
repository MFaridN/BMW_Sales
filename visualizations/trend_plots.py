import plotly.express as px

def plot_trend(df, x, y, color=None, chart_type="Line"):
    if chart_type == "Line":
        fig = px.line(df, x=x, y=y, color=color)
    else:
        fig = px.bar(df, x=x, y=y, color=color)

    fig.update_layout(
        title="Tren Penjualan BMW",
        xaxis_title=x,
        yaxis_title=y,
        template="plotly_dark",
        legend_title=color if color else ""
    )
    return fig
