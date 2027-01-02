# Family Tracker 1.2.2 | Install from a GitHub link

Core 2026.10.4 is the minimum CI target. The built-in Marketplace requires 2026.11 or later. Use synthetic profiles until the [acceptance checklist](acceptance.md) passes. Never submit personal data, logs, exports or backups to GitHub.

1. Before upgrading, follow the backup and isolated restoration procedure below. Preserve the previous component, dashboard module and resource URL separately. The database remains in /config/family_tracker (schema 6 since 0.7). Never delete that folder. For earlier schemas stop Core and preserve all database sidecars before testing migration on a copy. Remove obsolete service calls from dashboards and automations.
2. As an administrator, connect GitHub in Marketplace. Select **Add from link**, enter `https://github.com/CastorAlex/ha-family-tracker` and add the integration. On Core 2026.10 use HACS custom repositories with category Integration. Select the stable release and download it. If replacing a manual installation, preserve the existing config entry and verify the downloaded version before restarting. Do not install a second copy of the component.
3. Restart Home Assistant. For a new installation, add Family Tracker under Settings > Devices & services. For upgrades, verify that the existing entry loaded.
4. Under dashboard resources in advanced mode, add a single JavaScript module at `/family_tracker/family-tracker.js`. Replace the old `/local/family-tracker/family-tracker.js?v=...` entry if present. Reload all clients. No separate file copy is needed. Only the bundled JavaScript file is public at this URL.
5. For later releases keep GitHub connected, review the proposed update, verify a backup, install and restart. Reopen both clients. If the old card persists, clear the frontend cache. For rollback stop Core and restore the matching previous component and resource together after checking schema compatibility. Test on a copy first.
6. Create a separate blank Family dashboard for administrators. Use this configuration only in its raw editor.

```yaml
title: Family
views:
  - title: Family
    path: family
    type: panel
    cards:
      - type: custom:family-tracker-card
```

## Updating from 1.1.0

Keep the same resource URL. After backup, update, restart and reload each dashboard. The database stays at schema 6. Older versions do not understand time-only entries. For rollback, restore the matching pre-upgrade copy in isolation and account for entries made since that backup.

Advanced mode remains the default. Add `mode: simple` to the card to start with one-tap feeds and sleep starts. The last mode selected in this browser overrides the configured default for that account. On the Baby tab, select **Open this profile by default** to remember the current profile in this browser for this account.

## Profile management

Use the gear next to the profile selector to create, rename or archive profiles as an administrator. Finish running activities first. Archiving hides the profile on all dashboards. Select **Refresh** on other devices. Expand **Archived profiles** to reactivate a profile with its history, even when the active list is empty.

Before permanent deletion check the name, archive date and activity count. If names match, reactivate and check the history first. The optional download creates a verified server backup of **all profiles** and downloads an unencrypted copy. Use an encrypted device with cloud sync disabled. Check the file before reopening the confirmation. Enter the exact name and choose **Delete permanently**. This removes the profile, history, notes and replay records from the live database. There is no undo. Existing backups and exports remain intact. Check the profile list after a network error.

## Access

Under Configure select trusted active accounts only. Empty means admins only. Members can view, add, edit and delete records across **all household profiles** including archived history via API. Only admins manage profiles, back up or export. If necessary allow dashboard access and restrict view visibility to intended users. Visibility grants no API permissions. Verify revocation on the next request. Previously viewed copies and in-flight operations cannot be recalled.

Do not enable member access if household-wide sharing is too broad. Choose a profile on each client. Sessions are shared. Retry uncertain writes within the same card. After closing, review history before re-entering anything. Set device time zone to match HA. Missing and repeated wall times are rejected. Editing other fields preserves the original time.

## Private backup and restore

As admin select Back up database on profile selection or History. Wait for Verified backup. Identify the latest new `/config/family_tracker/family_tracker.sqlite3.v6-*.bak` by time. Repeat if uncertain. These snapshots include replay records even after event deletion. Plan space and retention. Do not assume HA backup coverage. Use a local encrypted removable drive such as BitLocker To Go with cloud sync disabled. Compare source and copied SHA-256 digests, disconnect the drive and store recovery material separately. Yellow database and snapshots are plaintext. Restrict physical access, shares, system backups and add-ons.

From the matching source checkout or extracted release archive on an isolated Python 3.14 computer, place the copy in backup.bak and run the following. Destination must be absent. Discard failed results. Schema, indexes, integrity, relations and every table row are checked.

```sh
python -I custom_components/family_tracker/restore.py backup.bak restored
```

Copy the resulting folder as config/family_tracker on a stopped isolated instance with no data directory. Compare profiles, histories, open sessions and totals at the same time. Never overwrite the active database. For a rollback specifically to 0.7 stop Core, preserve a verified backup, restore 0.7 component, JS and resource URL, retain schema 6 and restrict the dashboard to admins. Older service trace exposure returns. For earlier schemas restore matching code and snapshot into a fresh location.

## CSV

As admin use History > Export or choose an archived profile from the initial export dialog. Start is inclusive and end exclusive by event start. Includes all associated children regardless of paging or history filters. UTC, local offsets, units, IDs and revisions are included. Import comma-separated UTF-8 as text with formula conversion disabled. Unsafe prefixes are protected and line breaks escaped. Use an encrypted computer without download sync, verify file completion and remove unneeded copies. CSV is unsuitable for restoration.
