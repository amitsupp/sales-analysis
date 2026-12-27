"""Create the practice dataset (four CSV files in the data/ folder).

The CSV files are already included, so you only need to run this
if you want to change the data:  python generate_data.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)  # same seed = same data every time
DATA_DIR = Path(__file__).parent / "data"
START, END = date(2025, 1, 1), date(2026, 11, 30)

# name, category, selling price, cost to the shop
PRODUCTS = [
    ("Laptop 14 inch", "Electronics", 820, 640), ("Monitor 27 inch", "Electronics", 260, 185),
    ("Wireless Mouse", "Electronics", 25, 11), ("Mechanical Keyboard", "Electronics", 85, 48),
    ("USB-C Hub", "Electronics", 45, 21), ("Webcam HD", "Electronics", 60, 33),
    ("Office Chair", "Furniture", 210, 172), ("Standing Desk", "Furniture", 480, 405),
    ("Bookshelf", "Furniture", 130, 108), ("Desk Lamp", "Furniture", 40, 27),
    ("Filing Cabinet", "Furniture", 160, 134), ("Notebook Pack", "Stationery", 12, 4),
    ("Gel Pen Set", "Stationery", 9, 3), ("Printer Paper Box", "Stationery", 32, 19),
    ("Whiteboard", "Stationery", 75, 41), ("Desk Organiser", "Stationery", 22, 9),
    ("Backpack", "Accessories", 65, 30), ("Laptop Sleeve", "Accessories", 28, 10),
    ("Water Bottle", "Accessories", 18, 6), ("Headphone Stand", "Accessories", 24, 10),
]
FIRST = ["Asha", "Ben", "Chen", "Diana", "Emeka", "Fatima", "George", "Hana", "Ivan", "Julia",
         "Kabir", "Lena", "Mateo", "Nina", "Omar", "Priya", "Quinn", "Rosa", "Sam", "Tara"]
LAST = ["Adams", "Bose", "Costa", "Dubois", "Evans", "Fischer", "Gupta", "Haddad", "Ito", "Jones",
        "Khan", "Lopez", "Mehta", "Novak", "Okafor"]


def main():
    DATA_DIR.mkdir(exist_ok=True)

    products = pd.DataFrame(
        [(i, *p) for i, p in enumerate(PRODUCTS, 1)],
        columns=["product_id", "product_name", "category", "unit_price", "unit_cost"],
    )

    names = random.sample([f"{f} {l}" for f in FIRST for l in LAST], 250)
    customers = pd.DataFrame({
        "customer_id": range(1, 251),
        "customer_name": names,
        "segment": random.choices(["Consumer", "Corporate", "Small Business"], [55, 25, 20], k=250),
        "region": random.choices(["North", "South", "East", "West"], [30, 20, 15, 35], k=250),
    })

    # More orders in November/December, plus slow growth over time
    days = [START + timedelta(d) for d in range((END - START).days + 1)]
    day_weights = [(1.8 if d.month in (11, 12) else 1.0) * (1 + i / 1200) for i, d in enumerate(days)]
    order_dates = sorted(random.choices(days, day_weights, k=2000))
    customer_weights = [random.paretovariate(2) for _ in range(250)]  # a few customers buy a lot
    orders = pd.DataFrame({
        "order_id": range(1, 2001),
        "customer_id": random.choices(range(1, 251), customer_weights, k=2000),
        "order_date": order_dates,
        "status": random.choices(["Completed", "Returned", "Cancelled"], [90, 6, 4], k=2000),
    })

    popularity = [4, 6, 14, 8, 9, 6, 6, 3, 4, 7, 3, 14, 13, 9, 3, 8, 8, 9, 10, 5]
    items = []
    for order_id in orders["order_id"]:
        chosen = set(random.choices(range(1, 21), popularity, k=random.choice([1, 1, 2, 2, 3, 4])))
        for product_id in sorted(chosen):
            is_furniture = PRODUCTS[product_id - 1][1] == "Furniture"
            # Furniture is discounted more often, which hurts its profit
            discount = random.choices([0, 0.05, 0.10, 0.20], [35, 20, 25, 20] if is_furniture else [70, 15, 10, 5])[0]
            quantity = random.choices([1, 2, 3, 5], [60, 25, 10, 5])[0]
            items.append((len(items) + 1, order_id, product_id, quantity, discount))
    order_items = pd.DataFrame(
        items, columns=["order_item_id", "order_id", "product_id", "quantity", "discount"]
    )

    for name, table in [("customers", customers), ("products", products),
                        ("orders", orders), ("order_items", order_items)]:
        table.to_csv(DATA_DIR / f"{name}.csv", index=False)
        print(f"data/{name}.csv: {len(table)} rows")


if __name__ == "__main__":
    main()
