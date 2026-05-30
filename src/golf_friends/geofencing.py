from math import asin, cos, radians, sin, sqrt

from golf_friends.models import FriendStatus

EARTH_RADIUS_METERS = 6_371_000


def distance_meters(
    latitude_a: float,
    longitude_a: float,
    latitude_b: float,
    longitude_b: float,
) -> float:
    lat_a = radians(latitude_a)
    lon_a = radians(longitude_a)
    lat_b = radians(latitude_b)
    lon_b = radians(longitude_b)

    lat_delta = lat_b - lat_a
    lon_delta = lon_b - lon_a

    haversine = (
        sin(lat_delta / 2) ** 2
        + cos(lat_a) * cos(lat_b) * sin(lon_delta / 2) ** 2
    )
    return 2 * EARTH_RADIUS_METERS * asin(sqrt(haversine))


def status_from_location(
    user_latitude: float,
    user_longitude: float,
    course_latitude: float,
    course_longitude: float,
    radius_meters: int,
) -> tuple[FriendStatus, float]:
    distance = distance_meters(
        user_latitude,
        user_longitude,
        course_latitude,
        course_longitude,
    )
    status = (
        FriendStatus.ON_COURSE
        if distance <= radius_meters
        else FriendStatus.OFF_COURSE
    )
    return status, distance
