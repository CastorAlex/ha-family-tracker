"""Profile-scoped care events. All writes run under BEGIN IMMEDIATE."""

from datetime import UTC, date, datetime, time, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

from .schema import StorageError

START = {"start_sleep": "sleep", "start_nursing": "nursing", "start_pump": "pump"}
POINT = {
    "add_feeding": "feeding",
    "add_sleep_start": "sleep_start",
    "add_diaper": "diaper",
    "add_bottle": "bottle",
}
CHANGE = {
    "stop_sleep": "sleep",
    "stop_nursing": "nursing",
    "switch_side": "nursing",
    "stop_pump": "pump",
}
COMMANDS = START | POINT | CHANGE
KINDS = set(COMMANDS.values())


def instant(value, now):
    if value is None:
        return now
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None or dt > now:
            raise ValueError
        return dt.astimezone(UTC)
    except (ValueError, OverflowError, TypeError):
        raise StorageError("invalid_time") from None


def stamp(t):
    return t.isoformat(timespec="microseconds")


def duration(a, b, lo, hi):
    return max(0, (min(b, hi) - max(a, lo)).total_seconds())


def describe(db, row, now):
    item = dict(row)
    start = datetime.fromisoformat(row["start_utc"])
    end = datetime.fromisoformat(row["end_utc"]) if row["end_utc"] else now
    item["duration_seconds"] = (end - start).total_seconds()
    detail = item.pop("detail")
    if row["kind"] == "diaper":
        item["contents"] = detail
    if row["kind"] == "bottle":
        item["milk_type"] = detail
    if row["kind"] == "nursing":
        changes = db.execute(
            "SELECT side,start_utc FROM sides WHERE session_id=? ORDER BY start_utc", (row["id"],)
        ).fetchall()
        item.update(left_seconds=0, right_seconds=0, segments=[], last_side=changes[-1][0])
        for i, (side, begin) in enumerate(changes):
            finish = changes[i + 1][1] if i + 1 < len(changes) else row["end_utc"]
            seconds = (
                (datetime.fromisoformat(finish) if finish else end) - datetime.fromisoformat(begin)
            ).total_seconds()
            item[side + "_seconds"] += seconds
            item["segments"].append(dict(side=side, start_utc=begin, end_utc=finish))
    return item


def write(db, action, pid, data, at, now):
    kind = COMMANDS[action]
    side = data.get("side")
    if action in ("start_nursing", "switch_side") and side not in ("left", "right"):
        raise StorageError("invalid_side")
    volume = data.get("volume_ml")
    if action == "start_pump" and "volume_ml" in data and "end_at" not in data:
        raise StorageError("invalid_volume")
    if action in ("add_bottle", "stop_pump") or (action == "start_pump" and "end_at" in data):
        if type(volume) is not int or not 1 <= volume <= 2147483647:
            raise StorageError("invalid_volume")
    else:
        volume = None
    if action in CHANGE:
        sid = data.get("session_id")
        row = db.execute(
            "SELECT * FROM care WHERE profile_id=? AND kind=? AND id=? AND end_utc IS NULL",
            (pid, kind, sid),
        ).fetchone()
        if not row:
            raise StorageError("not_open")
        if type(data.get("revision")) is not int or data["revision"] != row["revision"]:
            raise StorageError("stale_revision")
        latest = row["start_utc"]
        if kind == "nursing":
            previous, latest = db.execute(
                "SELECT side,start_utc FROM sides WHERE session_id=? "
                "ORDER BY start_utc DESC LIMIT 1",
                (sid,),
            ).fetchone()
            if action == "switch_side" and side == previous:
                raise StorageError("invalid_side")
        if at <= latest:
            raise StorageError("invalid_time")
        if action == "switch_side":
            db.execute("INSERT INTO sides VALUES(?,?,?)", (sid, at, side))
            db.execute("UPDATE care SET revision=revision+1 WHERE id=?", (sid,))
        else:
            db.execute(
                "UPDATE care SET end_utc=?,volume_ml=?,revision=revision+1 WHERE id=?",
                (at, volume, sid),
            )
    else:
        detail = None
        if kind == "diaper":
            detail = data.get("contents")
            if detail not in ("urine", "stool", "both"):
                raise StorageError("invalid_contents")
        if kind == "bottle":
            detail = data.get("milk_type")
            if detail not in ("breast", "formula", "mixed"):
                raise StorageError("invalid_milk")
        end = at if action in POINT else None
        if action in START and "end_at" in data:
            if "at" not in data:
                raise StorageError("invalid_time")
            end = stamp(instant(data["end_at"], now))
            if (
                end <= at
                or db.execute(
                    "SELECT 1 FROM care WHERE profile_id=? AND kind=? AND start_utc<? "
                    "AND (end_utc IS NULL OR end_utc>?)",
                    (pid, kind, end, at),
                ).fetchone()
            ):
                raise StorageError("invalid_time")
        elif action in START:
            last = db.execute(
                "SELECT end_utc FROM care WHERE profile_id=? AND kind=? "
                "ORDER BY start_utc DESC LIMIT 1",
                (pid, kind),
            ).fetchone()
            if last and last[0] is None:
                raise StorageError("already_open")
            if last and at < last[0]:
                raise StorageError("invalid_time")
        sid = str(uuid4())
        if not db.execute(
            "INSERT INTO care VALUES(?,?,?,?,?,1,?,?) "
            "ON CONFLICT(profile_id,kind,start_utc) DO NOTHING",
            (sid, pid, kind, at, end, detail, volume),
        ).rowcount:
            raise StorageError("duplicate_time")
        if kind == "nursing":
            db.execute("INSERT INTO sides VALUES(?,?,?)", (sid, at, side))
    return {
        "event": describe(db, db.execute("SELECT * FROM care WHERE id=?", (sid,)).fetchone(), now)
    }


def totals(db, pid, lo, hi, now):
    result = dict(
        diaper_count=0,
        urine_count=0,
        stool_count=0,
        sleep_seconds=0,
        feed_count=0,
        bottle_ml=0,
        expressed_ml=0,
        left_seconds=0,
        right_seconds=0,
        pump_seconds=0,
    )
    rows = db.execute(
        "SELECT * FROM care WHERE profile_id=? AND start_utc<? AND (end_utc IS NULL OR end_utc>=?)",
        (pid, stamp(hi), stamp(lo)),
    )
    for row in rows:
        kind = row["kind"]
        start = datetime.fromisoformat(row["start_utc"])
        end = datetime.fromisoformat(row["end_utc"]) if row["end_utc"] else now
        if lo <= start < hi:
            if kind == "diaper":
                result["diaper_count"] += 1
                result["urine_count"] += int(row["detail"] in ("urine", "both"))
                result["stool_count"] += int(row["detail"] in ("stool", "both"))
            if kind in ("nursing", "bottle", "feeding"):
                result["feed_count"] += 1
            if kind == "bottle":
                result["bottle_ml"] += row["volume_ml"]
            if kind == "pump":
                result["expressed_ml"] += row["volume_ml"] or 0
        if kind == "sleep":
            result["sleep_seconds"] += duration(start, end, lo, hi)
        if kind == "pump":
            result["pump_seconds"] += duration(start, end, lo, hi)
        if kind == "nursing":
            for segment in describe(db, row, now)["segments"]:
                a = datetime.fromisoformat(segment["start_utc"])
                b = datetime.fromisoformat(segment["end_utc"]) if segment["end_utc"] else now
                result[segment["side"] + "_seconds"] += duration(a, b, lo, hi)
    return result


def read(db, action, pid, data, now, zone):
    if action == "care_history":
        kind = data.get("kind")
        if kind is not None and kind not in KINDS:
            raise StorageError("invalid_kind")
        limit, offset = data.get("limit", 25), data.get("offset", 0)
        if (
            type(limit) is not int
            or not 1 <= limit <= 100
            or type(offset) is not int
            or not 0 <= offset <= 2147483647
        ):
            raise StorageError("invalid_page")
        rows = db.execute(
            "SELECT * FROM care WHERE profile_id=? AND (? IS NULL OR kind=?) "
            "ORDER BY start_utc DESC,id LIMIT ? OFFSET ?",
            (pid, kind, kind, limit + 1, offset),
        ).fetchall()
        return dict(
            events=[describe(db, r, now) for r in rows[:limit]],
            next_offset=offset + limit if len(rows) > limit else None,
        )
    tz = ZoneInfo(zone)
    today = now.astimezone(tz).date()
    try:
        day = date.fromisoformat(data.get("day", today.isoformat()))
        if day > today:
            raise ValueError
        lo = datetime.combine(day, time.min, tz).astimezone(UTC)
        hi = datetime.combine(day + timedelta(days=1), time.min, tz).astimezone(UTC)
    except (ValueError, TypeError, OverflowError):
        raise StorageError("invalid_time") from None
    latest = {}
    for kind in sorted(KINDS):
        row = db.execute(
            "SELECT * FROM care WHERE profile_id=? AND kind=? ORDER BY start_utc DESC LIMIT 1",
            (pid, kind),
        ).fetchone()
        if row:
            latest[kind] = describe(db, row, now)
    feeds = [latest[k] for k in ("nursing", "bottle", "feeding") if k in latest]
    return dict(
        day=day.isoformat(),
        zone=zone,
        as_of_utc=stamp(now),
        latest=latest,
        last_feed=max(feeds, key=lambda e: e["start_utc"], default=None),
        local_day=totals(db, pid, lo, hi, now),
        last_24h=totals(db, pid, now - timedelta(hours=24), now, now),
    )
