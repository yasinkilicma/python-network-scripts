# Python Network Scripts - Usage Guide

## Installation

```bash
pip install -r requirements.txt
```

## Configuration Backup

### Setup Device Inventory

Edit `config_backup/devices.json`:

```json
[
  {
    "hostname": "core-rtr-01",
    "host": "192.168.1.10",
    "device_type": "cisco_ios",
    "username": "admin",
    "password": "your_password",
    "location": "DataCenter-Frankfurt"
  }
]
```

### Backup All Devices

```bash
python config_backup/backup_runner.py --all
```

### Backup Specific Device

```bash
python config_backup/backup_runner.py --device core-rtr-01
```

## Configuration Parsing

### Parse Cisco Configuration

```bash
python config_parser/parse_cisco.py --file router.cfg --report
```

### Parse Juniper Configuration

```bash
python config_parser/parse_juniper.py --file firewall.conf --report
```

### Compare Two Configs

```bash
python config_parser/diff_configs.py config_old.cfg config_new.cfg
```

### Parse Programatically

```python
from config_parser.parse_cisco import CiscoConfig

config = CiscoConfig.from_file('router.cfg')

# Get summary
print(config.generate_summary())

# Get interfaces
for iface in config.get_interfaces():
    print(f"{iface['name']}: {iface.get('ip_address')}")

# Get routes
for route in config.get_routes():
    print(f"{route['prefix']} -> {route['next_hop']}")
```

## Network Reporting

### Generate HTML Report

```bash
python reporting/generate_report.py --data config_backup/devices.json --output report.html
```

### Check Port Availability

```bash
python reporting/port_checker.py --host 192.168.1.10 --ports 22,80,443
```

## Network Automation

### Ping Sweep

```bash
python automation/batch_ping.py --network 192.168.1.0/24
```

### Extract ARP Table

```bash
python automation/arp_table.py --all --output arp_data.csv
```

## Troubleshooting

### "netmiko not installed"

```bash
pip install netmiko
```

### Connection Timeout

Increase timeout in script:
```python
connection = ConnectHandler(..., timeout=60)
```

### Authentication Failed

- Check username/password in devices.json
- Verify SSH access to device
- Check if device requires enable password