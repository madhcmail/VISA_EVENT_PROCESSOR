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


consumer = KafkaConsumer("events_incoming",
                         bootstrap_servers=['localhost:9092'],
                         group_id = "event_consumer_group-01",
                         auto_offset_reset="earliest", 
                         enable_auto_commit=False,
                         )


logger.info("Kafka consumer created successfully.")

try:
    for message in consumer:
        #print(f"key={message.key},value={message.value},partition={message.partition},offset={message.offset}")
 
        event = json.loads(message.value.decode("utf-8"))
        try:
            result = process_event(event)

            if result['destination'] =="DLQ":
                send_to_dlq(event, result["reason"])

            consumer.commit()

            logger.info(
                "Event processed: destination=%s validation_status=%s validation_reason=%s",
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
    consumer.close()
    logger.info("Kafka consumer closed.")