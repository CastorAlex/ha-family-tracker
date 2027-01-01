# Functional and technical specification

## Mobile workflow

Two authorized adults share a journal. Show the selected profile, open activities, latest feed and diaper change, and rolling 24-hour totals. Either adult can finish a shared session. Confirm writes only after the database commits. Report connection failures clearly and support backdated entries. Offline operation requires reconciliation with the server and is not guaranteed.

| Activity | Input | Result |
|---|---|---|
| Contractions | Start and end | Duration in seconds, start-to-start interval and mean of the last five available intervals with sample size |
| Movements | Start, add, undo latest and finish | Individual timestamps, count and session duration |
| Blood pressure | Systolic and diastolic in mmHg, optional pulse in bpm and note | One row per reading and two time series |
| Nursing | Starting side and side changes | Duration by side and session count |
| Bottle | Milk type and volume in mL | Measured consumption |
| Pumping | Start, end and volume in mL | Expressed volume separate from consumption |
| Diapers | Urine, stool or both | One mixed diaper contributes to both subtotals |
| Sleep | Sleep and wake times | Time within the window, including ongoing sleep |

Filter history by profile, period and activity. Allow backdating, corrections and confirmed deletion. Recalculate after edits. Distinguish local calendar days from rolling windows. Count starts within the window and clip durations to its boundaries. Never infer volume from nursing duration.

## Architecture

Use one configuration entry per household. Profiles are independent of HA accounts. Resolve a persistent path through HA configuration for dedicated SQLite storage outside www and Git. Verify backup coverage separately. Keep storage, business logic, HA request handling and Lovelace presentation separate.

The original logical model describes profiles with stable opaque IDs, labels and archive times. Events carry an ID, profile, kind, UTC start and end, parent, validated type-specific payload, revision and request ID. Index by profile, type and date. Enforce references from movements and nursing segments to their sessions. Use unique request IDs for retries. See [schema.py](../custom_components/family_tracker/schema.py) for the physical layout.

Distinguish point events from sessions. Allow one open session per profile and type. Change nursing sides atomically. Reject reversed times and revision conflicts. Store UTC timestamps, present local time and calculate elapsed time from the recorded start.

The original service proposal used family_tracker.* actions to create events, start and stop sessions, check revisions on update and deletion, and paginate history. Version 1.0 uses authenticated POST requests to `/api/family_tracker`. Return translated errors.

Enforce read, write and export permissions on the server. Test unauthorized access through states, traces and scripts as well as direct calls. Hidden tabs provide no access control. Keep sensitive notes out of entities.

Create consistent SQLite backups, encrypt off-device copies, restore in isolation and compare records. Protect on-demand CSV exports against spreadsheet formulas. No Notion integration is required.
