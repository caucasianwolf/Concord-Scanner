#!/usr/bin/env python3
"""Create a zip bundle of the `scanner` package into `dist/scanner_bundle.zip`.

Run this from the project root to produce a single distributable zip that Python
can import from (zipimport). This keeps the repository tidy while preserving
functionality.
"""
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "scanner"
DEST = ROOT / "dist"
DEST.mkdir(parents=True, exist_ok=True)
OUT = DEST / "scanner_bundle.zip"

def main():
    if not SRC.exists():
        print("scanner package not found; run from project root")
        return
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in SRC.rglob('*'):
            if p.is_file():
                arc = p.relative_to(ROOT)
                z.write(p, arc.as_posix())
    print(f"Created bundle: {OUT}")

if __name__ == '__main__':
    main()
