"""Constants for the second release."""

DOMAIN = "family_tracker"
SCHEMA_VERSION = 2
DATABASE_NAME = "family_tracker.sqlite3"
SERVICES = ("create_profile", "rename_profile", "archive_profile", "list_profiles")

ACTIVITIES = ("start_activity", "stop_activity", "add_movement", "undo_movement", "get_history")
SERVICES += ACTIVITIES
