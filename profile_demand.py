"""Profile weekly demand per SKU and list missing weeks.
Usage: python profile_demand.py [input.csv] [output_folder]"""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COLS = ["sku", "week", "demand", "on_hand", "lead_time_days", "unit_cost"]

def load(path):
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        raise ValueError("input file is empty")
    absent = [c for c in COLS if c not in df.columns]
    if absent:
        raise ValueError(f"missing columns: {absent}")
    if df.empty:
        raise ValueError("input has no data rows")
    if df[COLS].isna().any().any():
        raise ValueError("blank values found (not filled automatically)")
    for c in COLS[1:]:
        if not pd.api.types.is_numeric_dtype(df[c]):
            raise ValueError(f"non-numeric values in {c}")
        if (df[c] < 0).any():
            raise ValueError(f"negative values in {c}")
    if (df.week % 1 != 0).any() or (df.week < 1).any():
        raise ValueError("week must be a positive whole number")
    if df.duplicated(["sku", "week"]).any():
        raise ValueError("duplicate sku-week rows")
    return df

def profile(df):
    calendar = set(range(int(df.week.min()), int(df.week.max()) + 1))
    rows, gaps = [], []
    for sku, g in df.groupby("sku"):
        missing = sorted(calendar - set(g.week))
        gaps += [{"sku": sku, "missing_week": w} for w in missing]
        d = g.demand
        cv = d.std() / d.mean() if len(d) > 1 and d.mean() else float("nan")
        rows.append({
            "sku": sku, "observed_weeks": len(g), "missing_weeks": len(missing),
            "total_demand": d.sum(), "mean": d.mean(), "median": d.median(),
            "std_dev": d.std(), "min": d.min(), "max": d.max(), "cv": cv,
            "demand_value": (d * g.unit_cost).sum()})
    p = pd.DataFrame(rows)
    p["xyz"] = p.cv.map(lambda v: "n/a" if pd.isna(v) else "X" if v <= 0.5 else "Y" if v <= 1 else "Z")
    p = p.sort_values("demand_value", ascending=False)
    before = p.demand_value.cumsum().shift(fill_value=0) / max(p.demand_value.sum(), 1)
    p["abc"] = ["A" if s < 0.8 else "B" if s < 0.95 else "C" for s in before]
    return p.sort_values("sku").round(2), pd.DataFrame(gaps, columns=["sku", "missing_week"])

def chart(df, path):
    skus = sorted(df.sku.unique())
    weeks = range(int(df.week.min()), int(df.week.max()) + 1)
    fig, axes = plt.subplots(len(skus), 1, figsize=(10, 1.8 * len(skus)), sharex=True, squeeze=False)
    for ax, sku in zip(axes[:, 0], skus):
        s = df[df.sku == sku].set_index("week").demand.reindex(weeks)
        ax.plot(s.index, s.values, "o")  # points only: gaps are not interpolated
        ax.set_title(sku); ax.set_ylabel("demand")
    axes[-1, 0].set_xlabel("week")
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)

if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "data/practice-data.csv"
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "output")
    try:
        df = load(src)
    except ValueError as e:
        sys.exit(f"REJECTED: {e}")
    out.mkdir(exist_ok=True)
    p, gaps = profile(df)
    p.to_csv(out / "demand_profile.csv", index=False)
    gaps.to_csv(out / "missing_weeks.csv", index=False)
    chart(df, out / "demand_chart.png")
    print(f"OK: {len(df)} rows, {len(p)} SKUs, {len(gaps)} missing SKU-weeks, total demand {df.demand.sum()}")
