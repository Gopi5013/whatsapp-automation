from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.booking import Booking
from app.models.customer import Customer
from app.models.driver import Driver
from app.services.matching import find_nearest_available_driver
from app.ws.manager import manager


async def offer_booking_to_nearest_driver(
    db: AsyncSession, booking_id: int, *, exclude_driver_ids: set[int] | None = None
) -> Driver | None:
    res = await db.execute(select(Booking).where(Booking.id == booking_id))
    booking = res.scalar_one_or_none()
    if not booking:
        return None

    driver = await find_nearest_available_driver(
        db, booking.pickup_lat, booking.pickup_lng, exclude_driver_ids=exclude_driver_ids
    )
    if not driver:
        booking.status = "searching"
        await db.flush()
        return None

    booking.driver_id = driver.id
    booking.status = "offered"
    await db.flush()

    await manager.send_to_driver(
        driver.id,
        {
            "type": "booking_offer",
            "booking": {
                "id": booking.id,
                "pickup_text": booking.pickup_text,
                "drop_text": booking.drop_text,
                "pickup_time": booking.pickup_time.isoformat(),
                "distance_km": booking.distance_km,
                "eta_min": booking.eta_min,
                "fare_estimated": booking.fare_estimated,
            },
        },
    )
    return driver


async def get_customer_phone(db: AsyncSession, customer_id: int) -> str | None:
    res = await db.execute(select(Customer).where(Customer.id == customer_id))
    c = res.scalar_one_or_none()
    return c.phone if c else None
