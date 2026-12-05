import pandas as pd
from sqlalchemy import create_engine
from etl_scripts import config

# 1. Connect to PostgreSQL
engine = create_engine(config.DB_URL)

# 2. Create the tables from our SQL file
with engine.begin() as conn:
    conn.exec_driver_sql(open("sql_scripts/create_tables.sql").read())

# 3. Read cleaned data
df = pd.read_csv(f"{config.PROCESSED_DIR}/sales_clean.csv", dtype={"item_code": str})

# 4. Dimension: unique products, numbered 1, 2, 3...
dim = df[["supplier", "item_code", "item_description", "item_type"]].drop_duplicates(["supplier", "item_code"])
dim.insert(0, "product_key", range(1, len(dim) + 1))
dim.to_sql("dim_product", engine, if_exists="append", index=False)

# 5. Fact: sales + the product_key of each product
fact = df.merge(dim[["product_key", "supplier", "item_code"]], on=["supplier", "item_code"])
fact = fact.rename(columns={"cal_month_num": "month"})
fact = fact[["product_key", "sale_date", "calendar_year", "quarter", "month",
             "rtl_sales", "rtl_transfers", "whs_sales", "total_sales", "is_return"]]
fact.to_sql("fact_sales", engine, if_exists="append", index=False)

# 6. Summary: total sales per category and quarter
summary = (
    fact.merge(dim[["product_key", "item_type"]], on="product_key")
        .groupby(["item_type", "calendar_year", "quarter"], as_index=False)
        .agg(total_retail=("rtl_sales", "sum"),
             total_wholesale=("whs_sales", "sum"),
             total_sales=("total_sales", "sum"),
             num_records=("total_sales", "count"))
)
summary.to_sql("sales_summary_by_category", engine, if_exists="append", index=False)

print(f"Loaded: {len(dim)} products, {len(fact)} sales, {len(summary)} summary rows")