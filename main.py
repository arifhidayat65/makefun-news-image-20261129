#!/usr/bin/env python3
"""make.fun entrypoint for news-image-20261129 (v2).

Stdlib only. Copies entry.png (built by gen_image.py, shipped in this
repo) to /output/entry.png, or to $MAKEFUN_OUTPUT_DIR when set.
Prints the output size and dimensions to stderr.
Deterministic: the same input always produces the same output bytes.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def png_dimensions(path):
    with open(path, "rb") as f:
        header = f.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    width, height = png_dimensions(dst)
    size = os.path.getsize(dst)
    print(f"wrote {dst}: {size} bytes, {width}x{height} PNG",
          file=sys.stderr)


if __name__ == "__main__":
    main()
