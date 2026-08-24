import json
import logging
from kafka import KafkaConsumer
from processor.event_processor import process_event
from processor.dlq_producer import send_to_dlq

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logging.getLogger("kafka").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# Create Kafka consumer with manual offset commit
consumer = KafkaConsumer("events_incoming",
                         bootstrap_servers=['localhost:9092'],
                         group_id = "event_consumer_group-01",
                         auto_offset_reset="earliest", 
                         enable_auto_commit=False,
                         )


logger.info("Kafka consumer created successfully.")

try:
    # Continuously consume incoming events.
    for message in consumer:
        #print(f"key={message.key},value={message.value},partition={message.partition},offset={message.offset}")
 
        event = json.loads(message.value.decode("utf-8"))
        try:
            # Validate and process the event.
            result = process_event(event)

            # Send structurally invalid events to the DLQ.
            if result['destination'] =="DLQ":
                send_to_dlq(event, result["reason"])

            # Commit only after successful processing.
            consumer.commit()

            logger.info(
                "Event processed: event_id=%s event_type=%s destination=%s "
                "validation_status=%s validation_reason=%s",
                event.get("event_id"),
                event.get("event_type"),
                result["destination"],
                result.get("validation_status"),
                result.get("validation_reason")
                )
        except Exception:
            logger.exception(
            "Event processing failed: event_id=%s",
            event.get("event_id")
            )
            raise

except KeyboardInterrupt:
    logger.info("Shutting down Kafka consumer...")

finally:
    # Close the consumer gracefully.
    consumer.close()
    logger.info("Kafka consumer closed.")