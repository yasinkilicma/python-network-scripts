#!/usr/bin/env python3
"""
Cisco IOS Configuration Parser

Parses Cisco IOS/IOS-XE configurations and extracts:
- Interfaces
- IP routes
- Access control lists
- VLANs
- NAT rules
- Routing protocols
"""

import re
import argparse
from pathlib import Path
from typing import Dict, List, Optional


class CiscoConfig:
    """Parser for Cisco IOS configuration files."""

    def __init__(self, config_text: str):
        self.config_text = config_text
        self.lines = config_text.splitlines()

    @classmethod
    def from_file(cls, filepath: str) -> "CiscoConfig":
        """Load configuration from file."""
        with open(filepath, "r") as f:
            return cls(f.read())

    def get_hostname(self) -> Optional[str]:
        """Extract device hostname."""
        match = re.search(r"^hostname\s+(\S+)", self.config_text, re.MULTILINE)
        return match.group(1) if match else None

    def get_interfaces(self) -> List[Dict]:
        """Extract all interface configurations."""
        interfaces = []
        current_interface = None

        for line in self.lines:
            line = line.strip()

            if line.startswith("interface "):
                if current_interface:
                    interfaces.append(current_interface)

                iface_name = line.replace("interface ", "")
                current_interface = {
                    "name": iface_name,
                    "description": None,
                    "ip_address": None,
                    "mask": None,
                    "status": "up",
                    "vlan": None,
                }

            elif current_interface:
                if line.startswith("description "):
                    current_interface["description"] = line.replace("description ", "")
                elif line.startswith("ip address "):
                    parts = line.replace("ip address ", "").split()
                    if len(parts) >= 2:
                        current_interface["ip_address"] = parts[0]
                        current_interface["mask"] = parts[1]
                elif line == "shutdown":
                    current_interface["status"] = "admin down"
                elif "switchport access vlan" in line:
                    vlan = re.search(r"vlan\s+(\d+)", line)
                    if vlan:
                        current_interface["vlan"] = vlan.group(1)

        if current_interface:
            interfaces.append(current_interface)

        return interfaces

    def get_routes(self) -> List[Dict]:
        """Extract static routes."""
        routes = []
        pattern = re.compile(r"^ip route\s+(\S+)\s+(\S+)\s+(\S+)")

        for line in self.lines:
            match = pattern.match(line.strip())
            if match:
                routes.append({
                    "prefix": match.group(1),
                    "mask": match.group(2),
                    "next_hop": match.group(3),
                })

        return routes

    def get_acls(self) -> List[Dict]:
        """Extract access control lists."""
        acls = []
        current_acl = None

        for line in self.lines:
            line = line.strip()

            if line.startswith("ip access-list"):
                if current_acl:
                    acls.append(current_acl)

                parts = line.split()
                acl_type = parts[1] if len(parts) > 1 else "unknown"
                acl_name = parts[2] if len(parts) > 2 else ""
                current_acl = {
                    "type": acl_type,
                    "name": acl_name,
                    "entries": [],
                }

            elif current_acl and line:
                current_acl["entries"].append(line)

        if current_acl:
            acls.append(current_acl)

        return acls

    def get_vlans(self) -> List[Dict]:
        """Extract VLAN definitions."""
        vlans = []
        in_vlan_config = False

        for line in self.lines:
            line = line.strip()

            if line.startswith("vlan "):
                vlan_id = re.search(r"vlan\s+(\d+)", line)
                if vlan_id:
                    vlans.append({"id": vlan_id.group(1), "name": None})
                    in_vlan_config = True
            elif in_vlan_config and line.startswith("name "):
                if vlans:
                    vlans[-1]["name"] = line.replace("name ", "")
            elif in_vlan_config and not line.startswith(" "):
                in_vlan_config = False

        return vlans

    def get_nat_rules(self) -> List[Dict]:
        """Extract NAT rules."""
        nat_rules = []

        for line in self.lines:
            line = line.strip()

            if line.startswith("ip nat inside source"):
                parts = line.split()
                nat_rules.append({
                    "type": "inside source",
                    "config": line,
                })
            elif line.startswith("ip nat outside"):
                nat_rules.append({
                    "type": "outside",
                    "config": line,
                })

        return nat_rules

    def get_ospf_config(self) -> Optional[Dict]:
        """Extract OSPF configuration."""
        ospf_config = {"process_id": None, "networks": []}

        for line in self.lines:
            line = line.strip()

            if line.startswith("router ospf"):
                match = re.search(r"router ospf\s+(\d+)", line)
                if match:
                    ospf_config["process_id"] = match.group(1)
            elif "network" in line and ospf_config["process_id"]:
                ospf_config["networks"].append(line)

        return ospf_config if ospf_config["process_id"] else None

    def get_bgp_config(self) -> Optional[Dict]:
        """Extract BGP configuration."""
        bgp_config = {"asn": None, "neighbors": [], "networks": []}
        in_bgp = False

        for line in self.lines:
            line = line.strip()

            if line.startswith("router bgp"):
                match = re.search(r"router bgp\s+(\d+)", line)
                if match:
                    bgp_config["asn"] = match.group(1)
                    in_bgp = True
            elif in_bgp:
                if line.startswith("neighbor"):
                    bgp_config["neighbors"].append(line)
                elif line.startswith("network"):
                    bgp_config["networks"].append(line)
                elif line.startswith("router") or (line and not line[0].isdigit() and not line.startswith("!") and not line.startswith(" ")):
                    in_bgp = False

        return bgp_config if bgp_config["asn"] else None

    def get_snmp_config(self) -> List[str]:
        """Extract SNMP configuration."""
        snmp_configs = []

        for line in self.lines:
            line = line.strip()
            if line.startswith("snmp-server"):
                snmp_configs.append(line)

        return snmp_configs

    def generate_summary(self) -> Dict:
        """Generate configuration summary."""
        return {
            "hostname": self.get_hostname(),
            "interface_count": len(self.get_interfaces()),
            "route_count": len(self.get_routes()),
            "acl_count": len(self.get_acls()),
            "vlan_count": len(self.get_vlans()),
            "nat_rule_count": len(self.get_nat_rules()),
            "has_ospf": self.get_ospf_config() is not None,
            "has_bgp": self.get_bgp_config() is not None,
            "snmp_entries": len(self.get_snmp_config()),
        }


def main():
    parser = argparse.ArgumentParser(description="Parse Cisco IOS configuration")
    parser.add_argument("--file", required=True, help="Configuration file path")
    parser.add_argument("--report", action="store_true", help="Generate detailed report")

    args = parser.parse_args()

    config = CiscoConfig.from_file(args.file)

    if args.report:
        print(f"\n=== Cisco Config Report: {config.get_hostname()} ===\n")

        summary = config.generate_summary()
        for key, value in summary.items():
            print(f"  {key}: {value}")

        print("\n--- Interfaces ---")
        for iface in config.get_interfaces()[:5]:
            print(f"  {iface['name']}: {iface.get('ip_address', 'no IP')}")

        print("\n--- Routes (first 5) ---")
        for route in config.get_routes()[:5]:
            print(f"  {route['prefix']}/{route['mask']} -> {route['next_hop']}")

    else:
        summary = config.generate_summary()
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()