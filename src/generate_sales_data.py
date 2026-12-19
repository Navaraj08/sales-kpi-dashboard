"""Generate synthetic multi-year B2B/retail sales data for BI star-schema testing."""

from pathlib import Path
import numpy as np
import pandas as pd


PRODUCTS = [
    ("PRD-101", "Technology", "Laptops", "ProBook 14", 980.0, 0.28),
    ("PRD-102", "Technology", "Monitors", "UltraView 27", 340.0, 0.34),
    ("PRD-103", "Technology", "Accessories", "DockHub USB-C", 110.0, 0.48),
    ("PRD-201", "Office Supplies", "Paper", "Executive Print Pack", 42.0, 0.44),
    ("PRD-202", "Office Supplies", "Storage", "Archive Box Set", 36.0, 0.41),
    ("PRD-203", "Office Supplies", "Binders", "HeavyDuty Binder Kit", 28.0, 0.50),
    ("PRD-301", "Furniture", "Chairs", "ErgoMesh Chair", 420.0, 0.26),
    ("PRD-302", "Furniture", "Desks", "Standing Desk Core", 590.0, 0.24),
    ("PRD-303", "Furniture", "Tables", "Collab Meeting Table", 710.0, 0.21),
]

REGIONS = ["North", "South", "East", "West"]
SEGMENTS = ["Enterprise", "SMB", "Consumer"]


def generate_sales_transactions(n_orders: int = 3600, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    dates_2024 = pd.date_range("2024-01-01", "2024-12-31", freq="D")
    dates_2025 = pd.date_range("2025-01-01", "2025-12-31", freq="D")
    all_dates = np.concatenate([dates_2024, dates_2025])
    # Mild YoY volume uplift + Q4 seasonality
    months = pd.to_datetime(all_dates).month
    years = pd.to_datetime(all_dates).year
    weights = np.where(months >= 10, 1.35, 1.0) * np.where(years == 2025, 1.12, 1.0)
    weights = weights / weights.sum()

    order_dates = rng.choice(all_dates, size=n_orders, p=weights)
    product_idx = rng.integers(0, len(PRODUCTS), size=n_orders)
    region = rng.choice(REGIONS, size=n_orders, p=[0.28, 0.22, 0.26, 0.24])
    segment = rng.choice(SEGMENTS, size=n_orders, p=[0.30, 0.42, 0.28])
    quantity = rng.integers(1, 9, size=n_orders)
    discount_pct = rng.choice(
        [0.0, 0.05, 0.10, 0.15, 0.20, 0.25],
        size=n_orders,
        p=[0.38, 0.18, 0.18, 0.12, 0.09, 0.05],
    )

    rows = []
    for i in range(n_orders):
        pid, cat, subcat, pname, list_price, base_margin = PRODUCTS[product_idx[i]]
        gross_sales = list_price * quantity[i]
        discount_amt = round(gross_sales * discount_pct[i], 2)
        net_sales = round(gross_sales - discount_amt, 2)
        unit_cost = list_price * (1.0 - base_margin)
        cost_amt = round(unit_cost * quantity[i], 2)
        rows.append(
            {
                "order_id": f"ORD-{i + 1:06d}",
                "order_date": pd.Timestamp(order_dates[i]).strftime("%Y-%m-%d"),
                "product_id": pid,
                "category": cat,
                "sub_category": subcat,
                "product_name": pname,
                "region": region[i],
                "segment": segment[i],
                "quantity": int(quantity[i]),
                "discount_pct": float(discount_pct[i]),
                "gross_sales": round(gross_sales, 2),
                "discount_amount": discount_amt,
                "net_sales": net_sales,
                "cost_amount": cost_amt,
                "gross_profit": round(net_sales - cost_amt, 2),
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    out_path = Path("data") / "sample_sales_data.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df = generate_sales_transactions()
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df):,} synthetic orders to {out_path}")


if __name__ == "__main__":
    main()
