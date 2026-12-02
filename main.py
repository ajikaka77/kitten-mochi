#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown entry.

Ships a single AI-generated kitten picture (assets/entry.png) to an output
directory. The picture is treated as an opaque asset: it is copied byte for
byte and validated, never decoded or modified.
"""

import os
import shutil
import sys

# Where the shipped picture lives, relative to this file.
ASSET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "entry.png")

# Maximum accepted size for the shipped picture (1 MiB).
MAX_SIZE = 1048576

# The 8-byte PNG signature every PNG file must start with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def parse_png_size(data):
    """Return (width, height) parsed from the IHDR chunk, or None if invalid."""
    if not data.startswith(PNG_SIGNATURE):
        return None
    if len(data) < 24:
        return None
    # After the 8-byte signature: 4-byte length, 4-byte "IHDR", then width/height.
    if data[12:16] != b"IHDR":
        return None
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def main():
    """Locate the asset, copy it to the output dir, and validate the result."""
    if not os.path.isfile(ASSET_PATH):
        print(f"error: missing asset at {ASSET_PATH}", file=sys.stderr)
        return 2

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    output_path = os.path.join(output_dir, "entry.png")

    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(ASSET_PATH, "rb") as src, open(output_path, "wb") as dst:
            shutil.copyfileobj(src, dst)
    except OSError as exc:
        print(f"error: cannot write output to {output_path}: {exc}", file=sys.stderr)
        return 1

    with open(output_path, "rb") as f:
        data = f.read()

    size = len(data)
    size_info = parse_png_size(data)
    if size_info is None:
        raise SystemExit("error: output is not a valid PNG (bad signature or IHDR chunk)")
    width, height = size_info
    if (width, height) != (1024, 1024):
        raise SystemExit(f"error: expected 1024x1024, got {width}x{height}")
    if size > MAX_SIZE:
        raise SystemExit(f"error: output too large ({size} bytes > {MAX_SIZE})")

    print(f"entry.png {width}x{height} {size} bytes -> {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
