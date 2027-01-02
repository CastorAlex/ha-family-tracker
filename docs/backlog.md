# Backlog and acceptance criteria

| Version | Ticket | Expected behavior |
|---|---|---|
| 0.1 | FT-01 | Load, unload and reload in English and French. Reject a second entry. Pin HA in CI. |
| 0.1 | FT-02 | Create a temporary database and reopen without loss. Simulate failed writes and unknown schemas without overwriting data. |
| 0.1 | FT-03 | Create two synthetic profiles. Rename and archive the first. Verify IDs and status after restart. |
| 0.2 | FT-04 | Start at 10:00, stop at 10:00:45 and restart at 10:05. Expect 45 seconds and a five-minute interval. Concurrent starts leave one open session. |
| 0.2 | FT-05 | Record three movements and undo the last. Verify two timestamps after restart. |
| 0.3 | FT-06 | Record identical pressures at different times with and without pulse. Verify profile separation. |
| 0.4 | FT-07 | Switch sides and finish nursing on another device. Count one feed. Exclude expressed milk from consumption. |
| 0.5 | FT-08 | Count one mixed diaper. Split sleep from 23:30 to 00:30 equally across ordinary days. |
| 0.6 | FT-09 | Correct and delete an event. Check aggregates, stale edit rejection and both clock changes. |
| 0.7 | FT-10 | Test two phones, timer recovery after reopening, explicit network failure and duplicate-free retry. |
| 1.0 | FT-11 | Check direct and indirect access. Restore on another instance and compare records. Test export and rollback with compatible storage. |
| 1.0.x | FT-12 | Select English or French on the card and check Quebec French pediatric terms on mobile. |
| 1.0.x | FT-13 | Rename, archive, reactivate and permanently delete a profile from the card. |
| Development | FT-14 | Review repository and GitHub text in English. Verify the archive includes the English guides and both UI translations. |
| 1.1.0 | FT-15 | Verify dev promotion, stable releases and installation by link with the bundled dashboard. |
| 1.2.0 | FT-16 | Log feeds and sleep starts without measuring volume or duration. |
| 1.2.0 | FT-17 | Remember a default profile per account and browser. |
| 1.2.0 | FT-18 | Verify the combined release archive and promote dev through a release PR. |

Use synthetic data only. Postpone deployment if access or restoration checks fail.
