# Family Tracker 1.2.2

Family Tracker is a local household journal for Home Assistant. Its mobile dashboard tracks feeding, pumping, diapers, sleep, contractions, movements and blood pressure. You can correct records and review totals. The integration provides no medical advice.

**Use synthetic data until the [Yellow and two-phone checklist](docs/acceptance.md) passes.** Authorized household members share access to all profiles. Review the [access and storage audit](docs/audit-1.0.md) before enabling access.

## Set up the dashboard

If you are upgrading, [back up and test restoration](docs/installation.md#private-backup-and-restore) before installing the update.

1. On Home Assistant 2026.11 or later, open **Marketplace > Add from link** as an administrator. Enter `https://github.com/CastorAlex/ha-family-tracker` and download the stable release. On 2026.10, follow the [HACS instructions](docs/installation.md).
2. Restart Home Assistant. For a new installation, add **Family Tracker** under **Settings > Devices & services**.
3. Register `/family_tracker/family-tracker.js` once as a JavaScript module under dashboard resources. Reload the browser and use the [Family dashboard configuration](docs/installation.md) on a new, blank dashboard.
4. Use the gear beside the profile selector to open **Manage profiles** and create a test profile. Select it to start recording.

Access starts with administrators only. To share the dashboard, review [account permissions](docs/installation.md#access). Each authorized member can view, edit and delete entries across all profiles.

## Record a feed, diaper change or sleep

On the **Baby** tab, use **Advanced mode** (the default) for timers and detailed entries.

Select **Simple mode** to log a feed or the start of sleep with one tap. Each tap saves the current time. A feed counts once without adding any milk volume. A sleep start has no duration and needs no wake-up entry. Finish any running nursing or sleep timer first.

In Simple mode, choose **Bottle** to record the milk type and volume in mL. For a diaper change, tap **Wet**, **Dirty** or **Both**. **Both** records a single diaper.

Set `mode: simple` in the card configuration to start in this mode. Your last manual selection takes precedence for this Home Assistant account in this browser until you clear site data.

## Review or correct an entry

Open **History** for the selected profile. Filter by period and activity, then select an entry to correct it. You can also add a missed entry with its original time. If a connection drops, check History before recording the same event again.

## Default profile

Select a profile and choose **Open this profile by default** at the bottom of the Baby tab. This applies to your Home Assistant account in this browser. Switching profiles does not replace the default unless you press the button again on another profile. On the saved profile, choose **Clear default profile** to return to the picker on startup.

If the saved profile is archived or deleted, choose another one. Clearing site data also clears the preference.

## Dashboard language

The card follows Home Assistant's language, including Canadian French. The FR or EN button overrides that choice until reload. To set a default, use this configuration with `en` for English or `fr` for French.

```yaml
type: custom:family-tracker-card
language: en
```

## Manage profiles and data

Administrators can archive a profile to hide it on all devices and keep its history. To restore it, open **Manage profiles > Archived profiles**. Only archived profiles can be permanently deleted. Read the [deletion precautions](docs/installation.md#profile-management) first.

Use [database backups](docs/installation.md#private-backup-and-restore) for recovery. A [CSV export](docs/installation.md#csv) lets you review entries in a spreadsheet but cannot restore the journal.

[Release notes](CHANGELOG.md) · [Development guide](docs/Development.md)
