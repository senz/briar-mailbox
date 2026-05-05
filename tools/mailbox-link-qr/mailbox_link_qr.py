#!/usr/bin/env python3
"""CLI: briar-mailbox:// link -> PNG QR (byte payload, same as mailbox QrCodeEncoder)."""

from __future__ import annotations

import argparse
import base64
import binascii
import sys
from pathlib import Path

import segno

LINK_PREFIX = "briar-mailbox://"
EXPECTED_PAYLOAD_LEN = 65
# QrCodeEncoder.kt: FORMAT_ID = 1 in top 3 bits of first byte
FORMAT_ID_MASK = 0b11100000
FORMAT_ID_VALUE = 1 << 5


def _pad_base32(s: str) -> str:
    """RFC 4648 Base32: decoded length is multiple of 5 bits; padding to multiple of 8 chars."""
    pad = (-len(s)) % 8
    return s + ("=" * pad)


def decode_link_payload(link: str) -> bytes:
    s = link.strip()
    if not s.startswith(LINK_PREFIX):
        raise ValueError(f"Link must start with {LINK_PREFIX!r}")
    suffix = s[len(LINK_PREFIX) :].strip()
    if not suffix:
        raise ValueError("Empty Base32 payload after prefix")
    # Mailbox uses lowercase in URL; Python expects uppercase for b32decode
    padded = _pad_base32(suffix.upper())
    try:
        # validate= exists only in 3.11+; project supports 3.10+
        payload = base64.b32decode(padded)
    except (binascii.Error, ValueError) as e:
        raise ValueError(f"Invalid Base32 payload: {e}") from e
    if len(payload) != EXPECTED_PAYLOAD_LEN:
        raise ValueError(
            f"Decoded payload must be {EXPECTED_PAYLOAD_LEN} bytes, got {len(payload)}"
        )
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate a PNG QR code for Briar mailbox setup from briar-mailbox:// link."
    )
    parser.add_argument("link", help=f"Full link, e.g. {LINK_PREFIX}<base32>")
    parser.add_argument(
        "-o",
        "--output",
        default="qr.png",
        type=Path,
        help="Output PNG path (default: qr.png)",
    )
    parser.add_argument(
        "--scale",
        type=int,
        default=10,
        help="Module size in pixels (default: 10)",
    )
    parser.add_argument(
        "--border",
        type=int,
        default=4,
        help="Quiet zone in modules (default: 4)",
    )
    parser.add_argument(
        "--error",
        choices=("l", "m", "q", "h"),
        default="m",
        help="Error correction level (default: m)",
    )
    args = parser.parse_args(argv)

    try:
        payload = decode_link_payload(args.link)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    first = payload[0]
    if (first & FORMAT_ID_MASK) != FORMAT_ID_VALUE:
        print(
            f"warning: unexpected format id in first byte "
            f"(got {(first & FORMAT_ID_MASK) >> 5}, expected 1)",
            file=sys.stderr,
        )

    # Match ZXing: ISO-8859-1 string over raw bytes; segno byte mode + encoding
    qr = segno.make(
        payload,
        error=args.error,
        mode="byte",
        encoding="iso-8859-1",
        micro=False,
    )
    out: Path = args.output
    qr.save(out, scale=args.scale, border=args.border, kind="png")

    w, h = qr.symbol_size(scale=args.scale, border=args.border)
    print(f"Wrote {out.resolve()} ({w}x{h} px, error={args.error!r}, mode={qr.mode!r})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
