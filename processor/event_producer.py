import json
from kafka import KafkaProducer
from datetime import datetime

# create kafka producer
producer = KafkaProducer(bootstrap_servers=['localhost:9092'])
print("Kafka producer created successfully.")

topic = "events_incoming"

def publish_events(events):
    # Publish each event to Kafka.
    for event in events:

        # Use client ID as the Kafka message key.
        key = event["target_client_id"].encode("utf-8")

        value= json.dumps(event).encode("utf-8")

        future=producer.send(topic=topic, key=key,value=value)

        # Wait for Kafka to confirm the message.
        metadata = future.get(timeout=10)

        print(
            f"Message sent: event_id={event['event_id']} "
            f"topic={metadata.topic} "
            f"partition={metadata.partition} "
            f"offset={metadata.offset}"
        )

producer.flush()

events = [{
    "event_id": "evt-104",
    "event_type": "transaction_authorizer_event",
    "event_timestamp": "2026-08-23T12:00:00Z",
    "producer_id": "auth-service-01",
    "target_client_id": "client-105",
    "event_payload": {
        "transaction_id": "tx-101",
        "account_id": "acc-101",
        "tran_amount": 500,
        "currency": "USD"
    }

},
{
        "event_id": "evt-003",
        "event_type": "system_monitoring_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "monitoring-service",
        "target_client_id": "client-99",
        "event_payload": {
            "metric_name": "cpu_usage",
            "metric_id": 101,
            "resource_id": "server-01"
        }
    },
{
        "event_id": "evt-005",
        "event_type": "user_login_event",
        "event_timestamp": "2026-08-19T22:00:00Z",
        "producer_id": "login-service",
        "target_client_id": "client-99",
        "event_payload": {
            "user_id": "12345",
            "login_timestamp": "2026-08-19T21:59:00Z",
            "status": "SUCCESS",
            "device_type": "mobile"
        }
    }
]

publish_events(events)
producer.close()

