from typing import List, Dict
import re


def sanitize(text: str) -> str:
    """Return a cleaned, user-friendly string with control and unusual characters removed."""
    if not isinstance(text, str):
        try:
            text = str(text)
        except Exception:
            return ""
    # remove C0 control chars except newline/tab, and other non-printable sequences
    # allow basic printable ASCII and common Unicode range
    text = re.sub(r"[\x00-\x1F\x7F]+", "", text)
    # collapse multiple whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text

# Basic service risk mapping for common ports.
# Each entry provides: name, description, severity (low/medium/high/critical), remediation.
PORT_RISKS = {
    21: {"name": "FTP (21)", "desc": "Cleartext credentials possible; use SFTP/secure alternatives.", "severity": "medium", "remediation": "Disable plain FTP; use SFTP or FTPS; limit access."},
    22: {"name": "SSH (22)", "desc": "Default SSH exposed; enforce key auth, disable password logins, and keep updated.", "severity": "low", "remediation": "Use key-based auth, disable root login, enforce strong keys and patching."},
    23: {"name": "Telnet (23)", "desc": "Telnet is insecure (cleartext). Disable and use SSH.", "severity": "high", "remediation": "Disable Telnet; migrate to SSH or remove service."},
    25: {"name": "SMTP (25)", "desc": "Open SMTP can indicate mail server; ensure proper relay/auth controls and spam protections.", "severity": "medium", "remediation": "Restrict relaying, enable auth, and monitor for abuse."},
    53: {"name": "DNS (53)", "desc": "Open DNS may enable spoofing or recursion abuse; restrict recursion and use rate limits.", "severity": "medium", "remediation": "Disable open recursion, apply ACLs and rate limiting."},
    80: {"name": "HTTP (80)", "desc": "Unencrypted HTTP — consider redirecting to HTTPS and HSTS.", "severity": "low", "remediation": "Enable TLS, redirect HTTP to HTTPS, and use secure headers."},
    110: {"name": "POP3 (110)", "desc": "Cleartext email retrieval; prefer encrypted variants (POP3S).", "severity": "medium", "remediation": "Use TLS/SSL for email retrieval and strong auth."},
    139: {"name": "NetBIOS (139)", "desc": "Legacy Windows file sharing; restrict to LAN and migrate to SMBv3 with authentication.", "severity": "high", "remediation": "Restrict NetBIOS/SMB to trusted networks and patch SMB services."},
    143: {"name": "IMAP (143)", "desc": "Cleartext IMAP — prefer encrypted IMAPS.", "severity": "medium", "remediation": "Enable TLS for IMAP or use secure mail gateways."},
    443: {"name": "HTTPS (443)", "desc": "Encrypted web — check TLS config, supported protocols, and certificate validity.", "severity": "low", "remediation": "Use modern TLS versions, strong ciphers, and valid certs."},
    445: {"name": "SMB (445)", "desc": "Exposed SMB is high risk — restrict, require authentication, and patch promptly.", "severity": "critical", "remediation": "Block SMB at network edge, require VPN and patch endpoints."},
    3306: {"name": "MySQL (3306)", "desc": "Database exposed — should not be directly internet-accessible; use firewall/VPC and strong auth.", "severity": "high", "remediation": "Restrict DB access to application layer and use strong credentials."},
    3389: {"name": "RDP (3389)", "desc": "Remote Desktop exposed — enforce NLA, MFA, and VPN access only.", "severity": "critical", "remediation": "Restrict RDP via VPN, enable MFA and NLA, and monitor access."},
    5432: {"name": "Postgres (5432)", "desc": "Database exposed — restrict access, require auth and network controls.", "severity": "high", "remediation": "Limit access via firewall and use strong authentication."},
    5900: {"name": "VNC (5900)", "desc": "VNC often lacks encryption; enforce tunneling and authentication.", "severity": "high", "remediation": "Tunnel VNC over SSH or VPN and require strong auth."},
    8080: {"name": "HTTP-alt (8080)", "desc": "Alternative HTTP port; apply same HTTPS/TLS considerations.", "severity": "low", "remediation": "Use TLS and secure the web application."},
}


def assess_host_ports(host: str, scan_results: List[Dict]) -> Dict:
    """Return assessment for a host given scan results list of {port,open,banner}.

    Adds `severity` and `remediation` for known services. Keeps `risk` for backward compatibility.
    """
    issues = []
    for r in scan_results:
        if not r.get("open"):
            continue
        p = r["port"]
        banner = sanitize(r.get("banner", ""))
        if p in PORT_RISKS:
            info = PORT_RISKS[p]
            issues.append({
                "port": p,
                "service": sanitize(info["name"]),
                "risk": sanitize(info["desc"]),
                "severity": info.get("severity", "medium"),
                "remediation": sanitize(info.get("remediation", "Investigate and apply appropriate controls.")),
                "banner": banner,
            })
        else:
            issues.append({
                "port": p,
                "service": sanitize(f"tcp/{p}"),
                "risk": sanitize("Unknown service; investigate banner."),
                "severity": "medium",
                "remediation": sanitize("Inspect service banner and restrict access if unnecessary."),
                "banner": banner,
            })

    return {"host": host, "issues": issues}
