"""Private transfers. Exports contain current journal records, never the replay cache."""

from contextlib import closing
import csv
from datetime import UTC, datetime
from io import StringIO
from itertools import zip_longest
import sqlite3
import unicodedata
from zoneinfo import ZoneInfo

from .const import DATABASE_NAME, SCHEMA_VERSION
from .journal import bound, describe
from .schema import StorageError, validate


def restore(source, directory):
    """Offline only. Refuse even an empty existing destination directory."""
    if source.is_symlink() or not source.is_file():
        raise StorageError("invalid_database")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as src:
        src.execute("BEGIN")
        if src.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            raise StorageError("unsupported_schema")
        validate(src, SCHEMA_VERSION)
        directory.mkdir(mode=0o700, exist_ok=False)
        target = directory / DATABASE_NAME
        target.touch(mode=0o600, exist_ok=False)
        with closing(sqlite3.connect(target)) as dest:
            src.backup(dest)
            validate(dest, SCHEMA_VERSION)
            if dest.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
                raise StorageError("invalid_database")
            for (table,) in src.execute("SELECT name FROM sqlite_master WHERE type='table'"):
                query = f'SELECT rowid,* FROM "{table}" ORDER BY rowid'
                if any(a != b for a, b in zip_longest(src.execute(query), dest.execute(query))):
                    raise StorageError("invalid_database")
        target.with_suffix(".initialized").touch(mode=0o600, exist_ok=False)
        return target


def safe(value):
    if not isinstance(value, str):
        return value
    # Never allow user text to become a spreadsheet expression or a second row.
    value = value.replace("\r", "\\r").replace("\n", "\\n").replace("\t", "\\t").replace("\x00", "")
    probe = unicodedata.normalize("NFKC", value)
    first = next(
        (c for c in probe if not c.isspace() and not unicodedata.category(c).startswith("C")), ""
    )
    return "'" + value if first and first in "=+-@" else value


def export_csv(db, data, zone):
    pid = data["profile_id"]
    profile = db.execute("SELECT label,archived_at FROM profiles WHERE id=?", (pid,)).fetchone()
    if not profile:
        raise StorageError("profile_not_found")
    lo, hi = bound(data["from_at"]), bound(data["until"])
    if lo >= hi:
        raise StorageError("invalid_time")
    tz = ZoneInfo(zone)
    now = datetime.now(UTC)
    stream = StringIO(newline="")
    writer = csv.writer(stream, quoting=csv.QUOTE_ALL)
    fields = (
        "interval_seconds",
        "average_seconds",
        "sample_size",
        "duration_seconds",
        "volume_ml",
        "milk_type",
        "contents",
        "side",
        "last_side",
        "left_seconds",
        "right_seconds",
        "systolic",
        "diastolic",
        "pulse",
        "note",
    )
    writer.writerow(
        [
            "profile_id",
            "label",
            "archived_utc",
            "id",
            "parent_id",
            "kind",
            "revision",
            "start_utc",
            "start_local",
            "end_utc",
            "end_local",
            "timezone",
            "as_of_utc",
            *fields[:-4],
            "systolic_mmHg",
            "diastolic_mmHg",
            "pulse_bpm",
            "note",
        ]
    )

    def local(v):
        return datetime.fromisoformat(v).astimezone(tz).isoformat() if v else ""

    def emit(row, kind, parent="", revision=None):
        start = row.get("at_utc") or row["start_utc"]
        end = row.get("end_utc")
        writer.writerow(
            map(
                safe,
                [
                    pid,
                    *profile,
                    row["id"],
                    parent,
                    kind,
                    revision,
                    start,
                    local(start),
                    end,
                    local(end),
                    zone,
                    now.isoformat(),
                    *(row.get(k) for k in fields),
                ],
            )
        )

    for entry in db.execute(
        "SELECT * FROM journal WHERE profile_id=? AND at_utc>=? AND at_utc<? ORDER BY at_utc,id",
        (pid, lo, hi),
    ):
        event = describe(db, entry, now)
        emit(event, event["kind"], revision=event["revision"])
        for key, kind in (("segments", "segment"), ("movements", "movement")):
            for child in event.get(key, []):
                if kind == "segment":
                    end = datetime.fromisoformat(child["end_utc"]) if child["end_utc"] else now
                    child["duration_seconds"] = (
                        end - datetime.fromisoformat(child["start_utc"])
                    ).total_seconds()
                emit(child, kind, event["id"], event["revision"])
    return {"csv": "\ufeff" + stream.getvalue()}
