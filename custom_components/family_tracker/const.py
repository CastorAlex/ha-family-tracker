"""Constants for the private installation."""

DOMAIN = "family_tracker"
SCHEMA_VERSION = 6
DATABASE_NAME = "family_tracker.sqlite3"
SERVICES = (
    "create_profile",
    "rename_profile",
    "archive_profile",
    "restore_profile",
    "delete_profile",
    "list_profiles",
)

ACTIVITIES = (
    "dashboard",
    "event_history",
    "event_stats",
    "update_event",
    "delete_event",
    "add_session",
    "add_feeding",
    "add_sleep_start",
    "add_diaper",
    "start_sleep",
    "stop_sleep",
    "start_nursing",
    "switch_side",
    "stop_nursing",
    "add_bottle",
    "start_pump",
    "stop_pump",
    "care_history",
    "care_summary",
    "add_blood_pressure",
    "start_activity",
    "stop_activity",
    "add_movement",
    "undo_movement",
    "get_history",
)
SERVICES += ACTIVITIES
