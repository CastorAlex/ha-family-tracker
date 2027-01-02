"""Exercise real HA configuration, translations, services and lifecycle."""

import asyncio
from pathlib import Path
from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.translation import async_get_translations
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.family_tracker import SCHEMAS, dispatch
from custom_components.family_tracker.const import DATABASE_NAME, DOMAIN, SERVICES


async def setup(hass):
    entry = MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN, data={"initialized": False})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


@pytest.mark.parametrize("language", ["fr", "en"])
async def test_configure_reload_remove(hass, language):
    hass.config.language = language
    form = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert form["type"] is FlowResultType.FORM
    translations = await async_get_translations(hass, language, "config", {DOMAIN})
    description = translations[f"component.{DOMAIN}.config.step.user.description"]
    assert description.startswith("Créer" if language == "fr" else "Create")
    result = await hass.config_entries.flow.async_configure(form["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    entry = result["result"]
    assert entry.state is ConfigEntryState.LOADED
    duplicate = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert duplicate["type"] is FlowResultType.ABORT
    # The manifest's singleton guard runs before the integration's flow.
    assert duplicate["reason"] == "single_instance_allowed"
    old_store = entry.runtime_data
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert entry.runtime_data is not old_store
    assert await hass.config_entries.async_unload(entry.entry_id)
    assert all(not hass.services.has_service(DOMAIN, service) for service in SERVICES)
    assert await hass.config_entries.async_setup(entry.entry_id)
    path = Path(hass.config.path(DOMAIN, DATABASE_NAME))
    assert path.exists()
    await hass.config_entries.async_remove(entry.entry_id)
    assert path.exists()
    assert not hass.config_entries.async_entries(DOMAIN)


async def test_concurrent_flows(hass):
    results = await asyncio.gather(
        *(hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"}) for _ in range(2))
    )
    assert sum(r["type"] is FlowResultType.FORM for r in results) == 1
    assert sum(r["type"] is FlowResultType.ABORT for r in results) == 1


async def test_profiles_persist_after_reload(hass, hass_admin_user):
    entry = await setup(hass)

    async def call(service, **data):
        return await dispatch(hass, hass_admin_user.id, service, data)

    first = (await call("create_profile", label="Profil fictif A"))["profile"]
    second = (await call("create_profile", label="Fictional B"))["profile"]
    await call("rename_profile", profile_id=first["id"], label="Fictif C")
    archived = (await call("archive_profile", profile_id=first["id"]))["profile"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert (await call("list_profiles"))["profiles"] == [archived, second]
    assert archived["id"] == first["id"]
    assert archived["archived_at"] is not None
    await call("restore_profile", profile_id=first["id"], archived_at=archived["archived_at"])
    again = (await call("archive_profile", profile_id=first["id"]))["profile"]
    await call(
        "delete_profile",
        profile_id=first["id"],
        archived_at=again["archived_at"],
        confirm_label="Fictif C",
    )
    assert (await call("list_profiles"))["profiles"] == [second]
    with pytest.raises(ServiceValidationError) as err:
        await call("create_profile", label=" ")
    assert err.value.translation_key == "invalid_label"
    assert not any(state.entity_id.startswith(f"{DOMAIN}.") for state in hass.states.async_all())
    assert "recorder" not in hass.config.components
    assert "bluetooth" not in hass.config.components
    await hass.config_entries.async_unload(entry.entry_id)
    with pytest.raises(ServiceValidationError):
        await call("list_profiles")


@pytest.mark.parametrize("identity", ["anonymous", "unknown", "nonadmin"])
async def test_actions_deny_unauthorized(hass, hass_read_only_user, identity):
    await setup(hass)
    user_id = {"anonymous": None, "unknown": "missing", "nonadmin": hass_read_only_user.id}[
        identity
    ]
    for service, data in (
        ("create_profile", {"label": "Synthetic"}),
        ("rename_profile", {"profile_id": "missing", "label": "Synthetic"}),
        ("archive_profile", {"profile_id": "missing"}),
        ("list_profiles", {}),
        ("start_activity", dict(profile_id="a", kind="movements", request_id="1")),
        ("stop_activity", dict(profile_id="a", session_id="s", request_id="2")),
        ("add_movement", dict(profile_id="a", session_id="s", request_id="3")),
        ("undo_movement", dict(profile_id="a", session_id="s", request_id="4")),
        ("get_history", dict(profile_id="a", kind="contraction")),
        ("dashboard", dict(profile_id="a")),
        ("care_history", dict(profile_id="a")),
        ("event_history", dict(profile_id="a")),
        ("event_stats", dict(profile_id="a")),
        (
            "add_session",
            dict(profile_id="a", request_id="s", kind="contraction", at="a", end_at="b"),
        ),
        (
            "update_event",
            dict(profile_id="a", event_id="e", revision=1, request_id="u", changes={"at": "a"}),
        ),
        (
            "delete_event",
            dict(profile_id="a", event_id="e", revision=1, request_id="d", confirm=True),
        ),
        ("add_diaper", dict(profile_id="a", request_id="d", contents="both")),
        ("start_sleep", dict(profile_id="a", request_id="nap")),
        ("stop_sleep", dict(profile_id="a", request_id="awake", session_id="s", revision=1)),
        ("care_summary", dict(profile_id="a")),
        ("start_nursing", dict(profile_id="a", side="left", request_id="n")),
        ("get_history", dict(profile_id="a", kind="blood_pressure")),
        ("add_blood_pressure", dict(profile_id="a", request_id="p", systolic=123, diastolic=78)),
    ):
        with pytest.raises(ServiceValidationError) as err:
            await dispatch(hass, user_id, service, data)
        assert err.value.translation_key == "admin_required"


async def test_setup_error_preserves_database(hass, tmp_path):
    path = tmp_path / DOMAIN / DATABASE_NAME
    path.parent.mkdir()
    path.write_bytes(b"synthetic corrupted database")
    entry = MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN, data={"initialized": False})
    entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert path.read_bytes() == b"synthetic corrupted database"
    assert all(not hass.services.has_service(DOMAIN, service) for service in SERVICES)


async def test_shutdown_closes_store(hass):
    entry = await setup(hass)
    with patch.object(entry.runtime_data, "close", wraps=entry.runtime_data.close) as close:
        hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP)
        await hass.async_block_till_done()
        close.assert_called_once()


@pytest.mark.parametrize("language", ["fr", "en"])
async def test_action_translations(hass, language):
    await setup(hass)
    translations = await async_get_translations(hass, language, "services", {DOMAIN})
    assert translations[f"component.{DOMAIN}.services.create_profile.name"] == (
        "Créer un profil" if language == "fr" else "Create a profile"
    )
    assert translations[f"component.{DOMAIN}.services.start_activity.name"] == (
        "Démarrer une activité" if language == "fr" else "Start an activity"
    )
    assert translations[f"component.{DOMAIN}.services.add_blood_pressure.name"] == (
        "Enregistrer la pression artérielle" if language == "fr" else "Record blood pressure"
    )
    for service in SERVICES:
        assert translations[f"component.{DOMAIN}.services.{service}.name"]
        assert translations[f"component.{DOMAIN}.services.{service}.description"]


async def test_open_session_reload(hass, hass_admin_user):
    entry = await setup(hass)

    async def call(name, **data):
        return await dispatch(hass, hass_admin_user.id, name, data)

    pid = (await call("create_profile", label="Fiction"))["profile"]["id"]
    args = dict(profile_id=pid, kind="movements")
    started = await call("start_activity", **args, request_id="start")
    session = dict(profile_id=pid, session_id=started["session"]["id"])
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert await call("start_activity", **args, request_id="start") == started
    await call("add_movement", **session, request_id="add")
    assert (await call("get_history", **args))["sessions"][0]["count"] == 1
    await call("undo_movement", **session, request_id="undo")
    assert (await call("stop_activity", **session, request_id="stop"))["session"]["count"] == 0
    with pytest.raises(ServiceValidationError) as exc:
        await call("add_movement", **session, request_id="late")
    assert exc.value.translation_key == "not_open"


async def test_pressure_actions(hass, hass_admin_user, caplog):
    entry = await setup(hass)

    async def call(name, **data):
        return await dispatch(hass, hass_admin_user.id, name, data)

    pid = (await call("create_profile", label="Fiction"))["profile"]["id"]
    args = dict(profile_id=pid, systolic=123, diastolic=78)
    first = await call("add_blood_pressure", **args, request_id="a", at="2025-01-01T12:00Z")
    second = await call(
        "add_blood_pressure",
        **args,
        request_id="b",
        pulse=84,
        note="synthetic-note-FT06",
        at="2025-01-01T12:01Z",
    )
    assert await hass.config_entries.async_reload(entry.entry_id)
    history = await call("get_history", profile_id=pid, kind="blood_pressure")
    assert history["readings"] == [second["reading"], first["reading"]]
    with pytest.raises(ServiceValidationError) as err:
        await call("add_blood_pressure", **args, request_id="bad", pulse=-1)
    assert err.value.translation_key == "invalid_reading"
    assert "synthetic-note-FT06" not in caplog.text
    assert not any(s.entity_id.startswith("family_tracker.") for s in hass.states.async_all())


async def test_second_admin_finishes(hass, hass_admin_user, hass_owner_user):
    entry = await setup(hass)

    async def call(user, action, **data):
        return await dispatch(hass, user.id, action, data)

    pid = (await call(hass_admin_user, "create_profile", label="Fiction"))["profile"]["id"]
    first = (
        await call(
            hass_admin_user,
            "start_nursing",
            profile_id=pid,
            request_id="n1",
            side="left",
            at="2025-01-01T10:00Z",
        )
    )["event"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert hass_owner_user.id != hass_admin_user.id
    result = await call(
        hass_owner_user,
        "stop_nursing",
        profile_id=pid,
        request_id="n2",
        session_id=first["id"],
        revision=1,
        at="2025-01-01T10:01Z",
    )
    assert result["event"]["left_seconds"] == 60
    assert (await call(hass_admin_user, "care_summary", profile_id=pid, day="2025-01-01"))[
        "local_day"
    ]["feed_count"] == 1


async def test_sleep_and_diaper_service(hass, hass_admin_user, hass_owner_user):
    entry = await setup(hass)

    async def call(user, action, **data):
        return await dispatch(hass, user.id, action, data)

    pid = (await call(hass_admin_user, "create_profile", label="Fiction"))["profile"]["id"]
    await call(hass_admin_user, "add_diaper", profile_id=pid, request_id="diaper", contents="both")
    event = (
        await call(
            hass_admin_user,
            "start_sleep",
            profile_id=pid,
            request_id="sleep",
            at="2025-03-09T01:45-05:00",
        )
    )["event"]
    assert await hass.config_entries.async_reload(entry.entry_id)
    report = await call(hass_owner_user, "care_summary", profile_id=pid)
    assert report["last_24h"]["diaper_count"] == 1
    assert report["latest"]["sleep"]["id"] == event["id"]
    result = await call(
        hass_owner_user,
        "stop_sleep",
        profile_id=pid,
        session_id=event["id"],
        request_id="wake",
        revision=1,
        at="2025-03-09T03:15-04:00",
    )
    assert result["event"]["duration_seconds"] == 1800


async def test_correct_then_delete(hass, hass_admin_user, hass_owner_user):
    entry = await setup(hass)

    async def call(user, name, **data):
        return await dispatch(hass, user.id, name, data)

    pid = (await call(hass_admin_user, "create_profile", label="Fiction"))["profile"]["id"]
    event = (
        await call(
            hass_admin_user,
            "add_session",
            profile_id=pid,
            request_id="a",
            kind="movements",
            at="2025-01-01T10:00Z",
            end_at="2025-01-01T10:05Z",
            movements=["2025-01-01T10:01Z"],
        )
    )["event"]
    target = dict(profile_id=pid, event_id=event["id"], revision=event["revision"])
    change = dict(**target, request_id="b", changes={"end_at": "2025-01-01T10:03Z"})
    updated = await call(hass_owner_user, "update_event", **change)
    assert updated["event"]["duration_seconds"] == 180
    assert await hass.config_entries.async_reload(entry.entry_id)
    assert await call(hass_owner_user, "update_event", **change) == updated
    with pytest.raises(ServiceValidationError) as err:
        await call(hass_admin_user, "delete_event", **target, request_id="c", confirm=True)
    assert err.value.translation_key == "stale_revision"
    target["revision"] = updated["event"]["revision"]
    await call(hass_admin_user, "delete_event", **target, request_id="d", confirm=True)
    assert not (await call(hass_admin_user, "event_history", profile_id=pid))["events"]
    assert not (await call(hass_admin_user, "event_stats", profile_id=pid))["points"]


async def test_dashboard_replay_and_conflict(hass, hass_admin_user, hass_owner_user):
    entry = await setup(hass)

    async def call(user, name, **data):
        return await dispatch(hass, user.id, name, data)

    profile = await call(hass_admin_user, "create_profile", label="Fiction", request_id="p")
    pid = profile["profile"]["id"]
    await call(hass_admin_user, "start_activity", profile_id=pid, request_id="m", kind="movements")
    await hass.config_entries.async_reload(entry.entry_id)
    assert await call(hass_admin_user, "create_profile", label="Fiction", request_id="p") == profile
    snapshot = await call(hass_owner_user, "dashboard", profile_id=pid)
    session = snapshot["latest"]["movements"]
    args = dict(profile_id=pid, session_id=session["id"], revision=session["revision"])
    await call(hass_owner_user, "add_movement", request_id="m1", **args)
    with pytest.raises(ServiceValidationError) as err:
        await call(hass_admin_user, "stop_activity", request_id="m2", **args)
    assert err.value.translation_key == "stale_revision"
    updated = await call(hass_admin_user, "dashboard", profile_id=pid)
    assert updated["latest"]["movements"]["count"] == 1
    assert updated["as_of_utc"] >= snapshot["as_of_utc"]


async def test_private_http(
    hass, hass_client, hass_read_only_access_token, hass_read_only_user, caplog
):
    entry = await setup(hass)
    client = await hass_client()
    member = {"Authorization": f"Bearer {hass_read_only_access_token}"}

    async def post(action, args=None, headers=None):
        return await client.post(
            "/api/family_tracker",
            headers=headers,
            json={"service": action, "service_data": args or {}},
        )

    assert set(SCHEMAS) == set(SERVICES) | {"backup", "export_csv"}
    for name in SCHEMAS:
        assert not hass.services.has_service(DOMAIN, name)
        assert (await post(name, headers=member)).status == 403
    assert (await post("list_profiles", headers={"Authorization": ""})).status == 401
    assert (await client.get("/api/family_tracker")).status == 405
    label = "Synthetic-private-check"
    created = await post("create_profile", {"label": label})
    assert created.headers["Cache-Control"] == "no-store"
    pid = (await created.json())["response"]["profile"]["id"]
    assert (await post("backup")).status == 200
    assert len(list(Path(hass.config.path(DOMAIN)).glob("*.bak"))) == 1
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    assert flow["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"members": [hass_read_only_user.id]}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert (await post("list_profiles", headers=member)).status == 200
    assert (
        "response"
        in await (
            await post(
                "add_diaper", {"profile_id": pid, "request_id": "one", "contents": "both"}, member
            )
        ).json()
    )
    for name in (
        "create_profile",
        "rename_profile",
        "archive_profile",
        "restore_profile",
        "delete_profile",
        "backup",
        "export_csv",
    ):
        assert (await post(name, headers=member)).status == 403
    period = {"profile_id": pid, "from_at": "2000-01-01T00:00Z", "until": "2100-01-01T00:00Z"}
    assert label in (await (await post("export_csv", period)).json())["response"]["csv"]
    archived = (await (await post("archive_profile", {"profile_id": pid})).json())["response"][
        "profile"
    ]
    listing = await (await post("list_profiles", headers=member)).json()
    assert listing["response"]["profiles"] == []
    assert (await post("backup", {"download": True}, member)).status == 403
    invalid = {"profile_id": pid, "archived_at": archived["archived_at"], "confirm_label": "wrong"}
    assert (await (await post("delete_profile", invalid)).json())["error"] == "invalid_label"
    assert label not in caplog.text
    hass.config_entries.async_update_entry(entry, options={"members": []})
    assert (await post("dashboard", {"profile_id": pid}, member)).status == 403
    assert (await post("list_profiles", {"user_id": "admin"}, member)).status == 403
    assert not any(
        state.entity_id.startswith("family_tracker.") for state in hass.states.async_all()
    )
    await hass.config_entries.async_unload(entry.entry_id)
    assert (await post("list_profiles")).status == 403


async def test_inactive_and_indirect(hass, hass_admin_user):
    from homeassistant.core import Context
    from homeassistant.exceptions import ServiceNotFound

    await setup(hass)
    for name in SCHEMAS:
        with pytest.raises(ServiceNotFound):
            await hass.services.async_call(
                DOMAIN,
                name,
                {},
                blocking=True,
                context=Context(user_id=hass_admin_user.id, parent_id="script"),
            )
    await hass.auth.async_deactivate_user(hass_admin_user)
    for name in SCHEMAS:
        with pytest.raises(ServiceValidationError):
            await dispatch(hass, hass_admin_user.id, name, {})


async def test_missing_directory_after_reload(hass):
    entry = await setup(hass)
    await hass.config_entries.async_unload(entry.entry_id)
    path = Path(hass.config.path(DOMAIN))
    path.rename(path.with_name("offline"))
    assert not await hass.config_entries.async_setup(entry.entry_id)
    assert not (path / DATABASE_NAME).exists()


async def test_ws_service_channel_closed(hass, hass_ws_client):
    await setup(hass)
    ws = await hass_ws_client()
    for action in ("list_profiles", "add_diaper", "backup", "export_csv"):
        await ws.send_json_auto_id(
            {
                "type": "call_service",
                "domain": DOMAIN,
                "service": action,
                "service_data": {},
                "return_response": True,
            }
        )
        reply = await ws.receive_json()
        assert not reply["success"] and reply["error"]["code"] == "not_found"


async def test_rest_service_channel_closed(hass, hass_client):
    from homeassistant.setup import async_setup_component

    await setup(hass)
    assert await async_setup_component(hass, "api", {})
    client = await hass_client()
    for name in SCHEMAS:
        response = await client.post(f"/api/services/{DOMAIN}/{name}?return_response", json={})
        assert response.status == 400
    response = await client.post(
        "/api/family_tracker",
        json={"service": "list_profiles", "service_data": {}, "context": {"user_id": "admin"}},
    )
    assert response.status == 400


async def test_no_service_events(hass, hass_admin_user):
    from homeassistant.const import EVENT_CALL_SERVICE

    await setup(hass)
    observed = []
    unsubscribe = hass.bus.async_listen(EVENT_CALL_SERVICE, observed.append)
    try:
        await dispatch(hass, hass_admin_user.id, "create_profile", {"label": "Demo"})
        await dispatch(hass, hass_admin_user.id, "list_profiles", {})
        await hass.async_block_till_done()
        assert not any(event.data.get("domain") == DOMAIN for event in observed)
    finally:
        unsubscribe()


async def test_bundled_card_after_reload(hass, hass_client):
    entry = await setup(hass)
    client = await hass_client()
    for _ in range(2):
        response = await client.get("/family_tracker/family-tracker.js")
        assert response.status == 200
        assert (await response.text()).startswith("// Family Tracker 1.2.2.")
        assert "immutable" not in response.headers.get("Cache-Control", "")
        assert (await client.get("/family_tracker/manifest.json")).status == 404
        assert await hass.config_entries.async_reload(entry.entry_id)
