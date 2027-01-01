# Family Tracker 1.0.0 | Private Yellow installation

Target tested in CI with Home Assistant Core 2026.10.4 and Python 3.14.2, SQLite schema 6. Use two test accounts and synthetic profiles and complete the [acceptance checklist](acceptance.md) first. Physical Yellow and phone testing is pending.

1. On a trusted computer download the family-tracker-1.0.0 artifact from a successful Tests run on the intended private main commit. Extract the outer wrapper and compare the inner archive’s SHA-256 with both the package job log and checksum file using `Get-FileHash .\family-tracker-1.0.0.zip` or `sha256sum -c family-tracker-1.0.0.zip.sha256`. Stop on mismatch. This assumes a trusted repository and runner. To rebuild run `python build_release.py` from the checkout. No HACS or GitHub token on HA.
2. Before upgrades make and restore a verified backup as below. For earlier versions stop Core and preserve the entire data directory including sidecars, previous component and JS. Test on an isolated copy. Schema 6 is unchanged from 0.7. Earlier migrations create a separate snapshot. Remove previous family_tracker service calls from scripts, buttons, developer tools and automations. Never run an older card alongside 1.0. Version 1.0 uses private authenticated POST requests only.
3. Extract the verified inner ZIP locally. Use a restricted HA OS configuration share such as Samba on a private network. Replace only `/config/custom_components/family_tracker` with the new component. Leave `/config/family_tracker` untouched. Copy only family-tracker.js to `/config/www/family-tracker/family-tracker.js`. This public path is for code only. Disable sharing after use.
4. Restart Core and add Family Tracker under Settings > Devices & services or retain the existing entry. Verify manifest version 1.0.0 and successful startup. In advanced dashboard resources add or update a single JavaScript module `/local/family-tracker/family-tracker.js?v=1.0.0`. Reopen clients and clear frontend cache if needed.
5. Create a separate blank Family dashboard for administrators. Use this configuration only in its raw editor.

```yaml
title: Family
views:
  - title: Family
    path: family
    type: panel
    cards:
      - type: custom:family-tracker-card
```

## Profile management

Use the gear next to the profile selector to create, rename or archive profiles as an administrator. Finish running activities first. Archiving hides the profile on all dashboards. Select **Refresh** on other devices. Expand **Archived profiles** to reactivate a profile with its history, even when the active list is empty.

Before permanent deletion check the name, archive date and activity count. If names match, reactivate and check the history first. The optional download creates a verified server backup of **all profiles** and downloads an unencrypted copy. Use an encrypted device with cloud sync disabled. Check the file before reopening the confirmation. Enter the exact name and choose **Delete permanently**. This removes the profile, history, notes and replay records from the live database. There is no undo. Existing backups and exports remain intact. Check the profile list after a network error.

## Access

Under Configure select trusted active accounts only. Empty means admins only. Members can view, add, edit and delete records across **all household profiles** including archived history via API. Only admins manage profiles, back up or export. If necessary allow dashboard access and restrict view visibility to intended users. Visibility grants no API permissions. Verify revocation on the next request. Previously viewed copies and in-flight operations cannot be recalled.

Do not enable member access if household-wide sharing is too broad. Choose a profile on each client. Sessions are shared. Retry uncertain writes within the same card. After closing, review history before re-entering anything. Set device time zone to match HA. Missing and repeated wall times are rejected. Editing other fields preserves the original time.

## Private backup and restore

As admin select Back up database on profile selection or History. Wait for Verified backup. Identify the latest new `/config/family_tracker/family_tracker.sqlite3.v6-*.bak` by time. Repeat if uncertain. These snapshots include replay records even after event deletion. Plan space and retention. Do not assume HA backup coverage. Use a local encrypted removable drive such as BitLocker To Go with cloud sync disabled. Compare source and copied SHA-256 digests, disconnect the drive and store recovery material separately. Yellow database and snapshots are plaintext. Restrict physical access, shares, system backups and add-ons.

From the extracted ZIP root on an isolated Python 3.14 computer, place the copy in backup.bak and run the following. Destination must be absent. Discard failed results. Schema, indexes, integrity, relations and every table row are checked.

```sh
python -I custom_components/family_tracker/restore.py backup.bak restored
```

Copy the resulting folder as config/family_tracker on a stopped isolated instance with no data directory. Compare profiles, histories, open sessions and totals at the same time. Never overwrite the active database. For rollback stop Core, preserve a verified backup, restore 0.7 component, JS and resource URL, retain schema 6 and restrict the dashboard to admins. Older service trace exposure returns. For earlier schemas restore matching code and snapshot into a fresh location.

## CSV

As admin use History > Export or choose an archived profile from the initial export dialog. Start is inclusive and end exclusive by event start. Includes all associated children regardless of paging or history filters. UTC, local offsets, units, IDs and revisions are included. Import comma-separated UTF-8 as text with formula conversion disabled. Unsafe prefixes are protected and line breaks escaped. Use an encrypted computer without download sync, verify file completion and remove unneeded copies. CSV is unsuitable for restoration.
