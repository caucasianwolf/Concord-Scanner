#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

usage() {
  cat <<USAGE
Usage: $0 [--dry-run] [--uninstall]

Options:
  --dry-run    Build the bundle and .deb but do not install
  --uninstall  Remove the installed package (concord-scanner)
  --help       Show this help
USAGE
}

if [[ ${1-} == "--help" ]]; then
  usage
  exit 0
fi

if [[ ${1-} == "--uninstall" ]]; then
  echo "Removing package concord-scanner..."
  sudo dpkg -r concord-scanner || true
  echo "Done."
  exit 0
fi

DRY_RUN=false
if [[ ${1-} == "--dry-run" ]]; then
  DRY_RUN=true
fi

echo "Creating scanner bundle..."
python3 tools/bundle_scanner.py

echo "Building Debian package..."
bash packaging/build_debs.sh

DEB_PATH="dist/concord-scanner_0.1.0_all.deb"
if [[ ! -f "$DEB_PATH" ]]; then
  echo "Package not found at $DEB_PATH" >&2
  exit 2
fi

if $DRY_RUN; then
  echo "Dry run complete. Built package at: $DEB_PATH"
  exit 0
fi

echo "Installing package (requires sudo)..."
sudo dpkg -i "$DEB_PATH"
echo "Installation complete. You can run the app with: /usr/local/bin/concord-scanner-gui or concord-scanner"
