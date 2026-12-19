# Executive Sales & Margin KPI Dashboard

**Star-schema data pipeline and executive KPI summary built for Power BI, Tableau, and Excel reporting.**

---

## Business Problem

Leadership teams often spend hours stitching together monthly spreadsheets to answer basic performance questions:

- Which **regions and product categories** drive revenue vs. gross margin erosion?
- How is **YoY growth** trending across customer segments?
- Where are **discounts compressing margin** without lifting volume?

This repo provides a repeatable, Power BI–ready **star schema** pipeline (`dim_date`, `dim_product`, `dim_region`, `fact_sales`) and an automated KPI summary table.

---

## Repository Structure

```text
sales-kpi-dashboard/
├── data/
│   └── README.md                 # Data source setup & star-schema diagram
├── outputs/
│   └── executive_kpi_summary.md  # Generated YoY & margin summary snapshot
├── src/
│   ├── generate_sales_data.py    # Synthetic multi-region sales generator
│   └── build_kpi_model.py        # Star-schema CSV exporter & KPI engine
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic multi-year sales transactions (2024–2025)
python src/generate_sales_data.py

# 3. Build star-schema tables & executive KPI summary
python src/build_kpi_model.py
```

Outputs exported to `outputs/` (ready to import directly into **Power BI / Tableau / Excel Power Query**):
- `dim_date.csv`, `dim_product.csv`, `dim_region.csv`, `fact_sales.csv`
- `executive_kpi_summary.md` — Automated revenue, gross profit, gross margin %, discount rate, and YoY growth table.

---

## Recommended Dashboard Layout (Power BI / Tableau)

1. **Top KPI Cards:** Total Revenue · Gross Margin % · YoY Revenue Growth · Avg. Order Value (AOV) · Discount Rate %
2. **Trend Visual:** Monthly Revenue & Gross Margin % combo chart (2024 vs. 2025)
3. **Drivers:** Margin % vs. Discount % scatter by Product Category; Revenue breakdown by Region
4. **Slicers:** Year · Quarter · Region · Segment · Category

---

## Next Steps (Roadmap)

- [ ] Load a real retail dataset (e.g., Superstore Sales) into `data/`
- [ ] Build & attach screenshots of the **Power BI Executive Dashboard**
- [ ] Add Power BI `.pbix` theme JSON and DAX measure documentation

---

<sub>Author: [Navaraj Sarma](https://github.com/Navaraj08) · MBA Candidate, Business Analytics</sub>
