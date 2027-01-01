# Family Tracker 0.4 and 0.5 | FT-07 and FT-08

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses. Before upgrading, stop the test instance, preserve the component and entire data directory separately and verify that the copy opens in isolation.

Use two administrator accounts in Developer tools > Actions. Set the HA zone to America/Toronto for the examples. Replace A with a synthetic profile ID and N, P and S with the returned nursing, pumping and sleep session IDs. Run each block separately.

## 0.4 | Shared nursing

Start on the left and switch to the right.

```yaml
action: family_tracker.start_nursing
data: {profile_id: "A", request_id: "n1", side: left, at: "2025-01-01T10:00:00-05:00"}
response_variable: start
```

```yaml
action: family_tracker.switch_side
data: {profile_id: "A", session_id: "N", revision: 1, request_id: "n2", side: right, at: "2025-01-01T10:05:00-05:00"}
response_variable: change
```

Restart. On the second device read latest.nursing in the summary. Verify that ending with revision 1 and a distinct key fails. Finish with revision 2.

```yaml
action: family_tracker.stop_nursing
data: {profile_id: "A", session_id: "N", revision: 2, request_id: "n3", at: "2025-01-01T10:08:00-05:00"}
response_variable: end
```

Expect one feed, 300 seconds on the left, 180 on the right and last_side right. Each switch ends the previous segment at the next start. Volume remains unknown (null).

## 0.4 | Bottles and pumping

Choose breast, formula or mixed for milk_type. Record a bottle, then start and finish pumping.

```yaml
action: family_tracker.add_bottle
data: {profile_id: "A", request_id: "b1", milk_type: breast, volume_ml: 80, at: "2025-01-01T11:00:00-05:00"}
response_variable: bottle
```

```yaml
action: family_tracker.start_pump
data: {profile_id: "A", request_id: "p1", at: "2025-01-01T12:00:00-05:00"}
response_variable: pumping
```

```yaml
action: family_tracker.stop_pump
data: {profile_id: "A", session_id: "P", revision: 1, request_id: "p2", volume_ml: 55, at: "2025-01-01T12:10:00-05:00"}
response_variable: end_pumping
```

The January 1 summary should show two feeds, 80 mL of bottle intake, 55 mL expressed and 600 seconds pumping. Never infer volume from nursing duration. Version 0.4 uses schema 4 and verifies restoration before upgrading schemas 1 to 3.

## 0.5 | Diapers and sleep

```yaml
action: family_tracker.add_diaper
data: {profile_id: "A", request_id: "d1", contents: both, at: "2025-01-01T17:00:00-05:00"}
response_variable: diaper
```

Choose urine, stool or both. Replay unchanged and verify one diaper and one in each subtotal. Start sleep before midnight and finish the next day.

```yaml
action: family_tracker.start_sleep
data: {profile_id: "A", request_id: "s1", at: "2025-01-01T23:30:00-05:00"}
response_variable: sleep
```

```yaml
action: family_tracker.stop_sleep
data: {profile_id: "A", session_id: "S", revision: 1, request_id: "s2", at: "2025-01-02T00:30:00-05:00"}
response_variable: wake
```

## Profile history and summary

```yaml
action: family_tracker.care_history
data: {profile_id: "A", limit: 25, offset: 0}
response_variable: log
```

History sorts newest starts first. Filter kind by nursing, bottle, pump, diaper or sleep. Pass next_offset as offset until null. Page size ranges from 1 to 100. Inserts can shift pages. Use get_history for 0.2 and 0.3 activities.

```yaml
action: family_tracker.care_summary
data: {profile_id: "A", day: "2025-01-01"}
response_variable: summary
```

Repeat for January 2. Verify 1,800 seconds in local_day.sleep_seconds on both days. Omit day for today. Only local_day uses this date. The latest record per type and last_feed cover the entire profile. last_24h covers the preceding 24 hours. Counts and volumes follow starts. Durations include only overlapping time, even for open sessions. Results use UTC. Local days in the HA time zone can last 23 or 25 hours.

## Timing and retries

Omit at for now or include an explicit UTC offset. Reject future times, endings at or before the latest start and same-type overlaps. An open session blocks archiving. Use a distinct request_id per command and retry unchanged for the original response. Reread after another device changes a session.

In 0.5, supply at and end_at to insert a completed session in a free interval. Include volume_ml for pumping. This shortcut records one nursing side. For multiple sides, use timed sequential switches. General corrections and the dashboard arrive in later releases.

## Migration and rollback

Target SQLite schema 5. Before migrating an older supported schema, the component locks writes, copies the database through SQLite and tests restoration in memory. Check integrity, version and records before proceeding. Inspect the source after failure and never rely on interrupted copies. Local snapshots cannot protect against disk loss.

1. Stop the test instance. Save the complete upgraded directory separately. Pre-migration backups exclude later changes.
2. To return to 0.4, restore a verified `family_tracker.sqlite3.v4-*.bak` as `family_tracker/family_tracker.sqlite3` in a fresh configuration with matching code. For earlier sources use their own schema and code. Never mix SQLite sidecars or manually lower the schema version.
3. Check that `PRAGMA quick_check` returns `ok` and `PRAGMA user_version` matches. Restart in isolation and compare profiles, history, open sessions and child records.

Run the [Linux checks](version-0.1.md#reproducible-tests) with the dependencies from this release. Test restarts, migration failures and retries. Physical validation and indirect access checks remain separate.
