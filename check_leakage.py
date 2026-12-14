import pandas as pd

raw = pd.read_csv("data/airports.csv", dtype=str, keep_default_na=False)

for col in ["is_scheduled_service", "has_iata"]:
    print(pd.crosstab(raw[col], raw["hub_class"], normalize="index").round(3), "\n")

print(raw[["capital_distance_km", "is_near_capital"]].value_counts().head())
