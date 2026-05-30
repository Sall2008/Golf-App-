from dataclasses import dataclass

from golf_friends.status import PresenceStatus


@dataclass(frozen=True)
class Friend:
    user_id: str
    name: str
    status: PresenceStatus
    consent_given: bool
    updated_at: str
    last_location_checked_at: str | None = None
    last_distance_meters: float | None = None
    last_latitude: float | None = None
    last_longitude: float | None = None
