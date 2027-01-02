# Family Tracker development

Read the [development guidelines](../AGENTS.md), [specification](specifications.md), [backlog](backlog.md) and [changelog](../CHANGELOG.md). Write documentation, code comments and GitHub discussions in English. The interface supports French and English.

## Local checks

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

## Branches and releases

Start each ticket from dev and open its PR against dev. Only a PR from this repositoryâ€™s dev branch may target main. Use a merge commit and retain dev. For release preparation, update the manifest, card header, version tests, guides and changelog on dev through a ticket PR. A stable version increase is required.

Require promotion, test, browser and package checks on both protected branches. On main, after the tests and checksum pass, CI verifies the merged PR and publishes a GitHub release tagged vX.Y.Z at the tested commit. The attached archive is for recovery. Marketplace installs the component from the tagged source tree. Do not submit this repository to the default catalog. Anyone can find a public repository on GitHub.

The historical [action descriptions](legacy-services.yaml) are reference material for pre-1.0 versions only.
