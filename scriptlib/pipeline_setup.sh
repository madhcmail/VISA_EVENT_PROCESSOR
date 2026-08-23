#!/bin/bash

set -e

KAFKA_CONTAINER="kafka-local"
DYNAMODB_CONTAINER="dynamodb-local"
DYNAMODB_TABLE="event_records"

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

# Create Dynamo DB table
python3.12 processor/create_table.py

echo "Pipeline setup completed successfully."