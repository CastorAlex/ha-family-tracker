# Family Tracker 0.1.0 | FT-01 to FT-03

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses.

## Setup

SQLite schema 1 and HA entry version 1. The target uses probatio for validation and Python's built-in SQLite. See the HA [configuration flow](https://github.com/home-assistant/core/blob/2026.10.4/homeassistant/components/shopping_list/config_flow.py) and [service validation](https://github.com/home-assistant/core/blob/2026.10.4/homeassistant/helpers/service.py).

1. Copy custom_components/family_tracker into a fresh test configuration under custom_components and restart.
2. Open Settings > Devices & services > Add integration. Confirm Family Tracker and verify a second entry is rejected.
3. As an administrator, open Developer tools > Actions. Run the example manually. Actions require responses. Scripts must set `response_variable`.

```yaml
action: family_tracker.create_profile
data:
  label: Test profile A
response_variable: result
```

Expect a profile object with a stable UUID, label and null archived_at. Use `family_tracker.list_profiles` without fields to see all profiles, including archived ones. Creation and `rename_profile` accept labels of 1 to 80 trimmed characters. Duplicate names have distinct IDs. Supply profile_id to rename or archive_profile. Archiving is idempotent, records UTC time and prevents renaming.

## Persistence and errors

The configuration-relative path `family_tracker/family_tracker.sqlite3` is independent of the entry ID, www, Git and Recorder. Removal and reconfiguration preserve profiles. Each executor job opens and closes its connection. A lock serializes transactions and shutdown. SQLite uses its default journal and explicit transactions. Writes return after commit or roll back with translated errors. The integration omits SQL and profile contents from HA logs.

Reject empty, damaged, newer or unexpected schemas. Actions cannot recreate a database removed after loading. Interrupted initialization requires explicit intervention. There is no automatic migration or repair.

## Reproducible tests

On Ubuntu 24.04 use Python 3.14.2, pytest-homeassistant-custom-component 0.13.375, HA 2026.10.4 and Ruff 0.14.14.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m pip check
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
```

The fixtures use fresh temporary directories. A no-op replaces only the unused Bluetooth fixture targeting the missing habluetooth.util.recover_adapter. Tests check Bluetooth stays unloaded and exercise real HA configuration, translations, actions and SQLite.

The original Linux run passed 30 tests, dependency checks and Ruff. On Windows with SQLite 3.50.4, run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -q tests/test_storage.py` in a compatible shell. The original run passed 19 tests with two asyncio warnings. Windows lacks fcntl for HA. No production, browser or phone tests ran.

## Limits and rollback

This version stores profiles only. Administrator checks do not establish indirect access protection or HA backup coverage. Unload and stop before copying the whole data directory. Verify the copy on an isolated instance. Remove the component and restart to uninstall. Retain data separately. To restore 0.1 use matching code and a schema 1 copy in a fresh location. The preceding documentation-only revision contains no component. Do not merge or deploy automatically.
