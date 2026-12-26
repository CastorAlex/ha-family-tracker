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


@pytest.mark.parametrize("version", [0, 2, 999])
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


def test_translation_keys_and_versions():
    en = json.loads((PACKAGE / "translations/en.json").read_text(encoding="utf-8"))
    fr = json.loads((PACKAGE / "translations/fr.json").read_text(encoding="utf-8"))
    assert en == json.loads((PACKAGE / "strings.json").read_text(encoding="utf-8"))
    assert en["services"].keys() == fr["services"].keys()
    assert en["exceptions"].keys() == fr["exceptions"].keys()
    assert json.loads((PACKAGE / "manifest.json").read_text())["version"] == "0.1.0"
    for language in (en, fr):
        assert language["config"]["step"]["user"]["description"]
        for service in language["services"].values():
            assert service["name"] and service["description"]
