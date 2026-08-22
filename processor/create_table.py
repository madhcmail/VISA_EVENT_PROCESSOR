import boto3
from botocore.exceptions import ClientError

dynamodb = boto3.resource(
    "dynamodb",
    region_name="us-east-1",
    endpoint_url="http://localhost:8000",
    aws_access_key_id="dummy",
    aws_secret_access_key="dummy"
)

try:
    table = dynamodb.create_table(
        TableName="event_records",
        KeySchema=[
            {
                "AttributeName": "target_client_id",
                "KeyType": "HASH"
            },
            {
                "AttributeName": "event_id",
                "KeyType": "RANGE"
            }
        ],
        AttributeDefinitions=[
            {
                "AttributeName": "target_client_id",
                "AttributeType": "S"
            },
            {
                "AttributeName": "event_id",
                "AttributeType": "S"
            }
        ],
        BillingMode="PAY_PER_REQUEST"
    )

    print("Table created successfully.")
    print("Table name:", table.name)

except ClientError as e:
    if e.response["Error"]["Code"] == "ResourceInUseException":
        print("Table 'event_records' already exists.")
    else:
        raise