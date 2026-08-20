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



## Phase 1 Define Event Contract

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
