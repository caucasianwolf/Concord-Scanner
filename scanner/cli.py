#!/usr/bin/env python3
import argparse
import json
from typing import List

from scanner.discovery import get_local_network, discover_hosts
from scanner.portscan import tcp_connect_scan
from scanner.assess import assess_host_ports
from scanner.nmap_integration import is_available, nmap_scan


def default_common_ports() -> List[int]:
    return [21, 22, 23, 25, 53, 80, 110, 139, 143, 443, 445, 3306, 3389, 5432, 5900, 8080]


def parse_ports(ports_str: str):
    if not ports_str:
        return default_common_ports()
    parts = [p.strip() for p in ports_str.split(",") if p.strip()]
    ints = []
    for p in parts:
        if "-" in p:
            a, b = p.split("-", 1)
            ints.extend(range(int(a), int(b) + 1))
        else:
            ints.append(int(p))
    return sorted(set(ints))


def main():
    parser = argparse.ArgumentParser(description="Concord Scanner — defensive network scanner")
    parser.add_argument("--network", required=False, help="Target network in CIDR (e.g. 192.168.1.0/24). If omitted, auto-detects local network.")
    parser.add_argument("--ports", default=None, help="Comma or range-separated ports (e.g. 1-1024,22,80). Defaults to common ports.")
    parser.add_argument("--yes", action="store_true", help="Allow active scanning (required to actually scan)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--out", help="Write JSON report to file (when --format json)")
    parser.add_argument("--use-nmap", action="store_true", help="Use nmap (python-nmap) if available for scanning")
    args = parser.parse_args()

    ports = parse_ports(args.ports)

    if not args.network:
        net = get_local_network()
        if not net:
            print("Unable to auto-detect local network; please supply --network")
            return
        print(f"Auto-detected network: {net}")
        args.network = net

    print(f"Performing discovery (ping sweep) on {args.network}...")
    discovered = discover_hosts(args.network)
    hosts = [h["ip"] for h in discovered]
    print(f"Found {len(hosts)} live hosts")

    if not args.yes:
        print("DRY RUN: not performing active port scans. Re-run with --yes to scan discovered hosts.")
        if args.format == "json":
            print(json.dumps({"network": args.network, "hosts": discovered}, indent=2))
        return

    final = []
    for h in discovered:
        ip = h["ip"]
        mac = h.get("mac")
        print(f"Scanning {ip}...")
        if args.use_nmap:
            if is_available():
                try:
                    res = nmap_scan(ip, ports)
                except Exception as e:
                    print(f"nmap scan failed ({e}); falling back to internal TCP scanner.")
                    res = tcp_connect_scan(ip, ports)
            else:
                print("--use-nmap requested but python-nmap or nmap binary is unavailable; falling back to internal TCP scanner.")
                res = tcp_connect_scan(ip, ports)
        else:
            res = tcp_connect_scan(ip, ports)
        assessment = assess_host_ports(ip, res)
        assessment["mac"] = mac
        final.append(assessment)

    if args.format == "json":
        payload = final
        text = json.dumps(payload, indent=2)
        if args.out:
            try:
                with open(args.out, "w", encoding="utf-8") as f:
                    f.write(text)
                print(f"Wrote JSON report to {args.out}")
            except Exception as e:
                print(f"Failed to write report to {args.out}: {e}")
                print(text)
        else:
            print(text)
    else:
        for entry in final:
            print(f"Host: {entry['host']}")
            if not entry["issues"]:
                print("  No open ports of interest discovered.")
            for i in entry["issues"]:
                sev = i.get("severity")
                sev_txt = f" (severity: {sev})" if sev else ""
                print(f"  - Port {i['port']}: {i['service']}{sev_txt}")
                print(f"    Risk: {i['risk']}")
                rem = i.get("remediation")
                if rem:
                    print(f"    Remediation: {rem}")
                if i.get("banner"):
                    print(f"    Banner: {i['banner']}")


if __name__ == "__main__":
    main()
