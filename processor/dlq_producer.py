import json
from kafka import KafkaProducer


producer = KafkaProducer(bootstrap_servers=["localhost:9092"])


topic="events_dlq"

# send structurally invalid event to DLQ
def send_to_dlq(event,reason):
    event["dlq_reason"] = reason

    key = event["target_client_id"].encode("utf-8")
    value = json.dumps(event).encode("utf-8")

    future = producer.send(topic=topic,key=key,value=value)

    metadata = future.get(timeout=10)

    return metadata

