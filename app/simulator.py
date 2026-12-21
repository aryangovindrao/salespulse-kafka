"""Generate a local demo sale. Keep the order ID stable during a transient outage."""
from time import sleep
from uuid import uuid4
import random
import os
import httpx

PRODUCTS = {"Laptop": 65000, "Mouse": 800, "Keyboard": 1500,
            "Monitor": 12000, "Headphones": 2500}
CITIES = ["Delhi", "Mumbai", "Chennai", "Bangalore", "Pune", "Noida"]


def new_order():
    product = random.choice(list(PRODUCTS))
    return dict(order_id=str(uuid4()), city=random.choice(CITIES), product=product,
                quantity=random.randint(1, 5), unit_price_inr=PRODUCTS[product])


def main():
    delay = float(os.getenv("INTERVAL_SECONDS", "2"))
    with httpx.Client(base_url=os.environ["API_URL"], timeout=20, trust_env=False) as api:
        order = new_order()
        while True:
            try:
                response = api.post("/orders", json=order)
                response.raise_for_status()
                print("Published", response.json())
                order = new_order()
            except httpx.HTTPError as exc:
                print("Retrying", order["order_id"], exc)
            sleep(max(1, delay))


if __name__ == "__main__":
    main()
