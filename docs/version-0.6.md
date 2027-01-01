# Family Tracker 0.6.0 | FT-09

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses. Before upgrading, stop the test instance, preserve the component and entire data directory separately and verify that the copy opens in isolation.

Use two administrators in Developer tools > Actions. Run examples separately. Replace A with a synthetic profile ID. Use distinct request IDs for new writes and explicit offsets for dates.

## Add a past session

```yaml
action: family_tracker.add_session
data:
  profile_id: "A"
  request_id: "ft09-demo-1"
  kind: movements
  at: "2025-01-02T09:00:00-05:00"
  end_at: "2025-01-02T09:10:00-05:00"
  movements:
    - "2025-01-02T09:01:00-05:00"
    - "2025-01-02T09:06:00-05:00"
response_variable: session
```

For a contraction select contraction and omit movements. Keep movements within the session.

## Read history

```yaml
action: family_tracker.event_history
data:
  profile_id: "A"
  kind: movements
  from_at: "2025-01-02T00:00:00-05:00"
  until: "2025-01-03T00:00:00-05:00"
  limit: 10
response_variable: history
```

Results sort by descending start time, then ID. The start filter includes the lower bound and excludes the upper bound. Omit kind or bounds to expand results. Entries include at_utc and at_local. The limit ranges from 1 to 100 and defaults to 25.

Pass next_cursor as cursor with unchanged filters until null. This traversal excludes later inserts. Restart from page one after edits or deletions on the profile. Running durations reflect each read time. Legacy reads still support offsets.

## Correct an entry

Replace E with events[0].id and use the actual revision throughout. Child operations can advance revisions by more than one.

```yaml
action: family_tracker.update_event
data:
  profile_id: "A"
  event_id: "E"
  revision: 3
  request_id: "ft09-demo-2"
  changes:
    end_at: "2025-01-02T09:08:00-05:00"
response_variable: correction
```

Expect 480 seconds. Replay unchanged after reload for the original response. Using a new key with the old revision must fail. Reread and replace M with the first movement ID.

```yaml
action: family_tracker.update_event
data:
  profile_id: "A"
  event_id: "E"
  child_id: "M"
  revision: 4
  request_id: "ft09-demo-3"
  changes:
    at: "2025-01-02T09:02:00-05:00"
response_variable: movement
```

Send only changed fields. Profile and type are fixed. Inconsistent changes roll back together.

| Type | Allowed changes |
|---|---|
| All | at changes a reading time or start |
| Sessions | end_at changes the end or reopens with null if free |
| Contraction and sleep | Start and end only |
| Movements | add_at inserts a movement. Use child_id and at to move one. |
| Blood pressure | systolic, diastolic, pulse and note. Clear pulse or note with null. |
| Nursing | side sets the first side. flip_sides reverses all sides. add_at and side insert a switch. Edit a segment by child_id with at or side while maintaining alternation. |
| Bottle | milk_type (breast, formula or mixed) and volume_ml |
| Pump | Supply volume_ml when closing and clear it with null when reopening. |
| Diaper | contents (urine, stool or both) |

Change the first segment start on the nursing session itself. Each segment ends at the next start or the session end.

## Confirm deletion

Reread the profile, ID and revision. Try confirm false first. Include child_id to remove only a movement or segment. Otherwise deletion includes every child.

```yaml
action: family_tracker.delete_event
data:
  profile_id: "A"
  event_id: "E"
  revision: 5
  request_id: "ft09-demo-4"
  confirm: true
response_variable: deletion
```

Removing a side change extends the preceding segment and merges adjacent identical sides. Removing the first segment moves the session start to the next one. Delete a single-segment session as a whole. Replay commands and initial responses remain in SQLite after deletion.

## Compare statistics before and after editing

```yaml
action: family_tracker.event_stats
data:
  profile_id: "A"
  window: 7d
response_variable: summary
```

For a current test use yesterday in the examples. Compare today from HA local midnight with rolling 24h, 7d, 14d and 30d windows.

- counts tracks point events and starts by type. durations clips seconds to the window.
- movement_count and movements use individual times. points supplies chronological chart data. Distinguish started_in_window from overlapping seconds. Raw segments retain their boundaries.
- totals separates nursing sides, bottle intake and pumped volume. Assign volumes to starts. Mixed diapers count once and in both subtotals.
- Check past days with care_summary and day. Test sleep from 23:30 to 00:30 and both daylight saving transitions.

## Migration and rollback

Target SQLite schema 6. Before migrating an older supported schema, the component locks writes, copies the database through SQLite and tests restoration in memory. Check integrity, version and records before proceeding. Inspect the source after failure and never rely on interrupted copies. Local snapshots cannot protect against disk loss.

1. Stop the test instance. Save the complete upgraded directory separately. Pre-migration backups exclude later changes.
2. To return to 0.5, restore a verified `family_tracker.sqlite3.v5-*.bak` as `family_tracker/family_tracker.sqlite3` in a fresh configuration with matching code. For earlier sources use their own schema and code. Never mix SQLite sidecars or manually lower the schema version.
3. Check that `PRAGMA quick_check` returns `ok` and `PRAGMA user_version` matches. Restart in isolation and compare profiles, history, open sessions and child records.

Run the [Linux checks](version-0.1.md#reproducible-tests) with the dependencies from this release. Test restarts, migration failures and retries. Physical validation and indirect access checks remain separate.
