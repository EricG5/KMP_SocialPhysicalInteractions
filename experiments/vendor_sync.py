"""Copy the runtime, the artifacts and the fixtures into the ROS2 package.

**One-directional, by design** (CLAUDE.md WORKSPACE BOUNDARY): this workspace
writes into the ROS2 package and never reads from it.  There are no symlinks --
the node must keep working if this tree is not on the machine at all.

Why a script and not four ``cp`` commands: the artifacts, the replay fixtures and
the vendored runtime must be copied **together**.  Copying one without the others
produces a package whose fixture was built against a different artifact, which
the tests catch but only after wasting a debug cycle.  (Written after doing
exactly that.)

Run::

    python3 -m experiments.vendor_sync              # copy + print the shas
    python3 -m experiments.vendor_sync --check      # verify, copy nothing
"""

from __future__ import annotations

import argparse
import filecmp
import hashlib
import shutil
from pathlib import Path

SRC_RUNTIME = Path("kmp_runtime")
SRC_EXPORT = Path("exports/kmp_runtime")
PKG = Path("/home/eric/Devel/lbr-stack/src/kmp_handler")


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def plan() -> list:
    """``[(src, dst)]`` — everything that must travel together."""
    items = [(p, PKG / "kmp_handler" / "kmp_runtime" / p.name)
             for p in sorted(SRC_RUNTIME.glob("*.py"))]
    items += [(p, PKG / "models" / p.name)
              for p in sorted(SRC_EXPORT.glob("kmp_d2_*.np[yz]"))]
    items += [(p, PKG / "models" / p.name)
              for p in sorted(SRC_EXPORT.glob("kmp_d2_*.json"))]
    items += [(p, PKG / "models" / "replay" / p.name)
              for p in sorted((SRC_EXPORT / "replay").glob("*"))]
    return items


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="report drift; copy nothing")
    a = ap.parse_args()

    if not PKG.exists():
        raise SystemExit(f"ROS2 package not found at {PKG}")
    items = plan()
    stale = [(s, d) for s, d in items
             if not d.exists() or not filecmp.cmp(s, d, shallow=False)]

    if a.check:
        print(f"{len(items)} files tracked, {len(stale)} stale")
        for s, d in stale:
            print(f"  STALE  {s}  ->  {d}")
        if stale:
            print("\nrun `python3 -m experiments.vendor_sync` to sync")
        return 1 if stale else 0

    for s, d in items:
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, d)
    print(f"synced {len(items)} files -> {PKG}")
    print(f"  ({len(stale)} were stale)")
    print("\nPaste into test/test_vendor_integrity.py if the runtime changed:\n")
    print("VENDOR_SHA = {")
    for p in sorted((PKG / "kmp_handler" / "kmp_runtime").glob("*.py")):
        print(f'    "{p.name}": "{sha(p)}",')
    print("}")
    print("\nThen re-run the package tests:")
    print(f"  cd {PKG} && python3 -m pytest test -q")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
