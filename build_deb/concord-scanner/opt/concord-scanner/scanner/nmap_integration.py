"""Optional nmap integration using python-nmap.

This module is optional — if `python-nmap` or the `nmap` binary is missing, callers
should fall back to the internal TCP scanner.
"""
from typing import List, Dict

try:
    import nmap  # type: ignore
except Exception:
    nmap = None  # type: ignore


def is_available() -> bool:
    return nmap is not None


def nmap_scan(host: str, ports: List[int], args: str = "-sT -Pn") -> List[Dict]:
    """Run a simple nmap scan returning list of {port, open, banner}.

    `args` can be tuned (default: TCP connect scan, no ping).
    Requires `python-nmap` and the `nmap` binary to be installed.
    """
    if not is_available():
        raise RuntimeError("python-nmap not available")

    nm = nmap.PortScanner()
    port_str = ",".join(str(p) for p in ports)
    # construct arguments; specify ports with -p
    scan_args = f"-p {port_str} {args}"
    res = nm.scan(hosts=host, arguments=scan_args)
    out = []
    try:
        host_data = res.get("scan", {}).get(host, {})
        proto = host_data.get("tcp", {})
        for p_str, info in proto.items():
            portnum = int(p_str)
            state = info.get("state") == "open"
            banner = info.get("product", "") or info.get("name", "") or ""
            out.append({"port": portnum, "open": state, "banner": banner})
    except Exception:
        pass
    return sorted(out, key=lambda x: x["port"]) 
