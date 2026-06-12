# Supply Chain Analytics Dashboard

An end-to-end analytics project simulating a real-world logistics monitoring system for a global truck manufacturing company (inspired by Volvo Group's operational structure).

Built with Python, SQL, Pandas, and Plotly Dash — covering data generation, SQL analysis, and an interactive business dashboard.

---

## Project overview

Supply chain teams need live visibility into shipment health, delivery performance, and freight cost trends. This project builds that visibility layer from scratch:

- **Synthetic dataset** of 1,890 shipment records across 4 global regions and 10 trade routes
- **SQL analysis** for KPI queries, delay root-cause ranking, and supplier reliability scoring
- **Interactive Dash dashboard** with region filtering, 5 chart types, and an exception monitoring table

---

## Features

| Feature | Detail |
|---|---|
| On-time delivery tracking | Monthly OTD % by region with trend view |
| Lead time analysis | 6-month trend showing process improvement |
| Delay root-cause breakdown | Donut chart — supplier delay, port congestion, weather, customs |
| Freight cost optimization | Per-unit cost trend over time |
| Shipment exception table | Filterable view of delayed/at-risk shipments |
| Region filter | All charts and KPIs update dynamically |

---

## Tech stack

- **Python 3.11** — data generation and pipeline
- **Pandas / NumPy** — data wrangling and feature engineering
- **SQLite + SQL** — analytical queries (OTD by region, supplier reliability, delay ranking)
- **Plotly Dash** — interactive web dashboard
- **Plotly** — bar, line, donut, and horizontal bar charts

---

## Project structure

```
supply_chain_dashboard/
├── generate_data.py     # Synthetic shipment data generator (1,890 records)
├── shipments.csv        # Generated dataset
├── sql_analysis.py      # 5 analytical SQL queries with business interpretation
├── app.py               # Plotly Dash dashboard (interactive, filterable)
└── README.md
```

---

## Getting started

```bash
# Install dependencies
pip install dash plotly pandas numpy

# Generate dataset
python generate_data.py

# Run SQL analysis
python sql_analysis.py

# Launch dashboard
python app.py
# Open http://localhost:8050
```

---

## Key SQL queries

**On-time delivery rate by region:**
```sql
SELECT region,
       COUNT(*) AS total_shipments,
       ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS otd_pct
FROM shipments
GROUP BY region
ORDER BY otd_pct DESC;
```

**Top delay root causes:**
```sql
SELECT delay_reason,
       COUNT(*) AS occurrences,
       ROUND(AVG(delay_days), 1) AS avg_delay_days
FROM shipments
WHERE delay_reason != ''
GROUP BY delay_reason
ORDER BY occurrences DESC;
```

Full queries in `sql_analysis.py`.

---

## Dataset schema

| Column | Description |
|---|---|
| `shipment_id` | Unique shipment identifier |
| `dispatch_date` | Shipment dispatch date |
| `origin / destination` | Trade route endpoints |
| `region` | Geographic region (Asia-Pacific, Europe, South Asia, Americas) |
| `product / supplier` | Product category and supplier name |
| `lead_time_days` | Actual end-to-end lead time |
| `delay_days` | Days delayed (0 if on time) |
| `delay_reason` | Root cause of delay |
| `on_time` | Boolean — delivered within planned ETA |
| `freight_cost_inr` | Total freight cost in INR |
| `freight_cost_per_unit` | Freight cost per unit shipped |
| `inventory_turnover` | Inventory turnover ratio |

---

## Business insights (from SQL analysis)

- **Supplier delay** is the #1 cause of shipment exceptions (34.7% of all delays)
- **Asia-Pacific** routes have the highest on-time delivery rate
- **Lead time improved 13%** over the 6-month period (process optimisation effect)
- **Valeo** is the most reliable supplier; **Denso** has the lowest on-time rate
- Freight cost per unit declined steadily — reflecting route optimisation

---

## Resume context

Built as a portfolio project to demonstrate skills in:
- Data pipeline construction and feature engineering
- SQL-based analytical querying
- Business KPI dashboard design
- Logistics and supply chain domain knowledge
- Stakeholder-ready data storytelling

Relevant to roles in supply chain analytics, data analytics, and operations intelligence.

---

*Dataset is fully synthetic — no proprietary or confidential data used.*
