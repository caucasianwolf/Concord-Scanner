#!/usr/bin/env python3
import os
from scanner_bundle import ensure_bundle_on_path
ensure_bundle_on_path()
from scanner.cli import main


if __name__ == "__main__":
    main()
