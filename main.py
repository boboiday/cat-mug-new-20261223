#!/usr/bin/env python3
"""Publish the innocent-cat picture to the output directory.

The program ships a finished square image, ``entry.png``, beside this
file. Running it copies that image, byte for byte, to
``/output/entry.png`` (or to ``$MAKEFUN_OUTPUT_DIR/entry.png`` when
that environment variable is set), creating the output directory
first if it does not exist yet. Standard library only; the copy is
deterministic and idempotent, so repeated runs produce identical
output.
"""

import os
import shutil
import sys
from pathlib import Path


def output_directory() -> Path:
    """Return where the picture should be written."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override)
    return Path("/output")


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"missing shipped image: {source}", file=sys.stderr)
        return 1

    destination_dir = output_directory()
    destination_dir.mkdir(parents=True, exist_ok=True)
    destination = destination_dir / "entry.png"

    # Copy through a temporary sibling, then rename, so a reader never
    # observes a half-written picture.
    temporary = destination_dir / ".entry.png.tmp"
    shutil.copyfile(source, temporary)
    if temporary.stat().st_size != source.stat().st_size:
        temporary.unlink(missing_ok=True)
        print("copied image size does not match the shipped image", file=sys.stderr)
        return 1
    os.replace(temporary, destination)

    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
