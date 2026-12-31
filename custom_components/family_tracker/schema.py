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


# A stable insertion sequence bounds paginated reads. Triggers also cover
# existing 0.1-0.5 write paths, including undo and closing open sessions.
JOURNAL_DDL = [
    """CREATE TABLE journal (
seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL,
profile_id TEXT NOT NULL REFERENCES profiles(id), kind TEXT NOT NULL,
at_utc TEXT NOT NULL, end_utc TEXT, revision INTEGER NOT NULL)""",
    "CREATE INDEX journal_time ON journal(profile_id,at_utc DESC,id DESC)",
    """CREATE TABLE children (
id TEXT PRIMARY KEY NOT NULL, parent TEXT NOT NULL REFERENCES journal(id) ON DELETE CASCADE,
at_utc TEXT NOT NULL, UNIQUE(parent,at_utc))""",
    "CREATE TABLE changes (profile_id TEXT PRIMARY KEY, generation INTEGER NOT NULL)",
]
SOURCES = {
    "sessions": ("kind", "start_utc", "end_utc", "1"),
    "care": ("kind", "start_utc", "end_utc", "revision"),
    "blood_pressure": ("'blood_pressure'", "at_utc", "at_utc", "1"),
}
CHILDREN = {"movements": "at_utc", "sides": "start_utc"}
for table, (kind, start, end, revision) in SOURCES.items():
    k = "NEW.kind" if kind == "kind" else kind
    rev = "NEW.revision" if table == "care" else "1"
    JOURNAL_DDL.extend(
        [
            f"""CREATE TRIGGER ins_{table} AFTER INSERT ON {table} BEGIN
INSERT INTO journal(id,profile_id,kind,at_utc,end_utc,revision)
VALUES(NEW.id,NEW.profile_id,{k},NEW.{start},NEW.{end},{rev}); END""",
            f"""CREATE TRIGGER upd_{table} AFTER UPDATE ON {table} BEGIN
UPDATE journal SET at_utc=NEW.{start}, end_utc=NEW.{end},revision=revision+1
WHERE id=NEW.id; END""",
            f"""CREATE TRIGGER del_{table} AFTER DELETE ON {table} BEGIN
DELETE FROM journal WHERE id=OLD.id; END""",
        ]
    )
for table, column in CHILDREN.items():
    bump = "UPDATE journal SET revision=revision+1 WHERE id=" if table == "movements" else ""
    for op, sql in {
        "INSERT": "INSERT INTO children VALUES(lower(hex(randomblob(16))),"
        f"NEW.session_id,NEW.{column})",
        "DELETE": f"DELETE FROM children WHERE parent=OLD.session_id AND at_utc=OLD.{column}",
        "UPDATE": f"UPDATE children SET at_utc=NEW.{column} WHERE parent=OLD.session_id "
        f"AND at_utc=OLD.{column}",
    }.items():
        ref = "OLD" if op == "DELETE" else "NEW"
        extra = f"{bump}{ref}.session_id;" if bump else ""
        JOURNAL_DDL.append(
            f"CREATE TRIGGER {op}_{table} AFTER {op} ON {table} BEGIN {sql}; {extra} END"
        )
for op in ("UPDATE", "DELETE"):
    JOURNAL_DDL.append(f"""CREATE TRIGGER invalidate_{op} AFTER {op} ON journal BEGIN
INSERT INTO changes VALUES(OLD.profile_id,1)
ON CONFLICT(profile_id) DO UPDATE SET generation=generation+1; END""")


def validate(db, version):
    expected = [PROFILES] if version == 1 else [PROFILES, *DDL]
    if version >= 3:
        expected.extend(PRESSURE_DDL)
    if version >= 4:
        expected.extend(CARE_DDL)
    if version >= 5:
        expected.append(CARE_INDEX)
    if version >= 6:
        expected.extend(JOURNAL_DDL)
    statements = [
        r[0]
        for r in db.execute(
            "SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%'"
        )
    ]
    if (
        sorted(statements) != sorted(expected)
        or db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
        or db.execute("PRAGMA foreign_key_check").fetchone()
    ):
        raise StorageError("invalid_database")


def snapshot(path, db, version):
    # BEGIN IMMEDIATE on db prevents other writers while the reader copies.
    final = path.with_name(f"{path.name}.v{version}-{uuid4().hex}.bak")
    target = final.with_suffix(".pending")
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
        if version >= 6:
            tables.extend(["journal", "children", "changes", "sqlite_sequence"])
        for table in tables:
            query = f"SELECT rowid,* FROM {table} ORDER BY rowid"
            source_rows = map(tuple, db.execute(query))
            if any(a != b for a, b in zip_longest(source_rows, restored.execute(query))):
                raise StorageError("invalid_database")

    target.rename(final)
    return final


def initialize(path, db, exists):
    db.execute("BEGIN IMMEDIATE")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if exists:
        if version not in (1, 2, 3, 4, 5, SCHEMA_VERSION):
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
    if version < 5:
        db.execute(CARE_INDEX)
    for statement in JOURNAL_DDL:
        db.execute(statement)
    for table, (kind, start, end, revision) in SOURCES.items():
        db.execute(
            "INSERT INTO journal(id,profile_id,kind,at_utc,end_utc,revision) "
            f"SELECT id,profile_id,{kind},{start},{end},{revision} FROM {table}"
        )
    for table, column in CHILDREN.items():
        db.execute(
            "INSERT INTO children SELECT lower(hex(randomblob(16))),session_id,"
            f"{column} FROM {table}"
        )
    db.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
    validate(db, SCHEMA_VERSION)
