#!/bin/bash

set -e

KAFKA_CONTAINER="kafka-local"


until docker exec "$KAFKA_CONTAINER" \
    /opt/kafka/bin/kafka-topics.sh \
    --bootstrap-server localhost:9092 \
    --list >/dev/null 2>&1
do
    echo "Waiting for Kafka..."
    sleep 2
done

echo "Kafka is ready."

# Create Kafka Source topic

docker exec "$KAFKA_CONTAINER" \
/opt/kafka/bin/kafka-topics.sh \
--bootstrap-server localhost:9092 \
--create \
--if-not-exists \
--topic events_incoming \
--partitions 3 \
--replication-factor 1

# creating DLQ topic
docker exec "$KAFKA_CONTAINER" \
/opt/kafka/bin/kafka-topics.sh \
--bootstrap-server localhost:9092 \
--create \
--if-not-exists \
--topic events_dlq \
--partitions 1 \
--replication-factor 1

# Wait for DynamoDB
echo "Waiting for DynamoDB..."
until python3.12 -c "
import boto3
dynamodb = boto3.client(
    'dynamodb',
    endpoint_url='http://localhost:8000',
    region_name='us-east-1',
    aws_access_key_id='dummy',
    aws_secret_access_key='dummy'
)
dynamodb.list_tables()
" >/dev/null 2>&1
do
    echo "Waiting for DynamoDB..."
    sleep 2
done

echo "DynamoDB is ready."

# Create Dynamo DB table
python3.12 processor/create_table.py



echo "Pipeline setup completed successfully."