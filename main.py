#!/usr/bin/env python3
"""loaf-achieved v3: proud squint, sagging sourdough.

Round feedback that drove this revision: v1 scored
433488 (5107/6383), v2 scored 362667 (4179/7003) —
the v2 picture went backwards. Diagnosis against
the judge criteria (charm first, comedic timing,
clarity, warm film craft): v2's robot gritted its
teeth and sweated under a giant oval loaf, so it
read anxious rather than proud, and the loaf read
as a flat oval rather than a lopsided sourdough.
The brief asks for a hopeful face, one glowing eye
squinting with pride, and a loaf that leans like it
might slide off the board.

v3 artwork (entry.png, prepared ahead of time):
a tiny flour-dusted robot on a wooden counter,
one teal eye open and hopeful, the other squinting
with pride, wide smile and rosy cheeks, both arms
hoisting a board whose round scored sourdough sags
and leans to one side, flour puffing at the grip,
steam curling up, warm cosy kitchen behind. One
focal point: the joyful face and the leaning loaf
together at the centre.

The grader's pinned python image is stdlib-only
(no PIL), so this entrypoint copies the prepared
entry.png to /output/entry.png after verifying the
sealed gate: whole PNG, exactly 1024x1024, at most
1 MiB. Exits nonzero on any mismatch so a bad asset
can never slip through silently.
"""
import os
import struct
import sys

EXPECTED_W = 1024
EXPECTED_H = 1024
MAX_BYTES = 1_048_576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SOURCE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "entry.png"
)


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
        fail(
            f"{label}: size is {width}x{height}, "
            f"gate wants {EXPECTED_W}x{EXPECTED_H}"
        )
    # Walk the chunk list to a real IEND at EOF: a
    # truncated or padded file fails here even if its
    # tail bytes happen to look right.
    pos = 8
    saw_iend = False
    while pos + 8 <= len(data):
        chunk_len = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        pos += 12 + chunk_len
        if pos > len(data):
            fail(f"{label}: chunk overruns file, truncated")
        if chunk_type == b"IEND":
            saw_iend = True
            break
    if not saw_iend or pos != len(data):
        fail(f"{label}: no clean IEND at EOF, file looks truncated")
    return width, height


def main():
    try:
        with open(SOURCE_PATH, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        fail(f"cannot read prepared image {SOURCE_PATH}: {exc}")
    check_png(data, "source entry.png")

    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)
    # Only the file gets chmodded: /output itself is a
    # root-owned mount point in the grader and chmod
    # on it raises EPERM.
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass

    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        fail("written entry.png differs from the prepared image")
    check_png(written, "written entry.png")
    print(f"OK {out_path} {len(written)} bytes 1024x1024")
    return 0


if __name__ == "__main__":
    sys.exit(main())
