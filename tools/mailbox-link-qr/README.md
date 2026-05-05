# mailbox-link-qr

Generate a **PNG QR code** that Briar Android can scan during mailbox setup.

The mailbox CLI prints an ASCII QR (hard to scan) and a `briar-mailbox://…` link. The QR payload is **65 raw bytes** (not the URL string). This tool decodes the Base32 suffix from the link and encodes the same bytes into a QR image using [segno](https://segno.readthedocs.io/).

## Requirements

- [uv](https://docs.astral.sh/uv/)

## Usage

From this directory:

```bash
uv run mailbox-link-qr "briar-mailbox://YOUR_BASE32_SUFFIX" -o qr.png
```

Options:

- `-o`, `--output` — output PNG path (default: `qr.png`)
- `--scale` — module size in pixels (default: `10`)
- `--border` — quiet zone in modules (default: `4`)
- `--error` — error correction: `l`, `m`, `q`, `h` (default: `m`)

Install globally as a tool:

```bash
uv tool install .
mailbox-link-qr "briar-mailbox://..." -o qr.png
```

## How it works

1. Strip the `briar-mailbox://` prefix.
2. `base64.b32decode` the suffix (RFC 4648 alphabet, same as mailbox’s [`Base32.kt`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/setup/Base32.kt)).
3. Expect **65 bytes** (format byte + 32 hidden-service bytes + 32 setup token bytes), matching [`QrCodeEncoder.kt`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/setup/QrCodeEncoder.kt).
4. Build a QR in **byte mode** with encoding **ISO-8859-1**, matching ZXing’s `String(bytes, ISO_8859_1)` encoding path.

## Manual check (Briar Android)

After generating `qr.png` from a **real** link printed by your mailbox, open the image full-screen on a monitor and scan it with the Briar Android app during mailbox setup. If scanning fails, try a larger `--scale` (e.g. `12`–`16`).

## Automated smoke (payload only)

```bash
cd tools/mailbox-link-qr
LINK="briar-mailbox://$(python3 -c 'import os,base64; print(base64.b32encode(os.urandom(65)).decode().lower())')"
uv run mailbox-link-qr "$LINK" -o /tmp/qr.png
```

This checks that Base32 decoding and PNG generation work; it does **not** replace scanning with Briar (random bytes are not a valid mailbox setup).
