#!/usr/bin/env python3
"""Sofa Fluff Denial entry.

Writes the bundled 1024x1024 artwork (artwork.jpg, a whole JPEG) to
/output/entry.png. The gate accepts a whole PNG or JPEG of at most
1 MiB at exactly 1024x1024, so the validated JPEG bytes are written
as-is. Stdlib only.
"""

import hashlib
import os
import struct
import sys
import tempfile

MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED_W = 1024
EXPECTED_H = 1024

# JPEG markers that carry a Start Of Frame segment (dimensions live here).
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
# Markers with no payload segment.
STANDALONE = {0x01, 0xD8} | set(range(0xD0, 0xD8))


def jpeg_dimensions(data):
    """Return (width, height) parsed from the JPEG SOF segment.

    Walks every header segment (not just up to the first SOF) so a
    truncated or overrunning segment anywhere before the scan data is
    caught, and requires a Start Of Scan after the SOF: a header-only
    file with plausible dimensions but no image data must not pass.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("artwork is not a JPEG (missing SOI marker)")
    if data[-2] != 0xFF or data[-1] != 0xD9:
        raise ValueError("artwork is not a whole JPEG (missing EOI marker)")
    i = 2
    n = len(data)
    dims = None
    while i < n - 1:
        if data[i] != 0xFF:
            raise ValueError(f"corrupt JPEG: expected marker at offset {i}")
        marker = data[i + 1]
        if marker == 0xFF:  # fill byte before a marker
            i += 1
            continue
        if marker in STANDALONE:
            i += 2
            continue
        if i + 4 > n:
            raise ValueError("corrupt JPEG: truncated segment header")
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if seg_len < 2 or i + 2 + seg_len > n:
            raise ValueError("corrupt JPEG: segment overruns file")
        if marker in SOF_MARKERS:
            if dims is not None:
                raise ValueError("corrupt JPEG: multiple SOF segments")
            if seg_len < 8:
                raise ValueError("corrupt JPEG: short SOF segment")
            height = struct.unpack(">H", data[i + 5:i + 7])[0]
            width = struct.unpack(">H", data[i + 7:i + 9])[0]
            components = data[i + 9]
            if width == 0 or height == 0:
                raise ValueError("corrupt JPEG: zero dimension in SOF")
            if components not in (1, 3, 4):
                raise ValueError(
                    f"corrupt JPEG: implausible component count {components}")
            if seg_len != 8 + 3 * components:
                raise ValueError("corrupt JPEG: SOF length mismatch")
            dims = (width, height)
        if marker == 0xDA:  # Start Of Scan: entropy data follows to EOI
            if dims is None:
                raise ValueError("corrupt JPEG: scan data before any SOF")
            if i + 2 + seg_len >= n - 2:
                raise ValueError("corrupt JPEG: empty scan data")
            return dims
        i += 2 + seg_len
    raise ValueError("corrupt JPEG: no scan data found")


def load_artwork():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "artwork.jpg")
    with open(path, "rb") as fh:
        data = fh.read()
    if not data:
        raise ValueError("artwork.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"artwork.jpg is {len(data)} bytes, over the 1 MiB gate limit")
    width, height = jpeg_dimensions(data)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        raise ValueError(
            f"artwork.jpg is {width}x{height}, expected "
            f"{EXPECTED_W}x{EXPECTED_H}")
    return data


def write_entry(data, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, dest)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    # Make the rename itself durable, then read the entry back and
    # verify size, mode and bytes before claiming success.
    dir_fd = os.open(out_dir, os.O_RDONLY)
    try:
        os.fsync(dir_fd)
    finally:
        os.close(dir_fd)
    st = os.stat(dest)
    if st.st_size != len(data):
        raise OSError(
            f"read-back size mismatch: {st.st_size} != {len(data)}")
    if (st.st_mode & 0o777) != 0o644:
        raise OSError(
            f"read-back mode mismatch: {oct(st.st_mode & 0o777)} != 0o644")
    with open(dest, "rb") as fh:
        written = fh.read()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise OSError("read-back sha256 mismatch")
    if jpeg_dimensions(written) != (EXPECTED_W, EXPECTED_H):
        raise OSError("read-back dimensions mismatch")
    return dest


def main():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    data = load_artwork()
    dest = write_entry(data, out_dir)
    digest = hashlib.sha256(data).hexdigest()
    print(f"wrote {dest}: {len(data)} bytes, "
          f"{EXPECTED_W}x{EXPECTED_H} JPEG, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
