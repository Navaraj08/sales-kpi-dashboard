# Data Directory

Raw and generated CSVs are gitignored so the repository stays lightweight.

## Star Schema Output
Running `python src/build_kpi_model.py` produces a BI-ready star schema in `outputs/`:

```text
          dim_date
             |
dim_region -- fact_sales -- dim_product
```

- **`fact_sales.csv`**: Order line items with `sales_amount`, `discount_amount`, `cost_amount`, `gross_profit`, and foreign keys (`date_key`, `product_id`, `region_id`).
- **`dim_date.csv`**: Calendar table with `year`, `quarter`, `month`, `month_name`, and `year_month`.
- **`dim_product.csv`**: Product catalog with `category`, `sub_category`, and `product_name`.
- **`dim_region.csv`**: Geographic hierarchy (`region`, `segment`).
