# 02_eda.py
# Run AFTER 01_preprocessing.py (requires data/clean/*.csv).
# Run from the project folder. "# %%" markers = Run Cell in VS Code.

# %% 1. Imports & load
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files; remove this line to show charts in a window
import matplotlib.pyplot as plt

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

ind = pd.read_csv("data/clean/industry_clean.csv", parse_dates=["date"])
reg = pd.read_csv("data/clean/region_clean.csv", parse_dates=["date"])

pd.options.display.float_format = "{:,.2f}".format
pd.options.display.width = 150

# %% 2. Dataset overview
print("Industry data period:", ind["date"].min().date(), "->", ind["date"].max().date())
print("Number of months    :", ind["date"].nunique())
print("Number of industries:", ind["industry"].nunique())
print("Number of regions   :", reg["region_code"].nunique())

# %% 3. Totals & averages (industry dataset)
total_amount = ind["txn_amount"].sum()
total_count = ind["txn_count"].sum()
print(f"\nTotal transaction amount : NT$ {total_amount/1e9:,.1f} billion")
print(f"Total transaction count  : {total_count/1e6:,.1f} million transactions")
print(f"Average transaction value: NT$ {total_amount/total_count:,.0f} per transaction")

# %% 4. Highest & lowest values
# 4a. Per row (industry x month)
top = ind.loc[ind["txn_amount"].idxmax()]
low = ind.loc[ind["txn_amount"].idxmin()]
print(f"\nHighest (industry-month): {top['industry']} {top['date']:%Y-%m} = NT$ {top['txn_amount']/1e9:,.1f} billion")
print(f"Lowest  (industry-month): {low['industry']} {low['date']:%Y-%m} = NT$ {low['txn_amount']/1e9:,.2f} billion")

# 4b. Per month (all industries combined)
monthly = ind.groupby("date")[["txn_amount", "txn_count"]].sum()
print(f"Highest total month: {monthly['txn_amount'].idxmax():%Y-%m} (NT$ {monthly['txn_amount'].max()/1e9:,.1f} billion)")
print(f"Lowest total month : {monthly['txn_amount'].idxmin():%Y-%m} (NT$ {monthly['txn_amount'].min()/1e9:,.1f} billion)")

# %% 5. Descriptive statistics & distribution
print("\n--- describe (industry dataset) ---")
print(ind[["txn_count", "txn_amount", "avg_value"]].describe())

print("\nSkewness (>1 = right-skewed: many small values, a few very large ones):")
print(ind[["txn_count", "txn_amount", "avg_value"]].skew())

# %% 6. Distribution charts
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
for ax, col, title in zip(
    axes,
    ["txn_amount", "txn_count", "avg_value"],
    ["Transaction Amount (NT$)", "Transaction Count", "Average Transaction Value (NT$)"],
):
    ax.hist(ind[col], bins=30, edgecolor="white")
    ax.set_title(f"Distribution of {title}", fontsize=10)
    ax.set_ylabel("Frequency")
plt.tight_layout()
plt.savefig(OUT / "distribution_industry.png", dpi=150)
plt.close()

# Boxplot of monthly amount by industry (log scale because the range is very wide)
fig, ax = plt.subplots(figsize=(10, 5))
order = ind.groupby("industry")["txn_amount"].median().sort_values().index
ax.boxplot([ind.loc[ind["industry"] == i, "txn_amount"] for i in order], tick_labels=order)
ax.set_yscale("log")
ax.set_title("Monthly Transaction Amount by Industry (log scale)")
ax.tick_params(axis="x", rotation=30)
plt.tight_layout()
plt.savefig(OUT / "boxplot_industry.png", dpi=150)
plt.close()

# %% 7. Region dataset summary
print("\n--- describe (region dataset) ---")
print(reg[["txn_count", "txn_amount"]].describe())
print("\nTotal amount per region (code), top 5:")
print(reg.groupby("region_code")["txn_amount"].sum().sort_values(ascending=False).head(5))

print("\nDone. Charts saved in", OUT.resolve())
