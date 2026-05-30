from golf_friends.friend_views import Friend
from golf_friends.status import LocationSnapshot, Presence, PresenceStatus
from golf_friends.users import User


FriendStatus = PresenceStatus

__all__ = [
    "Friend",
    "FriendStatus",
    "LocationSnapshot",
    "Presence",
    "PresenceStatus",
    "User",
]
