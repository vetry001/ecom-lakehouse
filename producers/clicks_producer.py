import random

from common.utils import generate_id, current_timestamp


def generate_click(order):

    return {
        "event_id": generate_id("EVT"),
        "session_id": generate_id("SES"),
        "customer_id": order["customer_id"],
        "product_id": order["product_id"],
        "order_id": order["order_id"],
        "event_type": "purchase",
        "event_timestamp": current_timestamp()
    }