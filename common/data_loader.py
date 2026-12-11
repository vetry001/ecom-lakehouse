import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):

    with open(DATA_DIR / filename, "r") as file:
        return json.load(file)


def get_random_customer(customers):
    return random.choice(customers)


def get_random_product(products):
    return random.choice(products)


def get_random_order(orders):
    return random.choice(orders)