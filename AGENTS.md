# Development guidelines

- Read README.md and docs/ before each change. Work on one ticket per branch and open a pull request. Never modify production.
- Write documentation, code comments, docstrings, commit messages, issues, pull requests, reviews, GitHub comments and release notes in English. Keep localized UI strings and localization tests in their target languages.
- Place code in custom_components/family_tracker and tests in tests. Follow the target Home Assistant version's conventions and prefer public APIs. Provide French and English translations and visual editor action descriptions.
- Never modify Recorder. Isolate persistence and run disk operations outside the event loop. Parameterize queries, serialize writes and release resources on unload.
- Use synthetic data only. Never include health data, personal identifiers, backups, secrets or tokens in Git, logs, diagnostics or CI. Never export measurements to third parties.
- Test errors and restarts. Add a regression test for each fix. Run pytest and the configured style checks. Report versions, results, skipped checks and blockers. Update the documentation.
- Back up and test restoration before migration. Reject newer schemas. Never silently recreate a damaged database. Retain data when removing the integration.
- Never generate medical advice or diagnostic alerts. Use plain Quebec French for French UI text. Avoid em dashes.

- Branch each ticket from dev and target dev. Only promote dev to main through a release PR. Keep distribution link-only and never submit to the default catalog.
