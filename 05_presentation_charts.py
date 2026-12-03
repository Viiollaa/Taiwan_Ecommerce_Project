# 05_presentation_charts.py
# Extra / improved charts for the report and PPT.
# Run AFTER 01_preprocessing.py. Run from the project folder.
# "# %%" markers = Run Cell in VS Code.

# %% 1. Imports & load
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files; remove this line to show charts in a window
import matplotlib.pyplot as plt

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)
ind = pd.read_csv("data/clean/industry_clean.csv", parse_dates=["date"])
pd.options.display.float_format = "{:,.1f}".format

last_date = ind["date"].max()
last_year, last_month = last_date.year, last_date.month

# %% 2. Improved distribution charts (readable units)
fig, axes = plt.subplots(1, 3, figsize=(15, 4))

# (a) Amount in NT$ billion, log-spaced bins because the data is extremely right-skewed
amt = ind["txn_amount"] / 1e9
axes[0].hist(amt, bins=np.logspace(np.log10(amt.min()), np.log10(amt.max()), 30), edgecolor="white")
axes[0].set_xscale("log")
axes[0].set_title("Monthly Transaction Amount (NT$ billion, log scale)", fontsize=10)

# (b) Count in millions
axes[1].hist(ind["txn_count"] / 1e6, bins=30, edgecolor="white", color="#F58518")
axes[1].set_title("Monthly Transaction Count (million)", fontsize=10)

# (c) Average value, cut at the 99th percentile so one outlier does not stretch the axis
cap = ind["avg_value"].quantile(0.99)
axes[2].hist(ind.loc[ind["avg_value"] <= cap, "avg_value"], bins=30, edgecolor="white", color="#54A24B")
axes[2].set_title(f"Average Transaction Value (NT$, up to 99th pct = {cap:,.0f})", fontsize=10)

for ax in axes:
    ax.set_ylabel("Frequency (industry-months)")
plt.tight_layout()
plt.savefig(OUT / "distribution_industry_v2.png", dpi=150)
plt.close()

# %% 3. Monthly amount: "Others" vs all other industries
piv = ind.assign(group=np.where(ind["industry"] == "Others", "Others", "All other industries")) \
         .pivot_table(index="date", columns="group", values="txn_amount", aggfunc="sum") / 1e9

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(piv.index, piv["All other industries"], color="#4C78A8", label="All other industries")
ax.plot(piv.index, piv["Others"], color="#E45756", label="Others (spikes in May/June since 2023)")
ax.set_title("Monthly Transaction Amount: 'Others' vs. All Other Industries")
ax.set_ylabel("NT$ billion")
ax.legend()
plt.tight_layout()
plt.savefig(OUT / "trend_monthly_others_vs_rest.png", dpi=150)
plt.close()

# %% 4. Yearly amount by industry, share of total (stacked) - full years only
ind_year = ind.pivot_table(index="year", columns="industry", values="txn_amount", aggfunc="sum") / 1e9
full = ind_year.drop(index=last_year)
share = full.div(full.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(11, 5.5))
share.plot(kind="bar", stacked=True, ax=ax, width=0.8)
ax.axvline(6.5, color="black", linestyle="--", linewidth=1)   # between 2020 and 2021
ax.set_ylim(0, 108)
ax.text(6.6, 102, "2021: industry mix changes sharply", fontsize=9, va="center")
ax.set_title("Industry Share of Yearly Transaction Amount (%)")
ax.set_ylabel("% of yearly amount")
ax.set_xlabel("")
ax.legend(fontsize=8, bbox_to_anchor=(1.01, 1), loc="upper left")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(OUT / "industry_share_by_year.png", dpi=150)
plt.close()

# %% 5. Growth by industry
# 5a. CAGR 2022-2025 (starts after the 2021 shift, so it is more comparable)
start, end = 2022, 2025
cagr = ((ind_year.loc[end] / ind_year.loc[start]) ** (1 / (end - start)) - 1) * 100
cagr = cagr.sort_values()

# 5b. Jan-last_month of 2026 vs the same months of 2025
same = ind[ind["month"] <= last_month].pivot_table(index="year", columns="industry", values="txn_amount", aggfunc="sum")
yoy = ((same.loc[last_year] / same.loc[last_year - 1] - 1) * 100).sort_values()

growth = pd.DataFrame({f"CAGR_{start}_{end}_pct": cagr, f"YoY_Jan{last_month:02d}_{last_year}_pct": yoy})
print(growth.sort_values(growth.columns[0], ascending=False))
growth.to_csv(OUT / "industry_growth.csv", encoding="utf-8-sig")

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
for ax, s, title, color in [
    (axes[0], cagr, f"Annual Growth Rate (CAGR) {start}-{end}", "#4C78A8"),
    (axes[1], yoy, f"Growth Jan-{last_date:%b} {last_year} vs {last_year - 1}", "#54A24B"),
]:
    bars = ax.barh(s.index, s.values, color=color)
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set_title(title)
    ax.set_xlabel("% growth in transaction amount")
    ax.margins(x=0.15)
plt.tight_layout()
plt.savefig(OUT / "industry_growth.png", dpi=150)
plt.close()

print("\nDone. Charts saved in", OUT.resolve())
