# Manual Integration Tests

These tests verify the complete Event processing flow from kafka to Dynamo Db local

## Prerequisites

Start the local services:

```
docker compose up -d

Run the pipeline setup:
./scriptlib/pipeline_setup.sh
```

## Test Summary

| Test | Scenario | Result |
|---|---|---|
| 1 | Valid event → DynamoDB | PASS |
| 2 | Business validation failure → DynamoDB | PASS |
| 3 | Structural validation failure → DLQ | PASS |
| 4 | DynamoDB failure → recovery → Kafka replay | PASS |
| 5 | Duplicate event → idempotent persistence | PASS |

### Test 1: Send a structurally valid and business-valid event.

**Run** - python3.12 processor.event_producer.py

**Expected Output** ```{'destination': 'DYNAMODB', 'validation_status': 'VALID', 'validation_reason': 'VALID_RECORD'}```

**Verify DynamoDB table** python3.12 -m processor.read_events

**Expected Output of DynamoDB:**
```
Run python3.12 -m processor.read_events
Found 1 events
Event ID: evt-102
Event Type: transaction_authorizer_event
Target_Client_ID: client-105
Validation Status: VALID
Validation Reason: VALID_RECORD
```
### RESULT: PASS


### Test 2: Send a structurally valid event with an invalid transaction amount.(Business Rule Validation Failure)

"tran_amount": -100

**Expected Behavior**: The event should still be persisted to DynamoDB, but marked INVALID
```
{'destination': 'DYNAMODB','validation_status': 'INVALID','validation_reason': 'NON_POSITIVE_TRANSACTION_AMOUNT'}
```
**Verify:**
Read events from DynamoDB
```
python3.12 -m processor.read_events
Found 1 events
Event ID: evt-101
Event Type: transaction_authorizer_event
Target_Client_ID: client-105
Validation Status: INVALID
Validation Reason: NON_POSITIVE_TRANSACTION_AMOUNT
```

### RESULT: PASS

### Test 3: Sent an event missing a required field such as `event_timestamp` (Structural Validation Failure)

**Expected behavior**: The event should not be persisted to DynamoDB.It should be sent to the DLQ.

**Verify:** 
```
docker exec -it kafka-local \
/opt/kafka/bin/kafka-console-consumer.sh \
--bootstrap-server localhost:9092 \
--topic events_dlq \
--from-beginning 

Output:
{"event_id": "evt-dlq-test", "event_type": "transaction_authorizer_event", "target_client_id": "client-99", "producer_id": "test-producer", "event_payload": {}, "dlq_reason": "Missing required field: event_timestamp"}
```
### RESULT: PASS

### Test 4: Dynamo Db Failure. (Verify that an event is not lost when DynamoDB is unavailable.)
#### Steps
```
Stop DynamoDB:

1.  docker stop dynamodb-local
2.  Start Consumer : python3.12 -m processor.event_consumer
3.  Send an event: python3.12 processor/event_producer.py
4.  Expected: DynamoDB connection error
5.  Restart Dynamo DB: docker start dynamodb-local
6.  Recreate table: ./scriptlib/pipeline_setup.sh (because Dynamo DB local may not retain the table)
7.  Restart Consumer: python3.12 -m processor.event_consumer
8.  Do not send new event. The previously failed Kafka event should be relivered.
```
**Expected:**
``` {'destination': 'DYNAMODB','validation_status': 'VALID','validation_reason': 'VALID_RECORD'}```

### RESULT: PASS 
When persistence fails, the kafka offset is not committed. Once the DB is restored, it will consume and then kafka offset committed


### Test 5: Duplicate Event/Idempotent Persistence

1.  Send the exact same event twice using the same `target_client_id` and `event_id`
2.  Expected Behavior: The event may be processed more than one because of Kafka provides atleast-once delivery.
3.  However DynamoDb should contain only one item because the primary key is target_client_id + event_id
```
Verify: python3.12 -m processor.read_events
The result will be found only 1 Event for the same target_client_id + event_id
```
Result: PASS

