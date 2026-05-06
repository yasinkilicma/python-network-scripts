#!/usr/bin/env python3
"""
Juniper JunOS Configuration Parser

Parses Juniper JunOS configurations and extracts:
- System settings
- Interfaces
- Security zones and policies
- NAT rules
- Routing instances
"""

import re
import argparse
from typing import Dict, List, Optional


class JuniperConfig:
    """Parser for Juniper JunOS configuration files."""

    def __init__(self, config_text: str):
        self.config_text = config_text
        self.lines = config_text.splitlines()

    @classmethod
    def from_file(cls, filepath: str) -> "JuniperConfig":
        """Load configuration from file."""
        with open(filepath, "r") as f:
            return cls(f.read())

    def get_hostname(self) -> Optional[str]:
        """Extract device hostname."""
        match = re.search(r'host-name\s+(\S+);', self.config_text)
        return match.group(1) if match else None

    def get_interfaces(self) -> List[Dict]:
        """Extract interface configurations."""
        interfaces = []
        current_iface = None

        for line in self.lines:
            stripped = line.strip()

            if stripped.startswith("interfaces {"):
                continue
            elif "interface " in stripped and "{" in stripped:
                if current_iface:
                    interfaces.append(current_iface)

                match = re.search(r'(\S+)\s*{', stripped)
                if match:
                    current_iface = {
                        "name": match.group(1),
                        "description": None,
                        "ip_address": None,
                    }

            elif current_iface:
                if "description " in stripped:
                    match = re.search(r'description\s+"([^"]+)"', stripped)
                    if match:
                        current_iface["description"] = match.group(1)

                elif "address " in stripped:
                    match = re.search(r'address\s+([^/]+)/(\d+)', stripped)
                    if match:
                        current_iface["ip_address"] = f"{match.group(1)}/{match.group(2)}"

                elif stripped == "}":
                    current_iface = None

        if current_iface:
            interfaces.append(current_iface)

        return interfaces

    def get_security_zones(self) -> List[Dict]:
        """Extract security zones."""
        zones = []
        current_zone = None

        for line in self.lines:
            stripped = line.strip()

            if "security-zone " in stripped and "{" in stripped:
                if current_zone:
                    zones.append(current_zone)

                match = re.search(r'security-zone\s+(\S+)\s*{', stripped)
                if match:
                    current_zone = {
                        "name": match.group(1),
                        "interfaces": [],
                    }

            elif current_zone:
                if "interfaces " in stripped:
                    match = re.search(r'interfaces\s+"([^"]+)"', stripped)
                    if match:
                        current_zone["interfaces"].append(match.group(1))

                elif stripped == "}":
                    current_zone = None

        if current_zone:
            zones.append(current_zone)

        return zones

    def get_security_policies(self) -> List[Dict]:
        """Extract security policies."""
        policies = []

        for line in self.lines:
            stripped = line.strip()

            if "policy " in stripped and "from-zone-member" not in stripped:
                match = re.search(r'policy\s+"([^"]+)"', stripped)
                if match:
                    policies.append({
                        "name": match.group(1),
                        "config": stripped,
                    })

        return policies

    def get_nat_rules(self) -> List[Dict]:
        """Extract NAT rules."""
        nat_rules = []

        for line in self.lines:
            stripped = line.strip()

            if "nat {" in stripped or "source nat" in stripped or "destination nat" in stripped:
                nat_rules.append({"type": "nat", "config": stripped})

        return nat_rules

    def get_routing_options(self) -> Dict:
        """Extract routing options."""
        routes = {
            "static": [],
            "protocols": [],
        }

        in_static = False
        in_protocols = False

        for line in self.lines:
            stripped = line.strip()

            if stripped.startswith("routing-options {"):
                in_static = True
                continue

            if in_static:
                if stripped.startswith("static {"):
                    continue
                elif "route " in stripped:
                    match = re.search(r'route\s+(\S+)', stripped)
                    if match:
                        routes["static"].append(match.group(1))
                elif stripped == "}":
                    in_static = False

        return routes

    def generate_summary(self) -> Dict:
        """Generate configuration summary."""
        return {
            "hostname": self.get_hostname(),
            "interface_count": len(self.get_interfaces()),
            "security_zone_count": len(self.get_security_zones()),
            "security_policy_count": len(self.get_security_policies()),
            "nat_rule_count": len(self.get_nat_rules()),
            "static_route_count": len(self.get_routing_options()["static"]),
        }


def main():
    parser = argparse.ArgumentParser(description="Parse Juniper JunOS configuration")
    parser.add_argument("--file", required=True, help="Configuration file path")
    parser.add_argument("--report", action="store_true", help="Generate detailed report")

    args = parser.parse_args()

    config = JuniperConfig.from_file(args.file)

    if args.report:
        print(f"\n=== Juniper Config Report: {config.get_hostname()} ===\n")

        summary = config.generate_summary()
        for key, value in summary.items():
            print(f"  {key}: {value}")

        print("\n--- Interfaces ---")
        for iface in config.get_interfaces()[:5]:
            print(f"  {iface['name']}: {iface.get('ip_address', 'no IP')}")

        print("\n--- Security Zones ---")
        for zone in config.get_security_zones():
            print(f"  {zone['name']}: {', '.join(zone['interfaces'])}")

    else:
        summary = config.generate_summary()
        print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()