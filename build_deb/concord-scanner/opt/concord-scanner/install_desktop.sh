#!/usr/bin/env bash
# Install the CONCORD SCANNER desktop entry for the current user.
set -e
SRC="$(pwd)/concord-scanner.desktop"
DST="$HOME/.local/share/applications"
mkdir -p "$DST"
cp "$SRC" "$DST/"
chmod +x "$DST/concord-scanner.desktop"
echo "Installed concord-scanner.desktop to $DST"
echo "You may need to run 'update-desktop-database' depending on your distro."
