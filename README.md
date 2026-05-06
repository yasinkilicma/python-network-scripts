# Python Network Scripts

A collection of Python scripts for network automation, configuration management, and infrastructure monitoring. Designed for network engineers who want to automate repetitive tasks.

## Overview

This repository provides production-ready Python scripts for:
- **Configuration Backup**: Multi-vendor network device configuration backup
- **Configuration Parsing**: Parse and analyze Cisco/Juniper configurations
- **Network Reporting**: Generate HTML reports, check port availability
- **Network Automation**: Ping sweeps, ARP table extraction, batch operations

## Project Structure

```
python-network-scripts/
├── README.md
├── config_backup/
│   ├── backup_runner.py       # Multi-vendor backup automation
│   └── devices.json           # Device inventory
├── config_parser/
│   ├── parse_cisco.py         # Cisco IOS/IOS-XE parser
│   ├── parse_juniper.py       # Juniper JunOS parser
│   └── diff_configs.py       # Configuration diff tool
├── reporting/
│   ├── generate_report.py     # HTML report generator
│   └── port_checker.py        # Port availability checker
├── automation/
│   ├── batch_ping.py          # Ping sweep network range
│   └── arp_table.py          # ARP table extractor
├── requirements.txt
└── docs/
    └── usage-guide.md
```

## Prerequisites

- Python 3.8+
- `netmiko` for device connectivity
- `paramiko` for SSH
- `jinja2` for templating
- `openpyxl` for Excel reports (optional)

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Configuration Backup

```bash
python config_backup/backup_runner.py --device edge-rtr-01
```

### Parse Cisco Config

```bash
python config_parser/parse_cisco.py --file router.cfg --report
```

### Ping Sweep

```bash
python automation/batch_ping.py --network 192.168.1.0/24
```

## Scripts Description

### Config Backup (`config_backup/`)

| Script | Description |
|--------|-------------|
| `backup_runner.py` | Connects to devices via SSH/NETCONF, backs up running-config |
| `devices.json` | Device inventory with IP, credentials, vendor info |

### Config Parser (`config_parser/`)

| Script | Description |
|--------|-------------|
| `parse_cisco.py` | Parse Cisco IOS configs, extract interfaces, ACLs, routes |
| `parse_juniper.py` | Parse Juniper configs, extract policies, NAT rules |
| `diff_configs.py` | Compare two configs, show differences |

### Reporting (`reporting/`)

| Script | Description |
|--------|-------------|
| `generate_report.py` | Generate HTML network inventory report |
| `port_checker.py` | Check if ports are open on target hosts |

### Automation (`automation/`)

| Script | Description |
|--------|-------------|
| `batch_ping.py` | Ping sweep entire network range, report live hosts |
| `arp_table.py` | Extract ARP table from devices, export to CSV |

## Usage Examples

### Backup All Devices

```bash
python config_backup/backup_runner.py --all
```

### Parse Cisco Config and Extract Routes

```python
from parse_cisco import CiscoConfig

config = CiscoConfig.from_file('router.cfg')
routes = config.get_routes()

for route in routes:
    print(f"{route['prefix']} -> {route['next_hop']}")
```

### Generate Network Report

```bash
python reporting/generate_report.py --output network_report.html
```

### Ping Sweep

```python
from batch_ping import PingSweep

sweep = PingSweep('192.168.1.0/24')
live_hosts = sweep.run()
print(f"Found {len(live_hosts)} live hosts")
```

## Technologies Used

| Library | Purpose |
|---------|---------|
| netmiko | Multi-vendor SSH automation |
| paramiko | SSH protocol implementation |
| jinja2 | Configuration templating |
| ipaddress | IP address manipulation |
| concurrent.futures | Parallel task execution |
| json | Configuration file handling |
| csv | Data export |

## Author

**Yasin Kilic** — Network Specialist & Data Center Engineer

[LinkedIn](https://www.linkedin.com/in/yasin-kilic-cyber-security/?locale=en)