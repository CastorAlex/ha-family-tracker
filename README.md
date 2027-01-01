# Family Tracker 1.0.0

Family Tracker is a local household journal for Home Assistant. Its mobile dashboard tracks feeding, pumping, diapers, sleep, contractions, movements and blood pressure. You can correct records and review totals. The integration provides no medical advice.

**Use synthetic data until the [Yellow and two-phone checklist](docs/acceptance.md) passes.** Authorized household members share access to all profiles. Review the [access and storage audit](docs/audit-1.0.md) before enabling access.

## Getting started

Follow the [installation, backup and rollback guide](docs/installation.md). When upgrading from 0.7, replace the component and dashboard JavaScript together. Version 1.0 uses authenticated POST requests. The service examples in the 0.1 to 0.7 guides only work with their original versions.

Administrators can open **Manage profiles** from the gear beside the profile selector. Archiving hides a profile across devices and keeps its history. Only archived profiles can be permanently deleted. Read the [backup precautions](docs/installation.md#profile-management) first.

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

CI runs on pull requests to main and pushes to main. The package job verifies the archive checksum after both test jobs pass.
