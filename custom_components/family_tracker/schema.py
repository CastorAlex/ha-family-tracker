"""Transactional schema changes and verified snapshots."""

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


PRESSURE_DDL = (
    """CREATE TABLE blood_pressure (
    id TEXT PRIMARY KEY NOT NULL, profile_id TEXT NOT NULL REFERENCES profiles(id),
    at_utc TEXT NOT NULL, systolic INTEGER NOT NULL CHECK(systolic>0),
    diastolic INTEGER NOT NULL CHECK(diastolic>0), pulse INTEGER CHECK(pulse>0),
    note TEXT, UNIQUE(profile_id,at_utc))""",
)


CARE_DDL = (
    """CREATE TABLE care (
id TEXT PRIMARY KEY NOT NULL, profile_id TEXT NOT NULL REFERENCES profiles(id),
kind TEXT NOT NULL, start_utc TEXT NOT NULL, end_utc TEXT CHECK(end_utc>=start_utc),
revision INTEGER NOT NULL, detail TEXT, volume_ml INTEGER, UNIQUE(profile_id,kind,start_utc))""",
    "CREATE UNIQUE INDEX care_open ON care(profile_id,kind) WHERE end_utc IS NULL",
    """CREATE TABLE sides (
session_id TEXT NOT NULL REFERENCES care(id), start_utc TEXT NOT NULL,
side TEXT NOT NULL CHECK(side IN ('left','right')), PRIMARY KEY(session_id,start_utc))""",
)


CARE_INDEX = "CREATE INDEX care_history ON care(profile_id,start_utc DESC,id)"


def validate(db, version):
    expected = [PROFILES] if version == 1 else [PROFILES, *DDL]
    if version >= 3:
        expected.extend(PRESSURE_DDL)
    if version >= 4:
        expected.extend(CARE_DDL)
    if version >= 5:
        expected.append(CARE_INDEX)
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


def snapshot(path, db, version):
    # BEGIN IMMEDIATE on db prevents other writers while the reader copies.
    target = path.with_name(f"{path.name}.v{version}-{uuid4().hex}.bak")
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
        validate(restored, version)
        if restored.execute("PRAGMA user_version").fetchone()[0] != version:
            raise StorageError("invalid_database")
        from itertools import zip_longest

        tables = ["profiles"] if version == 1 else ["profiles", "sessions", "movements", "requests"]
        if version >= 3:
            tables.append("blood_pressure")
        if version >= 4:
            tables.extend(["care", "sides"])
        for table in tables:
            query = f"SELECT rowid,* FROM {table} ORDER BY rowid"
            source_rows = map(tuple, db.execute(query))
            if any(a != b for a, b in zip_longest(source_rows, restored.execute(query))):
                raise StorageError("invalid_database")


def initialize(path, db, exists):
    db.execute("BEGIN IMMEDIATE")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if exists:
        if version not in (1, 2, 3, 4, SCHEMA_VERSION):
            raise StorageError("unsupported_schema")
        validate(db, version)
        if version == SCHEMA_VERSION:
            return
        snapshot(path.resolve(), db, version)
    else:
        db.execute(PROFILES)
    if version < 2:
        for statement in DDL:
            db.execute(statement)
    if version < 3:
        for statement in PRESSURE_DDL:
            db.execute(statement)
    if version < 4:
        for statement in CARE_DDL:
            db.execute(statement)
    db.execute(CARE_INDEX)
    db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    validate(db, SCHEMA_VERSION)
