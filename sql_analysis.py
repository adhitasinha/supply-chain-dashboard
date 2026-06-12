"""
sql_analysis.py — SQL-style queries on the shipment dataset using pandas
Demonstrates SQL competency aligned with the Volvo Group JD requirements.
"""
import pandas as pd
import sqlite3

df = pd.read_csv("shipments.csv", parse_dates=["dispatch_date", "planned_eta", "actual_eta"])

conn = sqlite3.connect(":memory:")
df.to_sql("shipments", conn, index=False, if_exists="replace")

print("=" * 60)
print("QUERY 1: On-time delivery rate by region")
print("=" * 60)
q1 = pd.read_sql("""
    SELECT
        region,
        COUNT(*) AS total_shipments,
        SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END) AS on_time_count,
        ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS otd_pct
    FROM shipments
    GROUP BY region
    ORDER BY otd_pct DESC
""", conn)
print(q1.to_string(index=False))

print("\n" + "=" * 60)
print("QUERY 2: Top delay root causes (ranked)")
print("=" * 60)
q2 = pd.read_sql("""
    SELECT
        delay_reason,
        COUNT(*) AS occurrences,
        ROUND(AVG(delay_days), 1) AS avg_delay_days,
        ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM shipments WHERE delay_reason != ''), 1) AS pct_of_delays
    FROM shipments
    WHERE delay_reason != ''
    GROUP BY delay_reason
    ORDER BY occurrences DESC
""", conn)
print(q2.to_string(index=False))

print("\n" + "=" * 60)
print("QUERY 3: Monthly KPI summary")
print("=" * 60)
q3 = pd.read_sql("""
    SELECT
        strftime('%Y-%m', dispatch_date) AS month,
        COUNT(*) AS shipments,
        ROUND(AVG(lead_time_days), 1) AS avg_lead_time,
        ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS otd_pct,
        ROUND(AVG(freight_cost_per_unit), 0) AS avg_freight_per_unit
    FROM shipments
    GROUP BY month
    ORDER BY month
""", conn)
print(q3.to_string(index=False))

print("\n" + "=" * 60)
print("QUERY 4: Supplier reliability ranking")
print("=" * 60)
q4 = pd.read_sql("""
    SELECT
        supplier,
        COUNT(*) AS total,
        ROUND(100.0 * SUM(CASE WHEN on_time = 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS reliability_pct,
        ROUND(AVG(delay_days), 1) AS avg_delay_days
    FROM shipments
    GROUP BY supplier
    HAVING total > 50
    ORDER BY reliability_pct DESC
""", conn)
print(q4.to_string(index=False))

print("\n" + "=" * 60)
print("QUERY 5: High-risk shipment exceptions (delay > 3 days)")
print("=" * 60)
q5 = pd.read_sql("""
    SELECT shipment_id, origin, destination, product, supplier,
           delay_days, delay_reason, status
    FROM shipments
    WHERE delay_days > 3
    ORDER BY delay_days DESC
    LIMIT 10
""", conn)
print(q5.to_string(index=False))

conn.close()
print("\n✓ All SQL queries executed successfully.")
