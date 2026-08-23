import json
from kafka import KafkaProducer
from datetime import datetime

producer = KafkaProducer(bootstrap_servers=['localhost:9092'])
print("Kafka producer created successfully.")

topic = "events_incoming"

event = {
    "event_id": "evt-102",
    "event_type": "transaction_authorizer_event",
    "event_timestamp": "2026-08-23T12:00:00Z",
    "producer_id": "auth-service-01",
    "target_client_id": "client-104",
    "event_payload": {
        "transaction_id": "tx-101",
        "account_id": "acc-101",
        "tran_amount": -100,
        "currency": "USD"
    }
}

key = event["target_client_id"].encode("utf-8")
value= json.dumps(event).encode("utf-8")

future=producer.send(topic=topic, key=key,value=value)

metadata = future.get(timeout=10)

print("Message sent successfully.")
print("Topic:", metadata.topic)
print("Partition:", metadata.partition)
print("Offset:", metadata.offset)

producer.close()

