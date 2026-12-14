from pathlib import Path
import pandas as pd
import plotly.express as px

ORDER = ["Unconnected", "Feeder", "Regional", "Major", "Global hub"]

def load():
    df = pd.read_csv("data/airports_clean.csv", keep_default_na=False, na_values=[""])
    df["continent"] = df["continent"].fillna("Unknown")
    return df

def class_chart(df):
    counts = df["hub_class"].value_counts().reindex(ORDER).reset_index()
    return px.bar(counts, x="hub_class", y="count", title="Airports by hub class")

def map_chart(df):
    return px.scatter_geo(df, lat="latitude", lon="longitude", color="hub_class",
                          hover_name="name", category_orders={"hub_class": ORDER},
                          title="World airport network")

def wealth_chart(df):
    c = df.groupby("country").agg(
        gdp=("country_gdp_per_capita_usd", "first"),
        population=("country_population", "first"),
        routes=("n_routes_out", "sum"),
        continent=("continent", "first")).dropna().reset_index()
    c = c[c["routes"] > 0]
    c["routes_per_million"] = c["routes"] / (c["population"] / 1e6)
    return px.scatter(c, x="gdp", y="routes_per_million", color="continent",
                      hover_name="country", log_x=True, log_y=True,
                      title="Wealth vs air connectivity")

def isolation_chart(df):
    share = (df["hub_class"].eq("Unconnected").groupby(df["continent"])
             .mean().mul(100).sort_values().reset_index(name="percent"))
    return px.bar(share, x="continent", y="percent",
                  title="Unconnected airports (%) by continent")

if __name__ == "__main__":
    data = load()
    Path("charts").mkdir(exist_ok=True)
    for f in [class_chart, map_chart, wealth_chart, isolation_chart]:
        f(data).write_html(f"charts/{f.__name__}.html", include_plotlyjs="cdn")
    print("Done")
