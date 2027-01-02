# Family Tracker 1.2.0

Family Tracker is a local household journal for Home Assistant. Its mobile dashboard tracks feeding, pumping, diapers, sleep, contractions, movements and blood pressure. You can correct records and review totals. The integration provides no medical advice.

**Use synthetic data until the [Yellow and two-phone checklist](docs/acceptance.md) passes.** Authorized household members share access to all profiles. Review the [access and storage audit](docs/audit-1.0.md) before enabling access.

## Getting started

Use **Marketplace > Add from link** with `https://github.com/CastorAlex/ha-family-tracker`. This integration is distributed outside the default catalog. Follow the [installation, backup and rollback guide](docs/installation.md). Replace the old dashboard resource once with `/family_tracker/family-tracker.js`. Version 1.0 uses authenticated POST requests. The service examples in the 0.1 to 0.7 guides only work with their original versions.

Administrators can open **Manage profiles** from the gear beside the profile selector. Archiving hides a profile across devices and keeps its history. Only archived profiles can be permanently deleted. Read the [backup precautions](docs/installation.md#profile-management) first.

## Default profile

Select a profile and choose **Open this profile by default** at the bottom of the Baby tab. This applies to your Home Assistant account in this browser. Switching profiles does not replace the default unless you press the button again on another profile. On the saved profile, choose **Clear default profile** to return to the picker on startup.

Only an active profile returned by the authenticated API can open automatically. If the saved profile is archived or deleted, choose another one. Clearing site data also clears the preference.

## Dashboard language

The card follows Home Assistant's language, including Canadian French. The FR or EN button overrides that choice until reload. To set a default, use this configuration with `en` for English or `fr` for French.

```yaml
type: custom:family-tracker-card
language: en
```

## Development

Read the [development guidelines](AGENTS.md), [specification](docs/specifications.md), [backlog](docs/backlog.md) and [changelog](CHANGELOG.md). Write documentation, code comments and GitHub discussions in English. The interface supports French and English.

To reproduce CI on Ubuntu 24.04 with Python 3.14.2, start in a fresh virtual environment.

```sh
python -m pip install -r requirements-test.txt
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
python build_release.py
```

Run the browser checks in a separate environment.

```sh
python -m pip install playwright==1.56.0
python -m playwright install --with-deps chromium
python tests/browser_check.py
```

Start each ticket from dev and open its PR against dev. Only a PR from this repository’s dev branch may target main. Use a merge commit and retain dev. For release preparation, update the manifest, card header, version tests, guides and changelog on dev through a ticket PR. A stable version increase is required.

Require promotion, test, browser and package checks on both protected branches. On main, after the tests and checksum pass, CI verifies the merged PR and publishes a GitHub release tagged vX.Y.Z at the tested commit. The attached archive is for recovery. Marketplace installs the component from the tagged source tree. Do not submit this repository to the default catalog. Anyone can find a public repository on GitHub.

The historical action descriptions in docs/legacy-services.yaml are reference material for pre-1.0 versions only.

## Simple mode

Choose **Bottle** to record the milk type and volume in mL. For a diaper change, tap **Wet**, **Dirty** or **Both**. **Both** records a single diaper.

On the Baby tab, select **Simple mode** to log a feed or the start of sleep with one tap. Each tap saves the current time. A feed counts once without adding any milk volume. A sleep start has no duration and needs no wake-up entry. Use History to correct the time or add an earlier entry. Finish any running nursing or sleep timer first.

Set `mode: simple` in the card configuration to start in this mode. The default is advanced. Switch back with **Advanced mode** for timers and detailed entries.
