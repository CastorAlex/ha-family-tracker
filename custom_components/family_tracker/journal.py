"""Read one consistent snapshot across all activity types."""

from datetime import UTC, datetime, time, timedelta
import json
from zoneinfo import ZoneInfo

from . import care
from .schema import StorageError

POINTS = set(care.POINT.values()) | {"blood_pressure"}
KINDS = care.KINDS | {"movements", "contraction", "blood_pressure"}


def lookup(db, pid, uid):
    entry = db.execute("SELECT * FROM journal WHERE profile_id=? AND id=?", (pid, uid)).fetchone()
    if not entry:
        raise StorageError("event_missing")
    return entry


def describe(db, entry, now):
    from .activities import describe as session

    uid = entry["id"]
    kind = entry["kind"]
    if kind == "blood_pressure":
        item = dict(db.execute("SELECT * FROM blood_pressure WHERE id=?", (uid,)).fetchone())
    elif kind in care.KINDS:
        item = care.describe(
            db, db.execute("SELECT * FROM care WHERE id=?", (uid,)).fetchone(), now
        )
    else:
        item = session(db, db.execute("SELECT * FROM sessions WHERE id=?", (uid,)).fetchone(), now)
    if kind in ("movements", "nursing"):
        children = db.execute(
            "SELECT id,at_utc FROM children WHERE parent=? ORDER BY at_utc", (uid,)
        )
        if kind == "movements":
            item["movements"] = [dict(row) for row in children]
        else:
            for segment, child in zip(item["segments"], children, strict=True):
                segment["id"] = child["id"]
    if kind in POINTS:
        item.pop("end_utc", None)
        item.pop("duration_seconds", None)
    item.update(kind=kind, at_utc=entry["at_utc"], revision=entry["revision"])
    return item


def bound(value):
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            raise ValueError
        return care.stamp(dt.astimezone(UTC))
    except (ValueError, TypeError, OverflowError):
        raise StorageError("invalid_time") from None


def history(db, pid, data, now, zone):
    kind = data.get("kind")
    if kind is not None and kind not in KINDS:
        raise StorageError("invalid_kind")
    limit = data.get("limit", 25)
    if type(limit) is not int or not 1 <= limit <= 100:
        raise StorageError("invalid_page")
    lo = bound(data["from_at"]) if "from_at" in data else ""
    hi = bound(data["until"]) if "until" in data else "Z"
    if lo >= hi:
        raise StorageError("invalid_time")
    generation = db.execute("SELECT generation FROM changes WHERE profile_id=?", (pid,)).fetchone()
    scope = [pid, kind, lo, hi, generation[0] if generation else 0]
    ceiling = db.execute("SELECT COALESCE(MAX(seq),0) FROM journal").fetchone()[0]
    at, uid = "Z", ""
    if "cursor" in data:
        try:
            token = data["cursor"]
            if not isinstance(token, str) or len(token) > 1024:
                raise ValueError
            previous, seq, at, uid = json.loads(token)
            if (
                previous != scope
                or type(seq) is not int
                or not 0 <= seq <= ceiling
                or not isinstance(at, str)
                or not isinstance(uid, str)
            ):
                raise ValueError
            ceiling = seq
        except (ValueError, TypeError, RecursionError):
            raise StorageError("invalid_cursor") from None
    rows = db.execute(
        "SELECT * FROM journal WHERE profile_id=? AND (? IS NULL OR kind=?) "
        "AND at_utc>=? AND at_utc<? AND seq<=? AND (at_utc,id)<(?,?) "
        "ORDER BY at_utc DESC,id DESC LIMIT ?",
        (pid, kind, kind, lo, hi, ceiling, at, uid, limit + 1),
    ).fetchall()
    cursor = None
    if len(rows) > limit:
        last = rows[limit - 1]
        cursor = json.dumps([scope, ceiling, last["at_utc"], last["id"]])
    events = [describe(db, r, now) for r in rows[:limit]]
    tz = ZoneInfo(zone)
    for e in events:
        e["at_local"] = datetime.fromisoformat(e["at_utc"]).astimezone(tz).isoformat()
    return {"events": events, "next_cursor": cursor}


def stats(db, pid, data, now, zone):
    tz = ZoneInfo(zone)
    window = data.get("window", "today")
    if window == "today":
        lo = datetime.combine(now.astimezone(tz).date(), time.min, tz).astimezone(UTC)
    elif window in ("24h", "7d", "14d", "30d"):
        lo = now - timedelta(days={"24h": 1, "7d": 7, "14d": 14, "30d": 30}[window])
    else:
        raise StorageError("invalid_window")
    totals = care.totals(db, pid, lo, now, now)
    counts = dict.fromkeys(sorted(KINDS), 0)
    durations = dict.fromkeys(sorted(KINDS - POINTS), 0)
    points = []
    rows = db.execute(
        "SELECT * FROM journal WHERE profile_id=? AND at_utc<? "
        "AND (at_utc>=? OR end_utc IS NULL OR end_utc>?) ORDER BY at_utc,id",
        (pid, care.stamp(now), care.stamp(lo), care.stamp(lo)),
    )
    for row in rows:
        kind = row["kind"]
        start = datetime.fromisoformat(row["at_utc"])
        started = start >= lo
        if started:
            counts[kind] += 1
        point = dict(id=row["id"], kind=kind, at_utc=row["at_utc"], started_in_window=started)
        if kind not in POINTS:
            end = datetime.fromisoformat(row["end_utc"]) if row["end_utc"] else now
            point["seconds"] = care.duration(start, end, lo, now)
            point["end_utc"] = row["end_utc"]
            durations[kind] += point["seconds"]
        if kind in ("blood_pressure", "contraction", "bottle", "pump", "diaper", "nursing"):
            item = describe(db, row, now)
            for key in (
                "systolic",
                "diastolic",
                "pulse",
                "interval_seconds",
                "average_seconds",
                "sample_size",
                "milk_type",
                "contents",
                "segments",
                "volume_ml",
            ):
                if key in item and (key != "volume_ml" or started):
                    point[key] = item[key]
        points.append(point)
    movements = [
        dict(r)
        for r in db.execute(
            "SELECT m.session_id,m.at_utc FROM movements m JOIN sessions s ON s.id=m.session_id "
            "WHERE s.profile_id=? AND m.at_utc>=? AND m.at_utc<? ORDER BY m.at_utc",
            (pid, care.stamp(lo), care.stamp(now)),
        )
    ]
    return dict(
        window=window,
        zone=zone,
        from_utc=care.stamp(lo),
        until_utc=care.stamp(now),
        counts=counts,
        durations=durations,
        totals=totals,
        points=points,
        movement_count=len(movements),
        movements=movements,
    )
