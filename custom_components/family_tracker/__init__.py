"""Family Tracker 1.1."""

from pathlib import Path

from homeassistant.components.http import (
    KEY_HASS,
    KEY_HASS_USER,
    HomeAssistantView,
    StaticPathConfig,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, ServiceValidationError
import probatio

from .const import DATABASE_NAME, DOMAIN
from .storage import ProfileStore, StorageError


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Open dedicated storage off the event loop."""
    store = ProfileStore(Path(hass.config.path(DOMAIN, DATABASE_NAME)))
    try:
        await hass.async_add_executor_job(store.open, entry.data.get("initialized", True))
    except StorageError as err:
        raise ConfigEntryError(translation_domain=DOMAIN, translation_key=err.code) from None
    entry.runtime_data = store

    hass.config_entries.async_update_entry(entry, data={**entry.data, "initialized": True})
    hass.data[DOMAIN] = entry

    async def stop(_event):
        await hass.async_add_executor_job(store.close)

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Drain writes, block access, and retain all data on disk."""
    hass.data.pop(DOMAIN, None)
    await hass.async_add_executor_job(entry.runtime_data.close)
    return True


def _schemas():
    profile = {probatio.Required("profile_id"): str}
    write = {**profile, probatio.Required("request_id"): str}
    session = {**write, probatio.Required("session_id"): str}
    timestamp = {probatio.Optional("at"): str}
    revise = {**session, **timestamp, probatio.Required("revision"): int}
    side = {probatio.Required("side"): str}
    volume = {probatio.Required("volume_ml"): int}
    interval = {**write, **timestamp, probatio.Optional("end_at"): str}
    edit = {
        **write,
        probatio.Required("event_id"): str,
        probatio.Required("revision"): int,
        probatio.Optional("child_id"): str,
    }
    schemas = {
        "dashboard": profile,
        "event_history": {
            **profile,
            probatio.Optional("kind"): str,
            probatio.Optional("from_at"): str,
            probatio.Optional("until"): str,
            probatio.Optional("cursor"): str,
            probatio.Optional("limit"): int,
        },
        "event_stats": {**profile, probatio.Optional("window"): str},
        "add_session": {
            **write,
            probatio.Required("kind"): str,
            probatio.Required("at"): str,
            probatio.Required("end_at"): str,
            probatio.Optional("movements"): [str],
        },
        "update_event": {**edit, probatio.Required("changes"): dict},
        "delete_event": {**edit, probatio.Required("confirm"): bool},
        "add_feeding": {**write, **timestamp},
        "add_sleep_start": {**write, **timestamp},
        "add_diaper": {**write, **timestamp, probatio.Required("contents"): str},
        "start_sleep": interval,
        "stop_sleep": revise,
        "start_nursing": {**interval, **side},
        "switch_side": {**revise, **side},
        "stop_nursing": revise,
        "add_bottle": {**write, **timestamp, **volume, probatio.Required("milk_type"): str},
        "start_pump": {**interval, probatio.Optional("volume_ml"): int},
        "stop_pump": {**revise, **volume},
        "care_history": {
            **profile,
            probatio.Optional("kind"): str,
            probatio.Optional("limit"): int,
            probatio.Optional("offset"): int,
        },
        "care_summary": {**profile, probatio.Optional("day"): str},
        "add_blood_pressure": {
            **write,
            **timestamp,
            probatio.Required("systolic"): int,
            probatio.Required("diastolic"): int,
            probatio.Optional("pulse"): int,
            probatio.Optional("note"): str,
        },
        "start_activity": {**write, probatio.Required("kind"): str, **timestamp},
        "stop_activity": {**session, **timestamp},
        "add_movement": {**session, **timestamp},
        "undo_movement": session,
        "get_history": {
            **profile,
            probatio.Required("kind"): str,
            probatio.Optional("limit"): int,
            probatio.Optional("offset"): int,
        },
        "create_profile": {probatio.Required("label"): str, probatio.Optional("request_id"): str},
        "rename_profile": {
            **profile,
            probatio.Required("label"): str,
            probatio.Optional("expected_label"): str,
        },
        "archive_profile": {**profile, probatio.Optional("expected_label"): str},
        "restore_profile": {**profile, probatio.Required("archived_at"): str},
        "delete_profile": {
            **profile,
            probatio.Required("archived_at"): str,
            probatio.Required("confirm_label"): str,
        },
        "list_profiles": {probatio.Optional("counts"): bool},
    }
    for name in ("add_movement", "undo_movement", "stop_activity"):
        schemas[name] = {**schemas[name], probatio.Optional("revision"): int}

    schemas["backup"] = {probatio.Optional("download"): bool}
    schemas["export_csv"] = {
        **profile,
        probatio.Required("from_at"): str,
        probatio.Required("until"): str,
    }
    return {name: probatio.Schema(schema) for name, schema in schemas.items()}


SCHEMAS = _schemas()
ADMIN = {
    "create_profile",
    "archive_profile",
    "rename_profile",
    "restore_profile",
    "delete_profile",
    "backup",
    "export_csv",
}


async def dispatch(hass, user_id, action, data):
    entry = hass.data.get(DOMAIN)
    user = await hass.auth.async_get_user(user_id) if user_id else None
    if (
        not entry
        or not user
        or not user.is_active
        or user.system_generated
        or (
            not user.is_admin
            and (action in ADMIN or user.id not in entry.options.get("members", []))
        )
    ):
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="admin_required")
    try:
        if action not in SCHEMAS or not isinstance(data, dict):
            raise StorageError("invalid_action")
        args = SCHEMAS[action](data)
        if not user.is_admin and action == "list_profiles":
            args = {**args, "active_only": True}
        return await hass.async_add_executor_job(
            entry.runtime_data.execute, action, args, hass.config.time_zone
        )
    except probatio.Invalid:
        raise ServiceValidationError(
            translation_domain=DOMAIN, translation_key="invalid_request"
        ) from None
    except StorageError as err:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key=err.code) from None


class PrivateView(HomeAssistantView):
    url = "/api/family_tracker"
    name = "api:family_tracker"
    requires_auth = True

    async def post(self, request):
        headers = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
        try:
            body = await request.json()
            if (
                request.query_string
                or not request.headers.get("Authorization", "").startswith("Bearer ")
                or not isinstance(body, dict)
                or set(body) != {"service", "service_data"}
                or not isinstance(body["service"], str)
            ):
                return self.json({"error": "invalid_request"}, 400, headers)
            result = await dispatch(
                request.app[KEY_HASS],
                request[KEY_HASS_USER].id,
                body["service"],
                body["service_data"],
            )
            return self.json({"response": result}, headers=headers)
        except ServiceValidationError as err:
            return self.json(
                {"error": err.translation_key},
                403 if err.translation_key == "admin_required" else 200,
                headers,
            )
        except Exception:
            # Never propagate request bodies, notes or validation details to the HTTP logger.
            return self.json({"error": "invalid_request"}, 400, headers)


async def async_setup(hass, config):
    # Serve only the bundled module. Revalidate the stable URL after upgrades.
    card = Path(__file__).with_name("family-tracker.js")
    await hass.http.async_register_static_paths(
        [StaticPathConfig("/family_tracker/family-tracker.js", str(card), False)]
    )
    hass.http.register_view(PrivateView)
    return True
