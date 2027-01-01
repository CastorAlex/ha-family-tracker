# Family Tracker 0.2.0 | FT-04 and FT-05

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses. Before upgrading, stop the test instance, preserve the component and entire data directory separately and verify that the copy opens in isolation.

Use a fresh configuration or a synthetic 0.1 copy. HA entry version stays at 1. As an administrator create two profiles with `family_tracker.create_profile` and label. Use list_profiles to replace PROFILE_A with the first ID. Run each YAML block separately in Developer tools > Actions.

## Contractions

Start a session. Replace SESSION with the returned session.id before stopping.

```yaml
action: family_tracker.start_activity
data:
  profile_id: "PROFILE_A"
  kind: contraction
  request_id: "test-c1-start"
  at: "2025-01-01T10:00:00-05:00"
response_variable: start
```

```yaml
action: family_tracker.stop_activity
data:
  profile_id: "PROFILE_A"
  session_id: "SESSION"
  request_id: "test-c1-end"
  at: "2025-01-01T10:00:45-05:00"
response_variable: end
```

Restart and read history.

```yaml
action: family_tracker.get_history
data:
  profile_id: "PROFILE_A"
  kind: contraction
  limit: 10
  offset: 0
response_variable: history
```

Expect sessions[0].duration_seconds to remain 45. At 10:05 on the example date, since_start_seconds is 300 and keeps increasing. Omit at for live timing. Open sessions have a null end_utc and increasing duration.

Start again at 10:03 using a fresh key. Expect interval_seconds of 180 from start to start. Each average_seconds covers up to five preceding intervals ending at that contraction, even across pages. The first start has null interval and average and sample_size zero.

## Movements

Repeat the start block with kind movements, request_id test-m-start and time 11:00. Use the new session ID.

```yaml
action: family_tracker.add_movement
data:
  profile_id: "PROFILE_A"
  session_id: "SESSION"
  request_id: "test-m1"
  at: "2025-01-01T11:00:10-05:00"
response_variable: movement
```

Repeat at 11:00:20 and 11:00:30 with test-m2 and test-m3. Replay the last request unchanged and verify the count stays at three. Undo once.

```yaml
action: family_tracker.undo_movement
data:
  profile_id: "PROFILE_A"
  session_id: "SESSION"
  request_id: "test-undo"
response_variable: undo
```

Restart before closing. Request movements history and check two individual timestamps remain. Close using the stop example with the correct ID, new key and later time.

## Rules and limits

- Use a unique request_id of 1 to 100 characters across profiles for each write. Identical retries return the original response. Changed parameters with the same key fail. Read history for current state. Stored responses include results before undo and can grow during long sessions.
- One open session per type and profile prevents archiving. Archived history remains readable. Test duplicate starts, cross-profile closure and additions after closure.
- Supply explicit UTC offsets in chronological order. Results use UTC and seconds. Reject future times, simultaneous movements and endings before the last movement. Undo only while open.
- History is newest first. Pass next_offset as offset until null. The default limit is 25 and the range is 1 to 100. Inserts can shift pages.
- The family_tracker.initialized marker and v1 copies help detect missing files. Losing the entire directory can resemble a fresh installation. No dashboard or clinical guidance is included.

## Migration and rollback

Target SQLite schema 2. Before migrating an older supported schema, the component locks writes, copies the database through SQLite and tests restoration in memory. Check integrity, version and records before proceeding. Inspect the source after failure and never rely on interrupted copies. Local snapshots cannot protect against disk loss.

1. Stop the test instance. Save the complete upgraded directory separately. Pre-migration backups exclude later changes.
2. To return to 0.1, restore a verified `family_tracker.sqlite3.v1-*.bak` as `family_tracker/family_tracker.sqlite3` in a fresh configuration with matching code. For earlier sources use their own schema and code. Never mix SQLite sidecars or manually lower the schema version.
3. Check that `PRAGMA quick_check` returns `ok` and `PRAGMA user_version` matches. Restart in isolation and compare profiles, history, open sessions and child records.

Run the [Linux checks](version-0.1.md#reproducible-tests) with the dependencies from this release. Test restarts, migration failures and retries. Physical validation and indirect access checks remain separate.
