import json
from kafka import KafkaConsumer
from processor.event_processor import process_event
from processor.dlq_producer import send_to_dlq



consumer = KafkaConsumer("events_incoming",bootstrap_servers=['localhost:9092'],group_id = "event_consumer_group-01",
                         auto_offset_reset="earliest", enable_auto_commit=False,
                         key_deserializer=lambda key: key.decode("utf-8"), 
                         value_deserializer=lambda value: json.loads(value.decode("utf-8")))


print("Kafka consumer created successfully.")

try:
    for message in consumer:
        #print(f"key={message.key},value={message.value},partition={message.partition},offset={message.offset}")
 
        event = message.value

        result = process_event(event)

        if result['destination'] =="DLQ":
            send_to_dlq(event, result["reason"])
        
        consumer.commit()

        print(result)

except KeyboardInterrupt:
    print("Shutting down Kafka consumer...")

finally:
    consumer.close()
    print("Kafka consumer closed.")