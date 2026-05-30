from abc import ABC, abstractmethod
import json
from pathlib import Path

from golf_friends.config import FRIENDS_FILE, PRESENCE_FILE, USERS_FILE
from golf_friends.friend_views import Friend
from golf_friends.status import LocationSnapshot, Presence, PresenceStatus
from golf_friends.users import User


class UserRepository(ABC):
    @abstractmethod
    def load_all(self) -> list[User]:
        raise NotImplementedError

    @abstractmethod
    def save_all(self, users: list[User]) -> None:
        raise NotImplementedError


class PresenceRepository(ABC):
    @abstractmethod
    def load_all(self) -> list[Presence]:
        raise NotImplementedError

    @abstractmethod
    def save_all(self, presences: list[Presence]) -> None:
        raise NotImplementedError


class JsonUserRepository(UserRepository):
    def __init__(self, file_path: Path = USERS_FILE) -> None:
        self.file_path = file_path

    def load_all(self) -> list[User]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [User.from_dict(item) for item in data]

    def save_all(self, users: list[User]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [user.to_dict() for user in users]

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)


class JsonPresenceRepository(PresenceRepository):
    def __init__(self, file_path: Path = PRESENCE_FILE) -> None:
        self.file_path = file_path

    def load_all(self) -> list[Presence]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [Presence.from_dict(item) for item in data]

    def save_all(self, presences: list[Presence]) -> None:
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        data = [presence.to_dict() for presence in presences]

        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)


class LegacyFriendRepository:
    def __init__(self, file_path: Path = FRIENDS_FILE) -> None:
        self.file_path = file_path

    def load_all(self) -> list[Friend]:
        if not self.file_path.exists():
            return []

        with self.file_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return [self._friend_from_dict(item) for item in data]

    def _friend_from_dict(self, data: dict) -> Friend:
        return Friend(
            user_id=str(data.get("user_id") or data["name"]).strip().lower(),
            name=str(data["name"]),
            status=PresenceStatus(data["status"]),
            consent_given=bool(data["consent_given"]),
            updated_at=str(data["updated_at"]),
            last_location_checked_at=data.get("last_location_checked_at"),
            last_distance_meters=data.get("last_distance_meters"),
            last_latitude=data.get("last_latitude"),
            last_longitude=data.get("last_longitude"),
        )


def friend_to_user(friend: Friend) -> User:
    return User(id=friend.user_id, display_name=friend.name)


def friend_to_presence(friend: Friend) -> Presence:
    location = None
    if friend.last_latitude is not None and friend.last_longitude is not None:
        location = LocationSnapshot(
            latitude=friend.last_latitude,
            longitude=friend.last_longitude,
            distance_meters=float(friend.last_distance_meters or 0),
            checked_at=friend.last_location_checked_at or friend.updated_at,
        )

    return Presence(
        user_id=friend.user_id,
        status=friend.status,
        sharing_enabled=friend.consent_given,
        updated_at=friend.updated_at,
        location=location,
    )
