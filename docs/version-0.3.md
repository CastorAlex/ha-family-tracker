# Family Tracker 0.3.0 | FT-06

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses. Before upgrading, stop the test instance, preserve the component and entire data directory separately and verify that the copy opens in isolation.

## Record two readings

Use two synthetic profiles on a fresh instance or an isolated copy of schema 1 or 2. In Developer tools > Actions as an administrator, replace PROFILE_A with the first ID. Run each block separately.

```yaml
action: family_tracker.add_blood_pressure
data:
  profile_id: "PROFILE_A"
  request_id: "ft06-a-1"
  at: "2025-01-01T09:00:00-05:00"
  systolic: 123
  diastolic: 78
response_variable: first
```

```yaml
action: family_tracker.add_blood_pressure
data:
  profile_id: "PROFILE_A"
  request_id: "ft06-a-2"
  at: "2025-01-01T09:15:00-05:00"
  systolic: 123
  diastolic: 78
  pulse: 84
  note: "Synthetic test B"
response_variable: second
```

Pressures in mmHg and optional pulse in bpm must be positive integers. Notes allow up to 500 characters. These are format checks only. Omit at for current time or backdate with an explicit UTC offset. Future times fail.

Check that each reading has a distinct id, profile_id, at_utc, systolic, diastolic, pulse and note. Missing optional fields return null. Replay unchanged for the original response. Change the payload under the same request_id to verify rejection.

## History and chart data

Restart and run the following.

```yaml
action: family_tracker.get_history
data:
  profile_id: "PROFILE_A"
  kind: blood_pressure
  limit: 25
  offset: 0
response_variable: history
```

- On a new profile expect two readings, newest first. Only the newer one includes pulse and note. The second profile must have neither record.
- Each of series.systolic and series.diastolic contains two chronological at_utc and value pairs at 14:00 and 14:15 UTC. Series cover the requested page and include only times and pressures in mmHg.
- Set limit to 1 and follow next_offset until null. The range is 1 to 100. Concurrent inserts can shift pages. No clinical interpretation is provided.

## Migration and rollback

Target SQLite schema 3. Before migrating an older supported schema, the component locks writes, copies the database through SQLite and tests restoration in memory. Check integrity, version and records before proceeding. Inspect the source after failure and never rely on interrupted copies. Local snapshots cannot protect against disk loss.

1. Stop the test instance. Save the complete upgraded directory separately. Pre-migration backups exclude later changes.
2. To return to 0.2, restore a verified `family_tracker.sqlite3.v2-*.bak` as `family_tracker/family_tracker.sqlite3` in a fresh configuration with matching code. For earlier sources use their own schema and code. Never mix SQLite sidecars or manually lower the schema version.
3. Check that `PRAGMA quick_check` returns `ok` and `PRAGMA user_version` matches. Restart in isolation and compare profiles, history, open sessions and child records.

Run the [Linux checks](version-0.1.md#reproducible-tests) with the dependencies from this release. Test restarts, migration failures and retries. Physical validation and indirect access checks remain separate.
