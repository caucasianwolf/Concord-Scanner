
# Concord Scanner (CONCORD SCANNER)

Concord Scanner is a defensive network reconnaissance tool that discovers live hosts on a local network, scans common TCP ports, and provides concise, non-exploitative risk explanations and remediation guidance.

Author & Owner
-
Archil Veltauri — author and owner of this script and the Concord Scanner project.

Quick start (dry-run — no active scans):

```bash
PYTHONPATH=. python run_scanner.py --network 192.168.1.0/24
```

Run an active scan (uses TCP connect scans unless `python-nmap` + `nmap` are installed and `--use-nmap` is requested):

```bash
PYTHONPATH=. python run_scanner.py --network 192.168.1.0/24 --yes --use-nmap
```

Run the GUI application (CONCORD SCANNER):

```bash
PYTHONPATH=. python run_app.py
```

Virtual environment and optional dependencies
-
1. Create and activate a venv:

```bash
python3 -m venv .venv_scanner
source .venv_scanner/bin/activate
```

2. Install optional integration (nmap):

```bash
pip install -r requirements.txt
# ensure the `nmap` binary is installed on your system (e.g. `sudo apt install nmap`)
```

Desktop launcher
-
To install a desktop shortcut for easier launching, run:

```bash
./install_desktop.sh
```

The installer will copy `concord-scanner.desktop` to `~/.local/share/applications` and make it executable. The desktop entry runs the GUI from the project directory.

Full installer
-
You can install CONCORD SCANNER to your user directory (recommended) using the provided `install.sh` script. This copies the application to `~/.local/share/concord-scanner`, creates wrappers in `~/.local/bin` (`concord-scanner` and `concord-scanner-gui`), and installs a desktop entry using an airplane icon.

```bash
./install.sh
```

To uninstall:

```bash
./uninstall.sh
```

Make sure `$HOME/.local/bin` is in your `PATH` to run `concord-scanner` directly.

System-wide installation
-
If you want to install CONCORD SCANNER system-wide (for all users) on a Linux system, use the `install_system.sh` script with root privileges. This will copy the application to `/opt/concord-scanner`, install an icon under `/usr/share/icons/hicolor/128x128/apps/concord-scanner.svg`, create symlinks in `/usr/local/bin`, and add a desktop entry under `/usr/share/applications`.

To install system-wide (requires `sudo`):

```bash
sudo ./install_system.sh
```

To uninstall system-wide:

```bash
sudo ./uninstall_system.sh
```

Notes:
- After system install, users can start the GUI by running `concord-scanner-gui` or from desktop menus.
- You may need to re-run `sudo gtk-update-icon-cache /usr/share/icons/hicolor` depending on your distribution.

Security & safety
-
- This tool is defensive by design: it reports open ports and offers remediation advice — it does not attempt to exploit services.
- Always obtain permission from the network owner before scanning.
- Scans use network probes and may be logged by intrusion detection systems.

Files of interest
-
- `run_scanner.py` — CLI runner (safe defaults, requires `--yes` for active scanning).
- `run_app.py` — GUI launcher for CONCORD SCANNER.
- `scanner/` — main package (`discovery.py`, `portscan.py`, `assess.py`, `cli.py`, `gui.py`).
- `concord-scanner.desktop` and `install_desktop.sh` — desktop shortcut and installer script.

Testing
-
Run the unit tests with:

```bash
PYTHONPATH=. pytest
```

Exporting reports
-
- The GUI and CLI support exporting scan data. From the GUI you can choose export format (`json`, `txt`, or `pdf`) and save either the full scan or just the selected host.
- PDF export requires the `reportlab` Python package (`pip install reportlab`). If `reportlab` is not installed the GUI will notify you and you can export as `json` or `txt` instead.

License
-
Include a license if you want (not provided by default). If you want, I can add an MIT or other license file.

