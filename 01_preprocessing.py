# 01_preprocessing.py
# Run from the project folder (Taiwan_Ecommerce_Project/), not from inside a subfolder.
# "# %%" markers create "Run Cell" buttons in VS Code (interactive mode).

# %% 1. Imports & paths
from pathlib import Path
import pandas as pd

RAW = Path("data/raw")
CLEAN = Path("data/clean")
CLEAN.mkdir(parents=True, exist_ok=True)

# %% 2. Load data (utf-8-sig because the files contain a BOM)
ind = pd.read_csv(RAW / "BANK_EC_ALL.csv", encoding="utf-8-sig")
reg = pd.read_csv(RAW / "NCCC_LCSUM_EC.csv", encoding="utf-8-sig")

print("Shapes (rows, columns):", ind.shape, reg.shape)
print(ind.head())
print(reg.head())

# %% 3. Rename columns to English
ind.columns = ["ym", "region", "industry", "txn_count", "txn_amount"]
reg.columns = ["ym", "region_code", "txn_count", "txn_amount"]

# %% 4. Fix date format (201401 -> 2014-01-01)
for df in (ind, reg):
    df["date"] = pd.to_datetime(df["ym"].astype(str), format="%Y%m")
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

# %% 5. Translate industry names
ind["industry"] = ind["industry"].map({
    "食": "Food",
    "衣": "Clothing",
    "住": "Housing",
    "行": "Transportation",
    "文教康樂": "Education & Recreation",
    "百貨": "Department Store",
    "其他": "Others",
})
print("Unmapped industries:", ind["industry"].isna().sum())

# %% 6. Calculate average transaction value
ind["avg_value"] = ind["txn_amount"] / ind["txn_count"]

# %% 7. Check missing values, duplicates, and negative values
for name, df in [("industry", ind), ("region", reg)]:
    print(f"--- {name} ---")
    print("Missing values:", df.isna().sum().sum())
    print("Duplicate rows:", df.duplicated().sum())

neg = reg[(reg["txn_amount"] < 0) | (reg["txn_count"] < 0)]
print("\nNegative rows in the region dataset:", len(neg))
print(neg)

# %% 8. Save cleaned datasets
ind.to_csv(CLEAN / "industry_clean.csv", index=False, encoding="utf-8-sig")
reg.to_csv(CLEAN / "region_clean.csv", index=False, encoding="utf-8-sig")
print("Done. Files saved in", CLEAN.resolve())
