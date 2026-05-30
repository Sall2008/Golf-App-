from golf_friends.friend_views import Friend
from golf_friends.geofencing import status_from_location
from golf_friends.status import LocationSnapshot, Presence, PresenceStatus
from golf_friends.storage import (
    JsonPresenceRepository,
    JsonUserRepository,
    LegacyFriendRepository,
    PresenceRepository,
    UserRepository,
    friend_to_presence,
    friend_to_user,
)
from golf_friends.users import User


FriendStatus = PresenceStatus


class FriendService:
    def __init__(
        self,
        user_repository: UserRepository | None = None,
        presence_repository: PresenceRepository | None = None,
        legacy_repository: LegacyFriendRepository | None = None,
    ) -> None:
        self.user_repository = user_repository or JsonUserRepository()
        self.presence_repository = presence_repository or JsonPresenceRepository()
        self.legacy_repository = legacy_repository or LegacyFriendRepository()
        self._migrate_legacy_friends_if_needed()

    def list_friends(self) -> list[Friend]:
        users = self.user_repository.load_all()
        presences_by_user_id = {
            presence.user_id: presence for presence in self.presence_repository.load_all()
        }

        friends = [
            self._to_friend(user, presences_by_user_id.get(user.id))
            for user in users
        ]
        return sorted(friends, key=lambda friend: friend.name.lower())

    def list_friends_on_course_with_location(self) -> list[Friend]:
        return [
            friend
            for friend in self.list_friends()
            if friend.status == PresenceStatus.ON_COURSE
            and friend.consent_given
            and friend.last_latitude is not None
            and friend.last_longitude is not None
        ]

    def upsert_friend(
        self,
        name: str,
        status: PresenceStatus,
        consent_given: bool,
        last_distance_meters: float | None = None,
        last_latitude: float | None = None,
        last_longitude: float | None = None,
    ) -> Friend:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Bitte gib einen Namen ein.")

        if not consent_given:
            raise ValueError("Der Status darf nur mit ausdruecklicher Zustimmung geteilt werden.")

        user = self._get_or_create_user(clean_name)
        location = None
        if last_latitude is not None and last_longitude is not None:
            location = LocationSnapshot.create(
                latitude=last_latitude,
                longitude=last_longitude,
                distance_meters=float(last_distance_meters or 0),
            )
        presence = Presence.create(
            user_id=user.id,
            status=status,
            sharing_enabled=consent_given,
            location=location,
        )
        self._upsert_presence(presence)
        return self._to_friend(user, presence)

    def upsert_friend_from_location(
        self,
        name: str,
        user_latitude: float,
        user_longitude: float,
        course_latitude: float,
        course_longitude: float,
        radius_meters: int,
        consent_given: bool,
    ) -> Friend:
        status, distance = status_from_location(
            user_latitude=user_latitude,
            user_longitude=user_longitude,
            course_latitude=course_latitude,
            course_longitude=course_longitude,
            radius_meters=radius_meters,
        )
        return self.upsert_friend(
            name=name,
            status=status,
            consent_given=consent_given,
            last_distance_meters=round(distance, 1),
            last_latitude=user_latitude,
            last_longitude=user_longitude,
        )

    def _migrate_legacy_friends_if_needed(self) -> None:
        if self.user_repository.load_all() or self.presence_repository.load_all():
            return

        legacy_friends = self.legacy_repository.load_all()
        if not legacy_friends:
            return

        users = [friend_to_user(friend) for friend in legacy_friends]
        presences = [friend_to_presence(friend) for friend in legacy_friends]
        self.user_repository.save_all(users)
        self.presence_repository.save_all(presences)

    def _get_or_create_user(self, display_name: str) -> User:
        users = self.user_repository.load_all()
        for user in users:
            if user.display_name.lower() == display_name.lower():
                return user

        new_user = User.create(display_name)
        users.append(new_user)
        self.user_repository.save_all(users)
        return new_user

    def _upsert_presence(self, presence: Presence) -> None:
        presences = [
            existing
            for existing in self.presence_repository.load_all()
            if existing.user_id != presence.user_id
        ]
        presences.append(presence)
        self.presence_repository.save_all(presences)

    def _to_friend(self, user: User, presence: Presence | None) -> Friend:
        if presence is None:
            return Friend(
                user_id=user.id,
                name=user.display_name,
                status=PresenceStatus.OFF_COURSE,
                consent_given=False,
                updated_at="",
            )

        location = presence.location
        return Friend(
            user_id=user.id,
            name=user.display_name,
            status=presence.status,
            consent_given=presence.sharing_enabled,
            updated_at=presence.updated_at,
            last_location_checked_at=location.checked_at if location else None,
            last_distance_meters=location.distance_meters if location else None,
            last_latitude=location.latitude if location else None,
            last_longitude=location.longitude if location else None,
        )
