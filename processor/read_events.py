import boto3

TABLE_NAME="event_records"
AWS_REGION="us-east-1"

dynamodb= boto3.resource(
    "dynamodb",
    region_name=AWS_REGION,
    endpoint_url="http://localhost:8000",
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)
table = dynamodb.Table(TABLE_NAME)
response = table.query(
    KeyConditionExpression="target_client_id = :client_id",
    ExpressionAttributeValues={
        ":client_id": "client-99"
    }
)
events = response.get("Items", [])
print(f"Found {len(events)} events")

for event in events:
    print("Event ID:", event["event_id"])
    print("Event Type:", event["event_type"])
    print("Validation Status:", event["validation_status"])
    print("Validation Reason:", event["validation_reason"])
    