import ipaddress
import re
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional


def ping_host(ip: str, timeout: int = 1) -> bool:
    try:
        # Linux ping: send 1 packet, wait timeout seconds
        res = subprocess.run(["ping", "-c", "1", "-W", str(timeout), str(ip)],
                             stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        return res.returncode == 0
    except Exception:
        return False


def ping_sweep(network_cidr: str, workers: int = 64) -> List[str]:
    """Return list of alive host IP strings in the network CIDR."""
    net = ipaddress.ip_network(network_cidr, strict=False)
    ips = [str(ip) for ip in net.hosts()]
    alive: List[str] = []

    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(ping_host, ip): ip for ip in ips}
        for fut in as_completed(futures):
            ip = futures[fut]
            try:
                if fut.result():
                    alive.append(ip)
            except Exception:
                pass

    return alive


def _get_local_ip() -> Optional[str]:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


def get_local_network(default_prefix: int = 24) -> Optional[str]:
    """Attempt to auto-detect local network in CIDR form (e.g. 192.168.1.0/24).

    Falls back to using the local IP with `default_prefix` when precise prefix can't be determined.
    """
    local_ip = _get_local_ip()
    if not local_ip:
        return None

    # Try to get prefix via `ip -o -4 addr show`
    try:
        out = subprocess.check_output(["ip", "-o", "-4", "addr", "show"], text=True)
        # lines like: 2: eth0    inet 192.168.1.42/24 brd 192.168.1.255 scope global eth0
        for line in out.splitlines():
            if local_ip in line:
                m = re.search(r"(\d+\.\d+\.\d+\.\d+/\d+)", line)
                if m:
                    ip_with_prefix = m.group(1)
                    net = ipaddress.ip_network(ip_with_prefix, strict=False)
                    return str(net)
    except Exception:
        pass

    # Fallback: assume /{default_prefix}
    try:
        parts = local_ip.split(".")
        if len(parts) == 4:
            base = ".".join(parts[:3]) + ".0"
            return f"{base}/{default_prefix}"
    except Exception:
        pass

    return None


def parse_arp_table() -> Dict[str, str]:
    """Parse the kernel neighbor table (ip neigh) to map IP -> MAC where available."""
    result: Dict[str, str] = {}
    try:
        out = subprocess.check_output(["ip", "neigh"], text=True)
        # lines like: 192.168.1.1 dev eth0 lladdr aa:bb:cc:dd:ee:ff REACHABLE
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 5:
                ip = parts[0]
                if "lladdr" in parts:
                    idx = parts.index("lladdr")
                    if idx + 1 < len(parts):
                        mac = parts[idx + 1]
                        result[ip] = mac
    except Exception:
        pass
    return result


def discover_hosts(network_cidr: str = None, workers: int = 128) -> List[Dict]:
    """Discover live hosts in the network and attach ARP MAC addresses when available.

    Returns list of dicts: {"ip": "192.168.1.10", "mac": "aa:bb:.." or None}
    """
    if not network_cidr:
        network_cidr = get_local_network()
        if not network_cidr:
            raise RuntimeError("Unable to determine local network; please specify --network")

    alive = ping_sweep(network_cidr, workers=workers)
    arp = parse_arp_table()
    out: List[Dict] = []
    for ip in alive:
        out.append({"ip": ip, "mac": arp.get(ip)})
    return out

