from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum


class PresenceStatus(str, Enum):
    ON_COURSE = "Auf dem Golfplatz"
    OFF_COURSE = "Nicht auf dem Golfplatz"


@dataclass(frozen=True)
class LocationSnapshot:
    latitude: float
    longitude: float
    distance_meters: float
    checked_at: str

    @classmethod
    def create(
        cls,
        latitude: float,
        longitude: float,
        distance_meters: float,
    ) -> "LocationSnapshot":
        return cls(
            latitude=latitude,
            longitude=longitude,
            distance_meters=distance_meters,
            checked_at=datetime.now(timezone.utc).isoformat(),
        )

    @classmethod
    def from_dict(cls, data: dict) -> "LocationSnapshot":
        return cls(
            latitude=float(data["latitude"]),
            longitude=float(data["longitude"]),
            distance_meters=float(data["distance_meters"]),
            checked_at=str(data["checked_at"]),
        )

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Presence:
    user_id: str
    status: PresenceStatus
    sharing_enabled: bool
    updated_at: str
    location: LocationSnapshot | None = None

    @classmethod
    def create(
        cls,
        user_id: str,
        status: PresenceStatus,
        sharing_enabled: bool,
        location: LocationSnapshot | None = None,
    ) -> "Presence":
        return cls(
            user_id=user_id,
            status=status,
            sharing_enabled=sharing_enabled,
            updated_at=datetime.now(timezone.utc).isoformat(),
            location=location,
        )

    @classmethod
    def from_dict(cls, data: dict) -> "Presence":
        location_data = data.get("location")
        return cls(
            user_id=str(data["user_id"]),
            status=PresenceStatus(data["status"]),
            sharing_enabled=bool(data["sharing_enabled"]),
            updated_at=str(data["updated_at"]),
            location=(
                LocationSnapshot.from_dict(location_data)
                if isinstance(location_data, dict)
                else None
            ),
        )

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "status": self.status.value,
            "sharing_enabled": self.sharing_enabled,
            "updated_at": self.updated_at,
            "location": self.location.to_dict() if self.location else None,
        }
