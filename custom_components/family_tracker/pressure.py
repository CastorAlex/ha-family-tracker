"""Blood pressure records and aligned series. No clinical interpretation."""

import json
from uuid import uuid4

from .schema import StorageError


def validate(data):
    for field in ("systolic", "diastolic", "pulse"):
        if field == "pulse" and field not in data:
            continue
        value = data.get(field)
        if type(value) is not int or not 1 <= value <= 2**63 - 1:
            raise StorageError("invalid_reading")
    note = data.get("note", "")
    if not isinstance(note, str) or len(note) > 500 or "\x00" in note:
        raise StorageError("invalid_note")
    return note


def record(db, pid, at, data, key, command):
    """Write one reading and its replay response in the caller's transaction."""
    note = validate(data)
    reading = dict(
        id=str(uuid4()),
        profile_id=pid,
        at_utc=at,
        systolic=data["systolic"],
        diastolic=data["diastolic"],
        pulse=data.get("pulse"),
        note=note.strip() or None,
    )
    cursor = db.execute(
        "INSERT INTO blood_pressure(id,profile_id,at_utc,systolic,diastolic,pulse,note) "
        "VALUES(:id,:profile_id,:at_utc,:systolic,:diastolic,:pulse,:note) "
        "ON CONFLICT(profile_id,at_utc) DO NOTHING",
        reading,
    )
    if not cursor.rowcount:
        raise StorageError("duplicate_time")
    result = {"reading": reading}
    db.execute("INSERT INTO requests VALUES(?,?,?)", (key, command, json.dumps(result)))
    return result


def history(db, pid, limit, offset):
    """Return the recent page first, with graph points ordered oldest first."""
    rows = db.execute(
        "SELECT * FROM blood_pressure WHERE profile_id=? ORDER BY at_utc DESC LIMIT ? OFFSET ?",
        (pid, limit + 1, offset),
    ).fetchall()
    readings = [dict(row) for row in rows[:limit]]
    return {
        "readings": readings,
        "next_offset": offset + limit if len(rows) > limit else None,
        "series": {
            field: [{"at_utc": row["at_utc"], "value": row[field]} for row in reversed(readings)]
            for field in ("systolic", "diastolic")
        },
    }
