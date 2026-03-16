from pydantic import BaseModel


class DriverOut(BaseModel):
    id: int
    name: str
    phone: str
    is_online: bool
    is_available: bool
    current_lat: float | None
    current_lng: float | None


class DriverStatusIn(BaseModel):
    is_online: bool
    is_available: bool | None = None
    current_lat: float | None = None
    current_lng: float | None = None


class DriverCreateIn(BaseModel):
    name: str
    phone: str
    password: str
    vehicle_number: str | None = None
