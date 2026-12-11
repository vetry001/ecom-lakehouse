from confluent_kafka import Consumer
from pathlib import Path
from datetime import datetime, timezone
import json
import uuid

TOPICS = [
    "orders",
    "payments",
    "clickstream"
]

BASE_DIR = Path(__file__).resolve().parent.parent / "data/batches"

for topic in TOPICS:
    (BASE_DIR / topic).mkdir(parents=True, exist_ok=True)

consumer = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "ecommerce-lakehouse-v1",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": "true"
})

consumer.subscribe(TOPICS)

def save_event(topic, event):

     timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

     filename = (
          BASE_DIR 
          / topic 
          /f"{timestamp}_{uuid.uuid4().hex}.json"
     )

     with open (filename, "w") as file:
          json.dump(event, file)

          return filename

try:
     print("kafka consumer started...")

     while True:
          msg = consumer.poll(1.0)
          if msg is None:
               continue
          if msg.error():
               print(f"kafka error: {msg.error()}")
               continue

          event = json.loads(msg.value().decode("utf-8"))
          filename = save_event(
               msg.topic(), 
               event)
          consumer.commit(
               message=msg,
               asynchronous=True
               )

          print(f"Event saved to {filename}")
except KeyboardInterrupt:
     print("Kafka consumer stopped.")
finally:
    consumer.close()
     
