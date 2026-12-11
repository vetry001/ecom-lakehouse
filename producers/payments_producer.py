import random

from common.utils import generate_id, current_timestamp


def generate_payment(order):

    return {
        "event_id": generate_id("EVT"),
        "payment_id": generate_id("PAY"),
        "order_id": order["order_id"],
        "customer_id": order["customer_id"],
        "product_id": order["product_id"],
        "amount": order["amount"],
        "payment_method": random.choice([
            "credit_card",
            "debit_card",
            "upi"
        ]),
        "payment_status": random.choice([
            "success",
            "failed"
        ]),
        "event_timestamp": current_timestamp()
    }