#!/usr/bin/env python3
"""
Network Report Generator

Generates HTML reports for network inventory and device status.
"""

import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List

try:
    from jinja2 import Template
except ImportError:
    print("Error: jinja2 not installed. Run: pip install jinja2")
    Template = None


REPORT_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Network Inventory Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        h1 { color: #333; }
        .summary { display: flex; gap: 20px; margin: 20px 0; }
        .stat-box { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .stat-box h3 { margin: 0 0 10px 0; color: #666; font-size: 14px; }
        .stat-box .value { font-size: 32px; font-weight: bold; color: #333; }
        table { width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; }
        th { background: #4a90d9; color: white; padding: 12px; text-align: left; }
        td { padding: 10px 12px; border-bottom: 1px solid #eee; }
        tr:hover { background: #f9f9f9; }
        .status-ok { color: green; }
        .status-warning { color: orange; }
        .status-down { color: red; }
        .generated { color: #999; font-size: 12px; text-align: center; margin-top: 30px; }
    </style>
</head>
<body>
    <h1>Network Inventory Report</h1>

    <div class="summary">
        <div class="stat-box">
            <h3>Total Devices</h3>
            <div class="value">{{ total_devices }}</div>
        </div>
        <div class="stat-box">
            <h3>Routers</h3>
            <div class="value">{{ router_count }}</div>
        </div>
        <div class="stat-box">
            <h3>Switches</h3>
            <div class="value">{{ switch_count }}</div>
        </div>
        <div class="stat-box">
            <h3>Firewalls</h3>
            <div class="value">{{ firewall_count }}</div>
        </div>
    </div>

    <h2>Device Inventory</h2>
    <table>
        <thead>
            <tr>
                <th>Hostname</th>
                <th>IP Address</th>
                <th>Type</th>
                <th>Location</th>
            </tr>
        </thead>
        <tbody>
            {% for device in devices %}
            <tr>
                <td>{{ device.hostname }}</td>
                <td>{{ device.ip }}</td>
                <td>{{ device.type }}</td>
                <td>{{ device.location }}</td>
            </tr>
            {% endfor %}
        </tbody>
    </table>

    <div class="generated">
        Generated: {{ generation_time }}
    </div>
</body>
</html>
"""


def load_device_data(json_file: str) -> List[Dict]:
    """Load device data from JSON file."""
    with open(json_file, "r") as f:
        return json.load(f)


def generate_report(device_data: List[Dict], output_file: str):
    """Generate HTML report from device data."""
    if Template is None:
        print("Jinja2 not available, using simple output")
        for device in device_data:
            print(f"{device.get('hostname')}: {device.get('ip')}")
        return

    router_count = sum(1 for d in device_data if "router" in d.get("type", "").lower())
    switch_count = sum(1 for d in device_data if "switch" in d.get("type", "").lower())
    firewall_count = sum(1 for d in device_data if "firewall" in d.get("type", "").lower())

    context = {
        "devices": device_data,
        "total_devices": len(device_data),
        "router_count": router_count,
        "switch_count": switch_count,
        "firewall_count": firewall_count,
        "generation_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    template = Template(REPORT_TEMPLATE)
    html_content = template.render(**context)

    with open(output_file, "w") as f:
        f.write(html_content)

    print(f"Report generated: {output_file}")


def main():
    parser = argparse.ArgumentParser(description="Generate network inventory report")
    parser.add_argument("--data", default="config_backup/devices.json", help="Device data JSON file")
    parser.add_argument("--output", default="network_report.html", help="Output HTML file")

    args = parser.parse_args()

    if not Path(args.data).exists():
        print(f"Error: Data file not found: {args.data}")
        return

    device_data = load_device_data(args.data)
    generate_report(device_data, args.output)


if __name__ == "__main__":
    main()