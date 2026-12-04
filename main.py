#!/usr/bin/env python3
"""Publish the bundled front page as the competition entry.

The artwork (image.png) ships inside the repository next to this script.
This script does nothing but copy it, byte for byte, into the directory
the grader points at with MAKEFUN_OUTPUT_DIR. It uses only the standard
library, performs no network access, and refuses to publish anything
that does not look like the expected 1024x1024 PNG. The published file
is always named entry.png inside the output directory.
"""

import os
import struct
import sys

ART_NAME = "image.png"
SIZE_LIMIT = 1048576
EXPECTED_DIMS = (1024, 1024)
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def die(message):
    print("entry publisher: " + message, file=sys.stderr)
    raise SystemExit(1)


def artwork_location():
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, ART_NAME)
    if not os.path.isfile(candidate):
        die("bundled artwork not found next to this script: " + ART_NAME)
    return candidate


def check_png(data):
    if len(data) < 33 or data[:8] != PNG_MAGIC:
        die("bundled file is not a PNG image")
    if len(data) > SIZE_LIMIT:
        die("bundled PNG is larger than 1 MiB")
    width, height = struct.unpack(">II", data[16:24])  # IHDR fields
    if (width, height) != EXPECTED_DIMS:
        die("bundled PNG is %dx%d, expected 1024x1024" % (width, height))
    return data


def deliver(data):
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.png")
    with open(target, "wb") as handle:
        handle.write(data)
    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        die("write-back check failed: entry.png differs from the bundle")
    return target


def run():
    path = artwork_location()
    with open(path, "rb") as handle:
        payload = check_png(handle.read())
    target = deliver(payload)
    print("wrote %s (%d bytes)" % (target, len(payload)))


if __name__ == "__main__":
    run()
