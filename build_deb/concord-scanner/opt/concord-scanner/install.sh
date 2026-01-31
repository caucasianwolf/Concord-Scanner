#!/usr/bin/env bash
set -euo pipefail

# Unified installer: builds the .deb and installs it via dpkg
# Requires: dpkg-deb, dpkg (for install). Uses sudo if not root.

ROOT_DIR=$(cd "$(dirname "$0")" && pwd)
cd "$ROOT_DIR"

echo "Building Debian package..."
./packaging/build_debs.sh

DEB="dist/concord-scanner_0.1.0_all.deb"
if [ ! -f "$DEB" ]; then
  echo "Package $DEB not found; build failed." >&2
  exit 1
fi

if [ "$EUID" -ne 0 ]; then
  echo "Installing package as root (sudo required)..."
  sudo dpkg -i "$DEB"
  sudo apt-get -f install -y || true
else
  dpkg -i "$DEB"
  apt-get -f install -y || true
fi

echo "Installation complete. Run 'concord-scanner-gui' to start the GUI or 'concord-scanner' for CLI." 
