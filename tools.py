import json
from charts import load

df = load()

def _records(frame):
    return json.loads(frame.to_json(orient="records"))

COLS = ["name", "city", "country", "iata", "icao", "hub_class",
        "n_routes_out", "n_destinations", "n_airlines"]

def search_airports(query: str, limit: int = 5):
    """Search airports by name, city, IATA or ICAO code."""
    q = query.strip().lower()
    code = df["iata"].str.lower().eq(q) | df["icao"].str.lower().eq(q)
    text = (df["name"].str.lower().str.contains(q, regex=False, na=False)
            | df["city"].str.lower().str.contains(q, regex=False, na=False))
    found = df[code] if code.any() else df[text]
    return _records(found.nlargest(limit, "n_routes_out")[COLS])

def compare_airports(code1: str, code2: str):
    """Compare two airports by IATA code."""
    codes = [code1.upper(), code2.upper()]
    return _records(df[df["iata"].isin(codes)][COLS])

def country_stats(country: str):
    """Statistics for one country (English name)."""
    c = df[df["country"].str.lower() == country.strip().lower()]
    if c.empty:
        return {"error": "country not found"}
    return {"airports": len(c),
            "hub_classes": c["hub_class"].value_counts().to_dict(),
            "top_airports": _records(c.nlargest(3, "n_routes_out")[COLS])}

if __name__ == "__main__":
    print(search_airports("paris", 3))
    print(compare_airports("ATL", "CDG"))
    print(country_stats("France"))
