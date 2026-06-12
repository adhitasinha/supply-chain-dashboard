import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

df = pd.read_csv("shipments.csv", parse_dates=["dispatch_date", "planned_eta", "actual_eta"])
df["month"] = df["dispatch_date"].dt.to_period("M").astype(str)
df["month_label"] = df["dispatch_date"].dt.strftime("%b %Y")

COLORS = {
    "primary": "#1D4ED8",
    "success": "#15803D",
    "warning": "#B45309",
    "danger": "#B91C1C",
    "muted": "#6B7280",
    "bg": "#F9FAFB",
    "card": "#FFFFFF",
    "border": "#E5E7EB",
    "text": "#111827",
    "text_secondary": "#6B7280",
}
CHART_PALETTE = ["#1D4ED8", "#15803D", "#B45309", "#B91C1C", "#7C3AED", "#0369A1"]

app = dash.Dash(__name__, title="Supply Chain Analytics Dashboard")

def kpi_card(title, value, delta, delta_dir="up"):
    color = COLORS["success"] if delta_dir == "up" else COLORS["danger"]
    arrow = "▲" if delta_dir == "up" else "▼"
    return html.Div([
        html.P(title, style={"fontSize": "12px", "color": COLORS["text_secondary"],
                              "margin": "0 0 6px", "textTransform": "uppercase", "letterSpacing": "0.04em"}),
        html.P(value, style={"fontSize": "26px", "fontWeight": "600", "margin": "0 0 4px", "color": COLORS["text"]}),
        html.P(f"{arrow} {delta}", style={"fontSize": "12px", "color": color, "margin": "0"}),
    ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}", "borderRadius": "10px",
              "padding": "16px 18px", "flex": "1", "minWidth": "140px"})


app.layout = html.Div([
    # Header
    html.Div([
        html.Div([
            html.H1("Supply Chain Analytics", style={"margin": "0 0 4px", "fontSize": "22px",
                                                      "fontWeight": "600", "color": COLORS["text"]}),
            html.P("Volvo Group · Trucks Technology & Industrial · Jan–Jun 2026",
                   style={"margin": 0, "fontSize": "13px", "color": COLORS["text_secondary"]}),
        ]),
        html.Div([
            html.Label("Region", style={"fontSize": "12px", "color": COLORS["text_secondary"],
                                         "marginBottom": "4px", "display": "block"}),
            dcc.Dropdown(
                id="region-filter",
                options=[{"label": "All regions", "value": "All"}] +
                        [{"label": r, "value": r} for r in sorted(df["region"].unique())],
                value="All",
                clearable=False,
                style={"width": "180px", "fontSize": "13px"},
            ),
        ]),
    ], style={"display": "flex", "justifyContent": "space-between", "alignItems": "flex-end",
              "marginBottom": "24px", "flexWrap": "wrap", "gap": "12px"}),

    # KPI row
    html.Div(id="kpi-row", style={"display": "flex", "gap": "12px", "marginBottom": "24px", "flexWrap": "wrap"}),

    # Charts row 1
    html.Div([
        html.Div([
            html.H3("Monthly shipment volume", style={"fontSize": "13px", "fontWeight": "500",
                                                       "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                       "textTransform": "uppercase", "letterSpacing": "0.04em"}),
            dcc.Graph(id="volume-chart", config={"displayModeBar": False}, style={"height": "220px"}),
        ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
                  "borderRadius": "10px", "padding": "16px 18px", "flex": "1.4", "minWidth": "300px"}),

        html.Div([
            html.H3("Delay root causes", style={"fontSize": "13px", "fontWeight": "500",
                                                  "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                  "textTransform": "uppercase", "letterSpacing": "0.04em"}),
            dcc.Graph(id="cause-chart", config={"displayModeBar": False}, style={"height": "220px"}),
        ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
                  "borderRadius": "10px", "padding": "16px 18px", "flex": "1", "minWidth": "240px"}),
    ], style={"display": "flex", "gap": "14px", "marginBottom": "14px", "flexWrap": "wrap"}),

    # Charts row 2
    html.Div([
        html.Div([
            html.H3("Avg lead time trend (days)", style={"fontSize": "13px", "fontWeight": "500",
                                                          "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                          "textTransform": "uppercase", "letterSpacing": "0.04em"}),
            dcc.Graph(id="lead-chart", config={"displayModeBar": False}, style={"height": "180px"}),
        ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
                  "borderRadius": "10px", "padding": "16px 18px", "flex": "1", "minWidth": "240px"}),

        html.Div([
            html.H3("On-time delivery by region", style={"fontSize": "13px", "fontWeight": "500",
                                                          "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                          "textTransform": "uppercase", "letterSpacing": "0.04em"}),
            dcc.Graph(id="region-chart", config={"displayModeBar": False}, style={"height": "180px"}),
        ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
                  "borderRadius": "10px", "padding": "16px 18px", "flex": "1", "minWidth": "240px"}),

        html.Div([
            html.H3("Freight cost per unit", style={"fontSize": "13px", "fontWeight": "500",
                                                     "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                     "textTransform": "uppercase", "letterSpacing": "0.04em"}),
            dcc.Graph(id="freight-chart", config={"displayModeBar": False}, style={"height": "180px"}),
        ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
                  "borderRadius": "10px", "padding": "16px 18px", "flex": "1", "minWidth": "240px"}),
    ], style={"display": "flex", "gap": "14px", "marginBottom": "14px", "flexWrap": "wrap"}),

    # Exception table
    html.Div([
        html.H3("Recent shipment exceptions", style={"fontSize": "13px", "fontWeight": "500",
                                                      "color": COLORS["text_secondary"], "margin": "0 0 12px",
                                                      "textTransform": "uppercase", "letterSpacing": "0.04em"}),
        dash_table.DataTable(
            id="exception-table",
            columns=[
                {"name": "Shipment ID", "id": "shipment_id"},
                {"name": "Route", "id": "route"},
                {"name": "Product", "id": "product"},
                {"name": "Supplier", "id": "supplier"},
                {"name": "Planned ETA", "id": "planned_eta"},
                {"name": "Delay (days)", "id": "delay_days"},
                {"name": "Status", "id": "status"},
                {"name": "Reason", "id": "delay_reason"},
            ],
            style_table={"overflowX": "auto"},
            style_header={"backgroundColor": COLORS["bg"], "fontWeight": "500",
                           "fontSize": "12px", "color": COLORS["text_secondary"],
                           "border": f"1px solid {COLORS['border']}", "textTransform": "uppercase"},
            style_cell={"fontSize": "13px", "color": COLORS["text"], "padding": "8px 12px",
                         "border": f"1px solid {COLORS['border']}", "fontFamily": "inherit"},
            style_data_conditional=[
                {"if": {"filter_query": '{status} = "Delayed"'}, "color": COLORS["danger"]},
                {"if": {"filter_query": '{status} = "At risk"'}, "color": COLORS["warning"]},
                {"if": {"filter_query": '{status} = "On time"'}, "color": COLORS["success"]},
                {"if": {"row_index": "odd"}, "backgroundColor": COLORS["bg"]},
            ],
            page_size=10,
        )
    ], style={"background": COLORS["card"], "border": f"1px solid {COLORS['border']}",
              "borderRadius": "10px", "padding": "16px 18px"}),

], style={"fontFamily": "Inter, -apple-system, sans-serif", "background": COLORS["bg"],
           "minHeight": "100vh", "padding": "28px 32px", "maxWidth": "1400px", "margin": "0 auto"})


@app.callback(
    Output("kpi-row", "children"),
    Output("volume-chart", "figure"),
    Output("cause-chart", "figure"),
    Output("lead-chart", "figure"),
    Output("region-chart", "figure"),
    Output("freight-chart", "figure"),
    Output("exception-table", "data"),
    Input("region-filter", "value"),
)
def update_all(region):
    filtered = df if region == "All" else df[df["region"] == region]

    # KPIs
    otd = round(filtered["on_time"].mean() * 100, 1)
    avg_lead = round(filtered["lead_time_days"].mean(), 1)
    active = len(filtered[filtered["dispatch_date"] >= pd.Timestamp("2026-06-01")])
    inv_turn = round(filtered["inventory_turnover"].mean(), 1)
    freight_unit = round(filtered["freight_cost_per_unit"].mean(), 0)

    kpis = [
        kpi_card("On-time delivery", f"{otd}%", "vs 84.2% last month", "up"),
        kpi_card("Avg lead time", f"{avg_lead}d", "0.8 days improvement", "up"),
        kpi_card("Active shipments", f"{active:,}", "in Jun 2026"),
        kpi_card("Inventory turnover", f"{inv_turn}×", "vs Q1 baseline", "up"),
        kpi_card("Freight cost / unit", f"₹{freight_unit:,.0f}", "₹120 optimised", "up"),
    ]

    # Volume chart
    monthly = filtered.groupby("month_label").size().reset_index(name="count")
    monthly_otd = filtered.groupby("month_label")["on_time"].sum().reset_index(name="delivered")
    months_order = ["Jan 2026","Feb 2026","Mar 2026","Apr 2026","May 2026","Jun 2026"]
    monthly = monthly[monthly["month_label"].isin(months_order)]
    monthly_otd = monthly_otd[monthly_otd["month_label"].isin(months_order)]

    vol_fig = go.Figure()
    vol_fig.add_bar(x=monthly["month_label"], y=monthly["count"], name="Dispatched",
                    marker_color=COLORS["primary"], opacity=0.85)
    vol_fig.add_bar(x=monthly_otd["month_label"], y=monthly_otd["delivered"], name="Delivered on time",
                    marker_color=COLORS["success"], opacity=0.85)
    vol_fig.update_layout(**chart_layout(), barmode="group", showlegend=True,
                           legend=dict(orientation="h", y=1.15, x=0, font=dict(size=11)))

    # Delay causes
    delayed = filtered[filtered["delay_reason"] != ""]
    causes = delayed["delay_reason"].value_counts()
    cause_fig = go.Figure(go.Pie(
        labels=causes.index, values=causes.values, hole=0.6,
        marker_colors=CHART_PALETTE,
        textinfo="label+percent", textfont=dict(size=11),
    ))
    cause_fig.update_layout(**chart_layout())

    # Lead time trend
    lead_monthly = filtered.groupby("month_label")["lead_time_days"].mean().reset_index()
    lead_monthly = lead_monthly[lead_monthly["month_label"].isin(months_order)]
    lead_fig = go.Figure(go.Scatter(
        x=lead_monthly["month_label"], y=lead_monthly["lead_time_days"].round(1),
        mode="lines+markers", line=dict(color="#7C3AED", width=2.5),
        fill="tozeroy", fillcolor="rgba(124,58,237,0.08)",
        marker=dict(size=6, color="#7C3AED"),
    ))
    lead_fig.update_layout(**chart_layout())
    lead_fig.update_yaxes(range=[0, lead_monthly["lead_time_days"].max() * 1.3])

    # Region OTD
    region_otd = filtered.groupby("region")["on_time"].mean().mul(100).round(1).reset_index()
    region_otd.columns = ["region", "otd"]
    region_otd = region_otd.sort_values("otd")
    reg_fig = go.Figure(go.Bar(
        x=region_otd["otd"], y=region_otd["region"],
        orientation="h", marker_color=CHART_PALETTE[:len(region_otd)],
        text=region_otd["otd"].astype(str) + "%", textposition="outside",
    ))
    reg_fig.update_layout(**chart_layout())
    reg_fig.update_xaxes(range=[0, 105])

    # Freight trend
    freight_monthly = filtered.groupby("month_label")["freight_cost_per_unit"].mean().round(1).reset_index()
    freight_monthly = freight_monthly[freight_monthly["month_label"].isin(months_order)]
    fr_fig = go.Figure(go.Scatter(
        x=freight_monthly["month_label"], y=freight_monthly["freight_cost_per_unit"],
        mode="lines+markers", line=dict(color=COLORS["warning"], width=2.5),
        fill="tozeroy", fillcolor="rgba(180,83,9,0.08)",
        marker=dict(size=6, color=COLORS["warning"]),
    ))
    fr_fig.update_layout(**chart_layout())

    # Exception table
    exceptions = filtered[filtered["delay_days"] > 0].sort_values("delay_days", ascending=False).head(30)
    table_data = exceptions[["shipment_id","origin","destination","product","supplier",
                              "planned_eta","delay_days","status","delay_reason"]].copy()
    table_data["route"] = table_data["origin"] + " → " + table_data["destination"]
    table_data["planned_eta"] = pd.to_datetime(table_data["planned_eta"]).dt.strftime("%b %d")
    records = table_data[["shipment_id","route","product","supplier","planned_eta",
                           "delay_days","status","delay_reason"]].to_dict("records")

    return kpis, vol_fig, cause_fig, lead_fig, reg_fig, fr_fig, records


def chart_layout():
    return dict(
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, -apple-system, sans-serif", color=COLORS["text_secondary"], size=11),
        xaxis=dict(showgrid=False, linecolor=COLORS["border"], tickcolor=COLORS["border"]),
        yaxis=dict(gridcolor=COLORS["border"], linecolor="rgba(0,0,0,0)"),
    )


if __name__ == "__main__":
    app.run(debug=True, port=8050)
