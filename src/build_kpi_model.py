"""Build Power BI-ready star schema CSVs and an executive KPI summary."""

from pathlib import Path
import pandas as pd


def build_star_schema(input_path: Path, output_dir: Path) -> None:
    if not input_path.exists():
        raise FileNotFoundError(
            f"Missing input file: {input_path}. Run `python src/generate_sales_data.py` first."
        )

    df = pd.read_csv(input_path, parse_dates=["order_date"])
    output_dir.mkdir(parents=True, exist_ok=True)

    # Dimension: Date
    date_range = pd.date_range(df["order_date"].min(), df["order_date"].max(), freq="D")
    dim_date = pd.DataFrame(
        {
            "date_key": date_range.strftime("%Y%m%d").astype(int),
            "date": date_range.strftime("%Y-%m-%d"),
            "year": date_range.year,
            "quarter": "Q" + date_range.quarter.astype(str),
            "month": date_range.month,
            "month_name": date_range.strftime("%b"),
            "year_month": date_range.strftime("%Y-%m"),
        }
    )

    # Dimension: Product
    dim_product = (
        df[["product_id", "category", "sub_category", "product_name"]]
        .drop_duplicates()
        .sort_values("product_id")
        .reset_index(drop=True)
    )

    # Dimension: Region + Segment
    dim_region = (
        df[["region", "segment"]]
        .drop_duplicates()
        .sort_values(["region", "segment"])
        .reset_index(drop=True)
    )
    dim_region.insert(0, "region_id", [f"REG-{i + 1:02d}" for i in range(len(dim_region))])

    # Fact: Sales
    fact = df.merge(dim_region, on=["region", "segment"], how="left")
    fact["date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
    fact_sales = fact[
        [
            "order_id",
            "date_key",
            "product_id",
            "region_id",
            "quantity",
            "discount_pct",
            "gross_sales",
            "discount_amount",
            "net_sales",
            "cost_amount",
            "gross_profit",
        ]
    ]

    dim_date.to_csv(output_dir / "dim_date.csv", index=False)
    dim_product.to_csv(output_dir / "dim_product.csv", index=False)
    dim_region.to_csv(output_dir / "dim_region.csv", index=False)
    fact_sales.to_csv(output_dir / "fact_sales.csv", index=False)

    # Executive KPI summary (YoY & Category)
    df["year"] = df["order_date"].dt.year
    yearly = df.groupby("year").agg(
        orders=("order_id", "count"),
        net_sales=("net_sales", "sum"),
        gross_sales=("gross_sales", "sum"),
        discount_amount=("discount_amount", "sum"),
        gross_profit=("gross_profit", "sum"),
    )
    yearly["margin_pct"] = yearly["gross_profit"] / yearly["net_sales"]
    yearly["discount_rate"] = yearly["discount_amount"] / yearly["gross_sales"]
    yearly["aov"] = yearly["net_sales"] / yearly["orders"]

    by_cat = (
        df.groupby("category")
        .agg(
            net_sales=("net_sales", "sum"),
            gross_sales=("gross_sales", "sum"),
            discount_amount=("discount_amount", "sum"),
            gross_profit=("gross_profit", "sum"),
        )
        .sort_values("net_sales", ascending=False)
    )
    by_cat["margin_pct"] = by_cat["gross_profit"] / by_cat["net_sales"]
    by_cat["discount_rate"] = by_cat["discount_amount"] / by_cat["gross_sales"]

    by_region = (
        df.groupby("region")
        .agg(net_sales=("net_sales", "sum"), gross_profit=("gross_profit", "sum"))
        .sort_values("net_sales", ascending=False)
    )
    by_region["margin_pct"] = by_region["gross_profit"] / by_region["net_sales"]

    lines = [
        "# Executive KPI Summary",
        "",
        f"- **Input file:** `{input_path.as_posix()}`",
        f"- **Total orders processed:** {len(df):,}",
        "",
        "## Annual Performance",
        "",
        "| Year | Orders | Net Sales | Gross Profit | Margin % | Discount Rate | AOV |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for year, r in yearly.iterrows():
        lines.append(
            f"| {year} | {int(r['orders']):,} | ${r['net_sales']:,.0f} | ${r['gross_profit']:,.0f} | "
            f"{r['margin_pct']:.1%} | {r['discount_rate']:.1%} | ${r['aov']:,.0f} |"
        )

    years = sorted(yearly.index.tolist())
    if len(years) >= 2:
        prev_y, curr_y = years[-2], years[-1]
        rev_yoy = (yearly.loc[curr_y, "net_sales"] / yearly.loc[prev_y, "net_sales"]) - 1
        gp_yoy = (yearly.loc[curr_y, "gross_profit"] / yearly.loc[prev_y, "gross_profit"]) - 1
        lines.extend(
            [
                "",
                f"**YoY Change ({prev_y} → {curr_y}):** Net Sales **{rev_yoy:+.1%}** · Gross Profit **{gp_yoy:+.1%}**",
            ]
        )

    lines.extend(
        [
            "",
            "## Category Breakdown (All Years)",
            "",
            "| Category | Net Sales | Gross Profit | Margin % | Discount Rate |",
            "| :--- | ---: | ---: | ---: | ---: |",
        ]
    )
    for cat, r in by_cat.iterrows():
        lines.append(
            f"| {cat} | ${r['net_sales']:,.0f} | ${r['gross_profit']:,.0f} | {r['margin_pct']:.1%} | {r['discount_rate']:.1%} |"
        )

    lines.extend(
        [
            "",
            "## Regional Breakdown (All Years)",
            "",
            "| Region | Net Sales | Gross Profit | Margin % |",
            "| :--- | ---: | ---: | ---: |",
        ]
    )
    for reg, r in by_region.iterrows():
        lines.append(
            f"| {reg} | ${r['net_sales']:,.0f} | ${r['gross_profit']:,.0f} | {r['margin_pct']:.1%} |"
        )

    lines.extend(
        [
            "",
            "*Note: Generated from synthetic demo data for star-schema testing. Replace `data/sample_sales_data.csv` with a real dataset before reporting actual business findings.*",
        ]
    )

    summary_path = output_dir / "executive_kpi_summary.md"
    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Exported star-schema CSVs and {summary_path}")


def main() -> None:
    build_star_schema(Path("data/sample_sales_data.csv"), Path("outputs"))


if __name__ == "__main__":
    main()
