# Requirements

### Functional

1. Reactive Consumer - continuously listens for events from the configured event source.
2. Each event must contain an "event_type" to distinguish between different event types from different producers
3. Each event must identify the client it belongs to. So something like  "target_client_id" identifier has to be created and event can be delivered to that intented client. 
4. Schema-based Validation 
    -  Each event type has a declarative schema contract that defines the expected structure and data types.
    - We can define the schema in JSON format.
5. Validations:
    - structural validations: validates the event against its JSON Schema contract.
    - Business Rules validations:validates event-specific business rules after structural validation succeeds.
6. Valid events are persisted in the low-latency serving layer for consumption by downstream service for delivering events to clients
7. The persistence layer should support low-latency reads by the downstream delivery service, rather than just being optimized for only writes.
8. Resilience
    - Ensure no events are lost
    

### Non-functional

1. Scalaibility - support for future growth allowing to add new producers and event types without requiring significant changes to the core pipeline
2. The application should be able to run locally using docker based setup.
3. Clear documentation of the architecture/flow.
5. Test coverage for validation logic, core implementtaion