# Family Tracker 0.7.0 | FT-10

Use only the matching development release on an isolated Home Assistant instance with synthetic data. Version 1.0 removed these HA services. Legacy traces may retain parameters and responses. Before upgrading, stop the test instance, preserve the component and entire data directory separately and verify that the copy opens in isolation.

## Test installation

Keep an offline copy of 0.6 and its database. Install the 0.7 component and restart. SQLite stays at schema 6.

1. Copy only custom_components/family_tracker/family-tracker.js to www/family-tracker/family-tracker.js. This path is public.
2. In advanced mode open Settings > Dashboards > Resources. Register one JavaScript module at `/local/family-tracker/family-tracker.js?v=0.7.0` and reload. For YAML-managed resources add the same module there.
3. Create a new blank administrator-only Family dashboard. Use its raw configuration editor.

```yaml
title: Family
views:
  - title: Family
    path: family
    type: panel
    cards:
      - type: custom:family-tracker-card
```

For a manual card on an empty view, use `type: custom:family-tracker-card`.

## Two-device walkthrough

1. Sign in as different administrators. Use French and light mode on A, English and dark mode on B. Create two synthetic profiles.
2. In Baby start nursing on the left, switch sides and choose the same profile on B. Wait for refresh and finish on B. Reopen a running timer and check elapsed time.
3. Add a bottle with milk type and mL, a mixed diaper and a pumping session. Check totals and separation from the other profile. Test sleep and the Health activities.
4. Backdate an entry. Filter History by type and date, browse more than ten entries and test conflicting edits and confirmed deletion. Compare statistics.
5. Disconnect, verify the warning and reconnect. Retry a lost response in the same card to reuse its ID. Do not reload during retry. After closing, review history before entering anything again.
6. Check labels, keyboard focus and one-handed input on a small screen. Verify rejection for a regular account.

## Behavior and limits

This release uses authenticated HA WebSocket action responses without external services or health entities. Profile selections and pending requests stay in client memory. Avoid detailed transport traces and automations retaining responses. Administrators share all profiles. Local selection provides no access restriction.

Baby and Health refresh about every six seconds while visible and available. Refresh statistics and history manually after changes elsewhere. Match the device zone to HA and avoid ambiguous local times. The card cannot choose between repeated times. [Version 0.6 actions](version-0.6.md) accept explicit offsets.

## Reproducible tests

Run the [Linux checks](version-0.1.md#reproducible-tests). In a separate Playwright 1.56.0 environment run `python -m playwright install chromium`, create .tools and run `python tests/browser_check.py .tools`. Windows uses Edge and tzdata. Keep synthetic mobile and desktop previews local.

Two browser contexts share temporary SQLite storage with simulated transport. HA tests cover the server separately. Physical two-phone tests remain pending.

## Rollback

Remove only the new dashboard, its resource and the www module copy. Stop the test instance and preserve the complete directory. Restore the 0.6 component with compatible schema 6, restart and compare profiles, sessions and history.
