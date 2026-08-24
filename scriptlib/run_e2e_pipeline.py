import json
import time

import boto3
from kafka import KafkaProducer


KAFKA_BOOTSTRAP_SERVERS = ["localhost:9092"]
INPUT_TOPIC = "events_incoming"

DYNAMODB_ENDPOINT = "http://localhost:8000"
DYNAMODB_REGION = "us-east-1"
TABLE_NAME = "event_records"

# Create Kafka producer.
producer = KafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS)

# Connect to local DynamoDB.
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url=DYNAMODB_ENDPOINT,
    region_name=DYNAMODB_REGION,
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)

table = dynamodb.Table(TABLE_NAME)


def send_event(event):
    key = event["target_client_id"].encode("utf-8")
    value = json.dumps(event).encode("utf-8")

    # Send the event to Kafka.  
    future = producer.send(
        topic=INPUT_TOPIC,
        key=key,
        value=value
    )

    # wait for Kafka to confirm
    metadata = future.get(timeout=10)

    print(
        f"Event sent: event_id={event['event_id']} "
        f"partition={metadata.partition} "
        f"offset={metadata.offset}"
    )

def wait_for_event(event, timeout=10):
    # Wait for the consumer to persist the event.
    deadline = time.time() + timeout

    while time.time() < deadline:

        response = table.get_item(
            Key={
                "target_client_id": event["target_client_id"],
                "event_id": event["event_id"]
            }
        )

        if "Item" in response:
            return response["Item"]

        time.sleep(0.5)

    return None

def test_valid_event():
    print("\n[1/2] Testing valid event...")

    event = {
        "event_id": "e2e-valid-001",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-23T12:00:00Z",
        "producer_id": "e2e-test",
        "target_client_id": "e2e-client-001",
        "event_payload": {
            "transaction_id": "e2e-tx-001",
            "account_id": "e2e-account-001",
            "tran_amount": 100,
            "currency": "USD"
        }
    }

    send_event(event)

    # Give the consumer a little time to process the event.
    time.sleep(2)

    stored_event = wait_for_event(event)

    assert stored_event is not None, (
        "Valid event was not persisted to DynamoDB"
    )

    assert stored_event["event_id"] == event["event_id"]
    assert stored_event["target_client_id"] == event["target_client_id"]
    assert stored_event["validation_status"] == "VALID"
    assert stored_event["validation_reason"] == "VALID_RECORD"

    print("Valid event persisted to DynamoDB")


def test_business_invalid_event():
    print("\n[2/2] Testing business-invalid event...")

    event = {
        "event_id": "e2e-business-invalid-001",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-23T12:00:00Z",
        "producer_id": "e2e-test",
        "target_client_id": "e2e-client-002",
        "event_payload": {
            "transaction_id": "e2e-tx-002",
            "account_id": "e2e-account-002",
            "tran_amount": -100,
            "currency": "USD"
        }
    }

    send_event(event)
    stored_event = wait_for_event(event)

    assert stored_event is not None, (
        "Business-invalid event was not persisted to DynamoDB"
    )

    assert stored_event["event_id"] == event["event_id"]
    assert stored_event["target_client_id"] == event["target_client_id"]
    assert stored_event["validation_status"] == "INVALID"
    assert (
        stored_event["validation_reason"]
        == "NON_POSITIVE_TRANSACTION_AMOUNT"
    )

    print("Business-invalid event persisted to DynamoDB")
    


def main():
    print("=" * 50)
    print("Event Processor E2E Tests")
    print("=" * 50)

    # Test 1 : Valid Event → DynamoDB
    
    test_valid_event()

    # Test 2 : Business Validation Failure
    test_business_invalid_event()

    producer.close()
    
    print("\n" + "=" * 50)
    print("All E2E tests passed")
    print("=" * 50)
    producer.flush()

if __name__ == "__main__":
    main()