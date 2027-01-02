"""Real SQLite tests with synthetic data, also runnable without HA installed."""

from concurrent.futures import ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys
import types
from unittest.mock import patch

import pytest

# Load the pure repository without importing the HA lifecycle module.
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "custom_components" / "family_tracker"
package = types.ModuleType("storage_under_test")
package.__path__ = [str(PACKAGE)]
sys.modules[package.__name__] = package
spec = importlib.util.spec_from_file_location("storage_under_test.storage", PACKAGE / "storage.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
ProfileStore, StorageError = module.ProfileStore, module.StorageError


@pytest.fixture
def store(tmp_path):
    instance = ProfileStore(tmp_path / "family_tracker" / "family_tracker.sqlite3")
    instance.open()
    yield instance
    instance.close()


def test_profiles_survive_restart(store):
    first = store.execute("create_profile", {"label": "Profil fictif A"})["profile"]
    second = store.execute("create_profile", {"label": "Fictional profile B"})["profile"]
    assert first["id"] != second["id"]
    renamed = store.execute("rename_profile", {"profile_id": first["id"], "label": "Fictif C"})
    assert renamed["profile"]["id"] == first["id"]
    archived = store.execute("archive_profile", {"profile_id": first["id"]})["profile"]
    assert archived["label"] == "Fictif C"
    assert archived["archived_at"].endswith("+00:00")
    assert store.execute("archive_profile", {"profile_id": first["id"]})["profile"] == archived
    store.close()
    restarted = ProfileStore(store.path)
    restarted.open()
    assert restarted.execute("list_profiles")["profiles"] == [archived, second]
    restarted.close()


@pytest.mark.parametrize("label", ["", "  ", "x" * 81, None, 42])
def test_invalid_label_is_atomic(store, label):
    with pytest.raises(StorageError, match="invalid_label"):
        store.execute("create_profile", {"label": label})
    assert store.execute("list_profiles") == {"profiles": []}


def test_bound_parameters_and_trim(store):
    label = "  fictif'); DROP TABLE profiles; --  "
    created = store.execute("create_profile", {"label": label})["profile"]
    assert created["label"] == label.strip()
    assert store.execute("list_profiles")["profiles"] == [created]


def test_missing_and_archived_profile(store):
    with pytest.raises(StorageError, match="profile_not_found"):
        store.execute("rename_profile", {"profile_id": "missing", "label": "Fictif"})
    profile = store.execute("create_profile", {"label": "Fictif"})["profile"]
    store.execute("archive_profile", {"profile_id": profile["id"]})
    with pytest.raises(StorageError, match="profile_archived"):
        store.execute("rename_profile", {"profile_id": profile["id"], "label": "Fictif 2"})


@pytest.mark.parametrize("version", [0, 7, 999])
def test_unknown_schema_unchanged(tmp_path, version):
    path = tmp_path / "db.sqlite3"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE sentinel (value TEXT)")
        db.execute("INSERT INTO sentinel VALUES ('synthetic')")
        db.execute(f"PRAGMA user_version = {version}")
    before = path.read_bytes()
    with pytest.raises(StorageError, match="unsupported_schema"):
        ProfileStore(path).open()
    assert path.read_bytes() == before


@pytest.mark.parametrize("contents", [b"", b"not a sqlite database"])
def test_corrupt_database_never_recreated(tmp_path, contents):
    path = tmp_path / "db.sqlite3"
    path.write_bytes(contents)
    with pytest.raises(StorageError):
        ProfileStore(path).open()
    assert path.read_bytes() == contents


def test_wrong_table_schema(tmp_path):
    path = tmp_path / "db.sqlite3"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE profiles (wrong TEXT)")
        db.execute("PRAGMA user_version = 1")
    before = path.read_bytes()
    with pytest.raises(StorageError, match="invalid_database"):
        ProfileStore(path).open()
    assert path.read_bytes() == before


def test_write_failure_rolls_back_and_does_not_leak_details(store):
    original = store.execute("create_profile", {"label": "Synthetic"})["profile"]
    # A real SQLite trigger raises during the write transaction.
    with sqlite3.connect(store.path) as db:
        db.execute(
            "CREATE TRIGGER fail_update BEFORE UPDATE ON profiles "
            "BEGIN SELECT RAISE(ABORT, 'private synthetic detail'); END"
        )
    with pytest.raises(StorageError) as error:
        store.execute("rename_profile", {"profile_id": original["id"], "label": "Fictif"})
    assert str(error.value) == "storage_error"
    assert store.execute("list_profiles")["profiles"] == [original]
    store.close()
    with pytest.raises(StorageError, match="invalid_database"):
        store.open()
    with sqlite3.connect(store.path) as db:
        db.execute("DROP TRIGGER fail_update")
    store.open()
    assert store.execute("list_profiles")["profiles"] == [original]


def test_open_permission_error(tmp_path):
    with patch.object(Path, "mkdir", side_effect=PermissionError("synthetic path")):
        with pytest.raises(StorageError, match="storage_error"):
            ProfileStore(tmp_path / "db.sqlite3").open()


def test_serialized_writes_and_closed_store(store):
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(
            pool.map(lambda n: store.execute("create_profile", {"label": f"Fictif {n}"}), range(30))
        )
    assert len({item["profile"]["id"] for item in results}) == 30
    assert len(store.execute("list_profiles")["profiles"]) == 30
    store.close()
    with pytest.raises(StorageError, match="not_loaded"):
        store.execute("create_profile", {"label": "Fictif"})
    assert store.path.exists()


def test_deleted_database_is_not_recreated(store):
    store.path.unlink()
    with pytest.raises(StorageError):
        store.execute("list_profiles")
    assert not store.path.exists()
    store.close()
    with pytest.raises(StorageError, match="invalid_database"):
        store.open()
    assert not store.path.exists()


def test_translation_keys_and_versions():
    en = json.loads((PACKAGE / "translations/en.json").read_text(encoding="utf-8"))
    fr = json.loads((PACKAGE / "translations/fr.json").read_text(encoding="utf-8"))
    assert en == json.loads((PACKAGE / "strings.json").read_text(encoding="utf-8"))
    assert en["services"].keys() == fr["services"].keys()
    assert en["exceptions"].keys() == fr["exceptions"].keys()
    assert json.loads((PACKAGE / "manifest.json").read_text())["version"] == "1.2.0"
    for language in (en, fr):
        assert language["config"]["step"]["user"]["description"]
        for service in language["services"].values():
            assert service["name"] and service["description"]


def legacy(path):
    from contextlib import closing

    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            "CREATE TABLE profiles (id TEXT PRIMARY KEY NOT NULL, "
            "label TEXT NOT NULL CHECK(length(label) BETWEEN 1 AND 80), archived_at TEXT)"
        )
        db.execute(
            "INSERT INTO profiles VALUES ('a','Fiction A',NULL),"
            "('b','Fiction B','2025-01-01T00:00:00+00:00')"
        )
        db.execute("PRAGMA user_version=1")


def test_migration_and_restore(tmp_path):
    from contextlib import closing

    path = tmp_path / "test.sqlite3"
    legacy(path)
    store = ProfileStore(path)
    store.open()
    profiles = store.execute("list_profiles")["profiles"]
    assert [p["id"] for p in profiles] == ["a", "b"] and profiles[1]["archived_at"]
    store.close()
    store.open()
    store.close()
    (backup,) = tmp_path.glob("*.bak")
    with (
        closing(sqlite3.connect(backup)) as src,
        closing(sqlite3.connect(tmp_path / "restored.sqlite3")) as restored,
    ):
        src.backup(restored)
        assert restored.execute("PRAGMA user_version").fetchone()[0] == 1
        assert restored.execute("SELECT * FROM profiles").fetchall() == [
            tuple(p.values()) for p in profiles
        ]
        assert not restored.execute("SELECT 1 FROM sqlite_master WHERE name='sessions'").fetchone()


@pytest.mark.parametrize("failure", ["copy", "ddl", "restore"])
def test_migration_rollback(tmp_path, failure):
    path = tmp_path / "test.sqlite3"
    legacy(path)
    before = path.read_bytes()
    schema = sys.modules["storage_under_test.schema"]
    if failure == "copy":
        ctx = patch.object(schema, "snapshot", side_effect=OSError)
    elif failure == "ddl":
        ctx = patch.object(schema, "DDL", (*schema.DDL, "INVALID SQL"))
    else:

        def fail_restore(db, version):
            if db.execute("PRAGMA database_list").fetchone()[2] == "":
                raise StorageError("invalid_database")

        ctx = patch.object(schema, "validate", side_effect=fail_restore)
    with ctx, pytest.raises(StorageError):
        ProfileStore(path).open()
    assert path.read_bytes() == before


def at(seconds):
    from datetime import UTC, datetime, timedelta

    return (datetime(2025, 1, 1, 10, tzinfo=UTC) + timedelta(seconds=seconds)).isoformat()


@pytest.fixture
def activity(store):
    pid = store.execute("create_profile", {"label": "Fiction"})["profile"]["id"]

    def call(action, **data):
        return store.execute(action, {"profile_id": pid, **data})

    return call


def test_intervals(activity, store):
    for i, t in enumerate([0, 60, 180, 360, 600, 900, 1260]):
        row = activity("start_activity", kind="contraction", request_id=f"s{i}", at=at(t))[
            "session"
        ]
        assert row["sample_size"] == min(i, 5)
        if i == 0:
            assert row["average_seconds"] is None
        activity("stop_activity", session_id=row["id"], at=at(t + 45), request_id=f"e{i}")
    store.close()
    store.open()
    with patch.object(module.activities, "datetime", wraps=module.activities.datetime) as clock:
        clock.now.return_value = module.activities.datetime.fromisoformat(at(1560))
        history = activity("get_history", kind="contraction", limit=1)
    last = history["sessions"][0]
    assert last["duration_seconds"] == 45 and last["since_start_seconds"] == 300
    assert last["interval_seconds"] == 360 and last["average_seconds"] == 240
    assert history["next_offset"] == 1
    assert len(activity("get_history", kind="contraction", offset=1)["sessions"]) == 6


def test_movements(activity, store):
    sid = activity("start_activity", kind="movements", request_id="start", at=at(0))["session"][
        "id"
    ]
    with pytest.raises(StorageError, match="no_movement"):
        activity("undo_movement", session_id=sid, request_id="empty")
    for t in range(1, 4):
        activity("add_movement", session_id=sid, at=at(t), request_id=str(t))
    undo = activity("undo_movement", session_id=sid, request_id="undo")
    store.close()
    store.open()
    assert activity("undo_movement", session_id=sid, request_id="undo") == undo
    assert activity("get_history", kind="movements")["sessions"][0]["end_utc"] is None
    with pytest.raises(StorageError, match="invalid_time"):
        activity("stop_activity", session_id=sid, request_id="early", at=at(1))
    activity("stop_activity", session_id=sid, request_id="done", at=at(4))
    store.close()
    store.open()
    row = activity("get_history", kind="movements")["sessions"][0]
    assert row["duration_seconds"] == 4 and row["count"] == 2
    assert row["movements_utc"] == [at(t).replace("+", ".000000+") for t in (1, 2)]
    with pytest.raises(StorageError, match="not_open"):
        activity("add_movement", session_id=sid, request_id="late")


@pytest.mark.parametrize("same", [True, False])
def test_concurrent_starts(activity, same):
    def start(n):
        try:
            return activity(
                "start_activity", kind="contraction", request_id="same" if same else str(n)
            )["session"]["id"]
        except StorageError as e:
            assert e.code == "already_open"
            return None

    with ThreadPoolExecutor(8) as pool:
        ids = list(pool.map(start, range(8)))
    assert ids.count(None) == (0 if same else 7)
    assert len(set(ids) - {None}) == 1
    assert len(activity("get_history", kind="contraction")["sessions"]) == 1


def test_isolation_and_archive(activity, store):
    other = store.execute("create_profile", {"label": "Fiction B"})["profile"]["id"]
    row = activity("start_activity", kind="contraction", request_id="a", at=at(0))["session"]
    assert not activity("get_history", profile_id=other, kind="contraction")["sessions"]
    for action, kwargs, error in [
        ("archive_profile", {}, "already_open"),
        ("start_activity", dict(request_id="a", kind="movements"), "request_conflict"),
        ("add_movement", dict(request_id="b", session_id=row["id"]), "invalid_kind"),
        ("stop_activity", dict(request_id="c", session_id=row["id"], profile_id=other), "not_open"),
        ("stop_activity", dict(request_id="d", session_id=row["id"], at=at(-1)), "invalid_time"),
    ]:
        with pytest.raises(StorageError, match=error):
            activity(action, **kwargs)
    activity("stop_activity", session_id=row["id"], request_id="end", at=at(45))
    activity("archive_profile")
    assert activity("get_history", kind="contraction")["sessions"][0]["id"] == row["id"]
    with pytest.raises(StorageError, match="profile_archived"):
        activity("start_activity", kind="movements", request_id="new")


@pytest.mark.parametrize(
    "invalid",
    [
        {"at": "bad"},
        {"at": "2025-01-01"},
        {"at": "9999-01-01T00:00Z"},
        {"kind": "bad"},
        {"request_id": " "},
    ],
)
def test_invalid_commands(activity, invalid):
    with pytest.raises(StorageError):
        activity("start_activity", **({"kind": "contraction", "request_id": "req"} | invalid))
    assert not activity("get_history", kind="contraction")["sessions"]
    with pytest.raises(StorageError, match="invalid_page"):
        activity("get_history", kind="movements", limit=-1)


def test_concurrent_movement_retries(activity, store):
    sid = activity(
        "start_activity", kind="movements", at="2025-01-01T05:00:00-05:00", request_id="s"
    )["session"]["id"]

    def add(_):
        return activity("add_movement", session_id=sid, request_id="m", at=at(1))

    with ThreadPoolExecutor(4) as pool:
        replies = list(pool.map(add, range(4)))
    assert all(reply == replies[0] for reply in replies)
    assert replies[0]["session"]["start_utc"] == "2025-01-01T10:00:00.000000+00:00"
    with pytest.raises(StorageError, match="invalid_time"):
        activity("add_movement", session_id=sid, request_id="duplicate", at=at(1))
    store.close()
    store.open()
    assert activity("get_history", kind="movements")["sessions"][0]["count"] == 1


def measure(activity, key, t, **kwargs):
    values = dict(request_id=key, at=at(t), systolic=123, diastolic=78)
    return activity("add_blood_pressure", **(values | kwargs))["reading"]


def test_pressure_series_restart_and_profiles(activity, store):
    other = store.execute("create_profile", {"label": "Fiction B"})["profile"]["id"]
    b = measure(activity, "b", 60, pulse=84, note="  Fiction 'B'  ")
    a = measure(activity, "a", 0)
    c = measure(activity, "c", 0, profile_id=other)
    assert a["id"] != b["id"] and a["pulse"] is None and a["note"] is None
    assert b["pulse"] == 84 and b["note"] == "Fiction 'B'"
    store.close()
    store.open()
    assert measure(activity, "a", 0) == a
    history = activity("get_history", kind="blood_pressure")
    assert history["readings"] == [b, a]
    for field in ("systolic", "diastolic"):
        assert history["series"][field] == [
            dict(at_utc=r["at_utc"], value=r[field]) for r in (a, b)
        ]
    assert activity("get_history", kind="blood_pressure", profile_id=other)["readings"] == [c]
    page = activity("get_history", kind="blood_pressure", limit=1)
    assert page["next_offset"] == 1 and page["readings"] == [b]
    assert activity("get_history", kind="blood_pressure", offset=1)["readings"] == [a]
    activity("archive_profile")
    with pytest.raises(StorageError, match="profile_archived"):
        measure(activity, "archived", 120)
    assert activity("get_history", kind="blood_pressure") == history


def test_pressure_retries(activity):
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda _: measure(activity, "once", 0), range(4)))
    assert len({r["id"] for r in results}) == 1
    with pytest.raises(StorageError, match="request_conflict"):
        measure(activity, "once", 1)
    with pytest.raises(StorageError, match="duplicate_time"):
        measure(activity, "twice", 0, at="2025-01-01T05:00:00-05:00")
    assert len(activity("get_history", kind="blood_pressure")["readings"]) == 1


@pytest.mark.parametrize(
    "data",
    [
        {"systolic": 0},
        {"diastolic": -5},
        {"pulse": False},
        {"pulse": 1.5},
        {"pulse": 2**63},
        {"note": "x" * 501},
        {"at": "2025-01-01"},
        {"at": "9999-01-01T00:00Z"},
        {"profile_id": "unknown"},
    ],
)
def test_pressure_rejects_invalid(activity, data):
    with pytest.raises(StorageError):
        measure(activity, "invalid", 0, **data)
    assert not activity("get_history", kind="blood_pressure")["readings"]


def test_pressure_transaction_failure(store, activity):
    with sqlite3.connect(store.path) as db:
        db.execute(
            "CREATE TRIGGER fail_request BEFORE INSERT ON requests "
            "BEGIN SELECT RAISE(ABORT,'synthetic'); END"
        )
    with pytest.raises(StorageError, match="storage_error"):
        measure(activity, "retry", 0)
    assert activity("get_history", kind="blood_pressure")["readings"] == []
    with sqlite3.connect(store.path) as db:
        db.execute("DROP TRIGGER fail_request")
    assert measure(activity, "retry", 0)["systolic"] == 123


def test_upgrade_v2_and_restore(tmp_path):
    from contextlib import closing

    schema = sys.modules["storage_under_test.schema"]
    path = tmp_path / "demo.sqlite3"
    legacy(path)
    with closing(sqlite3.connect(path)) as db, db:
        for statement in schema.DDL:
            db.execute(statement)
        db.execute("PRAGMA user_version=2")
        db.execute("INSERT INTO sessions VALUES ('s','a','movements',?,NULL)", (at(0),))
        db.execute("INSERT INTO movements VALUES (1,'s',?)", (at(1),))
        db.execute("INSERT INTO requests VALUES ('key','command','{}')")
        before = list(db.iterdump())
    store = ProfileStore(path)
    with patch.object(schema, "PRESSURE_DDL", (*schema.PRESSURE_DDL, "INVALID SQL")):
        with pytest.raises(StorageError):
            store.open()
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2
        assert list(db.iterdump()) == before
    store.open()
    rows = store.execute("get_history", dict(profile_id="a", kind="movements"))["sessions"]
    assert rows[0]["movements_utc"] == [at(1)] and rows[0]["end_utc"] is None
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 6
        assert db.execute("SELECT * FROM requests").fetchall() == [("key", "command", "{}")]
    store.close()
    copies = list(tmp_path.glob("*.v2-*.bak"))
    assert len(copies) == 2
    for copy in copies:
        with (
            closing(sqlite3.connect(copy)) as src,
            closing(sqlite3.connect(":memory:")) as restored,
        ):
            src.backup(restored)
            assert restored.execute("PRAGMA user_version").fetchone()[0] == 2
            assert list(restored.iterdump()) == before


def test_nursing_race_and_feeds(activity, store):
    sid = activity("start_nursing", side="left", at=at(0), request_id="s")["event"]["id"]

    def change(key):
        try:
            return activity(
                "switch_side", session_id=sid, side="right", revision=1, at=at(60), request_id=key
            )
        except StorageError as err:
            assert err.code == "stale_revision"

    with ThreadPoolExecutor(2) as pool:
        assert len([r for r in pool.map(change, ["a", "b"]) if r]) == 1
    store.close()
    store.open()
    with pytest.raises(StorageError, match="already_open"):
        activity("archive_profile")
    with pytest.raises(StorageError, match="stale_revision"):
        activity("stop_nursing", revision=1, session_id=sid, at=at(90), request_id="stale")
    end = activity("stop_nursing", session_id=sid, revision=2, at=at(90), request_id="end")["event"]
    assert (end["left_seconds"], end["right_seconds"], end["last_side"]) == (60, 30, "right")
    assert end["volume_ml"] is None and len(end["segments"]) == 2
    for n in (1, 2):
        activity(
            "add_bottle", milk_type="formula", volume_ml=80, at=at(n * 100), request_id=f"b{n}"
        )
    pump = activity("start_pump", request_id="p", at=at(300))["event"]
    activity(
        "stop_pump", session_id=pump["id"], revision=1, volume_ml=55, at=at(360), request_id="pe"
    )
    report = activity("care_summary", day="2025-01-01")
    values = report["local_day"]
    assert values["feed_count"] == 3 and values["bottle_ml"] == 160
    assert values["expressed_ml"] == 55 and values["pump_seconds"] == 60
    assert report["last_feed"]["kind"] == "bottle"
    assert len(activity("care_history", kind="nursing")["events"]) == 1
    other = store.execute("create_profile", {"label": "Fiction B"})["profile"]["id"]
    assert not activity("care_summary", profile_id=other)["latest"]
    assert not activity("care_history", profile_id=other)["events"]


@pytest.mark.parametrize("volume", [True, 0, -1, 0.5, "50", 2**63])
def test_invalid_feed(activity, volume):
    with pytest.raises(StorageError, match="invalid_volume"):
        activity("add_bottle", milk_type="breast", volume_ml=volume, request_id="v")
    with pytest.raises(StorageError, match="invalid_milk"):
        activity("add_bottle", milk_type="invalid", volume_ml=50, request_id="v")
    assert not activity("care_history")["events"]


def test_atomic_switch(store, activity):
    sid = activity("start_nursing", request_id="s", at=at(0), side="right")["event"]["id"]
    with sqlite3.connect(store.path) as db:
        db.execute(
            "CREATE TRIGGER fail BEFORE UPDATE ON care BEGIN SELECT RAISE(ABORT,'test'); END"
        )
    with pytest.raises(StorageError, match="storage_error"):
        activity("switch_side", request_id="sw", session_id=sid, revision=1, side="left", at=at(5))
    event = activity("care_history")["events"][0]
    assert len(event["segments"]) == 1 and event["revision"] == 1
    with pytest.raises(StorageError, match="invalid_time"):
        activity("stop_nursing", request_id="end", session_id=sid, revision=1, at=at(-1))


def test_migrate_v3(tmp_path):
    from contextlib import closing

    schema = sys.modules["storage_under_test.schema"]
    path = tmp_path / "v3.sqlite3"
    legacy(path)
    with closing(sqlite3.connect(path)) as db, db:
        for sql in (*schema.DDL, *schema.PRESSURE_DDL):
            db.execute(sql)
        db.execute("INSERT INTO blood_pressure VALUES ('p','a',?,110,70,NULL,NULL)", (at(0),))
        db.execute("PRAGMA user_version=3")
        before = list(db.iterdump())
    store = ProfileStore(path)
    store.open()
    assert (
        store.execute("get_history", dict(profile_id="a", kind="blood_pressure"))["readings"][0][
            "id"
        ]
        == "p"
    )
    store.close()
    with (
        closing(sqlite3.connect(next(tmp_path.glob("*.v3-*.bak")))) as src,
        closing(sqlite3.connect(":memory:")) as copy,
    ):
        src.backup(copy)
        assert (
            list(copy.iterdump()) == before
            and copy.execute("PRAGMA user_version").fetchone()[0] == 3
        )


def test_diapers(activity):
    for i, contents in enumerate(("both", "urine", "stool")):
        for _ in range(2):
            activity("add_diaper", contents=contents, request_id=str(i), at=at(i))
    report = activity("care_summary", day="2025-01-01")
    totals = report["local_day"]
    assert (totals["diaper_count"], totals["urine_count"], totals["stool_count"]) == (3, 2, 2)
    assert report["latest"]["diaper"]["contents"] == "stool"
    with pytest.raises(StorageError, match="invalid_contents"):
        activity("add_diaper", contents="unknown", request_id="bad")
    assert len(activity("care_history", kind="diaper", limit=2)["events"]) == 2


@pytest.mark.parametrize(
    ("day", "start", "end", "hours"),
    [
        ("2025-03-09", "2025-03-09T00:00-05:00", "2025-03-10T00:00-04:00", 23),
        ("2025-11-02", "2025-11-02T00:00-04:00", "2025-11-03T00:00-05:00", 25),
    ],
)
def test_sleep_dst(store, day, start, end, hours):
    from datetime import UTC, datetime

    pid = store.execute("create_profile", {"label": "X"})["profile"]["id"]
    store.execute("start_sleep", dict(profile_id=pid, at=start, end_at=end, request_id="nap"))
    with patch.object(module.activities, "datetime", wraps=datetime) as clock:
        clock.now.return_value = datetime.fromisoformat(end).astimezone(UTC)
        report = store.execute("care_summary", dict(profile_id=pid, day=day), "America/Toronto")
    assert report["local_day"]["sleep_seconds"] == hours * 3600
    assert report["last_24h"]["sleep_seconds"] == min(hours, 24) * 3600


def test_sleep_restart_midnight(activity, store):
    from datetime import datetime

    sid = activity("start_sleep", at="2025-01-01T23:30Z", request_id="nap")["event"]["id"]
    store.close()
    store.open()
    with patch.object(module.activities, "datetime", wraps=datetime) as clock:
        clock.now.return_value = datetime.fromisoformat("2025-01-02T00:30Z")
        report = activity("care_summary")
        assert report["latest"]["sleep"]["duration_seconds"] == 3600
        assert report["local_day"]["sleep_seconds"] == 1800
        assert report["last_24h"]["sleep_seconds"] == 3600

    def finish(n):
        try:
            return activity(
                "stop_sleep", session_id=sid, revision=1, at="2025-01-02T00:30Z", request_id=str(n)
            )
        except StorageError as err:
            assert err.code == "not_open"

    with ThreadPoolExecutor(2) as pool:
        assert sum(bool(x) for x in pool.map(finish, [1, 2])) == 1
    for day in ("2025-01-01", "2025-01-02"):
        assert activity("care_summary", day=day)["local_day"]["sleep_seconds"] == 1800
    activity("start_sleep", at=at(0), end_at=at(90), request_id="older")
    with pytest.raises(StorageError, match="invalid_time"):
        activity("start_sleep", at=at(50), end_at=at(120), request_id="overlap")


def test_retroactive_feeds(activity):
    activity("start_pump", at=at(0), end_at=at(10), volume_ml=25, request_id="pump")
    activity("start_nursing", at=at(20), end_at=at(40), side="right", request_id="n")
    totals = activity("care_summary", day="2025-01-01")["local_day"]
    assert totals["right_seconds"] == 20 and totals["expressed_ml"] == 25
    assert totals["bottle_ml"] == 0
    with pytest.raises(StorageError, match="invalid_volume"):
        activity("start_pump", at=at(60), end_at=at(90), request_id="missing")


def test_upgrade_v4(tmp_path):
    from contextlib import closing

    schema = sys.modules["storage_under_test.schema"]
    path = tmp_path / "v4.sqlite3"
    legacy(path)
    with closing(sqlite3.connect(path)) as db, db:
        for sql in (*schema.DDL, *schema.PRESSURE_DDL, *schema.CARE_DDL):
            db.execute(sql)
        db.execute("INSERT INTO care VALUES('s','a','nursing',?,NULL,1,NULL,NULL)", (at(0),))
        db.execute("INSERT INTO sides VALUES('s',?,'left')", (at(0),))
        db.execute("PRAGMA user_version=4")
        before = list(db.iterdump())
    store = ProfileStore(path)
    store.open()
    event = store.execute(
        "stop_nursing",
        dict(profile_id="a", session_id="s", at=at(45), revision=1, request_id="end"),
    )["event"]
    assert event["left_seconds"] == 45
    store.close()
    with (
        closing(sqlite3.connect(next(tmp_path.glob("*.v4-*.bak")))) as src,
        closing(sqlite3.connect(":memory:")) as copy,
    ):
        src.backup(copy)
        assert (
            list(copy.iterdump()) == before
            and copy.execute("PRAGMA user_version").fetchone()[0] == 4
        )


def edit(call, event, key, **changes):
    return call(
        "update_event",
        event_id=event["id"],
        revision=event["revision"],
        request_id=key,
        changes=changes,
    )["event"]


def remove(call, event, key, **extra):
    return call(
        "delete_event",
        event_id=event["id"],
        revision=event["revision"],
        request_id=key,
        confirm=True,
        **extra,
    )


def test_journal_pagination(activity, store):
    for n in range(5):
        measure(activity, str(n), n)
    args = dict(kind="blood_pressure", from_at=at(1), until=at(4), limit=2)
    page = activity("event_history", **args)
    assert [x["at_utc"][17:19] for x in page["events"]] == ["03", "02"]
    measure(activity, "late", 1.5)
    store.close()
    store.open()
    tail = activity("event_history", **args, cursor=page["next_cursor"])
    assert len(tail["events"]) == 1 and tail["next_cursor"] is None
    updated = edit(activity, tail["events"][0], "edit", pulse=70, note="Fiction", systolic=124)
    assert updated["pulse"] == 70 and updated["systolic"] == 124
    with pytest.raises(StorageError, match="invalid_cursor"):
        activity("event_history", **args, cursor=page["next_cursor"])
    with pytest.raises(StorageError, match="duplicate_time"):
        edit(activity, updated, "time", at=at(2))
    with pytest.raises(StorageError, match="invalid_reading"):
        edit(activity, updated, "bad", pulse=-1)
    assert edit(activity, updated, "clear", pulse=None)["pulse"] is None


def test_revision_delete_replay(activity, store):
    event = activity("add_bottle", volume_ml=25, milk_type="formula", request_id="s", at=at(0))[
        "event"
    ]

    def attempt(n):
        try:
            return edit(activity, event, str(n), volume_ml=45, milk_type="mixed")
        except StorageError as exc:
            assert exc.code == "stale_revision"

    with ThreadPoolExecutor(2) as pool:
        (winner,) = [x for x in pool.map(attempt, [1, 2]) if x]
    assert activity("care_summary", day="2025-01-01")["local_day"]["bottle_ml"] == 45
    for confirm in [False, 1, "true"]:
        with pytest.raises(StorageError, match="confirm_delete"):
            activity(
                "delete_event",
                event_id=winner["id"],
                revision=winner["revision"],
                request_id="x",
                confirm=confirm,
            )
    with pytest.raises(StorageError, match="stale_revision"):
        remove(activity, event, "old")
    result = remove(activity, winner, "d")
    store.close()
    store.open()
    assert remove(activity, winner, "d") == result
    assert not activity("event_history")["events"]
    assert activity("care_summary", day="2025-01-01")["local_day"]["feed_count"] == 0


def test_children_and_rollback(activity, store):
    session = activity(
        "add_session",
        kind="movements",
        at=at(0),
        end_at=at(60),
        movements=[at(10), at(20)],
        request_id="s",
    )["event"]
    with pytest.raises(StorageError, match="invalid_time"):
        edit(activity, session, "bad", end_at=at(15))
    cid = session["movements"][0]["id"]
    updated = activity(
        "update_event",
        event_id=session["id"],
        revision=session["revision"],
        child_id=cid,
        changes={"at": at(12)},
        request_id="a",
    )["event"]
    assert updated["movements"][0]["id"] == cid and updated["count"] == 2
    updated = remove(activity, updated, "b", child_id=cid)["event"]
    assert updated["count"] == 1
    updated = edit(activity, updated, "extra", add_at=at(25))
    assert updated["count"] == 2
    remove(activity, updated, "all")
    with sqlite3.connect(store.path) as db:
        assert not db.execute("SELECT * FROM movements").fetchall()
        assert not db.execute("SELECT * FROM children").fetchall()


def test_sides_edit(activity):
    start = activity("start_nursing", side="left", at=at(0), request_id="s")["event"]
    for i, side in enumerate(["right", "left"], 1):
        activity(
            "switch_side",
            session_id=start["id"],
            revision=i,
            side=side,
            at=at(i * 10),
            request_id=str(i),
        )
    event = activity("event_history")["events"][0]
    cid = event["segments"][1]["id"]
    changed = activity(
        "update_event",
        event_id=event["id"],
        revision=3,
        child_id=cid,
        changes={"at": at(5)},
        request_id="move",
    )["event"]
    assert changed["right_seconds"] == 15
    changed = edit(activity, changed, "flip", flip_sides=True)
    assert changed["left_seconds"] == 15 and changed["segments"][1]["id"] == cid
    changed = edit(activity, changed, "unflip", flip_sides=True)
    merged = remove(activity, changed, "del", child_id=cid)["event"]
    assert len(merged["segments"]) == 1
    done = edit(activity, merged, "finish", end_at=at(50))
    assert done["left_seconds"] == 50
    remove(activity, done, "delete")
    assert not activity("care_history")["events"]


def test_contraction_recalculate(activity):
    for i in (0, 120, 60):
        activity("add_session", kind="contraction", at=at(i), end_at=at(i + 20), request_id=str(i))
    latest, middle, first = activity("event_history")["events"]
    assert latest["interval_seconds"] == 60
    with pytest.raises(StorageError, match="overlap"):
        edit(activity, middle, "bad", end_at=at(130))
    moved = edit(activity, middle, "m", at=at(50))
    assert activity("event_history")["events"][0]["interval_seconds"] == 70
    remove(activity, moved, "d")
    assert activity("event_history")["events"][0]["average_seconds"] == 120
    with pytest.raises(StorageError, match="overlap"):
        edit(activity, first, "open", end_at=None)


@pytest.mark.parametrize(
    "day,begin,finish,hours",
    [
        ("2025-03-09", "2025-03-09T00:00-05:00", "2025-03-09T23:30-04:00", 22.5),
        ("2025-11-02", "2025-11-02T00:00-04:00", "2025-11-02T23:30-05:00", 24.5),
    ],
)
def test_stats_windows(store, day, begin, finish, hours):
    from datetime import UTC, datetime, timedelta

    pid = store.execute("create_profile", {"label": "Fiction"})["profile"]["id"]
    start = datetime.fromisoformat(begin) - timedelta(minutes=30)
    store.execute("start_sleep", dict(profile_id=pid, at=start.isoformat(), request_id="nap"))
    for i, t in enumerate((begin, finish)):
        store.execute("add_diaper", dict(profile_id=pid, contents="both", at=t, request_id=str(i)))
    with patch.object(module.activities, "datetime", wraps=datetime) as clock:
        clock.now.return_value = datetime.fromisoformat(finish).astimezone(UTC)

        def report(w):
            return store.execute("event_stats", dict(profile_id=pid, window=w), "America/Toronto")

        today = report("today")
        assert today["from_utc"].startswith(day)
        assert today["counts"]["sleep"] == 0 and today["counts"]["diaper"] == 1
        assert today["durations"]["sleep"] == hours * 3600
        assert report("24h")["totals"]["sleep_seconds"] == min(24, hours + 0.5) * 3600
        for days in (7, 14, 30):
            result = report(f"{days}d")
            assert datetime.fromisoformat(result["from_utc"]) == clock.now.return_value - timedelta(
                days=days
            )
            assert result["counts"]["sleep"] == 1


def test_recalculate_care(activity, store):
    diaper = activity("add_diaper", request_id="d", contents="both")["event"]
    pump = activity("start_pump", request_id="p", at=at(0), end_at=at(10), volume_ml=50)["event"]
    pump = edit(activity, pump, "new", volume_ml=100)
    assert activity("care_summary", day="2025-01-01")["local_day"]["expressed_ml"] == 100
    diaper = edit(activity, diaper, "urine", contents="urine")
    totals = activity("event_stats", window="24h")["totals"]
    assert totals["diaper_count"] == totals["urine_count"] == 1 and totals["stool_count"] == 0
    other = store.execute("create_profile", {"label": "Other"})["profile"]["id"]
    with pytest.raises(StorageError, match="event_missing"):
        remove(activity, diaper, "wrong", profile_id=other)
    assert activity("event_history", profile_id=other)["events"] == []
    remove(activity, pump, "delete")
    assert activity("care_summary", day="2025-01-01")["local_day"]["expressed_ml"] == 0


def test_v5_restore_and_rollback(tmp_path):
    from contextlib import closing

    schema = sys.modules["storage_under_test.schema"]
    path = tmp_path / "v5.sqlite3"
    legacy(path)
    with closing(sqlite3.connect(path)) as db, db:
        for sql in (*schema.DDL, *schema.PRESSURE_DDL, *schema.CARE_DDL, schema.CARE_INDEX):
            db.execute(sql)
        db.execute("INSERT INTO care VALUES('s','a','nursing',?,NULL,2,NULL,NULL)", (at(0),))
        db.execute("INSERT INTO sides VALUES('s',?,'left'),('s',?,'right')", (at(0), at(15)))
        db.execute("PRAGMA user_version=5")
        before = list(db.iterdump())
    store = ProfileStore(path)
    with patch.object(schema, "JOURNAL_DDL", [*schema.JOURNAL_DDL, "INVALID SQL"]):
        with pytest.raises(StorageError):
            store.open()
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 5
        assert list(db.iterdump()) == before
    store.open()
    event = store.execute("event_history", {"profile_id": "a"})["events"][0]
    assert event["id"] == "s" and event["revision"] == 2
    assert len({seg["id"] for seg in event["segments"]}) == 2
    store.close()
    store.open()
    assert (
        store.execute("event_history", {"profile_id": "a"})["events"][0]["segments"]
        == event["segments"]
    )
    store.close()
    copies = list(tmp_path.glob("*.v5-*.bak"))
    assert len(copies) == 2
    for backup in copies:
        with closing(sqlite3.connect(backup)) as src, closing(sqlite3.connect(":memory:")) as dest:
            src.backup(dest)
            assert list(dest.iterdump()) == before
            assert dest.execute("PRAGMA user_version").fetchone()[0] == 5


def test_midnight_point_duration_and_reopen(activity):
    from datetime import datetime

    sleep = activity(
        "start_sleep", request_id="nap", at="2025-01-01T23:30Z", end_at="2025-01-02T01:00Z"
    )["event"]
    sleep = edit(activity, sleep, "shorter", end_at="2025-01-02T00:30Z")
    activity(
        "start_pump",
        request_id="p",
        at="2025-01-01T23:50Z",
        end_at="2025-01-02T00:10Z",
        volume_ml=50,
    )
    with patch.object(module.activities, "datetime", wraps=datetime) as clock:
        clock.now.return_value = datetime.fromisoformat("2025-01-02T02:00Z")
        today = activity("event_stats")
        assert today["durations"]["sleep"] == 1800 and today["counts"]["sleep"] == 0
        assert today["totals"]["pump_seconds"] == 600 and today["totals"]["expressed_ml"] == 0
        assert all("volume_ml" not in point for point in today["points"])
        assert activity("event_stats", window="24h")["totals"]["expressed_ml"] == 50
        sleep = edit(activity, sleep, "reopen", end_at=None)
        assert activity("event_stats")["durations"]["sleep"] == 7200
        remove(activity, sleep, "remove")
        assert activity("event_stats")["durations"]["sleep"] == 0


def test_private_backup_and_csv(store, tmp_path):
    import csv
    from io import StringIO

    from storage_under_test.transfer import restore

    pid = store.execute("create_profile", {"label": "=1+1"})["profile"]["id"]
    other = store.execute("create_profile", {"label": "Other"})["profile"]["id"]

    def write(name, n, **args):
        return store.execute(name, dict(profile_id=pid, request_id=str(n), at=at(n), **args))

    write("add_blood_pressure", 1, systolic=109, diastolic=75, note=" @SUM(1,2)")
    write("start_nursing", 2, side="left")
    write("start_sleep", 3)
    write("add_diaper", 4, contents="both")
    write("add_bottle", 5, volume_ml=50, milk_type="mixed")
    write("start_pump", 6, volume_ml=10, end_at=at(10))
    write("start_activity", 7, kind="contraction")
    write("start_activity", 8, kind="movements")

    def events():
        return store.execute("event_history", {"profile_id": pid})["events"]

    session = events()[0]
    write("add_movement", 9, session_id=session["id"])
    profile = {"profile_id": pid}
    data = dict(profile, from_at=at(1), until=at(9))

    def rows(data):
        result = store.execute("export_csv", data, "America/Toronto")
        return list(csv.DictReader(StringIO(result["csv"].lstrip("\ufeff"))))

    out = rows(data)
    assert len(out) == 10 and all(r["label"] == "'=1+1" for r in out)
    assert out[0]["note"].startswith("'") and out[0]["start_local"].endswith("-05:00")
    assert out[-1]["parent_id"] == session["id"]
    assert len(rows(dict(data, until=at(2)))) == 1
    assert not rows(dict(data, profile_id=other))
    with pytest.raises(StorageError):
        rows(dict(data, until=at(1)))
    target = store.path.with_name(store.execute("backup")["filename"])
    restored = restore(target, tmp_path / "isolated")
    with pytest.raises(FileExistsError):
        restore(target, store.path.parent)
    clone = ProfileStore(restored)
    clone.open()
    assert clone.execute("list_profiles") == store.execute("list_profiles")
    assert [(e["id"], e["revision"], e.get("end_utc")) for e in events()] == [
        (e["id"], e["revision"], e.get("end_utc"))
        for e in clone.execute("event_history", profile)["events"]
    ]
    for db in (store, clone):
        assert db.execute("dashboard", profile)["latest"]["sleep"]["end_utc"] is None
    with patch.object(module.activities, "datetime", wraps=module.activities.datetime) as clock:
        clock.now.return_value = module.activities.datetime.fromisoformat(at(120))
        assert clone.execute("event_history", profile) == store.execute("event_history", profile)
        for window in ("today", "24h", "7d", "14d", "30d"):
            stats = dict(profile, window=window)
            report = store.execute("event_stats", stats)
            assert report["counts"]["diaper"] == 1
            assert clone.execute("event_stats", stats) == report
    clone.close()
    with sqlite3.connect(target) as db:
        db.execute("PRAGMA user_version=999")
    with pytest.raises(StorageError):
        restore(target, tmp_path / "newer")
    target.write_bytes(b"corrupt")
    with pytest.raises(sqlite3.DatabaseError):
        restore(target, tmp_path / "broken")
    assert not (tmp_path / "broken").exists()


def test_backup_under_load(store):
    from storage_under_test.transfer import restore

    def operation(i):
        if i % 4:
            store.execute("create_profile", {"label": f"Test {i}"})
            return None
        return store.execute("backup")["filename"]

    with ThreadPoolExecutor(max_workers=4) as pool:
        copies = list(pool.map(operation, range(12)))
    for i, name in enumerate(filter(None, copies)):
        path = restore(store.path.with_name(name), store.path.parent / f"copy{i}")
        with sqlite3.connect(path) as db:
            assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert db.execute("SELECT COUNT(*) FROM profiles").fetchone()[0] <= 9
    assert len(store.execute("list_profiles")["profiles"]) == 9


@pytest.mark.parametrize("prefix", ["=", "+", "-", "@", "\ufeff=", "\u200b+", "  -", "＝"])
def test_csv_text(prefix):
    from storage_under_test.transfer import safe

    assert safe(prefix + "test").startswith("'")
    assert safe("\t=1\n@x") == "\\t=1\\n@x"


def test_private_files_and_damaged_copy(store, tmp_path):
    import os

    from storage_under_test.transfer import restore

    target = store.path.with_name(store.execute("backup")["filename"])
    if os.name == "posix":
        assert all(p.stat().st_mode & 0o077 == 0 for p in (store.path.parent, store.path, target))
    with sqlite3.connect(target) as db:
        db.execute("DROP INDEX journal_time")
    with pytest.raises(StorageError):
        restore(target, tmp_path / "bad-index")
    assert not (tmp_path / "bad-index").exists()


def test_offline_distribution(store, tmp_path):
    import io
    import subprocess
    import zipfile

    from build_release import FILES, build

    raw = build()
    assert raw == build()
    folder = tmp_path / "package"
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        assert sorted(FILES) == archive.namelist()
        assert {name for name in archive.namelist() if name.endswith(".md")} == {
            "docs/installation.md",
            "docs/acceptance.md",
        }
        for language in ("en", "fr"):
            assert f"custom_components/family_tracker/translations/{language}.json" in FILES
        assert all(n.endswith((".py", ".md", ".json", ".js", ".png")) for n in archive.namelist())
        archive.extractall(folder)
    store.execute("create_profile", {"label": "Demo"})
    source = store.path.with_name(store.execute("backup")["filename"])
    command = [
        sys.executable,
        "-I",
        "custom_components/family_tracker/restore.py",
        str(source),
        "restored",
    ]
    subprocess.run(command, cwd=folder, check=True, capture_output=True)
    assert subprocess.run(command, cwd=folder, capture_output=True).returncode == 1
    restored = ProfileStore(folder / "restored" / store.path.name)
    restored.open()
    assert restored.execute("list_profiles") == store.execute("list_profiles")
    restored.close()


def test_profile_lifecycle_and_purge(store):
    from base64 import b64decode

    def create(key):
        return store.execute("create_profile", dict(label="Démo", request_id=key))["profile"]["id"]

    pid, other = create("first"), create("second")

    def call(action, **args):
        return store.execute(action, dict(profile_id=pid, **args))

    store.execute(
        "add_diaper", dict(profile_id=other, contents="both", request_id="keep", at=at(0))
    )
    call(
        "add_session", kind="movements", at=at(0), end_at=at(60), movements=[at(10)], request_id="m"
    )
    call("start_nursing", at=at(0), end_at=at(60), side="left", request_id="n")
    call("add_blood_pressure", at=at(0), systolic=109, diastolic=75, request_id="bp")
    with pytest.raises(StorageError, match="profile_changed"):
        call("delete_profile", confirm_label="Démo")
    with pytest.raises(StorageError, match="profile_changed"):
        call("rename_profile", expected_label="ancien", label="autre")
    stamp = call("archive_profile")["profile"]["archived_at"]
    assert store.execute("list_profiles", {"counts": True})["profiles"][0]["count"] == 3
    assert len(store.execute("list_profiles", {"active_only": True})["profiles"]) == 1
    call("restore_profile", archived_at=stamp)
    assert len(call("event_history")["events"]) == 3
    current = call("archive_profile")["profile"]["archived_at"]
    with pytest.raises(StorageError, match="profile_changed"):
        call("delete_profile", archived_at=stamp, confirm_label="Démo")
    with pytest.raises(StorageError, match="invalid_label"):
        call("delete_profile", archived_at=current, confirm_label="démo")
    copy = b64decode(store.execute("backup", {"download": True})["content"])
    assert copy == next(store.path.parent.glob("*.bak")).read_bytes()
    with sqlite3.connect(store.path) as db:
        db.execute("""CREATE TRIGGER fail BEFORE DELETE ON profiles BEGIN
                      SELECT RAISE(ABORT,'failure'); END""")
        with pytest.raises(StorageError):
            call("delete_profile", archived_at=current, confirm_label="Démo")
        assert db.execute("SELECT count(*) FROM requests").fetchone()[0] == 6
        assert db.execute("SELECT count(*) FROM children").fetchone()[0] == 2
        db.execute("DROP TRIGGER fail")
    call("delete_profile", archived_at=current, confirm_label="Démo")
    store.close()
    store.open()
    assert [p["id"] for p in store.execute("list_profiles")["profiles"]] == [other]
    with sqlite3.connect(store.path) as db:
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
        for table in ("children", "movements", "sides", "sessions", "blood_pressure", "changes"):
            assert not db.execute(f"SELECT 1 FROM {table}").fetchall()
        assert db.execute("SELECT profile_id FROM journal").fetchall() == [(other,)]
        assert {r[0] for r in db.execute("SELECT id FROM requests")} == {
            "second",
            "keep",
        }


def test_time_only_entries(activity, store):
    activity("add_feeding", request_id="feed")
    activity("add_feeding", request_id="feed")
    activity("add_sleep_start", request_id="nap")
    store.close()
    store.open()
    dashboard = activity("dashboard")
    assert dashboard["last_feed"]["kind"] == "feeding"
    assert dashboard["last_24h"]["feed_count"] == 1
    assert dashboard["last_24h"]["bottle_ml"] == dashboard["last_24h"]["sleep_seconds"] == 0
    assert "sleep" not in dashboard["latest"]
    assert activity("event_history", kind="sleep_start")["events"][0]["kind"] == "sleep_start"
