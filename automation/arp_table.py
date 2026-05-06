#!/usr/bin/env python3
"""
ARP Table Extractor

Connects to network devices and extracts ARP table.
Exports to CSV format for analysis.
"""

import csv
import json
import argparse
from pathlib import Path
from datetime import datetime

try:
    from netmiko import ConnectHandler
except ImportError:
    print("Error: netmiko not installed. Run: pip install netmiko")
    import sys
    sys.exit(1)


def extract_arp_table_cisco(connection) -> list:
    """Extract ARP table from Cisco IOS device."""
    arp_entries = []

    output = connection.send_command("show ip arp", delay_factor=2)

    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 5 and not line.startswith("Protocol"):
            try:
                if "IP" in parts[0] or parts[0][0].isdigit():
                    ip = parts[1] if parts[0] == "IP" else parts[0]
                    mac = parts[3] if len(parts) > 3 else "Unknown"
                    interface = parts[4] if len(parts) > 4 else "Unknown"

                    if ":" in mac or "-" in mac:
                        arp_entries.append({
                            "ip": ip,
                            "mac": mac,
                            "interface": interface,
                        })
            except (IndexError, ValueError):
                continue

    return arp_entries


def extract_arp_table_juniper(connection) -> list:
    """Extract ARP table from Juniper Junos device."""
    arp_entries = []

    output = connection.send_command("show arp", delay_factor=2)

    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 4:
            try:
                ip = parts[0]
                mac = parts[2]
                interface = parts[3] if len(parts) > 3 else "Unknown"

                if ":" in mac:
                    arp_entries.append({
                        "ip": ip,
                        "mac": mac,
                        "interface": interface,
                    })
            except (IndexError, ValueError):
                continue

    return arp_entries


def get_arp_from_device(device_info: dict) -> list:
    """Connect to device and get ARP table."""
    hostname = device_info["hostname"]
    device_type = device_info.get("device_type", "cisco_ios")

    try:
        connection = ConnectHandler(
            device_type=device_type,
            host=device_info["host"],
            username=device_info.get("username", "admin"),
            password=device_info.get("password", ""),
            timeout=30,
        )
        connection.enable()

        if "cisco" in device_type:
            arp_entries = extract_arp_table_cisco(connection)
        elif "juniper" in device_type:
            arp_entries = extract_arp_table_juniper(connection)
        else:
            arp_entries = []

        connection.disconnect()

        for entry in arp_entries:
            entry["device"] = hostname

        return arp_entries

    except Exception as e:
        print(f"Error connecting to {hostname}: {e}")
        return []


def export_to_csv(arp_entries: list, output_file: str):
    """Export ARP entries to CSV."""
    if not arp_entries:
        print("No ARP entries to export")
        return

    fieldnames = ["device", "ip", "mac", "interface"]

    with open(output_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(arp_entries)

    print(f"Exported {len(arp_entries)} entries to {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Extract ARP table from network devices")
    parser.add_argument("--device", help="Device hostname from devices.json")
    parser.add_argument("--all", action="store_true", help="Get ARP from all devices")
    parser.add_argument("--output", default="arp_table.csv", help="Output CSV file")

    args = parser.parse_args()

    devices_file = Path(__file__).parent.parent / "config_backup" / "devices.json"

    if not devices_file.exists():
        print(f"Error: Devices file not found: {devices_file}")
        return

    with open(devices_file, "r") as f:
        devices = json.load(f)

    all_entries = []

    if args.all:
        for device in devices:
            entries = get_arp_from_device(device)
            all_entries.extend(entries)

    elif args.device:
        device = next((d for d in devices if d["hostname"] == args.device), None)
        if device:
            all_entries = get_arp_from_device(device)
        else:
            print(f"Device not found: {args.device}")
            return

    else:
        parser.print_help()
        return

    export_to_csv(all_entries, args.output)


if __name__ == "__main__":
    main()