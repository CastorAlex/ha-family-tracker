"""Family Tracker 0.7."""

from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import ConfigEntryError, ServiceValidationError
import probatio

from .const import DATABASE_NAME, DOMAIN, SERVICES
from .storage import ProfileStore, StorageError


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Open dedicated storage off the event loop and register profile actions."""
    store = ProfileStore(Path(hass.config.path(DOMAIN, DATABASE_NAME)))
    try:
        await hass.async_add_executor_job(store.open)
    except StorageError as err:
        raise ConfigEntryError(translation_domain=DOMAIN, translation_key=err.code) from None
    entry.runtime_data = store

    async def handle(call: ServiceCall):
        # Fail closed for anonymous contexts, including unattended automations.
        user = (
            await hass.auth.async_get_user(call.context.user_id) if call.context.user_id else None
        )
        if user is None or not user.is_active or not user.is_admin:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="admin_required"
            )
        try:
            return await hass.async_add_executor_job(
                store.execute, call.service, dict(call.data), hass.config.time_zone
            )
        except StorageError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key=err.code
            ) from None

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
        "rename_profile": {probatio.Required("profile_id"): str, probatio.Required("label"): str},
        "archive_profile": {probatio.Required("profile_id"): str},
        "list_profiles": {},
    }
    for name in ("add_movement", "undo_movement", "stop_activity"):
        schemas[name] = {**schemas[name], probatio.Optional("revision"): int}
    for service in SERVICES:
        hass.services.async_register(
            DOMAIN,
            service,
            handle,
            schema=probatio.Schema(schemas[service]),
            supports_response=SupportsResponse.ONLY,
        )

    async def stop(_event):
        await hass.async_add_executor_job(store.close)

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Drain writes, remove actions, and retain all data on disk."""
    for service in SERVICES:
        hass.services.async_remove(DOMAIN, service)
    await hass.async_add_executor_job(entry.runtime_data.close)
    return True
