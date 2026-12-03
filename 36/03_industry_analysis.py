# 03_industry_analysis.py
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

# %% 2. Industry summary table
summary = ind.groupby("industry").agg(
    total_amount=("txn_amount", "sum"),
    total_count=("txn_count", "sum"),
).reset_index()

# Weighted average = total amount / total count (more accurate than averaging monthly averages)
summary["avg_value"] = summary["total_amount"] / summary["total_count"]
summary["amount_share_pct"] = summary["total_amount"] / summary["total_amount"].sum() * 100
summary["count_share_pct"] = summary["total_count"] / summary["total_count"].sum() * 100

# %% 3. Rankings
summary["rank_amount"] = summary["total_amount"].rank(ascending=False).astype(int)
summary["rank_count"] = summary["total_count"].rank(ascending=False).astype(int)
summary["rank_avg_value"] = summary["avg_value"].rank(ascending=False).astype(int)
summary = summary.sort_values("rank_amount").reset_index(drop=True)

show = summary.copy()
show["total_amount"] = show["total_amount"] / 1e9   # NT$ billion
show["total_count"] = show["total_count"] / 1e6     # million transactions
show = show.rename(columns={"total_amount": "amount_NT$bn", "total_count": "count_million"})
print(show.to_string(index=False))

print("\nHighest amount        :", summary.sort_values("total_amount").iloc[-1]["industry"])
print("Highest count         :", summary.sort_values("total_count").iloc[-1]["industry"])
print("Highest avg value     :", summary.sort_values("avg_value").iloc[-1]["industry"])
print("Lowest  avg value     :", summary.sort_values("avg_value").iloc[0]["industry"])

# %% 4. Save the ranking table
summary.to_csv(OUT / "industry_ranking.csv", index=False, encoding="utf-8-sig")

# %% 5. Charts (one horizontal bar chart per metric)
def bar_chart(df, col, title, xlabel, filename, scale=1.0, color="#4C78A8"):
    d = df.sort_values(col)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(d["industry"], d[col] / scale, color=color)
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.margins(x=0.12)
    plt.tight_layout()
    plt.savefig(OUT / filename, dpi=150)
    plt.close()

bar_chart(summary, "total_amount", "Transaction Amount by Industry (2014-2026)",
          "NT$ billion", "industry_amount.png", scale=1e9)
bar_chart(summary, "total_count", "Transaction Count by Industry (2014-2026)",
          "Million transactions", "industry_count.png", scale=1e6, color="#F58518")
bar_chart(summary, "avg_value", "Average Transaction Value by Industry (2014-2026)",
          "NT$ per transaction", "industry_avg_value.png", color="#54A24B")

print("\nDone. Charts and ranking saved in", OUT.resolve())
