from fastapi import APIRouter, Depends, Header, HTTPException
from jose import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import get_db
from app.models.booking import Booking
from app.models.customer import Customer
from app.models.driver import Driver
from app.models.payment import Payment
from app.schemas.driver import DriverCreateIn, DriverOut

router = APIRouter()


def _require_admin_token(auth: str | None) -> int:
    if not auth or not auth.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    token = auth.split(" ", 1)[1].strip()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")
    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Forbidden")
    return int(payload["sub"])


@router.get("/drivers", response_model=list[DriverOut])
async def list_drivers(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    _require_admin_token(authorization)
    res = await db.execute(select(Driver).order_by(Driver.id.desc()))
    drivers = res.scalars().all()
    return [
        DriverOut(
            id=d.id,
            name=d.name,
            phone=d.phone,
            is_online=d.is_online,
            is_available=d.is_available,
            current_lat=d.current_lat,
            current_lng=d.current_lng,
        )
        for d in drivers
    ]


@router.post("/drivers", response_model=DriverOut)
async def create_driver(
    data: DriverCreateIn, db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)
):
    _require_admin_token(authorization)
    d = Driver(
        name=data.name,
        phone=data.phone,
        password_hash=hash_password(data.password),
        vehicle_number=data.vehicle_number,
        is_online=False,
        is_available=True,
    )
    db.add(d)
    await db.commit()
    return DriverOut(
        id=d.id,
        name=d.name,
        phone=d.phone,
        is_online=d.is_online,
        is_available=d.is_available,
        current_lat=d.current_lat,
        current_lng=d.current_lng,
    )


@router.get("/customers")
async def list_customers(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    _require_admin_token(authorization)
    res = await db.execute(select(Customer).order_by(Customer.id.desc()))
    rows = res.scalars().all()
    return [{"id": c.id, "phone": c.phone, "name": c.name, "created_at": c.created_at} for c in rows]


@router.get("/bookings")
async def list_bookings(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    _require_admin_token(authorization)
    res = await db.execute(select(Booking).order_by(Booking.id.desc()))
    rows = res.scalars().all()
    return [
        {
            "id": b.id,
            "customer_id": b.customer_id,
            "driver_id": b.driver_id,
            "pickup_text": b.pickup_text,
            "drop_text": b.drop_text,
            "pickup_time": b.pickup_time,
            "distance_km": b.distance_km,
            "eta_min": b.eta_min,
            "fare_estimated": b.fare_estimated,
            "fare_final": b.fare_final,
            "status": b.status,
            "created_at": b.created_at,
        }
        for b in rows
    ]


@router.get("/payments")
async def list_payments(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    _require_admin_token(authorization)
    res = await db.execute(select(Payment).order_by(Payment.id.desc()))
    rows = res.scalars().all()
    return [
        {"id": p.id, "booking_id": p.booking_id, "method": p.method, "status": p.status, "amount": p.amount}
        for p in rows
    ]
