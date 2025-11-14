"""Generate synthetic e-commerce datasets using Faker.

Creates five CSV files under the data_generation directory:
customers, products, orders, order_items, payments.
"""

from __future__ import annotations

import csv
import random
from datetime import date
from pathlib import Path
from typing import Dict, List

from faker import Faker

fake = Faker()

BASE_DIR = Path(__file__).resolve().parent

NUM_CUSTOMERS = 160
NUM_PRODUCTS = 140
NUM_ORDERS = 180

PAYMENT_METHODS = ["credit_card", "paypal", "bank_transfer", "gift_card"]
PRODUCT_CATEGORIES = [
    "electronics",
    "home",
    "beauty",
    "sports",
    "fashion",
    "outdoors",
    "toys",
    "grocery",
]


def write_csv(path: Path, headers: List[str], rows: List[Dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file_obj:
        writer = csv.DictWriter(file_obj, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def generate_customers() -> List[Dict[str, str]]:
    customers = []
    for customer_id in range(1, NUM_CUSTOMERS + 1):
        customers.append(
            {
                "customer_id": customer_id,
                "first_name": fake.first_name(),
                "last_name": fake.last_name(),
                "email": fake.unique.email(),
                "city": fake.city(),
            }
        )
    return customers


def generate_products() -> List[Dict[str, str]]:
    products = []
    for product_id in range(1, NUM_PRODUCTS + 1):
        products.append(
            {
                "product_id": product_id,
                "name": fake.catch_phrase(),
                "category": random.choice(PRODUCT_CATEGORIES),
                "price": f"{random.uniform(5, 500):.2f}",
            }
        )
    return products


def generate_orders(customers: List[Dict[str, str]]) -> List[Dict[str, str]]:
    orders = []
    for order_id in range(1, NUM_ORDERS + 1):
        orders.append(
            {
                "order_id": order_id,
                "customer_id": random.choice(customers)["customer_id"],
                "order_date": fake.date_between(
                    start_date="-18m", end_date=date.today()
                ).isoformat(),
            }
        )
    return orders


def generate_order_items(
    orders: List[Dict[str, str]], products: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    items: List[Dict[str, str]] = []
    order_totals = {int(order["order_id"]): 0.0 for order in orders}
    product_price_map = {
        int(product["product_id"]): float(product["price"]) for product in products
    }

    item_id = 1
    for order in orders:
        num_items = random.randint(1, 5)
        for _ in range(num_items):
            product = random.choice(products)
            quantity = random.randint(1, 4)
            product_id = int(product["product_id"])
            line_total = product_price_map[product_id] * quantity
            order_id = int(order["order_id"])
            order_totals[order_id] += line_total

            items.append(
                {
                    "item_id": item_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                }
            )
            item_id += 1

    # Attach totals for later use
    for order in orders:
        order["order_total"] = f"{order_totals[int(order['order_id'])]:.2f}"

    return items


def generate_payments(orders: List[Dict[str, str]]) -> List[Dict[str, str]]:
    payments = []
    for payment_id, order in enumerate(orders, start=1):
        amount = order.get("order_total") or f"{random.uniform(20, 500):.2f}"
        payments.append(
            {
                "payment_id": payment_id,
                "order_id": order["order_id"],
                "amount": amount,
                "payment_method": random.choice(PAYMENT_METHODS),
            }
        )
    return payments


def main() -> None:
    customers = generate_customers()
    products = generate_products()
    orders = generate_orders(customers)
    order_items = generate_order_items(orders, products)
    payments = generate_payments(orders)

    write_csv(BASE_DIR / "customers.csv", list(customers[0].keys()), customers)
    write_csv(BASE_DIR / "products.csv", list(products[0].keys()), products)

    order_headers = ["order_id", "customer_id", "order_date"]
    write_csv(BASE_DIR / "orders.csv", order_headers, [
        {k: order[k] for k in order_headers} for order in orders
    ])

    write_csv(BASE_DIR / "order_items.csv", list(order_items[0].keys()), order_items)
    write_csv(BASE_DIR / "payments.csv", list(payments[0].keys()), payments)
    print("Synthetic datasets created in", BASE_DIR)


if __name__ == "__main__":
    main()

