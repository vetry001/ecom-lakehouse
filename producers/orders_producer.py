import random

from common.utils import generate_id, current_timestamp


def generate_order(customers, products):

    customer = random.choice(customers)
    product = random.choice(products)

    quantity = random.randint(1, 5)

    return {
        "event_id": generate_id("EVT"),
        "order_id": generate_id("ORD"),
        "customer_id": customer["customer_id"],
        "product_id": product["product_id"],
        "quantity": quantity,
        "unit_price": product["price"],
        "amount": round(quantity * product["price"], 2),
        "status": "placed",
        "event_timestamp": current_timestamp()
    }