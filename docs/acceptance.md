# Family Tracker 1.2.2 | Acceptance on Yellow and two phones

- [ ] Update from 1.1.0 with a verified synthetic backup. Restart and reload both clients.
- [ ] Set `mode: simple` on A. Log a feed and a sleep start. On B, check History and verify one extra feed, unchanged volume and sleep duration, and no running timer. Correct the time and reload.
- [ ] Set a default profile on A, switch profiles and reload. Check that B retains its own preference. Archive the default and verify A returns to the picker after refresh.

**Do not use live data until every check passes.** Record versions, models, operating systems, time zone, date and results without user content. On failure, stop and follow the [rollback instructions](installation.md#private-backup-and-restore).

- [ ] On a test Yellow, test Add from link, stable update discovery and replacement of the old dashboard resource, cold start, reload, upgrade from 0.7 and removal with data retained.
- [ ] Test direct access as administrator A, member B and unauthorized account C. Deny C. Revoke B without signing out, verify immediate denial and restore access. B cannot export or back up.
- [ ] Use Companion on two physical phones. Test French in light mode and English in dark mode. Check focus, contrast, touch targets, small screens, zoom, keyboard and one-handed use.
- [ ] Use two synthetic profiles. Start nursing on A, switch sides and finish on B. Resume sleep after restart. Verify profile separation.
- [ ] Double-tap, disconnect after sending and retry without duplicates. Reject stale edits.
- [ ] Check midnight, daylight saving changes, all eight activity types, pagination, corrections, deletion and totals.
- [ ] Disable payload logging and external telemetry. Check states, Recorder, traces, diagnostics, HA and proxy logs, cache, URLs and www for synthetic markers.
- [ ] Export on an encrypted computer. Check time boundaries, notes, child records, volumes and formula handling during spreadsheet import.
- [ ] Restore an encrypted off-device copy on a second empty instance. Compare all records, revisions, sessions and totals.
- [ ] Test rollback, disk capacity and backup rotation.

## FT-13 | Synthetic profiles only

- [ ] Open the same profile on two devices. Rename on A, refresh on B and verify the name and activities. Reject archival during an activity.
- [ ] Archive the last profile, expand the archived list and reactivate it. Verify history after restart.
- [ ] On a disposable instance, download a backup before deletion and restore offline to an isolated directory. Reject a mismatched name and a stale confirmation after B reactivates and archives the profile again.
- [ ] Delete the synthetic profile and restart. Confirm its removal and retention of other profiles. Reject administrative commands from members.

Approve use only after all checks pass and everyone accepts household-wide sharing and the documented limits.
