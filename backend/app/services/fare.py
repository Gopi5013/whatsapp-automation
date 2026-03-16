from dataclasses import dataclass

from app.core.config import settings


@dataclass(frozen=True)
class FareQuote:
    distance_km: float
    eta_min: float
    fare: float


def calc_fare(distance_km: float, eta_min: float) -> float:
    return float(settings.fare_base + settings.fare_per_km * distance_km + settings.fare_per_min * eta_min)


def quote(distance_km: float, eta_min: float) -> FareQuote:
    return FareQuote(distance_km=distance_km, eta_min=eta_min, fare=calc_fare(distance_km, eta_min))

