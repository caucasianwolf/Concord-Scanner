#!/usr/bin/env bash
# Self-extracting installer stub for Concord Scanner
# This script expects a .deb appended after the marker line 'PAYLOAD:'.

set -euo pipefail

EXPECTED_SHA256="__EXPECTED_SHA256__"
SCRIPT_NAME=$(basename "$0")

usage(){
  cat <<USAGE
Usage: $SCRIPT_NAME [--dry-run] [--uninstall] [--help]
  --dry-run    Extract and verify embedded package, do not install
  --uninstall  Remove installed package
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

TMPDIR=$(mktemp -d)
PAYLOAD_FILE="$TMPDIR/package.deb"

# Find line number of marker
MARKER_LINE=$(awk '/^PAYLOAD:$/ {print NR; exit 0}' "$0" || true)
if [[ -z "$MARKER_LINE" ]]; then
  echo "Payload marker not found in installer." >&2
  exit 2
fi

# Extract payload (binary) following the marker
TAIL_START=$((MARKER_LINE + 1))
tail -n +$TAIL_START "$0" > "$PAYLOAD_FILE"

echo "Extracted embedded package to $PAYLOAD_FILE"

ACTUAL_SHA256=$(sha256sum "$PAYLOAD_FILE" | cut -d' ' -f1)
if [[ -n "$EXPECTED_SHA256" && "$EXPECTED_SHA256" != "__EXPECTED_SHA256__" ]]; then
  if [[ "$ACTUAL_SHA256" != "$EXPECTED_SHA256" ]]; then
    echo "Checksum mismatch: expected $EXPECTED_SHA256, got $ACTUAL_SHA256" >&2
    rm -rf "$TMPDIR"
    exit 3
  fi
  echo "Checksum OK: $ACTUAL_SHA256"
else
  echo "No expected checksum provided; computed $ACTUAL_SHA256"
fi

if $DRY_RUN; then
  echo "Dry run: package verified but not installed."
  rm -rf "$TMPDIR"
  exit 0
fi

echo "Installing package... (requires sudo)"
sudo dpkg -i "$PAYLOAD_FILE"
echo "Installation complete."

rm -rf "$TMPDIR"
exit 0

PAYLOAD:
