"""Accept an order and wait for Kafka to confirm its receipt."""
from contextlib import asynccontextmanager
from confluent_kafka import Producer, KafkaException
from fastapi import FastAPI, HTTPException
from orders import BROKER, TOPIC, Order


@asynccontextmanager
async def lifespan(app):
    app.state.producer = Producer({
        "bootstrap.servers": BROKER,
        "enable.idempotence": True,
        "message.timeout.ms": 10000,
    })
    yield
    app.state.producer.flush(12)


app = FastAPI(title="SalesPulse", lifespan=lifespan)


@app.post("/orders", status_code=202)
def publish(order: Order):
    producer = app.state.producer
    reports = []

    def delivered(error, message):
        reports.append((error, message))

    try:
        producer.produce(TOPIC, key=order.order_id, value=order.model_dump_json(),
                         on_delivery=delivered)
        # A simple wait for this low-volume lab. Batching is faster at scale.
        producer.flush(12)
    except (BufferError, KafkaException) as exc:
        raise HTTPException(503, "Kafka unavailable. Retry with the same order ID.") from exc
    if not reports or reports[0][0] is not None:
        raise HTTPException(503, "Delivery unconfirmed. Retry with the same order ID.")
    msg = reports[0][1]
    return {"accepted": order.order_id, "partition": msg.partition(), "offset": msg.offset()}
