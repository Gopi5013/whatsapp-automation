from fastapi import APIRouter, Depends, Header, HTTPException
from jose import jwt
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.models.driver import Driver
from app.models.ride_history import RideHistory
from app.schemas.driver import DriverOut, DriverStatusIn
from app.schemas.ride import RideHistoryOut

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


@router.get("/me", response_model=DriverOut)
async def me(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(Driver).where(Driver.id == driver_id))
    d = res.scalar_one()
    return DriverOut(
        id=d.id,
        name=d.name,
        phone=d.phone,
        is_online=d.is_online,
        is_available=d.is_available,
        current_lat=d.current_lat,
        current_lng=d.current_lng,
    )


@router.post("/me/status", response_model=DriverOut)
async def update_status(
    data: DriverStatusIn, db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)
):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(Driver).where(Driver.id == driver_id))
    d = res.scalar_one()
    d.is_online = data.is_online
    if data.is_available is not None:
        d.is_available = data.is_available
    if data.current_lat is not None:
        d.current_lat = data.current_lat
    if data.current_lng is not None:
        d.current_lng = data.current_lng
    await db.commit()
    return await me(db=db, authorization=authorization)


@router.get("/me/history")
async def my_history(db: AsyncSession = Depends(get_db), authorization: str | None = Header(default=None)):
    driver_id = _require_driver_token(authorization)
    res = await db.execute(select(RideHistory).where(RideHistory.driver_id == driver_id).order_by(RideHistory.id.desc()))
    rides = res.scalars().all()
    res_sum = await db.execute(
        select(func.coalesce(func.sum(RideHistory.fare_final), 0)).where(
            RideHistory.driver_id == driver_id, RideHistory.status == "completed"
        )
    )
    total = float(res_sum.scalar_one() or 0)
    return {
        "total_earnings": total,
        "rides": [
            RideHistoryOut(
                id=r.id,
                booking_id=r.booking_id,
                start_time=r.start_time,
                end_time=r.end_time,
                distance_km=r.distance_km,
                fare_final=r.fare_final,
                status=r.status,
            ).model_dump()
            for r in rides[:50]
        ],
    }
