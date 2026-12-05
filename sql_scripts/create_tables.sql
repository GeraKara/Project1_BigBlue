-- Drop in reverse dependency order so the script can be re-run
DROP TABLE IF EXISTS sales_summary_by_category;
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_product;

-- Dimension: one row per product (supplier + item_code)
CREATE TABLE dim_product (
    product_key       SERIAL PRIMARY KEY,
    supplier          VARCHAR(100) NOT NULL,
    item_code         VARCHAR(20)  NOT NULL,
    item_description  VARCHAR(255),
    item_type         VARCHAR(50)  NOT NULL,
    UNIQUE (supplier, item_code)
);

-- Fact: monthly sales per product
CREATE TABLE fact_sales (
    sales_id       SERIAL PRIMARY KEY,
    product_key    INT NOT NULL REFERENCES dim_product(product_key),
    sale_date      DATE NOT NULL,
    calendar_year  INT  NOT NULL,
    quarter        INT  NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month          INT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    rtl_sales      NUMERIC(12,2) NOT NULL,
    rtl_transfers  NUMERIC(12,2) NOT NULL,
    whs_sales      NUMERIC(12,2) NOT NULL,
    total_sales    NUMERIC(12,2) NOT NULL,
    is_return      BOOLEAN NOT NULL
);

-- Summary: totals per category and quarter
CREATE TABLE sales_summary_by_category (
    item_type       VARCHAR(50) NOT NULL,
    calendar_year   INT NOT NULL,
    quarter         INT NOT NULL,
    total_retail    NUMERIC(14,2),
    total_wholesale NUMERIC(14,2),
    total_sales     NUMERIC(14,2),
    num_records     INT,
    PRIMARY KEY (item_type, calendar_year, quarter)
);