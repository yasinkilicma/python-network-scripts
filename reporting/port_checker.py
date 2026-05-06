#!/usr/bin/env python3
"""
Port Availability Checker

Checks if specified ports are open on target hosts.
"""

import socket
import argparse
from concurrent.futures import ThreadPoolExecutor


def check_port(host: str, port: int, timeout: float = 2.0) -> dict:
    """Check if a port is open on a host."""
    result = {
        "host": host,
        "port": port,
        "status": "closed",
        "service": socket.getservbyport(port) if port <= 1024 else "unknown",
    }

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        connection = sock.connect_ex((host, port))
        sock.close()

        if connection == 0:
            result["status"] = "open"

    except socket.gaierror:
        result["status"] = "DNS error"
    except socket.timeout:
        result["status"] = "timeout"
    except Exception as e:
        result["status"] = f"error: {e}"

    return result


def check_ports(host: str, ports: list, timeout: float = 2.0) -> list:
    """Check multiple ports on a single host."""
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(check_port, host, port, timeout) for port in ports]
        for future in futures:
            results.append(future.result())
    return results


def main():
    parser = argparse.ArgumentParser(description="Check port availability on hosts")
    parser.add_argument("--host", required=True, help="Target host IP or hostname")
    parser.add_argument("--ports", required=True, help="Comma-separated port list (e.g., 22,80,443)")

    args = parser.parse_args()

    try:
        ports = [int(p.strip()) for p in args.ports.split(",")]
    except ValueError:
        print("Error: Invalid port number")
        return

    print(f"Checking ports {ports} on {args.host}...\n")

    results = check_ports(args.host, ports)

    for result in results:
        status_icon = "OK" if result["status"] == "open" else "FAIL"
        print(f"[{status_icon}] Port {result['port']} ({result['service']}): {result['status']}")


if __name__ == "__main__":
    main()