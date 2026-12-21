"""Send a duplicate pair via FastAPI. This intentionally adds one test sale."""
import os
import time
from uuid import uuid4
import httpx
from pg_store import connect


def check(api):
    key = "check-" + str(uuid4())
    order = dict(order_id=key, city="Delhi", product="Keyboard", quantity=2, unit_price_inr=1500)
    print("Checking", key)
    for _ in range(2):
        reply = api.post("/orders", json=order)
        reply.raise_for_status()
        print("Kafka accepted", reply.json())
    with connect() as db:
        for _ in range(40):
            result = db.execute("SELECT COUNT(*), SUM(total_inr) FROM sales WHERE order_id=%s",
                                (key,)).fetchone()
            if result == (1, 3000):
                print("PostgreSQL contains one order worth INR 3,000. Check worker logs for Duplicate.")
                return
            time.sleep(1)
    raise SystemExit("Expected order missing after 40 seconds. Check docker compose logs worker.")


if __name__ == "__main__":
    with httpx.Client(base_url=os.getenv("API_URL", "http://api:8000"), timeout=20,
                      trust_env=False) as api:
        check(api)
