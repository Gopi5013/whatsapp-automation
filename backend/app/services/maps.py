import random
from dataclasses import dataclass

from app.core.config import settings


@dataclass(frozen=True)
class RouteInfo:
    distance_km: float
    eta_min: float


async def route_info(pickup_text: str, drop_text: str) -> RouteInfo:
    if settings.map_provider == "mock":
        distance_km = round(random.uniform(2, 18), 1)
        eta_min = round(distance_km * random.uniform(2.0, 4.5), 0)
        return RouteInfo(distance_km=float(distance_km), eta_min=float(eta_min))
    raise NotImplementedError(f"Unsupported MAP_PROVIDER={settings.map_provider!r}")

