#!/usr/bin/env python3
"""make.fun news-image-20261129 entry: copy the bundled entry.png to the
output directory.

The grader runs this with no network, twice; both runs must write the
same bytes. The output directory is /output, or MAKEFUN_OUTPUT_DIR
when set (the kit's local-run convention).
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
src = os.path.join(HERE, "entry.png")
dst = os.path.join(out_dir, "entry.png")
shutil.copyfile(src, dst)

# Report what was copied, against the gate's limits, so a local run
# shows before submission whether the picture passes them (the gate
# itself also checks the whole file, so this is a hint, not a promise).
with open(src, "rb") as f:
    head = f.read(24)
size = os.path.getsize(src)
if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
    width, height = struct.unpack(">II", head[16:24])
    print(f"copied entry.png ({size} bytes, {width}x{height} pixels)",
          file=sys.stderr)
    if size > 1048576:
        print("picture cap: entry.png is over 1 MiB", file=sys.stderr)
    if width > 1024 or height > 1024:
        print("picture cap: entry.png is over 1024x1024 pixels", file=sys.stderr)
else:
    print("picture: entry.png is not a PNG", file=sys.stderr)
