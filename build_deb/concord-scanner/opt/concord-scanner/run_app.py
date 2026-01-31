#!/usr/bin/env python3
from scanner_bundle import ensure_bundle_on_path
ensure_bundle_on_path()
from scanner.gui import run


if __name__ == "__main__":
    run()
