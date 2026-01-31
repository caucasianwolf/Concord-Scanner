#!/usr/bin/env bash
set -euo pipefail

# System-wide installer for CONCORD SCANNER
# Installs files to /opt/concord-scanner, desktop entry to /usr/share/applications,
# icon to /usr/share/icons/hicolor/128x128/apps/, and symlinks to /usr/local/bin.

if [ "$EUID" -ne 0 ]; then
  echo "This installer must be run as root. Use sudo ./install_system.sh"
  exit 1
fi

INSTALL_DIR="/opt/concord-scanner"
BIN_LINK_DIR="/usr/local/bin"
DESKTOP_DIR="/usr/share/applications"
ICON_DIR="/usr/share/icons/hicolor/128x128/apps"

echo "Installing CONCORD SCANNER to $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
rsync -a --exclude '.venv_scanner' --exclude '.git' --exclude '__pycache__' --exclude 'tests' --exclude 'scan_report.json' ./ "$INSTALL_DIR/"

echo "Installing icon to $ICON_DIR"
mkdir -p "$ICON_DIR"
cp "$INSTALL_DIR/assets/airplane.svg" "$ICON_DIR/concord-scanner.svg"

echo "Creating symlinks in $BIN_LINK_DIR"
ln -sf "$INSTALL_DIR/run_app.py" "$BIN_LINK_DIR/concord-scanner-gui"
ln -sf "$INSTALL_DIR/run_scanner.py" "$BIN_LINK_DIR/concord-scanner"
chmod +x "$INSTALL_DIR/run_app.py" "$INSTALL_DIR/run_scanner.py"

echo "Installing desktop entry to $DESKTOP_DIR"
cat > "$DESKTOP_DIR/concord-scanner.desktop" <<DESKTOP
[Desktop Entry]
Version=1.0
Type=Application
Name=CONCORD SCANNER
Comment=Defensive network scanner (discover hosts, scan common ports, explain risks)
Exec=/usr/local/bin/concord-scanner-gui
Icon=concord-scanner
Terminal=false
Categories=Utility;Network;
StartupNotify=true
DESKTOP

echo "Update icon cache (may require gtk-update-icon-cache on some systems)"
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -f /usr/share/icons/hicolor >/dev/null || true
fi

echo "Installed system-wide. Run 'concord-scanner-gui' to start the application." 
