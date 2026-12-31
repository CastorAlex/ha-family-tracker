"""Offline restore from the verified distribution. Never invoked by HA."""

import argparse
from pathlib import Path
import sys
from types import ModuleType


def main():
    parser = argparse.ArgumentParser(description="Verify and restore into a NEW directory.")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    # Load the pure repository without starting Home Assistant or loading its config.
    package = ModuleType("offline_family_tracker")
    package.__path__ = [str(Path(__file__).resolve().parent)]
    sys.modules[package.__name__] = package
    from offline_family_tracker.transfer import restore

    try:
        restore(args.source, args.destination)
    except Exception:
        parser.exit(1, "Restore failed. Do not use the destination.\n")
    print("Verified SQLite restore OK")


if __name__ == "__main__":
    main()
