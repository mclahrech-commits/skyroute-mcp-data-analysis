import pandas as pd

df = pd.read_csv("data/airports.csv", keep_default_na=False, na_values=["\\N", ""])

print("Shape:", df.shape)
print(df.dtypes)
print(df.head().T)
print((df.isna().mean() * 100).round(1).sort_values(ascending=False))
print(df["hub_class"].value_counts(normalize=True))
print("Duplicated rows:", df.duplicated().sum())
