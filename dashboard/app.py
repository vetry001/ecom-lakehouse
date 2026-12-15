import os
import pandas as pd
import plotly.express as px
from dash import Dash, html, dcc, dash_table
from databricks import sql
from dotenv import load_dotenv

load_dotenv()  # reads .env from the project root

# ── connection ─────────────────────────────────────────────────────────────────

def get_connection():
    return sql.connect(
        server_hostname=os.environ["DATABRICKS_HOST"],
        http_path=os.environ["DATABRICKS_HTTP_PATH"],
        access_token=os.environ["DATABRICKS_TOKEN"],
    )


def query(sql_text: str) -> pd.DataFrame:
    with get_connection().cursor() as cur:
        cur.execute(sql_text)
        return cur.fetchall_arrow().to_pandas()


# ── load data ──────────────────────────────────────────────────────────────────

print("Connecting to Databricks…")

df_rev = query("""
    SELECT order_date, total_orders, total_revenue
    FROM workspace.gold.daily_revenue
    ORDER BY order_date DESC LIMIT 30
""")
df_rev = df_rev.sort_values("order_date")

df_prod = query("""
    SELECT product_id, product_name, units_sold, revenue
    FROM workspace.gold.top_products
    ORDER BY revenue DESC LIMIT 10
""")

df_ltv = query("""
    SELECT customer_id, total_orders, lifetime_value
    FROM workspace.gold.customer_ltv
    ORDER BY lifetime_value DESC LIMIT 20
""")

print("Data loaded.")

# ── KPIs ───────────────────────────────────────────────────────────────────────

total_rev = df_rev["total_revenue"].sum()
total_ord = df_rev["total_orders"].sum()
avg_order = round(total_rev / total_ord, 2) if total_ord else 0
top_ltv   = df_ltv["lifetime_value"].max() if not df_ltv.empty else 0

# ── charts ─────────────────────────────────────────────────────────────────────

fig_revenue = px.area(
    df_rev,
    x="order_date",
    y="total_revenue",
    labels={"order_date": "Date", "total_revenue": "Revenue ($)"},
    template="plotly_white",
    color_discrete_sequence=["#2563eb"],
)
fig_revenue.update_traces(line_width=2)
fig_revenue.update_layout(margin=dict(t=10, b=10, l=0, r=0))

fig_products = px.bar(
    df_prod,
    x="revenue",
    y="product_name",
    orientation="h",
    labels={"revenue": "Revenue ($)", "product_name": ""},
    template="plotly_white",
    color_discrete_sequence=["#2563eb"],
)
fig_products.update_layout(
    yaxis=dict(autorange="reversed"),
    margin=dict(t=10, b=10, l=0, r=0),
)

# ── styles ─────────────────────────────────────────────────────────────────────

CARD = {
    "background": "#fff",
    "border": "1px solid #e5e7eb",
    "borderRadius": "10px",
    "padding": "20px 24px",
}

KPI_VAL = {
    "fontSize": "28px",
    "fontWeight": "700",
    "color": "#111827",
    "margin": "4px 0 2px",
    "fontFamily": "monospace",
}

KPI_LABEL = {
    "fontSize": "12px",
    "fontWeight": "600",
    "color": "#6b7280",
    "textTransform": "uppercase",
    "letterSpacing": "0.05em",
}

KPI_SUB = {"fontSize": "12px", "color": "#9ca3af"}

# ── layout ─────────────────────────────────────────────────────────────────────

app = Dash(__name__)
app.title = "Ecom Gold Analytics"

app.layout = html.Div(
    style={"background": "#f5f6fa", "minHeight": "100vh", "fontFamily": "Inter, system-ui, sans-serif"},
    children=[

        # header
        html.Div(
            style={
                "background": "#fff", "borderBottom": "1px solid #e5e7eb",
                "padding": "14px 32px", "display": "flex",
                "alignItems": "center", "justifyContent": "space-between",
            },
            children=[
                html.Span("ecom gold analytics", style={"fontWeight": "700", "fontSize": "15px", "letterSpacing": "-0.3px"}),
                html.Span("workspace.gold · Databricks", style={
                    "fontSize": "11px", "fontWeight": "500", "color": "#6b7280",
                    "background": "#f3f4f6", "border": "1px solid #e5e7eb",
                    "padding": "3px 10px", "borderRadius": "4px",
                }),
            ],
        ),

        html.Div(
            style={"maxWidth": "1200px", "margin": "0 auto", "padding": "28px 24px"},
            children=[

                # KPI row
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "repeat(4, 1fr)", "gap": "14px", "marginBottom": "24px"},
                    children=[
                        html.Div(style=CARD, children=[
                            html.Div("Total Revenue (30d)", style=KPI_LABEL),
                            html.Div(f"${total_rev:,.0f}", style=KPI_VAL),
                            html.Div("from successful orders", style=KPI_SUB),
                        ]),
                        html.Div(style=CARD, children=[
                            html.Div("Total Orders (30d)", style=KPI_LABEL),
                            html.Div(f"{total_ord:,}", style=KPI_VAL),
                            html.Div("paid orders only", style=KPI_SUB),
                        ]),
                        html.Div(style=CARD, children=[
                            html.Div("Avg Order Value", style=KPI_LABEL),
                            html.Div(f"${avg_order:,.2f}", style=KPI_VAL),
                            html.Div("revenue ÷ orders", style=KPI_SUB),
                        ]),
                        html.Div(style=CARD, children=[
                            html.Div("Top Customer LTV", style=KPI_LABEL),
                            html.Div(f"${top_ltv:,.0f}", style=KPI_VAL),
                            html.Div("highest lifetime value", style=KPI_SUB),
                        ]),
                    ],
                ),

                # charts row
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px", "marginBottom": "24px"},
                    children=[
                        html.Div(style=CARD, children=[
                            html.Div("Daily Revenue", style={"fontWeight": "600", "fontSize": "14px", "marginBottom": "4px"}),
                            html.Div("gold.daily_revenue", style={"fontSize": "11px", "color": "#9ca3af", "marginBottom": "14px"}),
                            dcc.Graph(figure=fig_revenue, config={"displayModeBar": False}),
                        ]),
                        html.Div(style=CARD, children=[
                            html.Div("Top Products by Revenue", style={"fontWeight": "600", "fontSize": "14px", "marginBottom": "4px"}),
                            html.Div("gold.top_products", style={"fontSize": "11px", "color": "#9ca3af", "marginBottom": "14px"}),
                            dcc.Graph(figure=fig_products, config={"displayModeBar": False}),
                        ]),
                    ],
                ),

                # tables row
                html.Div(
                    style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px"},
                    children=[
                        html.Div(style=CARD, children=[
                            html.Div("Products Detail", style={"fontWeight": "600", "fontSize": "14px", "marginBottom": "4px"}),
                            html.Div("gold.top_products", style={"fontSize": "11px", "color": "#9ca3af", "marginBottom": "14px"}),
                            dash_table.DataTable(
                                data=df_prod.rename(columns={
                                    "product_id": "ID", "product_name": "Name",
                                    "units_sold": "Units", "revenue": "Revenue ($)",
                                }).to_dict("records"),
                                style_header={"fontWeight": "600", "fontSize": "11px", "color": "#6b7280", "border": "none", "background": "#f9fafb"},
                                style_cell={"fontSize": "13px", "padding": "10px 12px", "border": "none", "borderBottom": "1px solid #f3f4f6"},
                                style_data_conditional=[{"if": {"row_index": "odd"}, "background": "#fafafa"}],
                                page_size=8,
                            ),
                        ]),
                        html.Div(style=CARD, children=[
                            html.Div("Customer Lifetime Value", style={"fontWeight": "600", "fontSize": "14px", "marginBottom": "4px"}),
                            html.Div("gold.customer_ltv", style={"fontSize": "11px", "color": "#9ca3af", "marginBottom": "14px"}),
                            dash_table.DataTable(
                                data=df_ltv.rename(columns={
                                    "customer_id": "Customer ID",
                                    "total_orders": "Orders",
                                    "lifetime_value": "LTV ($)",
                                }).to_dict("records"),
                                style_header={"fontWeight": "600", "fontSize": "11px", "color": "#6b7280", "border": "none", "background": "#f9fafb"},
                                style_cell={"fontSize": "13px", "padding": "10px 12px", "border": "none", "borderBottom": "1px solid #f3f4f6"},
                                style_data_conditional=[{"if": {"row_index": "odd"}, "background": "#fafafa"}],
                                page_size=10,
                            ),
                        ]),
                    ],
                ),
            ],
        ),
    ],
)

if __name__ == "__main__":
    app.run(debug=False, port=8050)
