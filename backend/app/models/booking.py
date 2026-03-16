from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"), index=True)
    driver_id: Mapped[int | None] = mapped_column(ForeignKey("drivers.id"), nullable=True, index=True)

    pickup_text: Mapped[str] = mapped_column(String(255))
    drop_text: Mapped[str] = mapped_column(String(255))

    pickup_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    pickup_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    drop_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    drop_lng: Mapped[float | None] = mapped_column(Float, nullable=True)

    pickup_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    distance_km: Mapped[float | None] = mapped_column(Float, nullable=True)
    eta_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    fare_estimated: Mapped[float | None] = mapped_column(Float, nullable=True)
    fare_final: Mapped[float | None] = mapped_column(Float, nullable=True)

    status: Mapped[str] = mapped_column(
        String(32),
        default="pending",
        index=True,
        doc="pending, searching, offered, accepted, enroute, ongoing, completed, canceled",
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

