import json
from confluent_kafka import Producer

from common.data_loader import load_json
from producers.orders_producer import generate_order
from producers.payments_producer import generate_payment
from producers.clicks_producer import generate_click
import time

# Step 1: Load master data
customers = load_json("customers.json")
products = load_json("products.json")

# Step 2: Create valid ID sets
valid_product_ids = {
    product["product_id"] for product in products
}

valid_customer_ids = {
    customer["customer_id"] for customer in customers
}

# Kafka configuration
producer = Producer({
    "bootstrap.servers": "localhost:9092"
})


def send_to_kafka(topic, key, data):
    producer.produce(
        topic,
        key=str(key),
        value=json.dumps(data).encode("utf-8")
    )
    producer.poll(0)


# Step 3: Validate generated data
def validate_events(order, payment, click):

    # Validate order
    assert order["product_id"] in valid_product_ids
    assert order["customer_id"] in valid_customer_ids

    # Validate payment
    assert payment["order_id"] == order["order_id"]
    assert payment["product_id"] == order["product_id"]
    assert payment["customer_id"] == order["customer_id"]

    # Validate click
    assert click["product_id"] in valid_product_ids
    assert click["customer_id"] in valid_customer_ids

    print("All ID validations passed!")


def run():

    # Step 4: Generate events
    order = generate_order(customers, products)

    payment = generate_payment(order)

    click = generate_click(order)

    # Step 5: Validate BEFORE sending to Kafka
    validate_events(order, payment, click)

    # Step 6: Send validated events
    send_to_kafka("orders", order["order_id"], order)

    send_to_kafka("payments", payment["order_id"], payment)

    send_to_kafka("clickstream", click["session_id"], click)

    producer.flush()

    print("Events sent successfully!")


import time

if __name__ == "__main__":
    try:
        while True:
            run()
            time.sleep(2)

    except KeyboardInterrupt:
        print("Stopping event generator...")

    finally:
        producer.flush()