#!/usr/bin/env python3
"""Use the image's system OpenBLAS for Clarabel's SDP feature.

Binder's runtime proxy does not allow GitHub downloads, and openblas-src
normally downloads the OpenBLAS source tarball during the notebook build.
The image already installs libopenblas-dev, so switch Clarabel's vendored
openblas-src dependency to the system backend and update its checksum.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: patch_vendor.py VENDOR_DIR")

    crate = Path(sys.argv[1]) / "clarabel"
    manifest = crate / "Cargo.toml"
    text = manifest.read_text()
    old = """[target."cfg(not(windows))".dependencies.openblas-src]
version = "0.10.11"
features = ["static"]
optional = true"""
    new = """[target."cfg(not(windows))".dependencies.openblas-src]
version = "0.10.11"
features = ["system"]
optional = true"""
    if old not in text:
        raise SystemExit("Clarabel openblas-src dependency was not found")
    manifest.write_text(text.replace(old, new, 1))

    checksum_path = crate / ".cargo-checksum.json"
    checksum = json.loads(checksum_path.read_text())
    checksum["files"]["Cargo.toml"] = hashlib.sha256(manifest.read_bytes()).hexdigest()
    checksum_path.write_text(json.dumps(checksum))


if __name__ == "__main__":
    main()
