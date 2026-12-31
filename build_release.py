"""Build from an explicit allowlist. No recursive copy of the working tree."""

import hashlib
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).parent
COMPONENT = "custom_components/family_tracker/"
FILES = [
    COMPONENT + name
    for name in (
        "__init__.py activities.py care.py config_flow.py const.py corrections.py "
        "family-tracker.js journal.py manifest.json pressure.py restore.py schema.py storage.py "
        "strings.json transfer.py translations/en.json translations/fr.json"
    ).split()
] + ["docs/installation-fr.md", "docs/installation-en.md", "docs/recette.md"]


def build():
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name in sorted(FILES):
            path = ROOT / name
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT.resolve()):
                raise ValueError(name)
            content = path.read_text(encoding="utf8").encode()
            if name.endswith(".py"):
                compile(content, name, "exec")
            if name.endswith(".json"):
                json.loads(content)
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, content)
    with zipfile.ZipFile(output) as archive:
        assert archive.namelist() == sorted(FILES)
        assert archive.testzip() is None
        version = json.loads(archive.read(COMPONENT + "manifest.json"))["version"]
        assert version == "1.0.0" and version.encode() in archive.read(
            COMPONENT + "family-tracker.js"
        )
    return output.getvalue()


if __name__ == "__main__":
    data = build()
    if data != build():
        raise ValueError("Unstable build")
    target = ROOT / "dist" / "family-tracker-1.0.0.zip"
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    target.with_suffix(".zip.sha256").write_bytes(f"{digest}  {target.name}\n".encode())
    print(digest)
