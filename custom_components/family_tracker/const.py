"""Constants for the third release."""

DOMAIN = "family_tracker"
SCHEMA_VERSION = 3
DATABASE_NAME = "family_tracker.sqlite3"
SERVICES = ("create_profile", "rename_profile", "archive_profile", "list_profiles")

ACTIVITIES = (
    "add_blood_pressure",
    "start_activity",
    "stop_activity",
    "add_movement",
    "undo_movement",
    "get_history",
)
SERVICES += ACTIVITIES
