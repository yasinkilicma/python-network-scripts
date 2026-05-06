#!/usr/bin/env python3
"""
Network Device Configuration Backup Runner

Connects to network devices via SSH and backs up running configuration.
Supports Cisco IOS, Juniper JunOS, and generic devices.
"""

import os
import sys
import json
import argparse
import logging
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from netmiko import ConnectHandler, NetMikoAuthenticationException, NetMikoTimeoutException
except ImportError:
    print("Error: netmiko not installed. Run: pip install netmiko")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

DEVICES_FILE = Path(__file__).parent / "devices.json"
BACKUP_DIR = Path(__file__).parent.parent / "backups"


def load_devices(filepath):
    """Load device inventory from JSON file."""
    with open(filepath, "r") as f:
        return json.load(f)


def get_backup_command(device_type):
    """Return vendor-specific backup command."""
    commands = {
        "cisco_ios": "show running-config",
        "cisco_nxos": "show running-config",
        "cisco_xr": "show running-config",
        "juniper_junos": "show configuration",
        "arista_eos": "show running-config",
        "generic": "show running-config",
    }
    return commands.get(device_type, "show running-config")


def backup_device(device_info):
    """Connect to device and backup configuration."""
    device_name = device_info["hostname"]
    device_type = device_info.get("device_type", "generic")
    ip = device_info["host"]
    username = device_info.get("username", "admin")
    password = device_info.get("password", "")

    logger.info(f"Connecting to {device_name} ({ip})...")

    try:
        connection = ConnectHandler(
            device_type=device_type,
            host=ip,
            username=username,
            password=password,
            timeout=30,
        )
        connection.enable()

        backup_cmd = get_backup_command(device_type)
        output = connection.send_command(backup_cmd, delay_factor=2)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        device_backup_dir = BACKUP_DIR / device_name
        device_backup_dir.mkdir(parents=True, exist_ok=True)

        filename = device_backup_dir / f"{device_name}_{timestamp}.cfg"
        with open(filename, "w") as f:
            f.write(output)

        logger.info(f"Backup saved: {filename}")
        connection.disconnect()
        return {"device": device_name, "status": "success", "file": str(filename)}

    except NetMikoAuthenticationException:
        logger.error(f"Authentication failed for {device_name}")
        return {"device": device_name, "status": "auth_failed", "file": None}

    except NetMikoTimeoutException:
        logger.error(f"Connection timeout for {device_name}")
        return {"device": device_name, "status": "timeout", "file": None}

    except Exception as e:
        logger.error(f"Error backing up {device_name}: {e}")
        return {"device": device_name, "status": "error", "file": None}


def backup_all_devices(max_workers=5):
    """Backup all devices in parallel."""
    if not DEVICES_FILE.exists():
        logger.error(f"Devices file not found: {DEVICES_FILE}")
        sys.exit(1)

    devices = load_devices(DEVICES_FILE)
    logger.info(f"Starting backup for {len(devices)} devices...")

    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(backup_device, dev): dev for dev in devices}

        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            status_icon = "OK" if result["status"] == "success" else "FAIL"
            logger.info(f"[{status_icon}] {result['device']}: {result['status']}")

    success_count = sum(1 for r in results if r["status"] == "success")
    logger.info(f"Backup complete: {success_count}/{len(devices)} successful")

    return results


def main():
    parser = argparse.ArgumentParser(description="Network Device Configuration Backup")
    parser.add_argument("--device", help="Specific device hostname to backup")
    parser.add_argument("--all", action="store_true", help="Backup all devices")
    parser.add_argument("--workers", type=int, default=5, help="Parallel workers")

    args = parser.parse_args()

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    if args.device:
        devices = load_devices(DEVICES_FILE)
        device = next((d for d in devices if d["hostname"] == args.device), None)
        if device:
            backup_device(device)
        else:
            logger.error(f"Device not found: {args.device}")
            sys.exit(1)

    elif args.all:
        backup_all_devices(max_workers=args.workers)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()