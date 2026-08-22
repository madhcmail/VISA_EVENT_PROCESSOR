import boto3


dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name="us-east-1",
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)

table = dynamodb.Table("event_records")

event_1 = {
    "target_client_id": "overwrite-test-client",
    "event_id": "overwrite-001",
    "event_type": "transaction_authorizer_event",
    "event_timestamp": "2026-08-21T10:00:00Z",
    "producer_id": "test-producer",
    "event_payload": {
        "transaction_id": "tx-001",
        "tran_amount": 100,
        "currency": "USD"
    },
    "validation_status": "VALID",
    "validation_reason": "VALID_RECORD"
}

event_2 = {
    "target_client_id": "overwrite-test-client",
    "event_id": "overwrite-002",
    "event_type": "transaction_authorizer_event",
    "event_timestamp": "2026-08-21T10:01:00Z",
    "producer_id": "test-producer",
    "event_payload": {
        "transaction_id": "tx-002",
        "tran_amount": 200,
        "currency": "USD"
    },
    "validation_status": "VALID",
    "validation_reason": "VALID_RECORD"
}

table.put_item(Item=event_1)
table.put_item(Item=event_2)

# scan the table and look for these test producers
response = table.scan()


matching_events = [item for item in response["Items"] if item["target_client_id"] == "overwrite-test-client"]

print(f"Number of events found: {len(matching_events)}")

for event in matching_events:
    print(f"event_id={event['event_id']}, " f"transaction_id={event['event_payload']['transaction_id']}, " f"amount={event['event_payload']['tran_amount']}"
    )