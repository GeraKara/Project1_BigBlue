import pandas as pd
from etl_scripts import config

# 1. Load data (all as text; types are set explicitly below)
df = pd.read_csv(f"{config.PROCESSED_DIR}/sales_combined.csv", dtype=str)
rows_in = len(df)

# 2. Data types
df["calendar_year"] = df["calendar_year"].astype(int)
df["cal_month_num"] = df["cal_month_num"].astype(int)
for col in ["rtl_sales", "rtl_transfers", "whs_sales"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)

# 3. Text cleaning
text_cols = ["supplier", "item_description", "item_type"]
for col in text_cols:
    df[col] = (
        df[col]
        .str.replace(r'["`;]', "", regex=True)   
        .str.replace(r"\s+", " ", regex=True)    
        .str.strip()
        .str.upper()
    )

# 4. Supplier: null or "DEFAULT" → "NO SUPPLIER"
df["supplier"] = df["supplier"].fillna("NO SUPPLIER").replace("DEFAULT", "NO SUPPLIER")

# 5. Duplicates (safety check)
df = df.drop_duplicates()

# 6. Shaping: derived columns for analysis
df["quarter"] = (df["cal_month_num"] - 1) // 3 + 1
df["sale_date"] = pd.to_datetime(
    dict(year=df["calendar_year"], month=df["cal_month_num"], day=1)
)
df["total_sales"] = df["rtl_sales"] + df["whs_sales"]
df["is_return"] = (df[["rtl_sales", "rtl_transfers", "whs_sales"]] < 0).any(axis=1)

# 7. Save cleaned data and print a short summary
df.to_csv(f"{config.PROCESSED_DIR}/sales_clean.csv", index=False)
print(f"Rows in: {rows_in} | Rows out: {len(df)}")
print(f"Categories: {df['item_type'].nunique()} | Returns flagged: {df['is_return'].sum()}")