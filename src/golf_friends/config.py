from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
FRIENDS_FILE = DATA_DIR / "friends.json"
USERS_FILE = DATA_DIR / "users.json"
PRESENCE_FILE = DATA_DIR / "presence.json"
PLANNED_VISITS_FILE = DATA_DIR / "planned_visits.json"

# Bochumer Golfclub e.V., Im Mailand 127, 44797 Bochum-Stiepel.
DEFAULT_GOLF_COURSE_NAME = "Bochumer Golfclub e.V."
DEFAULT_GOLF_COURSE_LATITUDE = 51.428886
DEFAULT_GOLF_COURSE_LONGITUDE = 7.258331
DEFAULT_GEOFENCE_RADIUS_METERS = 900
