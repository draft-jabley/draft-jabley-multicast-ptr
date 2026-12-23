#!/usr/bin/env python3
"""Make the tables of labels in the draft from proposed-labels.csv.

Usage: make-appendix.py proposed-labels.csv
This writes initial-ipv4.table and initial-ipv6.table in the same directory.
"""

import csv
import ipaddress
import pathlib
import sys

DISPOSITION = {
    "MCAST.NET": "existing",
    "IPv4 name": "matching",
    "description": "proposed",
    "adjusted": "proposed",
}


def compress(address):
    if ":" not in address:
        return address
    scope, rest = address[:4], address[4:]
    return scope + str(ipaddress.ip_address("ff00" + rest)).upper()[4:]


def main():
    source = pathlib.Path(sys.argv[1])
    lines = {"IPv4": [], "IPv6": []}
    with open(source, newline="") as f:
        for row in csv.DictReader(f):
            entries = [(row["DNS Label"], DISPOSITION[row["Source"]])]
            if row["Alias"]:
                entries.append((row["Alias"], "alias"))
            for label, disposition in entries:
                lines[row["Family"]].append(
                    f"{compress(row['Address']):15} {label:30} "
                    f"{disposition}")
    for family, body in lines.items():
        head = f"{'Address':15} {'DNS Label':30} Disposition"
        rule = f"{'-' * 15} {'-' * 30} {'-' * 11}"
        path = source.with_name(f"initial-{family.lower()}.table")
        path.write_text("\n".join([head, rule] + body) + "\n")


if __name__ == "__main__":
    main()
