from datetime import datetime

from pydantic import BaseModel


class RideHistoryOut(BaseModel):
    id: int
    booking_id: int
    start_time: datetime | None
    end_time: datetime | None
    distance_km: float | None
    fare_final: float | None
    status: str


class RideEndIn(BaseModel):
    distance_km: float | None = None
    fare_final: float | None = None

