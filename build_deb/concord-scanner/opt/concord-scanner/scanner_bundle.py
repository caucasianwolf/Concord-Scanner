"""Loader for the scanner zip bundle.

This script adds `dist/scanner_bundle.zip` to `sys.path` when present so the
rest of the repo can import `scanner.*` from a single bundled file. If the
bundle is missing, normal imports still work.

Usage: place this file in the project root; runners will import via this loader.
"""
import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / 'dist' / 'scanner_bundle.zip'

def ensure_bundle_on_path():
    try:
        # If bundle exists and not already on sys.path, insert it at front
        if BUNDLE.exists():
            p = str(BUNDLE)
            if p not in sys.path:
                sys.path.insert(0, p)
    except Exception:
        # non-fatal; allow normal imports
        pass

ensure_bundle_on_path()

# Export a convenience import function if desired
def import_scanner():
    """Import and return the scanner package module object."""
    ensure_bundle_on_path()
    import importlib
    return importlib.import_module('scanner')
