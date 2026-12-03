# 04_trend_analysis.py
# Run AFTER 01_preprocessing.py. Run from the project folder.
# "# %%" markers = Run Cell in VS Code.

# %% 1. Imports & load
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # save charts to files; remove this line to show charts in a window
import matplotlib.pyplot as plt

OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

ind = pd.read_csv("data/clean/industry_clean.csv", parse_dates=["date"])
pd.options.display.float_format = "{:,.2f}".format
pd.options.display.width = 150

last_date = ind["date"].max()
last_year, last_month = last_date.year, last_date.month
print(f"Data ends at {last_date:%Y-%m}. {last_year} is a PARTIAL year (Jan-{last_date:%b}).")

# %% 2. Monthly trend (all industries combined)
monthly = ind.groupby("date")[["txn_amount", "txn_count"]].sum()
monthly["avg_value"] = monthly["txn_amount"] / monthly["txn_count"]
monthly["amount_bn"] = monthly["txn_amount"] / 1e9
monthly["count_m"] = monthly["txn_count"] / 1e6

print("\nTop 5 months by amount (NT$ billion):")
print(monthly["amount_bn"].nlargest(5).to_string())
print("\nBottom 5 months by amount (NT$ billion):")
print(monthly["amount_bn"].nsmallest(5).to_string())

# %% 3. Yearly trend
yearly = ind.groupby("year")[["txn_amount", "txn_count"]].sum()
yearly["avg_value"] = yearly["txn_amount"] / yearly["txn_count"]
yearly["amount_bn"] = yearly["txn_amount"] / 1e9
yearly["count_m"] = yearly["txn_count"] / 1e6
yearly["months_in_data"] = ind.groupby("year")["date"].nunique()

# Fair year-over-year growth: compare the same months (Jan..last_month) in every year
same_period = (
    ind[ind["month"] <= last_month]
    .groupby("year")[["txn_amount", "txn_count"]].sum()
)
yearly["amount_yoy_pct"] = yearly["amount_bn"].pct_change() * 100        # full-year basis
yearly["amount_yoy_same_period_pct"] = same_period["txn_amount"].pct_change() * 100
yearly["count_yoy_same_period_pct"] = same_period["txn_count"].pct_change() * 100

print("\nYearly summary:")
print(yearly[["months_in_data", "amount_bn", "count_m", "avg_value",
              "amount_yoy_pct", "amount_yoy_same_period_pct"]].to_string())

# Compound annual growth rate over full years only (2014-2025)
full = yearly[yearly["months_in_data"] == 12]
n_years = full.index.max() - full.index.min()
cagr = (full["txn_amount"].iloc[-1] / full["txn_amount"].iloc[0]) ** (1 / n_years) - 1
print(f"\nCAGR of amount, {full.index.min()}-{full.index.max()}: {cagr*100:.1f}% per year")

# %% 4. Seasonality (average share of the year by calendar month, full years only)
full_years = full.index
season = ind[ind["year"].isin(full_years)].groupby(["year", "month"])["txn_amount"].sum().unstack()
season_share = season.div(season.sum(axis=1), axis=0) * 100   # % of each year's total
season_avg = season_share.mean()
print("\nAverage share of yearly amount by month (%):")
print(season_avg.round(2).to_string())
print(f"Strongest month: {season_avg.idxmax()}  |  Weakest month: {season_avg.idxmin()}")

# %% 5. Amount by industry per year (for trend per industry)
ind_year = ind.pivot_table(index="year", columns="industry", values="txn_amount", aggfunc="sum") / 1e9

# %% 6. Save tables
yearly.to_csv(OUT / "yearly_trend.csv", encoding="utf-8-sig")
monthly.to_csv(OUT / "monthly_trend.csv", encoding="utf-8-sig")

# %% 7. Charts
# 7a. Monthly transaction trend (amount + count)
fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(monthly.index, monthly["amount_bn"], color="#4C78A8", label="Amount (NT$ billion)")
ax1.set_ylabel("Amount (NT$ billion)", color="#4C78A8")
ax2 = ax1.twinx()
ax2.plot(monthly.index, monthly["count_m"], color="#F58518", alpha=0.8, label="Count (million)")
ax2.set_ylabel("Count (million transactions)", color="#F58518")
ax1.set_title("Monthly E-commerce Credit Card Transactions in Taiwan")
plt.tight_layout()
plt.savefig(OUT / "trend_monthly.png", dpi=150)
plt.close()

# 7b. Yearly transaction trend (2026 is partial -> lighter color)
fig, ax = plt.subplots(figsize=(10, 5))
colors = ["#4C78A8" if m == 12 else "#BFD3E6" for m in yearly["months_in_data"]]
bars = ax.bar(yearly.index.astype(str), yearly["amount_bn"], color=colors)
ax.bar_label(bars, fmt="%.0f", fontsize=8, padding=2)
ax.set_title(f"Yearly Transaction Amount (NT$ billion) - {last_year} is partial (Jan-{last_date:%b})")
ax.set_ylabel("NT$ billion")
plt.tight_layout()
plt.savefig(OUT / "trend_yearly_amount.png", dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(10, 5))
bars = ax.bar(yearly.index.astype(str), yearly["count_m"], color=["#F58518" if m == 12 else "#FBD3A8" for m in yearly["months_in_data"]])
ax.bar_label(bars, fmt="%.0f", fontsize=8, padding=2)
ax.set_title(f"Yearly Transaction Count (million) - {last_year} is partial (Jan-{last_date:%b})")
ax.set_ylabel("Million transactions")
plt.tight_layout()
plt.savefig(OUT / "trend_yearly_count.png", dpi=150)
plt.close()

# 7c. Yearly amount by industry
fig, ax = plt.subplots(figsize=(11, 5.5))
ind_year.drop(index=last_year).plot(ax=ax, marker="o")   # drop the partial year so lines are comparable
ax.set_title(f"Yearly Transaction Amount by Industry (full years only, excl. {last_year})")
ax.set_ylabel("NT$ billion")
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(OUT / "trend_yearly_by_industry.png", dpi=150)
plt.close()

# 7d. Seasonality
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.bar(season_avg.index.astype(str), season_avg.values, color="#54A24B")
ax.axhline(100 / 12, color="gray", linestyle="--", label="Even share (8.33%)")
ax.set_title("Average Share of Yearly Amount by Month (full years)")
ax.set_xlabel("Month")
ax.set_ylabel("% of yearly amount")
ax.legend()
plt.tight_layout()
plt.savefig(OUT / "trend_seasonality.png", dpi=150)
plt.close()

print("\nDone. Charts and tables saved in", OUT.resolve())
