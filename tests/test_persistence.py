import boto3
import pytest
from unittest.mock import patch
from processor.persistence import persist_event


# Connect to local DynamoDB.
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name="us-east-1",
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)

table = dynamodb.Table("event_records")


def test_persist_event():
    event = {
        "target_client_id": "client-test",
        "event_id": "evt-test-001",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T12:00:00Z",
        "producer_id": "auth-service-01",
        "event_payload": {
            "transaction_id": "tx-test-001",
            "account_id": "acc-test-001",
            "tran_amount": 100,
            "currency": "USD"
        },
        "validation_status": "VALID",
        "validation_reason": "VALID_RECORD"
    }

    # Persist the event.
    result = persist_event(event)

    # Verify the persistence operation succeeded.
    assert result is True

    # Read the event back from DynamoDB.
    response = table.get_item(
        Key={
            "target_client_id": "client-test",
            "event_id": "evt-test-001"
        }
    )

    # Verify the event was actually stored.
    assert "Item" in response

    stored_event = response["Item"]

    assert stored_event["event_id"] == "evt-test-001"
    assert stored_event["target_client_id"] == "client-test"
    assert stored_event["validation_status"] == "VALID"
    assert stored_event["validation_reason"] == "VALID_RECORD"

# Check that a DynamoDB failure is returned to the caller
# so the Kafka message can be retried.
def test_persist_event_failure():

    event = {
        "target_client_id": "client-test",
        "event_id": "evt-failure-001"
    }
    with patch(
        "processor.persistence.table.put_item",
        side_effect=Exception("DynamoDB unavailable")
    ):
        with pytest.raises(Exception, match="DynamoDB unavailable"):
            persist_event(event)