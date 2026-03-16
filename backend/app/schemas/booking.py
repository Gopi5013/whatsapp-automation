from datetime import datetime

from pydantic import BaseModel


class BookingOut(BaseModel):
    id: int
    customer_id: int
    driver_id: int | None
    pickup_text: str
    drop_text: str
    pickup_time: datetime
    distance_km: float | None
    eta_min: float | None
    fare_estimated: float | None
    fare_final: float | None
    status: str


class BookingAcceptIn(BaseModel):
    accept: bool

