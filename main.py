"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Writes one square picture to ``entry.png`` inside ``OUTPUT_DIR``
(default ``/output``): a cheerful corgi in a tiny astronaut suit and
clear helmet, floating in zero gravity beside a round spacecraft
window over Earth, slurping instant ramen with chopsticks while the
noodles, broth droplets and cup drift weightlessly. The shipped
``picture.jpg`` is exactly 1024x1024 and well under the 1 MiB gate;
this program checks the JPEG dimensions before copying it out.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576


def jpeg_size(data):
    """Return (width, height) parsed from JPEG SOF markers."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    raise ValueError("no JPEG frame header found")


def main():
    src = Path(__file__).with_name("picture.jpg")
    data = src.read_bytes()
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, cap is {MAX_BYTES}")
    if jpeg_size(data) != (1024, 1024):
        raise ValueError(f"picture is {jpeg_size(data)}, gate is 1024x1024")
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out_dir / "entry.png")
    print(f"wrote {out_dir / 'entry.png'} ({len(data)} bytes, 1024x1024 JPEG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
