"""Synchronous SQLite repository, called only in HA executor jobs.

Every operation owns and closes its connection. The lock serializes complete
transactions and close, even if an awaiting coroutine is cancelled.
"""

from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
import sqlite3
from threading import Lock
from uuid import uuid4

from .const import SCHEMA_VERSION


class StorageError(Exception):
    """A safe, translatable error code without user data or database paths."""

    def __init__(self, code="storage_error"):
        super().__init__(code)
        self.code = code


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

    def open(self):
        """Initialize once or validate, never migrate or replace an existing DB."""
        with self._lock:
            if not self._closed:
                return
            try:
                self.path.parent.mkdir(parents=True, exist_ok=True)
                exists = self.path.exists()
                if exists and self.path.stat().st_size == 0:
                    raise StorageError("invalid_database")
                with closing(self._connect(existing=exists)) as db:
                    version = db.execute("PRAGMA user_version").fetchone()[0]
                    if exists:
                        if version != SCHEMA_VERSION:
                            raise StorageError("unsupported_schema")
                        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                            raise StorageError("invalid_database")
                        columns = db.execute("PRAGMA table_info(profiles)").fetchall()
                        if [row[1] for row in columns] != ["id", "label", "archived_at"]:
                            raise StorageError("invalid_database")
                    else:
                        with db:
                            db.execute("BEGIN IMMEDIATE")
                            db.execute(
                                "CREATE TABLE profiles (id TEXT PRIMARY KEY NOT NULL, "
                                "label TEXT NOT NULL CHECK(length(label) BETWEEN 1 AND 80), "
                                "archived_at TEXT)"
                            )
                            db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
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

    def execute(self, action, data=None):
        """Execute a whitelisted operation; return only after durable commit."""
        data = data or {}
        with self._lock:
            if self._closed:
                raise StorageError("not_loaded")
            try:
                # mode=rw ensures a removed database is never silently recreated.
                with closing(self._connect(existing=True)) as db, db:
                    db.execute("BEGIN IMMEDIATE" if action != "list_profiles" else "BEGIN")
                    if action == "list_profiles":
                        return {
                            "profiles": [
                                dict(row)
                                for row in db.execute(
                                    "SELECT id, label, archived_at FROM profiles ORDER BY rowid"
                                )
                            ]
                        }
                    if action == "create_profile":
                        profile_id = str(uuid4())
                        db.execute(
                            "INSERT INTO profiles VALUES (?, ?, NULL)",
                            (profile_id, self._label(data.get("label"))),
                        )
                    elif action in ("rename_profile", "archive_profile"):
                        profile_id = data.get("profile_id")
                        row = db.execute(
                            "SELECT * FROM profiles WHERE id = ?", (profile_id,)
                        ).fetchone()
                        if row is None:
                            raise StorageError("profile_not_found")
                        if action == "rename_profile":
                            if row["archived_at"] is not None:
                                raise StorageError("profile_archived")
                            db.execute(
                                "UPDATE profiles SET label = ? WHERE id = ?",
                                (self._label(data.get("label")), profile_id),
                            )
                        elif row["archived_at"] is None:
                            db.execute(
                                "UPDATE profiles SET archived_at = ? WHERE id = ?",
                                (datetime.now(UTC).isoformat(), profile_id),
                            )
                    else:
                        raise StorageError("invalid_action")
                    return {
                        "profile": dict(
                            db.execute(
                                "SELECT * FROM profiles WHERE id = ?", (profile_id,)
                            ).fetchone()
                        )
                    }
            except (OSError, sqlite3.Error):
                raise StorageError() from None
