# FT-11 | Access and storage audit

This review covers Home Assistant 2026.10.4 source and isolated tests. It assumes a trusted host, administrators, installed add-ons and authenticated browser. It does not independently audit a deployed installation.

| Channel | Design | Evidence and remaining checks |
|---|---|---|
| Services, scripts and automations | Service parameters can reach the event bus before handler authorization. Version 1.0 removes all service registrations. Never send measurements through automations, including old service calls. | tests/ha/test_integration.py checks the registry, indirect administrator context, legacy REST and WebSocket calls and absence of card service events. |
| Direct requests | POST /api/family_tracker uses HA header authentication without query parameters. The server rechecks identity, accepts only service and service_data and returns no-store responses. | HA HTTP client tests cover anonymous, unauthorized, member, revoked and administrator access and unload. Handler tests cover inactive accounts. |
| Permissions | HA configuration options require an administrator. Members can read and edit records across all profiles. Only administrators can export CSV, but readers can copy visible data. | Tests check default denial for each command, denial of administrative operations to members and separation by profile ID. |
| States and diagnostics | No entities, custom diagnostics or Recorder changes. Request errors omit values. | Code inspection and tests check states and synthetic markers in logs. Verify active Recorder, traces, system backups and proxies on Yellow. |
| Browser | Only JavaScript belongs in www. Retries stay in memory. The selected Baby mode (simple or advanced) and the optional default profile use separate account-specific localStorage keys. The default saves an opaque profile ID in localStorage under an account-specific key. Account and profile IDs may remain after logout or revocation until site data is cleared. No labels or measurements are saved there. Explicit CSV and full backup downloads use temporary objects. URLs contain no measurements. | tests/browser_check.py uses two contexts, simulated transport and real storage. It checks revocation and browser storage. OS caches, keyboards, screenshots, extensions and download sync remain outside scope. |
| Storage | POSIX directory mode 0700 and file mode 0600. Only new setups can create a missing database. Under lock, backup checks integrity, keys, DDL and every row before renaming .pending to .bak. | tests/test_storage.py covers migration, concurrency, corruption, missing indexes, future schemas, isolated restoration from the ZIP and fixed-time comparisons. Ignore interrupted .pending files. |
| Distribution | The ZIP includes only approved source files and guides. Its digest is separate. No data files are included. | Two identical builds and CRC checks verify consistency. The digest cannot authenticate the GitHub account. |

## Operating limits

Earlier script history and backups remain. Deleting an event leaves its replay response and existing copies. Backups cover the entire household. Members have no per-profile restrictions. Revocation cannot recall received data. Recheck HA account options separately after restoration.

Yellow has not undergone sustained load testing. Backup validation uses an in-memory database and blocks writes. Exports accumulate in memory, so split long periods. After a 15-second timeout, check files or history before retrying. The server may still complete an accepted operation. The integration performs no clinical assessment.

Native HA backup coverage remains unverified. Follow the [separate backup procedure](installation.md#private-backup-and-restore). Disable HTTP body capture, session telemetry and verbose traces. Use protected transport and controlled devices. Complete the [acceptance checklist](acceptance.md).
