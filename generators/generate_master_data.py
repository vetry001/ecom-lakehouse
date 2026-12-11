from faker import Faker
import json
import random
from pathlib import Path

fake = Faker()

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


def generate_customers(count=1000):

    customers = []

    for customer_id in range(1, count + 1):

        customers.append({
            "customer_id": customer_id,
            "customer_name": fake.name(),
            "email": fake.email(),
            "city": fake.city()
        })

    return customers


def generate_products(count=100):

    products = []

    categories = [
        "Electronics",
        "Fashion",
        "Home",
        "Beauty"
    ]

    for product_id in range(1, count + 1):

        products.append({
            "product_id": product_id,
            "product_name": f"Product_{product_id}",
            "category": random.choice(categories),
            "price": round(random.uniform(100, 50000), 2)
        })

    return products


def save_json(filename, data):

    with open(DATA_DIR / filename, "w") as file:
        json.dump(data, file, indent=4)


if __name__ == "__main__":

    customers = generate_customers()
    products = generate_products()

    save_json("customers.json", customers)
    save_json("products.json", products)

    print("Master data generated successfully")