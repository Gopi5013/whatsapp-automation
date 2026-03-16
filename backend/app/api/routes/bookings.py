from fastapi import APIRouter, Depends, Header, HTTPException
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.models.booking import Booking
from app.models.driver import Driver
from app.models.payment import Payment
from app.models.ride_history import RideHistory
from app.schemas.booking import BookingAcceptIn, BookingOut
from app.schemas.ride import RideEndIn
from app.services.dispatch import offer_booking_to_nearest_driver
from app.services.dispatch import get_customer_phone
from app.services.whatsapp import send_text
from datetime import datetime, timezone

router = APIRouter()


def _require_driver_token(auth: str | None) -> int:
    if not auth or not auth.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = auth.split(" ", 1)[1].strip()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("role") != "driver":
        raise HTTPException(status_code=403, detail="Forbidden")
    return int(payload["sub"])


@router.get("/my/active", response_model=list[BookingOut])
async def my_active(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(
        select(Booking).where(
            Booking.driver_id == driver_id, Booking.status.in_(["offered", "accepted", "enroute", "ongoing"])
        )
    )
    rows = res.scalars().all()
    return [
        BookingOut(
            id=b.id,
            customer_id=b.customer_id,
            driver_id=b.driver_id,
            pickup_text=b.pickup_text,
            drop_text=b.drop_text,
            pickup_time=b.pickup_time,
            distance_km=b.distance_km,
            eta_min=b.eta_min,
            fare_estimated=b.fare_estimated,
            fare_final=b.fare_final,
            status=b.status,
        )
        for b in rows
    ]


@router.post("/{booking_id}/respond", response_model=BookingOut)
async def respond_to_offer(
    booking_id: int,
    data: BookingAcceptIn,
    db: AsyncSession = Depends(get_db),
    authorization: str | None = Header(default=None),
):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(Booking).where(Booking.id == booking_id))
    b = res.scalar_one_or_none()
    if not b:
        raise HTTPException(status_code=404, detail="Not found")
    if b.driver_id != driver_id or b.status != "offered":
        raise HTTPException(status_code=400, detail="Not an active offer")

    if not data.accept:
        b.driver_id = None
        b.status = "searching"
        await offer_booking_to_nearest_driver(db, booking_id=b.id, exclude_driver_ids={driver_id})
        await db.commit()
    else:
        b.status = "accepted"
        res_d = await db.execute(select(Driver).where(Driver.id == driver_id))
        d = res_d.scalar_one()
        d.is_available = False
        await db.commit()
        customer_phone = await get_customer_phone(db, b.customer_id)
        if customer_phone:
            try:
                await send_text(
                    customer_phone,
                    f"✅ Driver accepted! Driver: {d.name} ({d.phone}). Pickup: {b.pickup_text}. Booking ID: {b.id}",
                )
            except Exception:
                pass

    return BookingOut(
        id=b.id,
        customer_id=b.customer_id,
        driver_id=b.driver_id,
        pickup_text=b.pickup_text,
        drop_text=b.drop_text,
        pickup_time=b.pickup_time,
        distance_km=b.distance_km,
        eta_min=b.eta_min,
        fare_estimated=b.fare_estimated,
        fare_final=b.fare_final,
        status=b.status,
    )


@router.post("/{booking_id}/start", response_model=BookingOut)
async def start_ride(
    booking_id: int, db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)
):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(Booking).where(Booking.id == booking_id))
    b = res.scalar_one_or_none()
    if not b or b.driver_id != driver_id:
        raise HTTPException(status_code=404, detail="Not found")
    if b.status not in {"accepted", "enroute", "ongoing"}:
        raise HTTPException(status_code=400, detail="Cannot start this ride")

    b.status = "ongoing"
    res_r = await db.execute(select(RideHistory).where(RideHistory.booking_id == b.id))
    r = res_r.scalar_one_or_none()
    if not r:
        r = RideHistory(
            booking_id=b.id,
            driver_id=driver_id,
            customer_id=b.customer_id,
            start_time=datetime.now(timezone.utc),
            status="ongoing",
        )
        db.add(r)
    else:
        r.start_time = r.start_time or datetime.now(timezone.utc)
        r.status = "ongoing"
    await db.commit()

    return BookingOut(
        id=b.id,
        customer_id=b.customer_id,
        driver_id=b.driver_id,
        pickup_text=b.pickup_text,
        drop_text=b.drop_text,
        pickup_time=b.pickup_time,
        distance_km=b.distance_km,
        eta_min=b.eta_min,
        fare_estimated=b.fare_estimated,
        fare_final=b.fare_final,
        status=b.status,
    )


@router.post("/{booking_id}/end", response_model=BookingOut)
async def end_ride(
    booking_id: int,
    data: RideEndIn,
    db: AsyncSession = Depends(get_db),
    authorization: str | None = Header(default=None),
):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(Booking).where(Booking.id == booking_id))
    b = res.scalar_one_or_none()
    if not b or b.driver_id != driver_id:
        raise HTTPException(status_code=404, detail="Not found")
    if b.status not in {"ongoing"}:
        raise HTTPException(status_code=400, detail="Cannot end this ride")

    if data.distance_km is not None:
        b.distance_km = float(data.distance_km)
    if data.fare_final is not None:
        b.fare_final = float(data.fare_final)
    if b.fare_final is None:
        b.fare_final = b.fare_estimated
    b.status = "completed"

    res_d = await db.execute(select(Driver).where(Driver.id == driver_id))
    d = res_d.scalar_one()
    d.is_available = True

    res_r = await db.execute(select(RideHistory).where(RideHistory.booking_id == b.id))
    r = res_r.scalar_one_or_none()
    if not r:
        r = RideHistory(booking_id=b.id, driver_id=driver_id, customer_id=b.customer_id)
        db.add(r)
    r.end_time = datetime.now(timezone.utc)
    r.distance_km = b.distance_km
    r.fare_final = b.fare_final
    r.status = "completed"

    res_p = await db.execute(select(Payment).where(Payment.booking_id == b.id))
    p = res_p.scalar_one_or_none()
    if not p:
        p = Payment(booking_id=b.id, amount=float(b.fare_final or 0), status="unpaid", method="cash")
        db.add(p)
    else:
        p.amount = float(b.fare_final or 0)

    await db.commit()

    customer_phone = await get_customer_phone(db, b.customer_id)
    if customer_phone:
        try:
            await send_text(customer_phone, f"🏁 Ride completed. Total fare: ₹{(b.fare_final or 0):.0f}. Thanks!")
        except Exception:
            pass

    return BookingOut(
        id=b.id,
        customer_id=b.customer_id,
        driver_id=b.driver_id,
        pickup_text=b.pickup_text,
        drop_text=b.drop_text,
        pickup_time=b.pickup_time,
        distance_km=b.distance_km,
        eta_min=b.eta_min,
        fare_estimated=b.fare_estimated,
        fare_final=b.fare_final,
        status=b.status,
    )
