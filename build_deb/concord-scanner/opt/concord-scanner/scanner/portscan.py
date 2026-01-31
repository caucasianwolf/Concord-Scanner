import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple, Optional


def scan_tcp_port(host: str, port: int, timeout: float = 1.0) -> Tuple[int, bool, str]:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        try:
            s.settimeout(0.5)
            banner = s.recv(1024).decode(errors="ignore").strip()
        except Exception:
            banner = ""
        s.close()
        return port, True, banner
    except Exception:
        try:
            s.close()
        except Exception:
            pass
        return port, False, ""


def tcp_connect_scan(host: str, ports: List[int], workers: int = 100, cancel_event: Optional[object] = None) -> List[dict]:
    """Scan list of ports on host using TCP connect.

    If `cancel_event` is provided it should have an `is_set()` method (like `threading.Event`) and
    the scan will try to stop between port checks.
    """
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(scan_tcp_port, host, p): p for p in ports}
        for fut in as_completed(futures):
            # Check cancel event between results
            try:
                if cancel_event is not None and getattr(cancel_event, "is_set", lambda: False)():
                    break
            except Exception:
                pass

            port = futures[fut]
            try:
                p, open_, banner = fut.result()
                results.append({"port": p, "open": open_, "banner": banner})
            except Exception:
                results.append({"port": port, "open": False, "banner": ""})
    return sorted(results, key=lambda x: x["port"])
