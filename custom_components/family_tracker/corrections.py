"""Validate and apply one command inside the repository's write transaction."""

import sqlite3
from uuid import uuid4

from . import care, journal, pressure
from .schema import StorageError


def timestamp(value, now):
    if not isinstance(value, str):
        raise StorageError("invalid_time")
    return care.stamp(care.instant(value, now))


def check_interval(db, pid, kind, uid, start, end):
    if end is not None and end <= start:
        raise StorageError("invalid_time")
    if db.execute(
        "SELECT 1 FROM journal WHERE profile_id=? AND kind=? AND id<>? "
        "AND (at_utc=? OR (at_utc<? AND (end_utc IS NULL OR end_utc>?)))",
        (pid, kind, uid, start, end or "Z", start),
    ).fetchone():
        raise StorageError("overlap")


def check_fields(values, allowed):
    if not isinstance(values, dict) or not values or not values.keys() <= allowed:
        raise StorageError("invalid_changes")


def add_session(db, pid, data, now):
    kind = data.get("kind")
    if kind not in ("movements", "contraction"):
        raise StorageError("invalid_kind")
    start = timestamp(data.get("at"), now)
    end = timestamp(data.get("end_at"), now)
    uid = str(uuid4())
    check_interval(db, pid, kind, uid, start, end)
    db.execute("INSERT INTO sessions VALUES(?,?,?,?,?)", (uid, pid, kind, start, end))
    moves = data.get("movements", [])
    if not isinstance(moves, list) or (kind != "movements" and "movements" in data):
        raise StorageError("invalid_changes")
    previous = None
    for value in moves:
        at = timestamp(value, now)
        if not start <= at <= end or (previous and at <= previous):
            raise StorageError("invalid_time")
        db.execute("INSERT INTO movements(session_id,at_utc) VALUES(?,?)", (uid, at))
        previous = at
    return uid


def child_change(db, row, data, delete, now):
    uid = row["id"]
    cid = data["child_id"]
    child = db.execute("SELECT at_utc FROM children WHERE id=? AND parent=?", (cid, uid)).fetchone()
    if not child:
        raise StorageError("event_missing")
    old = child[0]
    nursing = row["kind"] == "nursing"
    table, column = ("sides", "start_utc") if nursing else ("movements", "at_utc")
    if delete:
        if nursing and old == row["at_utc"]:
            following = db.execute(
                "SELECT MIN(start_utc) FROM sides WHERE session_id=? AND start_utc>?", (uid, old)
            ).fetchone()[0]
            if following is None:
                raise StorageError("first_segment")
            db.execute(
                "UPDATE care SET start_utc=?,revision=revision+1 WHERE id=?", (following, uid)
            )
            db.execute("DELETE FROM sides WHERE session_id=? AND start_utc=?", (uid, old))
            return
        db.execute(f"DELETE FROM {table} WHERE session_id=? AND {column}=?", (uid, old))
        if nursing:
            # A removed segment may join two adjacent runs on the same breast.
            previous = None
            for side, at in db.execute(
                "SELECT side,start_utc FROM sides WHERE session_id=? ORDER BY start_utc", (uid,)
            ).fetchall():
                if side == previous:
                    db.execute("DELETE FROM sides WHERE session_id=? AND start_utc=?", (uid, at))
                previous = side
    else:
        patch = data.get("changes")
        check_fields(patch, {"at", "side"} if nursing else {"at"})
        at = timestamp(patch.get("at", old), now)
        if nursing:
            if old == row["at_utc"] and at != old:
                raise StorageError("first_segment")
            if "side" in patch and patch["side"] not in ("left", "right"):
                raise StorageError("invalid_side")
            db.execute(
                "UPDATE sides SET start_utc=?,side=COALESCE(?,side) "
                "WHERE session_id=? AND start_utc=?",
                (at, patch.get("side"), uid, old),
            )
        else:
            db.execute(
                "UPDATE movements SET at_utc=? WHERE session_id=? AND at_utc=?", (at, uid, old)
            )
    if nursing:
        db.execute("UPDATE care SET revision=revision+1 WHERE id=?", (uid,))


def validate_children(db, uid, kind, start, end):
    if kind == "nursing":
        previous = None
        for side, at in db.execute(
            "SELECT side,start_utc FROM sides WHERE session_id=? ORDER BY start_utc", (uid,)
        ):
            if previous is None and at != start:
                raise StorageError("invalid_time")
            if side == previous:
                raise StorageError("invalid_side")
            if end and at >= end:
                raise StorageError("invalid_time")
            previous = side
        if previous is None:
            raise StorageError("invalid_side")
    if (
        kind == "movements"
        and db.execute(
            "SELECT 1 FROM movements WHERE session_id=? AND (at_utc<? OR at_utc>?)",
            (uid, start, end or "Z"),
        ).fetchone()
    ):
        raise StorageError("invalid_time")


def update(db, row, patch, now):
    kind, uid = row["kind"], row["id"]
    allowed = {"at"}
    if kind not in journal.POINTS:
        allowed.add("end_at")
    allowed.update(
        {
            "blood_pressure": {"systolic", "diastolic", "pulse", "note"},
            "bottle": {"milk_type", "volume_ml"},
            "pump": {"volume_ml"},
            "diaper": {"contents"},
            "movements": {"add_at"},
            "nursing": {"add_at", "side", "flip_sides"},
        }.get(kind, set())
    )
    check_fields(patch, allowed)
    start = timestamp(patch.get("at", row["at_utc"]), now)
    end = row["end_utc"]
    if kind in journal.POINTS:
        end = start
    else:
        if "end_at" in patch:
            end = timestamp(patch["end_at"], now) if patch["end_at"] is not None else None
        check_interval(db, row["profile_id"], kind, uid, start, end)
    if kind == "blood_pressure":
        item = dict(db.execute("SELECT * FROM blood_pressure WHERE id=?", (uid,)).fetchone())
        item.update(patch)
        for key in ("pulse", "note"):
            if item[key] is None:
                item.pop(key)
        note = pressure.validate(item)
        db.execute(
            "UPDATE blood_pressure SET at_utc=?,systolic=?,diastolic=?,pulse=?,note=? WHERE id=?",
            (
                start,
                item["systolic"],
                item["diastolic"],
                item.get("pulse"),
                note.strip() or None,
                uid,
            ),
        )
    elif kind in ("contraction", "movements"):
        db.execute("UPDATE sessions SET start_utc=?,end_utc=? WHERE id=?", (start, end, uid))
        if "add_at" in patch:
            db.execute(
                "INSERT INTO movements(session_id,at_utc) VALUES(?,?)",
                (uid, timestamp(patch["add_at"], now)),
            )
    else:
        detail, volume = db.execute(
            "SELECT detail,volume_ml FROM care WHERE id=?", (uid,)
        ).fetchone()
        if kind == "nursing":
            if "flip_sides" in patch:
                if patch["flip_sides"] is not True or "add_at" in patch or "side" in patch:
                    raise StorageError("invalid_changes")
                db.execute(
                    "UPDATE sides SET side=CASE side WHEN 'left' THEN 'right' "
                    "ELSE 'left' END WHERE session_id=?",
                    (uid,),
                )
            if start != row["at_utc"]:
                db.execute(
                    "UPDATE sides SET start_utc=? WHERE session_id=? AND start_utc=?",
                    (start, uid, row["at_utc"]),
                )
            if "add_at" in patch:
                if patch.get("side") not in ("left", "right"):
                    raise StorageError("invalid_side")
                db.execute(
                    "INSERT INTO sides VALUES(?,?,?)",
                    (uid, timestamp(patch["add_at"], now), patch["side"]),
                )
            elif "side" in patch:
                if patch["side"] not in ("left", "right"):
                    raise StorageError("invalid_side")
                db.execute(
                    "UPDATE sides SET side=? WHERE session_id=? AND start_utc=?",
                    (patch["side"], uid, start),
                )
        if kind == "bottle":
            detail = patch.get("milk_type", detail)
            if detail not in ("breast", "formula", "mixed"):
                raise StorageError("invalid_milk")
        if kind == "diaper":
            detail = patch.get("contents", detail)
            if detail not in ("urine", "stool", "both"):
                raise StorageError("invalid_contents")
        if kind in ("pump", "bottle"):
            volume = patch.get("volume_ml", volume)
            if end is None:
                if volume is not None:
                    raise StorageError("invalid_volume")
            elif type(volume) is not int or not 1 <= volume <= 2147483647:
                raise StorageError("invalid_volume")
        db.execute(
            "UPDATE care SET start_utc=?,end_utc=?,detail=?,volume_ml=?,revision=revision+1 "
            "WHERE id=?",
            (start, end, detail, volume, uid),
        )


def apply(db, action, pid, data, now):
    if action == "add_session":
        uid = add_session(db, pid, data, now)
    else:
        uid = data.get("event_id")
        row = journal.lookup(db, pid, uid)
        if type(data.get("revision")) is not int or row["revision"] != data["revision"]:
            raise StorageError("stale_revision")
        delete = action == "delete_event"
        if delete and data.get("confirm") is not True:
            raise StorageError("confirm_delete")
        kind = row["kind"]
        if "child_id" in data:
            child_change(db, row, data, delete, now)
        elif delete:
            if kind == "movements":
                db.execute("DELETE FROM movements WHERE session_id=?", (uid,))
            if kind == "nursing":
                db.execute("DELETE FROM sides WHERE session_id=?", (uid,))
            table = (
                "care"
                if kind in care.KINDS
                else ("blood_pressure" if kind == "blood_pressure" else "sessions")
            )
            db.execute(f"DELETE FROM {table} WHERE id=?", (uid,))
            return {"deleted_id": uid}
        else:
            update(db, row, data.get("changes"), now)
    entry = journal.lookup(db, pid, uid)
    validate_children(db, uid, entry["kind"], entry["at_utc"], entry["end_utc"])
    result = {"event": journal.describe(db, entry, now)}
    if action == "delete_event":
        result["deleted_id"] = data["child_id"]
    return result


def execute(db, action, pid, data, now):
    try:
        return apply(db, action, pid, data, now)
    except sqlite3.IntegrityError:
        raise StorageError("duplicate_time") from None
