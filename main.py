#!/usr/bin/env python3
"""Entry program for the "Sum up 27 November's world news in one image" bounty.

Validates the finished poster (``assets/entry.png``, a 1024x1024 PNG) and
copies it byte-for-byte to the output directory as ``entry.png``.

The output directory is chosen in this order:

1. the ``--output <dir>`` command-line argument,
2. the ``MAKEFUN_OUTPUT_DIR`` environment variable,
3. the default ``/output``.

The poster is checked thoroughly before anything is written: PNG
signature, every chunk's length and CRC, exactly one IHDR chunk as the
first chunk, IEND as the last chunk, 1024x1024 dimensions, a bit depth /
colour type combination that is valid for a normal PNG, and a total file
size of at most 1 MiB. On any failure a clear error is printed to stderr
and the program exits non-zero without writing any output.

Standard library only.
"""

import argparse
import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_FILE_SIZE = 1024 * 1024  # 1 MiB
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# Valid bit depths for each PNG colour type (see the PNG specification):
#   0 greyscale, 2 truecolour, 3 indexed-colour, 4 greyscale+alpha,
#   6 truecolour+alpha.
VALID_BIT_DEPTHS = {
    0: {1, 2, 4, 8, 16},
    2: {8, 16},
    3: {1, 2, 4, 8},
    4: {8, 16},
    6: {8, 16},
}


class ValidationError(ValueError):
    """Raised when the poster fails one of the validation checks."""


def _read_chunk(data, offset):
    """Read one PNG chunk at ``offset`` and return (type, payload, next offset).

    Verifies the chunk fits inside ``data`` and that its stored CRC matches
    the CRC computed over the chunk type and payload.
    """
    if offset + 8 > len(data):
        raise ValidationError(
            f"truncated chunk header at byte offset {offset}"
        )
    (length,) = struct.unpack(">I", data[offset:offset + 4])
    chunk_type = data[offset + 4:offset + 8]
    if not chunk_type.isalpha() or not chunk_type.isascii():
        raise ValidationError(
            f"invalid chunk type {chunk_type!r} at byte offset {offset}"
        )
    end = offset + 8 + length + 4
    if end > len(data):
        raise ValidationError(
            f"chunk {chunk_type.decode('ascii')} overruns the file "
            f"(declares {length} data bytes at offset {offset})"
        )
    payload = data[offset + 8:offset + 8 + length]
    (stored_crc,) = struct.unpack(">I", data[offset + 8 + length:end])
    computed_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
    if stored_crc != computed_crc:
        raise ValidationError(
            f"chunk {chunk_type.decode('ascii')} at offset {offset} has a "
            f"bad CRC (stored {stored_crc:#010x}, computed {computed_crc:#010x})"
        )
    return chunk_type.decode("ascii"), payload, end


def _validate_ihdr(payload):
    """Validate the IHDR payload and return (width, height)."""
    if len(payload) != 13:
        raise ValidationError(
            f"IHDR chunk must hold 13 bytes, got {len(payload)}"
        )
    width, height, bit_depth, colour_type, compression, filter_method, interlace = struct.unpack(
        ">IIBBBBB", payload
    )
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        raise ValidationError(
            f"poster must be {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}, "
            f"got {width}x{height}"
        )
    if colour_type not in VALID_BIT_DEPTHS:
        raise ValidationError(f"unknown PNG colour type {colour_type}")
    if bit_depth not in VALID_BIT_DEPTHS[colour_type]:
        raise ValidationError(
            f"bit depth {bit_depth} is not valid for colour type {colour_type}"
        )
    if compression != 0:
        raise ValidationError(
            f"unsupported PNG compression method {compression} (expected 0)"
        )
    if filter_method != 0:
        raise ValidationError(
            f"unsupported PNG filter method {filter_method} (expected 0)"
        )
    if interlace not in (0, 1):
        raise ValidationError(f"unsupported PNG interlace method {interlace}")
    return width, height


def validate_png(data):
    """Validate ``data`` as a complete 1024x1024 PNG, or raise ValidationError."""
    if len(data) > MAX_FILE_SIZE:
        raise ValidationError(
            f"poster is {len(data)} bytes, over the 1 MiB limit"
        )
    if len(data) < len(PNG_SIGNATURE) + 8:
        raise ValidationError("file is too short to be a PNG")
    if data[:8] != PNG_SIGNATURE:
        raise ValidationError("missing or incorrect PNG signature")

    offset = len(PNG_SIGNATURE)
    chunk_types = []
    ihdr_count = 0
    idat_count = 0
    while offset < len(data):
        chunk_type, payload, offset = _read_chunk(data, offset)
        chunk_types.append(chunk_type)
        if chunk_type == "IHDR":
            ihdr_count += 1
            if len(chunk_types) != 1:
                raise ValidationError("IHDR must be the first chunk")
            _validate_ihdr(payload)
        elif chunk_type == "IDAT":
            idat_count += 1
        elif chunk_type == "IEND":
            if len(payload) != 0:
                raise ValidationError("IEND chunk must be empty")
            if offset != len(data):
                raise ValidationError("data found after the IEND chunk")

    if ihdr_count != 1:
        raise ValidationError(f"expected exactly one IHDR chunk, found {ihdr_count}")
    if idat_count == 0:
        raise ValidationError("poster contains no IDAT (image data) chunk")
    if not chunk_types or chunk_types[-1] != "IEND":
        raise ValidationError("IEND must be the last chunk")


def resolve_output_dir(cli_output):
    """Return the output directory: CLI argument, then env var, then /output."""
    if cli_output:
        return Path(cli_output)
    env_output = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_output:
        return Path(env_output)
    return Path("/output")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate the 27 November world-news poster and copy it to the output directory."
    )
    parser.add_argument(
        "--output",
        metavar="DIR",
        default=None,
        help="output directory (overrides MAKEFUN_OUTPUT_DIR, default /output)",
    )
    args = parser.parse_args(argv)

    source = Path(__file__).resolve().parent / "assets" / "entry.png"
    try:
        data = source.read_bytes()
    except OSError as exc:
        print(f"error: cannot read poster {source}: {exc}", file=sys.stderr)
        return 1

    try:
        validate_png(data)
    except ValidationError as exc:
        print(f"error: invalid poster {source}: {exc}", file=sys.stderr)
        return 1

    output_dir = resolve_output_dir(args.output)
    destination = output_dir / "entry.png"
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)  # byte-for-byte copy, no re-encoding
    except OSError as exc:
        print(f"error: cannot write {destination}: {exc}", file=sys.stderr)
        return 1

    digest = hashlib.sha256(data).hexdigest()
    print(f"Wrote {destination}")
    print(f"SHA256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
