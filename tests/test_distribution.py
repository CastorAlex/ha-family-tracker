"""Check distribution metadata and reject non-stable versions."""

import json

import pytest

import build_release as release


def test_marketplace():
    component = release.ROOT / release.COMPONENT
    manifest = json.loads((component / "manifest.json").read_text())
    marketplace = json.loads((release.ROOT / "hacs.json").read_text())
    assert marketplace["name"] == manifest["name"]
    assert manifest["issue_tracker"] == manifest["documentation"] + "/issues"
    assert (component / "brand/icon.png").read_bytes().startswith(b"\x89PNG")
    assert f"## {release.version()}\n" in (release.ROOT / "CHANGELOG.md").read_text(encoding="utf8")
    assert set(release.FILES) == {
        p.relative_to(release.ROOT).as_posix()
        for p in component.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    } | {"docs/installation.md", "docs/acceptance.md"}


@pytest.mark.parametrize("value", ["1.1.0-beta", "01.0.0", "1.0", "1.1.0\n"])
def test_reject_invalid_version(monkeypatch, tmp_path, value):
    monkeypatch.setattr(release, "ROOT", tmp_path)
    component = tmp_path / release.COMPONENT
    component.mkdir(parents=True)
    (component / "manifest.json").write_text(json.dumps({"version": value}))
    with pytest.raises(ValueError):
        release.version()
