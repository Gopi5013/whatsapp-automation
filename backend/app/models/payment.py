from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id"), unique=True, index=True)

    method: Mapped[str] = mapped_column(String(32), default="cash")
    status: Mapped[str] = mapped_column(String(32), default="unpaid")  # unpaid, paid, failed, refunded
    amount: Mapped[float] = mapped_column(Float, default=0)
    currency: Mapped[str] = mapped_column(String(8), default="INR")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

