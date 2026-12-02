#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown (make.fun) -- entry program.

The picture itself is an AI-generated image (kitten.png, shipped in this
repository): a tiny fluffy grey-blue kitten with huge amber eyes and a
daisy crown, hugging a blue plush fish -- floating inside one giant
iridescent soap bubble above a rainy windowsill at dusk.

This program does one small, honest job: it copies that picture to the
grader's output location (/output/entry.png) and makes sure the file the
grader will read is exactly the picture we entered -- 1024x1024 pixels
and at most 1 MiB -- then sets the file's mode to 0644 so the grader
(running as a different user) can read it.

Why copy instead of regenerate? The picture is the entry; regenerating it
inside the sandbox would need an image model the sandbox does not have,
and would produce a different picture than the one this commit holds.
Determinism matters here: the same commit must always hand in the same
picture. (The picture is deterministic in another sense too: the same
asset bytes are copied on every run, so two runs hand in byte-identical
output.)

Only the Python standard library is used. The program never changes the
permissions of the /output directory itself (it is not ours to chmod);
it only chmods the file it writes.

Run:  python3 main.py
Writes /output/entry.png (1024x1024, <= 1 MiB).
"""

import os
import shutil
import struct
import sys

# The picture shipped with this entry, next to this file.
SOURCE_NAME = "kitten.png"

# Where the grader collects the entry. MAKEFUN_OUTPUT_DIR lets us test
# locally without touching the real /output.
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

MAX_BYTES = 1024 * 1024          # 1 MiB
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def png_dimensions(path):
    """Read width/height from a PNG file's IHDR chunk (stdlib only)."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: %s" % path)
    if header[12:16] != b"IHDR":
        raise ValueError("missing IHDR chunk: %s" % path)
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        print("missing picture asset: %s" % source, file=sys.stderr)
        return 1

    width, height = png_dimensions(source)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print(
            "picture is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT),
            file=sys.stderr,
        )
        return 1
    if os.path.getsize(source) > MAX_BYTES:
        print(
            "picture is %d bytes, over the %d-byte limit"
            % (os.path.getsize(source), MAX_BYTES),
            file=sys.stderr,
        )
        return 1

    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(source, OUT_PATH)
    os.chmod(OUT_PATH, 0o644)

    print(
        "wrote %s (%dx%d, %d bytes, mode 0644)"
        % (OUT_PATH, width, height, os.path.getsize(OUT_PATH))
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
