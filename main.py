#!/usr/bin/env python3
"""The Cat's Secret Job: one frame, one joke.

The house cat moonlights as a video-game quest NPC: its glowing raised
tail and the round spot on its butt form a golden question-mark quest
marker, and a knight kneels to accept the quest.

The artwork ships beside this file as artwork.png (1024x1024, well
under the 1 MiB gate). Running this program validates that PNG and
writes it to the grader output path (see output_path).
"""

import os
import struct
import sys

MAX_BYTES = 1024 * 1024
MAX_EDGE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def artwork_path():
    """Return the path of the artwork shipped with this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "artwork.png")


def read_artwork(path):
    """Read the artwork and check it against the entry gate."""
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("artwork.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(
            "artwork.png is %d bytes, over the %d byte gate"
            % (len(data), MAX_BYTES)
        )
    if b"IEND" not in data[-16:]:
        raise ValueError("artwork.png has no IEND chunk; it is truncated")
    # The IHDR chunk follows the 8-byte signature: length, type, then
    # width and height as big-endian 32-bit integers.
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_EDGE or height > MAX_EDGE:
        raise ValueError(
            "artwork.png is %dx%d, over the %d pixel gate"
            % (width, height, MAX_EDGE)
        )
    return data, width, height


def output_path():
    """Pick $MAKEFUN_OUTPUT_DIR/entry.png (the grader's /output)."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isdir(folder) and os.access(folder, os.W_OK):
        return os.path.join(folder, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(here, "output")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "entry.png")


def main():
    # Validate first, so a bad frame never reaches the grader.
    data, width, height = read_artwork(artwork_path())
    destination = output_path()
    # Write beside the destination, then rename, so a reader never
    # sees a half-written frame.
    staging = destination + ".tmp"
    with open(staging, "wb") as handle:
        handle.write(data)
    # The grader reads outputs as another user: keep the file public.
    os.chmod(staging, 0o644)
    os.replace(staging, destination)
    print(
        "wrote %s (%dx%d PNG, %d bytes)"
        % (destination, width, height, len(data))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
