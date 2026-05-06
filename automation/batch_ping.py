#!/usr/bin/env python3
"""
Batch Ping - Network Ping Sweep

Ping sweep an entire network range and report live hosts.
"""

import ipaddress
import subprocess
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed


def ping_host(ip: str, count: int = 1, timeout: int = 1) -> dict:
    """Ping a single host."""
    result = {
        "ip": str(ip),
        "status": "down",
        "latency": None,
    }

    try:
        cmd = ["ping", "-c", str(count), "-W", str(timeout), str(ip)]
        output = subprocess.check_output(cmd, stderr=subprocess.DEVNULL).decode()

        if "bytes from" in output or "time=" in output:
            result["status"] = "up"
            for line in output.splitlines():
                if "time=" in line:
                    try:
                        time_str = line.split("time=")[1].split()[0]
                        result["latency"] = float(time_str)
                    except (IndexError, ValueError):
                        pass

    except subprocess.CalledProcessError:
        pass
    except Exception:
        pass

    return result


class PingSweep:
    """Ping sweep a network range."""

    def __init__(self, network: str, workers: int = 50):
        self.network = ipaddress.ip_network(network, strict=False)
        self.workers = workers

    def run(self) -> list:
        """Execute ping sweep and return live hosts."""
        live_hosts = []

        print(f"Pinging {self.network.num_addresses} hosts in {self.network}...")

        with ThreadPoolExecutor(max_workers=self.workers) as executor:
            futures = {executor.submit(ping_host, str(ip)): ip for ip in self.network.hosts()}

            for future in as_completed(futures):
                result = future.result()
                if result["status"] == "up":
                    live_hosts.append(result)
                    latency_str = f" ({result['latency']}ms)" if result['latency'] else ""
                    print(f"[UP] {result['ip']}{latency_str}")

        return live_hosts


def main():
    parser = argparse.ArgumentParser(description="Ping sweep a network range")
    parser.add_argument("--network", required=True, help="Network in CIDR notation (e.g., 192.168.1.0/24)")
    parser.add_argument("--workers", type=int, default=50, help="Parallel workers")
    parser.add_argument("--count", type=int, default=1, help="Ping count per host")

    args = parser.parse_args()

    try:
        sweep = PingSweep(args.network, workers=args.workers)
        live_hosts = sweep.run()

        print(f"\n=== Summary ===")
        print(f"Network: {args.network}")
        print(f"Live hosts: {len(live_hosts)}/{sweep.network.num_addresses - 2}")

    except ValueError as e:
        print(f"Error: Invalid network: {e}")


if __name__ == "__main__":
    main()