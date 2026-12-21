"""Read one event, save it in SQL, then record progress in Kafka."""
from contextlib import closing
from confluent_kafka import Consumer, KafkaException
from pydantic import ValidationError
from orders import BROKER, TOPIC, Order
from pg_store import connect, save


def process(consumer, message, db):
    if message.error():
        raise KafkaException(message.error())
    try:
        order = Order.model_validate_json(message.value() or b"")
    except ValidationError:
        print("Skipping invalid event at", message.partition(), message.offset(), flush=True)
    else:
        inserted = save(db, order)
        print("Saved" if inserted else "Duplicate", order.order_id, flush=True)
    # If the database write fails, the exception prevents this commit.
    consumer.commit(message=message, asynchronous=False)


def main():
    consumer = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": "sales-postgres-v1",
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })
    consumer.subscribe([TOPIC])
    print("Listening for PostgreSQL orders. Press Ctrl+C to stop.", flush=True)
    try:
        with closing(connect()) as db:
            while True:
                message = consumer.poll(1)
                if message is not None:
                    process(consumer, message, db)
    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()


if __name__ == "__main__":
    main()
