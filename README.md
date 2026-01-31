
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
Full installer
-
A single self-extracting installer is provided in `dist/concord-installer.sh`. It embeds the packaged `.deb` and verifies an internal checksum before installing.

To verify the embedded package without installing:

```bash
bash dist/concord-installer.sh --dry-run
```

To install system-wide (requires `sudo`):

```bash
sudo bash dist/concord-installer.sh
```

To uninstall:

```bash
# Concord Scanner

Creator & Owner: Archil Veltauri

Quick usage
- Run the GUI:

```bash
./concord-scanner-gui
```

- Run the CLI (dry-run):

```bash
./concord-scanner --network 192.168.1.0/24
```

- Run the CLI (active scan — will perform probes):

```bash
./concord-scanner --network 192.168.1.0/24 --yes
```

Requirements
- Python 3
- Optional: `nmap` + `python-nmap` (richer scans), `reportlab` (PDF export), `OPENAI_API_KEY` (online AI summaries)

Warnings & cautions
- This is a defensive, non-exploitative tool. It only scans and reports open services and recommended mitigations.
- Always obtain explicit permission from the network owner before scanning any network.
- Scanning may trigger intrusion detection systems or be logged by network operators.

Files
- Launchers: `concord-scanner-gui`, `concord-scanner` (run from project folder)
- Core package: `scanner/` (contains discovery, scanning, assessment, and GUI code)

Contact
- Owner: Archil Veltauri


