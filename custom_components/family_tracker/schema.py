"""Transactional schema changes and verified v1 snapshots."""

from contextlib import closing
import sqlite3
from uuid import uuid4

from .const import SCHEMA_VERSION


class StorageError(Exception):
    def __init__(self, code="storage_error"):
        super().__init__(code)
        self.code = code


PROFILES = (
    "CREATE TABLE profiles (id TEXT PRIMARY KEY NOT NULL, "
    "label TEXT NOT NULL CHECK(length(label) BETWEEN 1 AND 80), archived_at TEXT)"
)
DDL = (
    """CREATE TABLE sessions (
id TEXT PRIMARY KEY NOT NULL, profile_id TEXT NOT NULL REFERENCES profiles(id),
kind TEXT NOT NULL CHECK(kind IN ('contraction','movements')),
start_utc TEXT NOT NULL, end_utc TEXT CHECK(end_utc >= start_utc),
UNIQUE(profile_id,kind,start_utc))""",
    "CREATE UNIQUE INDEX one_open ON sessions(profile_id,kind) WHERE end_utc IS NULL",
    """CREATE TABLE movements (
seq INTEGER PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id),
at_utc TEXT NOT NULL, UNIQUE(session_id,at_utc))""",
    "CREATE TABLE requests (id TEXT PRIMARY KEY NOT NULL, command TEXT NOT NULL, "
    "result TEXT NOT NULL)",
)


def validate(db, version):
    expected = [PROFILES] if version == 1 else [PROFILES, *DDL]
    statements = [
        r[0]
        for r in db.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%'"
        )
    ]
    if (
        sorted(statements) != sorted(expected)
        or db.execute("PRAGMA quick_check").fetchone()[0] != "ok"
        or db.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise StorageError("invalid_database")


def snapshot(path, db):
    # BEGIN IMMEDIATE on db prevents other writers while the reader copies.
    target = path.with_name(f"{path.name}.v1-{uuid4().hex}.bak")
    target.touch(mode=0o600, exist_ok=False)
    with (
        closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source,
        closing(sqlite3.connect(target)) as backup,
    ):
        source.backup(backup)
    with (
        closing(sqlite3.connect(target.as_uri() + "?mode=ro", uri=True)) as backup,
        closing(sqlite3.connect(":memory:")) as restored,
    ):
        backup.backup(restored)
        validate(restored, 1)
        query = "SELECT rowid,* FROM profiles ORDER BY rowid"
        if restored.execute("PRAGMA user_version").fetchone()[0] != 1 or list(
            restored.execute(query)
        ) != [tuple(r) for r in db.execute(query)]:
            raise StorageError("invalid_database")


def initialize(path, db, exists):
    db.execute("BEGIN IMMEDIATE")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if exists:
        if version not in (1, SCHEMA_VERSION):
            raise StorageError("unsupported_schema")
        validate(db, version)
        if version == SCHEMA_VERSION:
            return
        snapshot(path.resolve(), db)
    else:
        db.execute(PROFILES)
    for statement in DDL:
        db.execute(statement)
    db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    validate(db, SCHEMA_VERSION)
