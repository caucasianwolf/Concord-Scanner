#!/usr/bin/env bash
set -euo pipefail

# Unified uninstaller: removes the Debian package via dpkg
ROOT_DIR=$(cd "$(dirname "$0")" && pwd)

if [ "$EUID" -ne 0 ]; then
	echo "Uninstalling package (requires root)..."
	sudo dpkg -r concord-scanner || true
else
	dpkg -r concord-scanner || true
fi

echo "Package removal attempted. If package files remain, you may need to remove them manually."
