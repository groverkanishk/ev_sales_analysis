import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files, don't open windows
import matplotlib.pyplot as plt

FILE = "EV data by country 2026.csv"

# Show all columns in the terminal instead of "..."
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)


# 1. LOAD + CLEAN
def load_and_clean(path):
    df = pd.read_csv(path)
    df = df.rename(columns={"Aggregate group": "aggregate_group"})

    before = len(df)
    df = df.drop_duplicates()                      # 15 exact duplicate rows
    print(f"Rows: {before} -> {len(df)} after removing duplicates")

    # Price rows have no region (blank) -> label them instead of losing them
    df["region_country"] = df["region_country"].fillna("Not specified")

    # Real countries only (not World / Europe / EU / "Advanced Economies" ...)
    df["is_country"] = df["aggregate_group"].isin(["Other", "Projection_country"])
    return df


def pick(df, parameter, mode=None, powertrain=None, category="Historical",
         countries_only=False):
    """Filter helper so every analysis below reads like a sentence."""
    out = df[(df["parameter"] == parameter) & (df["category"] == category)]
    if mode:
        out = out[out["mode"] == mode]
    if powertrain:
        out = out[out["powertrain"] == powertrain]
    if countries_only:
        out = out[out["is_country"]]
    return out


def save(name):
    plt.tight_layout()
    plt.savefig(name, dpi=120)
    plt.close()
    print(f"  (chart saved: {name})")


# 2. ANALYSES
def global_sales_trend(df):
    print("\n=== 1. World EV car sales over time (BEV vs PHEV) ===")
    # Use BEV and PHEV separately so we don't double count with "EV"
    w = pick(df, "EV sales", mode="Cars")
    w = w[(w["region_country"] == "World") & w["powertrain"].isin(["BEV", "PHEV"])]
    table = w.pivot_table(index="year", columns="powertrain", values="value", aggfunc="sum")
    table["Total"] = table["BEV"] + table["PHEV"]
    table["YoY growth %"] = (table["Total"].pct_change() * 100).round(1)
    print((table[["BEV", "PHEV", "Total"]] / 1e6).round(2).join(table["YoY growth %"]).tail(10))

    (table[["BEV", "PHEV"]] / 1e6).plot(kind="bar", stacked=True, figsize=(10, 5))
    plt.ylabel("Cars sold (millions)")
    plt.title("World EV car sales")
    save("ev_1_world_sales.png")


def top_countries_by_sales(df, year):
    print(f"\n=== 2. Top 10 countries by EV car sales, {year} ===")
    s = pick(df, "EV sales", mode="Cars", powertrain="EV", countries_only=True)
    top = s[s["year"] == year].set_index("region_country")["value"].nlargest(10)
    print((top / 1e6).round(2).rename("sales (millions)"))

    (top / 1e6).sort_values().plot(kind="barh", figsize=(8, 5))
    plt.xlabel("EV car sales (millions)")
    plt.title(f"Top 10 countries by EV car sales, {year}")
    save("ev_2_top_countries.png")


def top_countries_by_share(df, year):
    print(f"\n=== 3. Top 10 countries by EV share of new car sales, {year} ===")
    s = pick(df, "EV sales share", mode="Cars", powertrain="EV", countries_only=True)
    top = s[s["year"] == year].set_index("region_country")["value"].nlargest(10)
    print(top.rename("EV share of sales (%)"))

    top.sort_values().plot(kind="barh", figsize=(8, 5), color="seagreen")
    plt.xlabel("% of new cars sold that are EVs")
    plt.title(f"Highest EV sales share, {year}")
    save("ev_3_top_share.png")


def fastest_growth(df, start, end):
    print(f"\n=== 4. Fastest-growing EV car markets, {start} -> {end} ===")
    s = pick(df, "EV sales", mode="Cars", powertrain="EV", countries_only=True)
    t = s.pivot_table(index="region_country", columns="year", values="value", aggfunc="sum")
    t = t[[start, end]].dropna()
    t = t[t[start] >= 1000]            # ignore tiny starting markets (x100 of 5 cars is noise)
    t["growth_x"] = (t[end] / t[start]).round(1)
    print(t.sort_values("growth_x", ascending=False).head(10))


def charging_infrastructure(df, year):
    print(f"\n=== 5. Public charging points, {year} ===")
    c = pick(df, "EV charging points", countries_only=True)
    c = c[c["year"] == year]
    t = c.pivot_table(index="region_country", columns="powertrain", values="value", aggfunc="sum").fillna(0)
    t["Total"] = t.sum(axis=1)
    t["Fast+ultra share %"] = ((t["Publicly available fast"] + t["Publicly available ultra-fast"])
                               / t["Total"] * 100).round(1)
    top = t.sort_values("Total", ascending=False).head(10)
    print(top)

    top.sort_values("Total")[["Publicly available slow", "Publicly available fast",
                              "Publicly available ultra-fast"]].plot(
        kind="barh", stacked=True, figsize=(9, 5))
    plt.xlabel("Charging points")
    plt.title(f"Top 10 countries by public charging points, {year}")
    save("ev_5_charging.png")


def projections_2035(df, year):
    print("\n=== 6. EV share of car sales: today vs 2035 scenarios ===")
    # STEPS = current policy pledges met | CPS = only policies already in place
    places = ["World", "China", "Europe", "USA", "India", "Japan", "Korea"]
    rows = {}
    for label, cat in [("Today", "Historical"), ("2035 CPS", "Projection-CPS"),
                       ("2035 STEPS", "Projection-STEPS")]:
        s = pick(df, "EV sales share", mode="Cars", powertrain="EV", category=cat)
        s = s[s["year"] == (year if cat == "Historical" else 2035)]
        rows[label] = s.set_index("region_country")["value"]
    t = pd.DataFrame(rows).reindex(places)
    print(t)

    t.plot(kind="bar", figsize=(10, 5), rot=0)
    plt.ylabel("% of new car sales")
    plt.title("EV sales share: today vs 2035 scenarios")
    save("ev_6_projections.png")


def car_prices(df):
    print("\n=== 7. Median new-car price: BEV vs ICEV (medium car, 2025 USD) ===")
    # Price rows mix country-level and unlabeled rows, so we take the median
    # across all of them. Treat this as a rough global picture, not exact.
    p = pick(df, "price_p50_2025USD", mode="Medium car")
    t = p[p["powertrain"].isin(["BEV", "ICEV"])].pivot_table(
        index="year", columns="powertrain", values="value", aggfunc="median")
    t["BEV premium %"] = ((t["BEV"] / t["ICEV"] - 1) * 100).round(1)
    print(t.round(0).tail(8))

    t[["BEV", "ICEV"]].plot(figsize=(9, 5), marker="o")
    plt.ylabel("USD (2025)")
    plt.title("Median price of a medium car")
    save("ev_7_prices.png")


# 3. RUN EVERYTHING
if __name__ == "__main__":
    df = load_and_clean(FILE)
    latest = df[df["category"] == "Historical"]["year"].max()
    print(f"Latest historical year in data: {latest}")

    global_sales_trend(df)
    top_countries_by_sales(df, latest)
    top_countries_by_share(df, latest)
    fastest_growth(df, 2020, latest)
    charging_infrastructure(df, latest)
    projections_2035(df, latest)
    car_prices(df)
    print("\nDone.")