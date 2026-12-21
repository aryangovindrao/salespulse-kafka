"""Shared event contract. Each order is one completed sale of a single product."""
import os
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

BROKER = os.environ["KAFKA_BROKER"]
TOPIC = "sales.orders"
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    order_id: Label
    city: Label
    product: Label
    quantity: int = Field(ge=1, le=1000)
    unit_price_inr: int = Field(ge=1, le=1_000_000)

    @property
    def total(self):
        return self.quantity * self.unit_price_inr
