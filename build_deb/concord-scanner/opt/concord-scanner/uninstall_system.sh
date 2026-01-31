#!/usr/bin/env bash
set -euo pipefail

if [ "$EUID" -ne 0 ]; then
  echo "This uninstaller must be run as root. Use sudo ./uninstall_system.sh"
  exit 1
fi

INSTALL_DIR="/opt/concord-scanner"
BIN_LINK_DIR="/usr/local/bin"
DESKTOP_DIR="/usr/share/applications"
ICON_DIR="/usr/share/icons/hicolor/128x128/apps"

echo "Removing $INSTALL_DIR"
rm -rf "$INSTALL_DIR"

echo "Removing symlinks"
rm -f "$BIN_LINK_DIR/concord-scanner-gui" "$BIN_LINK_DIR/concord-scanner"

echo "Removing desktop entry"
rm -f "$DESKTOP_DIR/concord-scanner.desktop"

echo "Removing icon"
rm -f "$ICON_DIR/concord-scanner.svg"

echo "Uninstalled system-wide CONCORD SCANNER."
