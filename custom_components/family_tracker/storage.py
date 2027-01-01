"""Synchronous SQLite repository, called only in HA executor jobs.

Every operation owns and closes its connection. The lock serializes complete
transactions and close, even if an awaiting coroutine is cancelled.
"""

from base64 import b64encode
from contextlib import closing
from datetime import UTC, datetime
import json
from pathlib import Path
import sqlite3
from threading import Lock
from uuid import uuid4

from . import activities
from .const import ACTIVITIES, SCHEMA_VERSION
from .schema import StorageError as StorageError
from .schema import initialize, snapshot, validate
from .transfer import export_csv


def _delete_profile(db, pid):
    # Creation requests identify their owner in the response. Other commands
    # store it in the second element of the serialized command.
    db.execute(
        """DELETE FROM requests WHERE json_extract(command,'$[1].profile_id')=?1
        OR json_extract(result,'$.profile.id')=?1""",
        (pid,),
    )
    # Source triggers remove journal entries and cascade to children.
    for statement in (
        "DELETE FROM movements WHERE session_id IN (SELECT id FROM sessions WHERE profile_id=?)",
        "DELETE FROM sides WHERE session_id IN (SELECT id FROM care WHERE profile_id=?)",
        "DELETE FROM sessions WHERE profile_id=?",
        "DELETE FROM care WHERE profile_id=?",
        "DELETE FROM blood_pressure WHERE profile_id=?",
        "DELETE FROM changes WHERE profile_id=?",
        "DELETE FROM profiles WHERE id=?",
    ):
        db.execute(statement, (pid,))


class ProfileStore:
    """Persist profiles in a database separate from Recorder."""

    def __init__(self, path: Path):
        self.path = path
        self._lock = Lock()
        self._closed = True

    def _connect(self, *, existing=False):
        target = f"{self.path.resolve().as_uri()}?mode=rw" if existing else self.path
        connection = sqlite3.connect(target, uri=existing, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def open(self, initialized=False):
        """Initialize once or validate, never migrate or replace an existing DB."""
        with self._lock:
            if not self._closed:
                return
            try:
                if self.path.parent.is_symlink() or self.path.is_symlink():
                    raise StorageError("invalid_database")
                self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                if self.path.parent.name == "family_tracker":
                    self.path.parent.chmod(0o700)
                marker = self.path.with_suffix(".initialized")
                if not self.path.exists() and (
                    initialized
                    or marker.exists()
                    or any(self.path.parent.glob(self.path.name + ".v*-*"))
                ):
                    raise StorageError("invalid_database")
                try:
                    self.path.touch(exist_ok=False, mode=0o600)
                    exists = False
                except FileExistsError:
                    exists = True
                    if not self.path.stat().st_size or self.path.stat().st_nlink != 1:
                        raise StorageError("invalid_database")
                self.path.chmod(0o600)
                with closing(self._connect(existing=True)) as db, db:
                    db.execute("PRAGMA foreign_keys=ON")
                    initialize(self.path, db, exists)
                if not marker.exists():
                    marker.touch(mode=0o600)
                self._closed = False
            except (OSError, sqlite3.Error):
                raise StorageError() from None

    def close(self):
        """Wait for current work and reject any queued or subsequent operation."""
        with self._lock:
            self._closed = True

    @staticmethod
    def _label(label):
        if not isinstance(label, str) or not 1 <= len(label.strip()) <= 80:
            raise StorageError("invalid_label")
        return label.strip()

    def execute(self, action, data=None, zone="UTC"):
        """Execute a whitelisted operation; return only after durable commit."""
        data = data or {}
        with self._lock:
            if self._closed:
                raise StorageError("not_loaded")
            try:
                # mode=rw ensures a removed database is never silently recreated.
                with closing(self._connect(existing=True)) as db, db:
                    db.execute("PRAGMA foreign_keys=ON")
                    db.execute(
                        "BEGIN"
                        if action
                        in (
                            "export_csv",
                            "dashboard",
                            "event_history",
                            "event_stats",
                            "list_profiles",
                            "get_history",
                            "care_history",
                            "care_summary",
                        )
                        else "BEGIN IMMEDIATE"
                    )
                    if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
                        raise StorageError("unsupported_schema")
                    if action == "backup":
                        validate(db, SCHEMA_VERSION)
                        target = snapshot(self.path.resolve(), db, SCHEMA_VERSION)
                        if data.get("download"):
                            return {"content": b64encode(target.read_bytes()).decode("ascii")}
                        return {"filename": target.name, "schema": SCHEMA_VERSION}
                    if action == "export_csv":
                        return export_csv(db, data, zone)
                    if action in ACTIVITIES:
                        return activities.execute(db, action, data, zone)
                    if action == "list_profiles":
                        query = "SELECT id, label, archived_at FROM profiles ORDER BY rowid"
                        profiles = [
                            dict(row)
                            for row in db.execute(query)
                            if not data.get("active_only") or not row["archived_at"]
                        ]
                        if data.get("counts"):
                            for item in profiles:
                                if item["archived_at"]:
                                    item["count"] = db.execute(
                                        "SELECT count(*) FROM journal WHERE profile_id=?",
                                        (item["id"],),
                                    ).fetchone()[0]
                        return {"profiles": profiles}
                    if action == "create_profile":
                        if "request_id" in data:
                            key = data["request_id"]
                            if (
                                not isinstance(key, str)
                                or not 1 <= len(key) <= 100
                                or key.strip() != key
                            ):
                                raise StorageError("invalid_request")
                            command = json.dumps([action, data], sort_keys=True)
                            saved = db.execute(
                                "SELECT command,result FROM requests WHERE id=?", (key,)
                            ).fetchone()
                            if saved:
                                if saved[0] != command:
                                    raise StorageError("request_conflict")
                                return json.loads(saved[1])
                        profile_id = str(uuid4())
                        db.execute(
                            "INSERT INTO profiles VALUES (?, ?, NULL)",
                            (profile_id, self._label(data.get("label"))),
                        )
                    elif action in (
                        "rename_profile",
                        "archive_profile",
                        "restore_profile",
                        "delete_profile",
                    ):
                        profile_id = data.get("profile_id")
                        row = db.execute(
                            "SELECT * FROM profiles WHERE id = ?", (profile_id,)
                        ).fetchone()
                        if row is None:
                            raise StorageError("profile_not_found")
                        if data.get("expected_label", row["label"]) != row["label"]:
                            raise StorageError("profile_changed")
                        if action in ("restore_profile", "delete_profile"):
                            if (
                                not row["archived_at"]
                                or data.get("archived_at") != row["archived_at"]
                            ):
                                raise StorageError("profile_changed")
                            if action == "delete_profile":
                                if data.get("confirm_label") != row["label"]:
                                    raise StorageError("invalid_label")
                                _delete_profile(db, profile_id)
                                return {"deleted": True}
                            db.execute(
                                "UPDATE profiles SET archived_at=NULL WHERE id=?", (profile_id,)
                            )
                        elif action == "rename_profile":
                            if row["archived_at"] is not None:
                                raise StorageError("profile_archived")
                            db.execute(
                                "UPDATE profiles SET label = ? WHERE id = ?",
                                (self._label(data.get("label")), profile_id),
                            )
                        elif row["archived_at"] is None:
                            if db.execute(
                                "SELECT 1 FROM sessions WHERE profile_id=?1 AND end_utc IS NULL "
                                "UNION SELECT 1 FROM care WHERE profile_id=?1 AND end_utc IS NULL",
                                (profile_id,),
                            ).fetchone():
                                raise StorageError("already_open")
                            db.execute(
                                "UPDATE profiles SET archived_at = ? WHERE id = ?",
                                (datetime.now(UTC).isoformat(), profile_id),
                            )
                    else:
                        raise StorageError("invalid_action")
                    result = {
                        "profile": dict(
                            db.execute(
                                "SELECT * FROM profiles WHERE id = ?", (profile_id,)
                            ).fetchone()
                        )
                    }
                    if action == "create_profile" and "request_id" in data:
                        db.execute(
                            "INSERT INTO requests VALUES(?,?,?)", (key, command, json.dumps(result))
                        )
                    return result
            except (OSError, sqlite3.Error):
                raise StorageError() from None
