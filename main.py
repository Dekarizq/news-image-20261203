#!/usr/bin/env python3
"""Publish the bundled front page for the 3 December 2026 news-image bounty.

make.fun's "Sum up 3 December's world news in one image" asks for a single
image that captures the day. The artwork itself — a newspaper front page
titled "The World Today" — already lives in this repository as ``image.png``;
this little script is only the delivery mechanism that hands those exact
bytes to the grader.

What the front page shows, for the record: Kim Jong Un's first state
visit to China in fifteen years, meeting Xi Jinping in Beijing; the
Russian strikes on Kyiv that killed 24 people and damaged the German
embassy; India's Lok Sabha passing the delimitation and women's
reservation bills; a migrant boat capsizing off Mauritania with hundreds
feared dead; a winter storm flooding California; and the Epstein files
bill on its way to the president's desk, with Estonia's border closure,
Gukesh's Game 7 draw, the India–New Zealand Test draw and China's
space-weapon test running in the ticker.

The script is deliberately boring: pure standard library, no network,
no clock, no randomness. It reads the bundled PNG, checks that it is
really a PNG of an allowed size, and writes it to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (falling back to ``/output/entry.png``).
Because the bytes are fixed, every run produces an identical file.
"""

import os
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_SIDE = 1024          # bounty limit: at most 1024x1024 pixels
MAX_FILE_BYTES = 1024 * 1024  # bounty limit: at most 1 MiB on disk

# Path of the bundled artwork, next to this script.
HERE = os.path.dirname(os.path.abspath(__file__))
BUNDLED_ART = os.path.join(HERE, "image.png")


def fail(message: str) -> int:
    """Print an error and report failure."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def load_bundled_art() -> bytes | None:
    """Read the bundled front page, or None if it is missing/invalid.

    Guards, in order: the file must exist, it must start with the PNG
    signature, it must declare dimensions within the bounty limits in
    its IHDR chunk, and it must fit under the 1 MiB file limit.
    """
    if not os.path.isfile(BUNDLED_ART):
        print(f"error: bundled image not found: {BUNDLED_ART}", file=sys.stderr)
        return None

    with open(BUNDLED_ART, "rb") as handle:
        payload = handle.read()

    if not payload:
        print("error: bundled image is empty", file=sys.stderr)
        return None

    if not payload.startswith(PNG_MAGIC):
        print("error: bundled image does not start with the PNG signature",
              file=sys.stderr)
        return None

    if len(payload) < 24:
        print("error: bundled image is too short to hold a PNG header",
              file=sys.stderr)
        return None

    # The IHDR chunk holds width and height as big-endian 32-bit ints
    # right after the 8-byte signature and the 8-byte chunk header.
    pic_width = int.from_bytes(payload[16:20], "big")
    pic_height = int.from_bytes(payload[20:24], "big")
    if pic_width > MAX_SIDE or pic_height > MAX_SIDE:
        print(
            f"error: bundled image is {pic_width}x{pic_height}, "
            f"over the {MAX_SIDE}x{MAX_SIDE} limit",
            file=sys.stderr,
        )
        return None

    if len(payload) > MAX_FILE_BYTES:
        print(
            f"error: bundled image is {len(payload)} bytes, "
            f"over the {MAX_FILE_BYTES} byte limit",
            file=sys.stderr,
        )
        return None

    return payload


def publish(payload: bytes) -> int:
    """Write the artwork to the grader's output directory.

    The destination directory is created if needed (the grader may hand
    us a fresh one), and the written file is read back and compared
    byte-for-byte so a truncated write can never pass as success.
    """
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, "entry.png")

    with open(target_path, "wb") as handle:
        handle.write(payload)

    with open(target_path, "rb") as handle:
        written = handle.read()
    if written != payload:
        return fail("written output does not match the bundled image")

    return 0


def run() -> int:
    """Load the bundled front page and publish it."""
    payload = load_bundled_art()
    if payload is None:
        return 1
    return publish(payload)


if __name__ == "__main__":
    sys.exit(run())
