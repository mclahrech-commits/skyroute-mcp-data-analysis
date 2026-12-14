import pandas as pd

df = pd.read_csv("data/airports.csv", keep_default_na=False, na_values=["\\N", ""])

constant = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
print("Dropped:", constant)
df = df.drop(columns=constant)

assert df["airport_id"].is_unique
assert df["hub_class"].notna().all()

df.to_csv("data/airports_clean.csv", index=False, encoding="utf-8")
print("Saved:", df.shape)
