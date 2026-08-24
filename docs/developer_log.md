# Design Evolution

How the solution took shape — what I tried, what broke, and why I changed direction.

## Aug 20 - Getting started

Created README file with Project details, goal, functional and non-functional requirements.
Basic project setup


Events -> Receive-> validate -> persist

python_producer 
    -> kafka 
    -> python_consumer 
        -> validate, 
        -> persist 
    -> Persistence layer

#### Persistence Layer Evaluation
- The requirement says "the choice should allow low-latency consumption by the subsequent service responsible for sending events to clients."

Options:
- Dynamo DB
- Redis
- Iceberg on S3

Redis provides low latency in-memory access, but the primary requiement is durability, scalable serving store rather than a cache.

Iceberg on S3 is a data lake-house solution for analytical workloads and not preferred for low-latency consumption

DynamoDB is a durable, high scalable NoSql service layer with key-based access suitable for retrieving events by target client id.

Persistence layer : Dynamo DB

Create a high-level design with these components.



## Phase 1 Define Event Contract [Completed]

- Define a common event fields across all event_types
- Define Event_types 
- Define payload structure for each event type
- Define structural validation rules
- Define Business  validation rules

#### Common Event fields
`event_id`, 
`event_type`, 
`event_timestamp`, 
`producer_id`, 
`target_client_id`,
`event_payload`

#### Event_types:

`transaction_authorizer_event`,
`system_monitoring_event`,
`user_profile_event`,
`user_login_event`

#### Event_type payloads

`transaction_authorizer_event` 
```
    transaction_id : string,
    account_id     : string,
    tran_amount    : integer,
    currency       : string
```
`system_monitoring_event`
```
    metric_name : string
    metric_id   : integer
    resource_id : string
```
`user_login_event`
```
    user_id         : integer
    login_timestamp : ISO-8601 timestamp
    status          : string
    device_type     : string
```
`user_profile_event`
```
    user_id     : integer
    user_action : string
```


#### Structural Validation Rules

- Malformed JSON → Structural failure
- Required fields and data types:
  - `event_id` → string
  - `event_type` → string
  - `event_timestamp` → valid ISO-8601 timestamp
  - `producer_id` → string
  - `target_client_id` → string
  - `event_payload` → object
- Event-specific payloads must confined to the schema defined for the event_type.

#### Business Rules Validation

- transaction_authorizer_event:
    tran_amount > 0

- system_monitoring_event:
    metric_id > 0

- user_login_event:
    status - {SUCCESS, FAILURE}

- user_profile_event:
   user_action - {signup, profile_update, delete}


## Phase 2 Python setup [Completed]

- Virtual env setup
- requirements install
- create structural_validation.py to validate for structural errors
- Creates business rules validator 
- imported pytest and written the validation tests.

## Phase 3 Create Event_processor orchestrator to corordinate both validators 
- create processor/event_processor.py
- if structural_validataor is SUCCESS -> push the event to business_rules_validation
- if structural_validation is FAILED -> route the event to dlq 

- if business_rules_validation is SUCCEEDED -> persist the event to dynamoDB with validation_status="VALID" and validation_reason="VALID_RECORD"
- if business_rules_validation is FAILED -> push the event to dynamoDB with validation_status="INVALID" and bvalidation_status=<business_rule>
```

validation_status = "VALID"
validation_reason = "VALID_RECORD"

validation_status = "INVALID"
validation_reason = "NON_POSITIVE_TRANSACTION_AMOUNT"
```

## Phase 4 - Define what fields we should persist in the DynamoDB

- need to create a table `event_records`
- columns: 
    `event_id`, 
    `event_type`, 
    `event_timestamp`, 
    `producer_id`, 
    `target_client_id`,
    `event_payload`,
    `validation_status`
    `validation_reason`

- partition_key: `target_client_id`


# Aug 21st

- Processing/audit metadata
    `validation_status`
    `validation_reason`
    `processed_timestamp`
    

-   After testing found that DynamoDb put_item will overwite the event when another event uses the same partition key and there is nosort key. To uniquely identify the multiple events belongs to teh same client , we need to have sort_key as well. Both primary ky and sort key uniquely identifies the event.

- `sort_key`: event_id


# Aug 22

## Kafka Topics

`events_incoming` : Topic containing events from multiple producers/evet types
`events_dlq` : Stores events that are structurally invalid events.

### partition_strategy

`events_incoming`:

- I initially thought to partition by event_date/event_type. If I use event_date all the events generated on that day
will have same paratition.
- If event_type is used as partition key then this would create low cardinality partitioning. All events of same type would
go to same partition and can create partition_skew.

Decision:
  - Partition by `target_client_id` with partition count set to 3 so that events coming from 
partitcular client will go to same partition and this ensures ordering with in that partition. Also,
it align with the sender service ultimately route the events to their respective clients.


### Infra setup

- docker-compose file is created with kafka and Dynamo deb installation. Along with pipeline setup.sh script
is created which creates kafka source, dlq topic and dynamodb table.

- Next is create event_producer.py , Tried to send few events to the topic and tested them successfully.
- Let's try kafka consumer as well and see if we can read the produced messages.

# Aug 23
event_producer.py
-   publishes normal events

event_consumer.py
-   consumes + orchestrates

event_processor.py
-   validates + decides destination

dlq_producer.py
-   publishes structurally invalid events

persistence.py
-   writes to DynamoDB

-    The missing part is dlq_producer.py . Let's write a sample producer and if it works perfectly then 
integrated it with event_consumer.py so the consumer routes events based on the destination returned by event_processor.py

-   Code pipeline implementation completed. Next: reliability and resilience.
-   Reloabilty: By default kafka has automatic offset enabled. This is not ideal processing flow. If kafka commits teh offset before a successful write to DynamoDb, then the kafka thinks it processed teh event but dunamoDB never received it.
This breaks teh requriement of flow should be resiliant.
-   We need to commit the offset only after the successful processing to DunamoDB or DLQ topic.
- We need to enable `enable_auto_commit=false` in event_consumer.py

-   Scenerio 1: what if we reprocess the same event incase of commit failure.
- kafka-delivery : at-least once
- DynamoDB: since it uses composite key (target_client_id + event-id) provides Idempotency

 Kafka process at-least once meaning any event may be delivered more than once but since dynamoDB uses composite key as
 identifier does not create duplicate item. So reprocessing the same event will not create any duplicate entries in 
 dynamoDB.

- Created doc/manual-integration-tests.md file mentioning all the tests that have been done successfully.

- Add python logging module and clean up print statements. I used Python's standard logging module for application-level logs. 

