"""Activity commands executed within a single repository transaction."""

from datetime import UTC, datetime
import json
from uuid import uuid4

from . import care, corrections, journal, pressure
from .schema import StorageError


def seconds(end, start):
    return (end - datetime.fromisoformat(start)).total_seconds()


def describe(db, row, now):
    item = dict(row)
    start = item["start_utc"]
    end = item["end_utc"]
    item["duration_seconds"] = seconds(datetime.fromisoformat(end) if end else now, start)
    item["since_start_seconds"] = seconds(now, start)
    if item["kind"] == "contraction":
        starts = [start] + [
            r[0]
            for r in db.execute(
                "SELECT start_utc FROM sessions WHERE profile_id=? AND kind='contraction' "
                "AND start_utc<? ORDER BY start_utc DESC LIMIT 5",
                (item["profile_id"], start),
            )
        ]
        gaps = [seconds(datetime.fromisoformat(a), b) for a, b in zip(starts, starts[1:])]
        item.update(
            interval_seconds=gaps[0] if gaps else None,
            average_seconds=sum(gaps) / len(gaps) if gaps else None,
            sample_size=len(gaps),
        )
    else:
        times = [
            r[0]
            for r in db.execute(
                "SELECT at_utc FROM movements WHERE session_id=? ORDER BY at_utc", (item["id"],)
            )
        ]
        item.update(movements_utc=times, count=len(times))
    return item


def execute(db, action, data, zone="UTC"):
    now = datetime.now(UTC)
    pid = data.get("profile_id")
    profile = db.execute("SELECT archived_at FROM profiles WHERE id=?", (pid,)).fetchone()
    if not profile:
        raise StorageError("profile_not_found")
    if action == "dashboard":
        if profile[0] is not None:
            raise StorageError("profile_archived")
        snapshot = care.read(db, "care_summary", pid, {}, now, zone)
        for category in ("contraction", "movements", "blood_pressure"):
            row = db.execute(
                "SELECT * FROM journal WHERE profile_id=? AND kind=? ORDER BY at_utc DESC LIMIT 1",
                (pid, category),
            ).fetchone()
            if row:
                item = journal.describe(db, row, now)
                item.pop("note", None)
                snapshot["latest"][category] = item
        return snapshot
    if action == "event_history":
        return journal.history(db, pid, data, now, zone)
    if action == "event_stats":
        return journal.stats(db, pid, data, now, zone)
    if action in ("care_history", "care_summary"):
        return care.read(db, action, pid, data, now, zone)
    kind = data.get("kind")
    if (
        action in ("start_activity", "get_history")
        and kind not in ("contraction", "movements")
        and not (action == "get_history" and kind == "blood_pressure")
    ):
        raise StorageError("invalid_kind")
    if action == "get_history":
        limit, offset = data.get("limit", 25), data.get("offset", 0)
        if (
            type(limit) is not int
            or not 1 <= limit <= 100
            or type(offset) is not int
            or not 0 <= offset <= 2147483647
        ):
            raise StorageError("invalid_page")
        if kind == "blood_pressure":
            return pressure.history(db, pid, limit, offset)
        rows = db.execute(
            "SELECT * FROM sessions WHERE profile_id=? AND kind=? "
            "ORDER BY start_utc DESC LIMIT ? OFFSET ?",
            (pid, kind, limit + 1, offset),
        ).fetchall()
        return {
            "sessions": [describe(db, r, now) for r in rows[:limit]],
            "next_offset": offset + limit if len(rows) > limit else None,
        }
    key = data.get("request_id")
    if not isinstance(key, str) or not 1 <= len(key) <= 100 or key != key.strip():
        raise StorageError("invalid_request")
    command = json.dumps([action, data], sort_keys=True)
    previous = db.execute("SELECT command,result FROM requests WHERE id=?", (key,)).fetchone()
    if previous:
        if previous[0] != command:
            raise StorageError("request_conflict")
        return json.loads(previous[1])
    if profile[0] is not None:
        raise StorageError("profile_archived")
    if action in ("add_session", "update_event", "delete_event"):
        result = corrections.execute(db, action, pid, data, now)
        db.execute("INSERT INTO requests VALUES(?,?,?)", (key, command, json.dumps(result)))
        return result
    at = care.instant(data.get("at"), now).isoformat(timespec="microseconds")
    if action in care.COMMANDS:
        result = care.write(db, action, pid, data, at, now)
        db.execute("INSERT INTO requests VALUES(?,?,?)", (key, command, json.dumps(result)))
        return result
    if action == "add_blood_pressure":
        return pressure.record(db, pid, at, data, key, command)
    if action == "start_activity":
        last = db.execute(
            "SELECT end_utc,start_utc FROM sessions WHERE profile_id=? AND kind=? "
            "ORDER BY start_utc DESC LIMIT 1",
            (pid, kind),
        ).fetchone()
        if last:
            if last[0] is None:
                raise StorageError("already_open")
            if at < last[0] or at <= last[1]:
                raise StorageError("invalid_time")
        sid = str(uuid4())
        db.execute("INSERT INTO sessions VALUES(?,?,?,?,NULL)", (sid, pid, kind, at))
    else:
        sid = data.get("session_id")
        row = db.execute(
            "SELECT * FROM sessions WHERE id=? AND profile_id=?", (sid, pid)
        ).fetchone()
        if not row or row["end_utc"] is not None:
            raise StorageError("not_open")
        if "revision" in data and (
            type(data["revision"]) is not int
            or data["revision"] != journal.lookup(db, pid, sid)["revision"]
        ):
            raise StorageError("stale_revision")
        latest = db.execute(
            "SELECT at_utc FROM movements WHERE session_id=? ORDER BY at_utc DESC LIMIT 1", (sid,)
        ).fetchone()
        if action == "stop_activity":
            if at < row["start_utc"] or (latest and at < latest[0]):
                raise StorageError("invalid_time")
            db.execute("UPDATE sessions SET end_utc=? WHERE id=?", (at, sid))
        elif row["kind"] != "movements":
            raise StorageError("invalid_kind")
        elif action == "add_movement":
            if at < row["start_utc"] or (latest and at <= latest[0]):
                raise StorageError("invalid_time")
            db.execute("INSERT INTO movements(session_id,at_utc) VALUES(?,?)", (sid, at))
        elif action == "undo_movement":
            if not latest:
                raise StorageError("no_movement")
            db.execute("DELETE FROM movements WHERE session_id=? AND at_utc=?", (sid, latest[0]))
        else:
            raise StorageError("invalid_action")
    result = {
        "session": describe(
            db, db.execute("SELECT * FROM sessions WHERE id=?", (sid,)).fetchone(), now
        )
    }
    db.execute("INSERT INTO requests VALUES(?,?,?)", (key, command, json.dumps(result)))
    return result
