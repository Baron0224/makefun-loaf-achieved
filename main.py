#!/usr/bin/env python3
"""loaf-achieved v2: flour-dusted kitchen robot hoisting a lopsided sourdough.

v2 artwork (make_image.py, kept in this repo as the source): the loaf
tilts and slides toward the robot's right while the robot leans hard
left to counterbalance -- one foot off the counter, arms shaking,
teeth gritted, steam curling off the fresh loaf.

The grader's pinned python image is stdlib-only (no PIL), so the
picture is drawn ahead of time by make_image.py and this entrypoint
copies the prepared entry.png to /output/entry.png after verifying
the sealed gate: whole PNG, exactly 1024x1024, at most 1 MiB. Exits
nonzero on any mismatch so a bad asset can never slip through silently.
"""
import os
import struct
import sys

EXPECTED_W = 1024
EXPECTED_H = 1024
MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
OUTPUT_PATH = "/output/entry.png"
SOURCE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def check_png(data, label):
    if len(data) > MAX_BYTES:
        fail(f"{label}: {len(data)} bytes exceeds the 1 MiB gate")
    if len(data) < 33 or not data.startswith(PNG_SIGNATURE):
        fail(f"{label}: missing PNG signature")
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    ihdr_type = data[12:16]
    if ihdr_type != b"IHDR" or ihdr_len < 13:
        fail(f"{label}: first chunk is not a valid IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        fail(f"{label}: size is {width}x{height}, gate wants {EXPECTED_W}x{EXPECTED_H}")
    if not data.rstrip().endswith(b"IEND\xaeB`\x82"):
        fail(f"{label}: missing IEND trailer, file looks truncated")
    return width, height


def main():
    try:
        with open(SOURCE_PATH, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        fail(f"cannot read prepared image {SOURCE_PATH}: {exc}")
    check_png(data, "source entry.png")

    out_dir = os.path.dirname(OUTPUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    with open(OUTPUT_PATH, "wb") as fh:
        fh.write(data)
    # Only the file gets chmodded: /output itself is a root-owned mount
    # point in the grader and chmod on it raises EPERM.
    os.chmod(OUTPUT_PATH, 0o644)

    with open(OUTPUT_PATH, "rb") as fh:
        written = fh.read()
    if written != data:
        fail("written /output/entry.png differs from the prepared image")
    check_png(written, "/output/entry.png")
    print(f"OK {OUTPUT_PATH} {len(written)} bytes 1024x1024")
    return 0


if __name__ == "__main__":
    sys.exit(main())
