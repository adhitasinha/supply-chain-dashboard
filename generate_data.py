import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

routes = [
    ("Shanghai", "Göteborg", "Asia-Pacific", 18),
    ("Pune", "Bangalore", "South Asia", 3),
    ("Hamburg", "Chicago", "Europe", 12),
    ("Bangalore", "Lyon", "South Asia", 14),
    ("Singapore", "Mumbai", "Asia-Pacific", 7),
    ("São Paulo", "Hamburg", "Americas", 16),
    ("Detroit", "Gothenburg", "Americas", 11),
    ("Lyon", "Shanghai", "Europe", 15),
    ("Mumbai", "Singapore", "South Asia", 6),
    ("Chicago", "Lyon", "Americas", 10),
]

suppliers = ["Bosch", "Continental", "Magna", "Denso", "Aptiv", "ZF Group", "Valeo", "Lear Corp"]
products = ["Engine Components", "Brake Systems", "Transmission Parts", "Electrical Modules",
            "Suspension Units", "Exhaust Systems", "Fuel Systems", "Cab Assemblies"]
delay_reasons = ["Supplier delay", "Port congestion", "Weather", "Customs clearance", "Documentation error", None]
delay_weights = [0.06, 0.04, 0.03, 0.025, 0.015, 0.84]

rows = []
shipment_id = 4000

start_date = datetime(2026, 1, 1)
for day_offset in range(180):
    date = start_date + timedelta(days=day_offset)
    n = random.randint(6, 14)
    for _ in range(n):
        route = random.choice(routes)
        origin, dest, region, base_days = route
        lead_time = base_days + np.random.normal(0, 1.5)
        lead_time = max(1, round(lead_time, 1))
        trend_factor = 1 - (day_offset / 180) * 0.12
        lead_time = round(lead_time * trend_factor, 1)

        dispatch_date = date
        planned_eta = dispatch_date + timedelta(days=int(lead_time))

        delay_reason = random.choices(delay_reasons, weights=delay_weights)[0]
        delay_days = 0
        if delay_reason:
            delay_days = random.randint(1, 5)
        actual_eta = planned_eta + timedelta(days=delay_days)

        on_time = delay_days == 0
        status = "On time" if on_time else ("At risk" if delay_days <= 2 else "Delayed")

        freight_cost = round(random.uniform(800, 3500) * (1 - day_offset / 180 * 0.08), 0)
        units = random.randint(50, 500)

        rows.append({
            "shipment_id": f"SHP-{shipment_id}",
            "dispatch_date": dispatch_date.strftime("%Y-%m-%d"),
            "origin": origin,
            "destination": dest,
            "region": region,
            "product": random.choice(products),
            "supplier": random.choice(suppliers),
            "planned_eta": planned_eta.strftime("%Y-%m-%d"),
            "actual_eta": actual_eta.strftime("%Y-%m-%d"),
            "lead_time_days": lead_time,
            "delay_days": delay_days,
            "delay_reason": delay_reason if delay_reason else "",
            "on_time": on_time,
            "status": status,
            "units": units,
            "freight_cost_inr": freight_cost,
            "freight_cost_per_unit": round(freight_cost / units, 1),
            "inventory_turnover": round(random.uniform(7, 12), 1),
        })
        shipment_id += 1

df = pd.DataFrame(rows)
df.to_csv("shipments.csv", index=False)
print(f"Generated {len(df)} records | OTD rate: {round(df['on_time'].mean()*100,1)}%")