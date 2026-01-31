#!/usr/bin/env bash
set -euo pipefail

# Build two Debian packages:
#  - concord-scanner (installs to /opt/concord-scanner)
#  - concord-scanner-local (installs to /usr/local/share/concord-scanner)

ROOT=$(pwd)
BUILD_DIR="$ROOT/build_deb"
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

build_pkg() {
  name=$1
  dest=$2
  pkgdir="$BUILD_DIR/${name}"
  mkdir -p "$pkgdir"/DEBIAN
  mkdir -p "$pkgdir$dest"
  mkdir -p "$pkgdir/usr/local/bin"
  mkdir -p "$pkgdir/usr/share/applications"
  mkdir -p "$pkgdir/usr/share/icons/hicolor/128x128/apps"

  # copy application files into target dest
  rsync -a --exclude '.venv_scanner' --exclude '.git' --exclude '__pycache__' --exclude 'tests' --exclude 'scan_report.json' ./ "$pkgdir$dest/"

  # wrapper scripts in /usr/local/bin
  cat > "$pkgdir/usr/local/bin/$name-gui" <<BASH
#!/usr/bin/env bash
PYTHONPATH=$dest python3 $dest/run_app.py "$@"
BASH
  cat > "$pkgdir/usr/local/bin/$name" <<BASH
#!/usr/bin/env bash
PYTHONPATH=$dest python3 $dest/run_scanner.py "$@"
BASH
  chmod 0755 "$pkgdir/usr/local/bin/$name" "$pkgdir/usr/local/bin/$name-gui"

  # desktop entry
  cat > "$pkgdir/usr/share/applications/$name.desktop" <<DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=CONCORD SCANNER
Comment=Defensive network scanner (discover hosts, scan common ports, explain risks)
Exec=/usr/local/bin/${name}-gui
Icon=concord-scanner
Terminal=false
Categories=Utility;Network;
StartupNotify=true
DESKTOP

  # icon
  mkdir -p "$pkgdir/usr/share/icons/hicolor/128x128/apps"
  cp assets/airplane.svg "$pkgdir/usr/share/icons/hicolor/128x128/apps/concord-scanner.svg"

  # control file
  cat > "$pkgdir/DEBIAN/control" <<CONTROL
Package: $name
Version: 0.1.0
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-tk, python3-requests, nmap
Recommends: python3-reportlab
Maintainer: Archil Veltauri <noreply@example.com>
Description: Concord Scanner (CONCORD SCANNER) defensive network scanner
 A defensive network scanner that discovers hosts, scans common ports, and explains risks.
CONTROL

  # postinst: make wrappers executable and update icon cache if possible
  cat > "$pkgdir/DEBIAN/postinst" <<POST
#!/bin/sh
set -e
chmod +x /usr/local/bin/${name}
chmod +x /usr/local/bin/${name}-gui
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null || true
fi
exit 0
POST

  # prerm: try to remove symlinks if present
  cat > "$pkgdir/DEBIAN/prerm" <<PR
#!/bin/sh
set -e
rm -f /usr/local/bin/${name} /usr/local/bin/${name}-gui || true
exit 0
PR

  chmod 0755 "$pkgdir/DEBIAN/postinst" "$pkgdir/DEBIAN/prerm"

}

# build single package (system /opt target)
build_pkg "concord-scanner" "/opt/concord-scanner"

echo "Building .deb packages (requires dpkg-deb)"
mkdir -p dist
if command -v dpkg-deb >/dev/null 2>&1; then
  dpkg-deb --build "$BUILD_DIR/concord-scanner" dist/concord-scanner_0.1.0_all.deb
  echo "Done. Package created in dist/concord-scanner_0.1.0_all.deb"
else
  echo "dpkg-deb not available — package directories prepared in $BUILD_DIR; run 'dpkg-deb --build <dir> dist/<pkg>.deb' to build packages." >&2
fi