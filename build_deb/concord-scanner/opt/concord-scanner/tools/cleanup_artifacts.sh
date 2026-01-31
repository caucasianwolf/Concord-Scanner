#!/usr/bin/env bash
# Remove common build artifacts created during packaging to keep workspace clean.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)/.."
cd "$ROOT"
rm -rf build_deb || true
# keep dist (deb) by default; to remove: pass --remove-deb
if [[ ${1-} == "--remove-deb" ]]; then
  rm -rf dist || true
fi
find . -type d -name '__pycache__' -print0 | xargs -0 -r rm -rf
echo "Cleaned build artifacts (build_deb and __pycache__)."