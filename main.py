#!/usr/bin/env python3
"""news-image-20261127 round 6 — entrypoint (Python 3.13, stdlib only).

Copies the pre-rendered entry.png (built by build_image.py, same
repository) to $MAKEFUN_OUTPUT_DIR/entry.png after verifying it is a
whole JPEG (magic bytes FF D8 FF ... end marker FF D9). No network,
no randomness, no clock reads: two runs write byte-identical output.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    with open(SRC, "rb") as f:
        data = f.read()
    if not data.startswith(b"\xff\xd8\xff"):
        sys.exit("entry.png is not a JPEG (bad magic bytes)")
    if not data.endswith(b"\xff\xd9"):
        sys.exit("entry.png is not a whole JPEG (missing end marker)")
    if len(data) > 1048576:
        sys.exit("entry.png exceeds 1 MiB")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    print(f"wrote {dst} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
