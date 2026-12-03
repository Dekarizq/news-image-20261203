"""News in one image: 3 December 2026.

The entry program for make.fun's "Sum up 3 December's world news in
one image" bounty. It writes the bundled front-page image to
``$MAKEFUN_OUTPUT_DIR/entry.png`` (default ``/output/entry.png``).

The image is a newspaper front page summing up Thursday 3 December
2026: Kim Jong Un meets Xi Jinping in Beijing on his first state
visit to China in 15 years; Russian strikes on Kyiv kill 24 and
damage the German embassy; India's Lok Sabha passes the delimitation
and women's reservation bills; a migrant boat capsizes off Mauritania
with hundreds feared dead; a winter storm floods California; the
Epstein files bill heads to Trump's desk — plus Estonia's border
closure, Gukesh's Game 7 draw, the India–New Zealand Test draw and
China's space-weapon test in the ticker.

The program is fully deterministic: it copies fixed bytes from the
repository, makes no network calls and uses no clock or randomness, so
two runs write identical bytes.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "image.png")


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    # Read the bundled bytes and write them to a fresh file, so the
    # output is writable and byte-identical on every run even though
    # the repository is mounted read-only in the grader.
    if not os.path.isfile(SOURCE):
        print(f"missing bundled image: {SOURCE}", file=sys.stderr)
        return 1
    with open(SOURCE, "rb") as src:
        data = src.read()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        print("bundled image is not a PNG", file=sys.stderr)
        return 1
    # Parse the PNG IHDR (no image library needed) and enforce the
    # bounty limits: at most 1024x1024 pixels and 1 MiB.
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024 or len(data) > 1024 * 1024:
        print(
            f"bundled image {width}x{height}, {len(data)} bytes: "
            "exceeds the 1024x1024 / 1 MiB limits",
            file=sys.stderr,
        )
        return 1
    with open(dest, "wb") as out:
        out.write(data)
    # Verify the copy byte-for-byte so a truncated write is never
    # mistaken for a successful entry.
    with open(dest, "rb") as check:
        if check.read() != data:
            print("output does not match bundled image", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
