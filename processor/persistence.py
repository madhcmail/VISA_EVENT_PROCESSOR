import boto3

TABLE_NAME = "event_records"
AWS_REGION = "us-east-1"

# Connect to local DynamoDB instance
dynamodb = boto3.resource(
    "dynamodb",
    endpoint_url="http://localhost:8000",
    region_name=AWS_REGION,
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)

table = dynamodb.Table(TABLE_NAME)

def persist_event(event):
    # Persist event to DynamoDB

    table.put_item(Item=event)

    return True

if __name__ == "__main__":

    # Sample event for testing persistence locally.
    event = {
        "target_client_id": "client-99",
        "event_id": "evt-100",
        "event_type": "transaction_authorizer_event",
        "event_timestamp": "2026-08-20T12:00:00Z",
        "producer_id": "auth-service-01",
        "event_payload": {
            "transaction_id": "tx-100",
            "account_id": "acc-100",
            "tran_amount": 100,
            "currency": "USD"
        },
        "validation_status": "VALID",
        "validation_reason": "VALID_RECORD"
    }

    persist_event(event)

    print("Event persisted successfully")