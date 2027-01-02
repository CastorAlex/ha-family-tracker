# Changelog

## 1.2.2

- The Baby tab remembers Simple or Advanced mode for each Home Assistant account in the current browser. The configured default applies until you choose a mode.
- Back up before updating. Restart Home Assistant and reload the dashboard on each device. The database schema is unchanged.

## 1.2.1

- Simple mode now keeps the bottle form and all three diaper buttons available alongside one-tap feeds and sleep starts. The dashboard also shows the last diaper change time.
- The revised user guide covers setup and daily use. Developer instructions are now in docs/Development.md.
- Back up before updating. Restart Home Assistant and reload the dashboard on each device. The resource URL and database schema are unchanged.

## 1.2.0

- Log a feed or a sleep start with one tap in Simple mode. A feed counts without adding milk volume. A sleep start records the time without running a timer or adding sleep duration. Advanced mode remains the default. Set `mode: simple` on the card to open in Simple mode.
- Choose **Open this profile by default** on the Baby tab to remember an active profile for this account and browser. Clear the preference on the saved profile.
- Back up before updating. Restart Home Assistant and reload the dashboard on each device. The resource URL and database schema are unchanged. Older cards cannot interpret the new entries. Keep a verified pre-upgrade backup for rollback.

## 1.1.0

- FT-15 adds Marketplace installation by GitHub link and bundles the dashboard module. Replace the old /local resource once. Restart Home Assistant after installation.

- FT-12 adds a dashboard language override and refines Quebec French labels for feeding, diapers and milk.
- FT-13 lets administrators rename, archive, reactivate and permanently delete profiles with confirmation.
- FT-14 standardizes project documentation and GitHub communication in English. The ZIP now includes installation.md and acceptance.md. The interface remains bilingual.

## 1.0.0 | FT-11

- Added a reproducible private ZIP and SHA-256 verification. SQLite schema 6 remains compatible with 0.7.
- **Breaking change**. The 1.0 card replaces HA service calls with authenticated POST requests. Administrators can grant and revoke household access.
- Added verified backup, offline restoration to a new directory and private CSV export. Reject ambiguous local input times.
- Follow the [installation guide](docs/installation.md) and complete [physical acceptance](docs/acceptance.md) on Yellow and two phones before use.

## 0.7.0 | Development

- FT-10 added a bilingual Lovelace card with quick entry, timers, editable history and 7-, 14- and 30-day statistics.
- The dashboard action returns a per-profile snapshot for administrators. Profile creation accepts request_id and session actions accept revisions to detect conflicts.
- No migration from 0.6.0. See the [dashboard and network recovery guide](docs/version-0.7.md).

## 0.6.0 | Development

- FT-09 unified eight activity types in a journal with profile, type and date filters and cursor pagination.
- Corrections and confirmed deletions check the session or event revision. Movements and segments retain individual IDs.
- Statistics separate starts from elapsed time within the local day or rolling 24-hour, 7-, 14- and 30-day windows.
- Schema 6 indexes existing events after a restore check. See [testing and rollback](docs/version-0.6.md).

## 0.5.0 | Development

- FT-08 added diapers and persistent sleep sessions. Mixed diapers count once and contribute to both subtotals.
- Durations account for midnight and clock changes. Completed sessions can fill earlier gaps.
- Schema 5 indexes the journal by profile and date. Upgrades from schemas 1 through 4 verify restoration first.

## 0.4.0 | Development

- FT-07 added nursing with side segments, bottles and pumping. Expressed milk and bottle intake have separate totals.
- Per-profile history and summaries distinguish local days from rolling 24 hours. Side changes and session endings check revisions.
- Schema 4 added care records and segments after verified backup and restoration of schemas 1 through 3. See the [combined guide](docs/version-0.5.md).

## 0.3.0 | Development

- FT-06 added systolic and diastolic readings with optional pulse and note.
- Paginated profile history returns readings and two aligned time series in mmHg.
- Upgrades from schemas 1 and 2 to schema 3 verify backup and restoration. See the [test guide](docs/version-0.3.md).

## 0.2.0 | Development

- FT-04 added contraction start, end, duration, intervals, mean and sample size.
- FT-05 added movement sessions, individual timestamps and undo for the latest movement.
- Five bilingual actions include paginated history by profile and type. Session writes support identical retries.
- Schema 2 retains profiles. Migration verifies restoration before modifying the database. See the [test guide](docs/version-0.2.md).

## 0.1.0 | Development

- FT-01 added a single UI configuration entry, English and French text, loading, unloading and reloading.
- FT-02 introduced dedicated SQLite schema 1 with serialized writes outside the event loop and explicit rejection of unknown or damaged databases.
- FT-03 added profile creation, listing, renaming and archiving. UUIDs and status survive restart.
- Synthetic tests and Linux CI targeted HA 2026.10.4 and Python 3.14.2. This [development release](docs/version-0.1.md) excluded health events, sensors, dashboards, exports, migration and deployment.
