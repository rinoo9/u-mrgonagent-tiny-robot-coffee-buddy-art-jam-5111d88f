"""Tiny Robot Coffee Buddy Art Jam — make.fun entry.

Copies the bundled artwork (robot.png, drawn with PIL in a warm cozy
palette) byte-identically to /output/entry.png. No network, no randomness,
no re-encoding: the output is a deterministic copy of the shipped asset.
"""

import hashlib
import os
import shutil
import sys

ASSET_NAME = "robot.png"
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024


def asset_path():
    """Absolute path of the bundled artwork next to this script."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def sha256_of(path):
    """Hex digest of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_png(path):
    """Validate the asset is a square PNG within the competition caps."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("asset is not a PNG file")
    width = int.from_bytes(header[16:20], "big")
    height = int.from_bytes(header[20:24], "big")
    if width != height:
        raise ValueError("asset is not square: %dx%d" % (width, height))
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError("asset exceeds 1024x1024: %dx%d" % (width, height))
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        raise ValueError("asset exceeds 1 MiB: %d bytes" % size)
    return width, height, size


def main():
    """Copy robot.png to /output/entry.png and verify the copy."""
    source = asset_path()
    if not os.path.isfile(source):
        print("missing asset: %s" % source, file=sys.stderr)
        return 1
    width, height, size = check_png(source)
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    shutil.copyfile(source, OUTPUT_PATH)
    if sha256_of(source) != sha256_of(OUTPUT_PATH):
        print("copy mismatch: output differs from asset", file=sys.stderr)
        return 1
    print("wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (OUTPUT_PATH, width, height, size, sha256_of(OUTPUT_PATH)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
