"""Copy the 28 November 2026 front page to the grader's output path.

The finished image is committed in this repository as assets/entry.png.
This program reads those bytes, confirms they are one complete PNG
within the competition's limits, and writes the same bytes to the place
the grader reads. Only the standard library is used, there is no network
access, and the result is the same on every run."""

import pathlib as pl
from hashlib import sha256 as _sha256
from os import environ as _environ
from zlib import crc32 as _crc32

BYTE_CAP = 1_048_576
SIDE_CAP = 1_024
SIGNATURE = b"\x89PNG\r\n\x1a\n"
SRC = pl.Path(__file__).resolve().parent / "assets" / "entry.png"


def reject(why):
    raise SystemExit("entry refused: " + why)


def out_path():
    directory = pl.Path(_environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    directory.mkdir(parents=True, exist_ok=True)
    return directory / "entry.png"


def validate(blob):
    """Check blob is one whole PNG inside the limits; return (width, height)."""
    if len(blob) < 8 or blob[:8] != SIGNATURE:
        reject("committed image is not a PNG file")
    if len(blob) > BYTE_CAP:
        reject(f"committed image is {len(blob)} bytes, over the 1 MiB cap")
    header_ok = blob[12:16] == b"IHDR"
    if not header_ok:
        reject("committed image has no IHDR chunk")
    wide = int.from_bytes(blob[16:20], "big")
    high = int.from_bytes(blob[20:24], "big")
    if wide < 1 or high < 1 or wide > SIDE_CAP or high > SIDE_CAP:
        reject(f"committed image is {wide}x{high}, outside the limits")
    # Step through the chunks, checking each CRC and the clean ending.
    pos = 8
    finished = False
    image_data = bytearray()
    while not finished and pos + 8 <= len(blob):
        size = int.from_bytes(blob[pos:pos + 4], "big")
        kind = blob[pos + 4:pos + 8]
        tail = pos + 12 + size
        if tail > len(blob):
            reject(f"committed image stops inside its {kind!r} chunk")
        wanted = int.from_bytes(blob[pos + 8 + size:tail], "big")
        if _crc32(kind + blob[pos + 8:pos + 8 + size]) != wanted:
            reject(f"committed image has a bad CRC in its {kind!r} chunk")
        if kind == b"IDAT":
            image_data += blob[pos + 8:pos + 8 + size]
        pos = tail
        finished = kind == b"IEND"
    if not finished or pos != len(blob):
        reject("committed image does not end with a clean IEND chunk")
    if not image_data:
        reject("committed image carries no IDAT chunk")
    try:
        from zlib import decompressobj as _decompressor
        _decompressor().decompress(bytes(image_data))
    except Exception:
        reject("committed image has IDAT data that does not decompress")
    return (wide, high)


def execute():
    if not SRC.is_file():
        reject("committed image missing: " + str(SRC))
    blob = SRC.read_bytes()
    wide, high = validate(blob)
    dest = out_path()
    dest.write_bytes(blob)
    if dest.read_bytes() != blob:
        reject("the written file differs from the committed image")
    print(f"entry.png: {wide}x{high}, {len(blob)} bytes, sha256={_sha256(blob).hexdigest()}")
    print(f"copied {SRC.name} to {dest}")


_GO = __name__ == "__main__"
if _GO:
    raise SystemExit(execute())
