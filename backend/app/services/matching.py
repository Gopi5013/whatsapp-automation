import math

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.driver import Driver


def _haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c


async def find_nearest_available_driver(
    db: AsyncSession,
    pickup_lat: float | None,
    pickup_lng: float | None,
    *,
    exclude_driver_ids: set[int] | None = None,
) -> Driver | None:
    exclude_driver_ids = exclude_driver_ids or set()
    result = await db.execute(
        select(Driver).where(Driver.is_online.is_(True), Driver.is_available.is_(True))
    )
    drivers = [d for d in result.scalars().all() if d.id not in exclude_driver_ids]
    if not drivers:
        return None
    if pickup_lat is None or pickup_lng is None:
        return drivers[0]

    scored: list[tuple[float, Driver]] = []
    for d in drivers:
        if d.current_lat is None or d.current_lng is None:
            continue
        scored.append((_haversine_km(pickup_lat, pickup_lng, d.current_lat, d.current_lng), d))
    if not scored:
        return drivers[0]
    scored.sort(key=lambda x: x[0])
    return scored[0][1]
