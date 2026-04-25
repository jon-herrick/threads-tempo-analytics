import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

random.seed(42)
np.random.seed(42)

# Product catalog
PRODUCTS = {
    "tops": [
        ("Oversized Graphic Tee", 45),
        ("Washed Hoodie", 95),
        ("Coach Jacket", 135),
        ("Crewneck Sweatshirt", 75),
        ("Zip-Up Fleece", 110),
    ],
    "bottoms": [
        ("Cargo Pants", 120),
        ("Relaxed Denim", 145),
        ("Track Pants", 85),
        ("Nylon Shorts", 65),
        ("Sweat Shorts", 55),
    ],
    "accessories": [
        ("Logo Cap", 35),
        ("Beanie", 28),
        ("Tote Bag", 40),
        ("Socks 3-Pack", 22),
        ("Crossbody Bag", 68),
    ],
    "footwear": [
        ("Classic Low Sneaker", 110),
        ("Chunky Runner", 155),
        ("Slip-On Mule", 90),
        ("Canvas High-Top", 130),
        ("Sandal", 75),
    ],
}

# Flatten for easy lookup
ALL_PRODUCTS = []
for cat, items in PRODUCTS.items():
    for name, price in items:
        ALL_PRODUCTS.append({"category": cat, "product_name": name, "unit_price": price})

DISCOUNT_TIERS = [0, 10, 20, 30]

# Customer pool
NUM_CUSTOMERS = 180
CUSTOMER_IDS = [f"CUST{str(i).zfill(4)}" for i in range(1, NUM_CUSTOMERS + 1)]

# Date range: all of 2024
START_DATE = datetime(2024, 1, 1)
END_DATE = datetime(2024, 12, 31)
DATE_RANGE = (END_DATE - START_DATE).days


def random_date():
    return START_DATE + timedelta(days=random.randint(0, DATE_RANGE))


def pick_products_for_order(first_category=None):
    """
    Returns a list of (product_dict, quantity) for one order.
    Patterns baked in:
    1. High-discount orders → higher quantity (volume driver, thin margin)
    2. Accessories act as loss leader: cheap, drive repeat visits
    3. Accessories + footwear frequently co-purchased
    """
    items = []

    if first_category:
        # Force first purchase to the given category
        candidates = [p for p in ALL_PRODUCTS if p["category"] == first_category]
        primary = random.choice(candidates)
    else:
        # Weighted category selection — footwear and accessories co-purchase pattern
        weights = {"tops": 3, "bottoms": 2, "accessories": 2, "footwear": 2}
        category = random.choices(
            list(weights.keys()), weights=list(weights.values())
        )[0]
        candidates = [p for p in ALL_PRODUCTS if p["category"] == category]
        primary = random.choice(candidates)

    items.append(primary)

    # Accessories + footwear cross-sell: if primary is footwear, add an accessory 60% of the time
    if primary["category"] == "footwear" and random.random() < 0.60:
        acc = random.choice([p for p in ALL_PRODUCTS if p["category"] == "accessories"])
        items.append(acc)

    # If primary is accessory, add footwear 45% of the time
    if primary["category"] == "accessories" and random.random() < 0.45:
        fw = random.choice([p for p in ALL_PRODUCTS if p["category"] == "footwear"])
        items.append(fw)

    return items


rows = []
order_counter = 1

# --- Pattern 2: accessories as loss leader — seed repeat buyers ---
# 40 customers make their first purchase in accessories, then come back
repeat_seeds = random.sample(CUSTOMER_IDS, 40)
first_purchase_done = set()

for cust in repeat_seeds:
    date = random_date()
    products = pick_products_for_order(first_category="accessories")
    discount = random.choices([0, 10], weights=[60, 40])[0]  # low discount on first buy

    for prod in products:
        qty = 1
        revenue = round(prod["unit_price"] * qty * (1 - discount / 100), 2)
        rows.append({
            "order_id": f"ORD{str(order_counter).zfill(5)}",
            "date": date.strftime("%Y-%m-%d"),
            "product_name": prod["product_name"],
            "category": prod["category"],
            "unit_price": prod["unit_price"],
            "quantity": qty,
            "discount_pct": discount,
            "revenue": revenue,
            "customer_id": cust,
        })
    order_counter += 1
    first_purchase_done.add(cust)

    # 70% chance of a follow-up purchase in tops/bottoms/footwear
    if random.random() < 0.70:
        date2 = date + timedelta(days=random.randint(14, 90))
        if date2 > END_DATE:
            date2 = END_DATE
        followup_cat = random.choice(["tops", "bottoms", "footwear"])
        products2 = pick_products_for_order(first_category=followup_cat)
        discount2 = random.choices(DISCOUNT_TIERS, weights=[40, 25, 20, 15])[0]

        for prod in products2:
            qty = 1
            revenue = round(prod["unit_price"] * qty * (1 - discount2 / 100), 2)
            rows.append({
                "order_id": f"ORD{str(order_counter).zfill(5)}",
                "date": date2.strftime("%Y-%m-%d"),
                "product_name": prod["product_name"],
                "category": prod["category"],
                "unit_price": prod["unit_price"],
                "quantity": qty,
                "discount_pct": discount2,
                "revenue": revenue,
                "customer_id": cust,
            })
        order_counter += 1

# --- Fill remaining rows up to 500 ---
used_rows = len(rows)
remaining_orders = 500 - order_counter + 1

for _ in range(remaining_orders):
    cust = random.choice(CUSTOMER_IDS)
    date = random_date()

    # Pattern 1: high-discount orders → higher quantity
    discount = random.choices(DISCOUNT_TIERS, weights=[35, 28, 22, 15])[0]
    if discount >= 20:
        qty = random.choices([2, 3, 4, 5], weights=[40, 30, 20, 10])[0]
    else:
        qty = random.choices([1, 2, 3], weights=[65, 25, 10])[0]

    products = pick_products_for_order()

    for prod in products:
        revenue = round(prod["unit_price"] * qty * (1 - discount / 100), 2)
        rows.append({
            "order_id": f"ORD{str(order_counter).zfill(5)}",
            "date": date.strftime("%Y-%m-%d"),
            "product_name": prod["product_name"],
            "category": prod["category"],
            "unit_price": prod["unit_price"],
            "quantity": qty,
            "discount_pct": discount,
            "revenue": revenue,
            "customer_id": cust,
        })
    order_counter += 1

df = pd.DataFrame(rows)
df = df.head(500)  # enforce exactly 500 rows
df.to_csv("threads_tempo_sales.csv", index=False)
print(f"Generated threads_tempo_sales.csv — {len(df)} rows, {df['order_id'].nunique()} orders, {df['customer_id'].nunique()} unique customers")
print(df.head())
