#!/usr/bin/env python3
"""Propose address labels for existing multicast address assignments.

Follows the procedure in the IANA Considerations section of
draft-jabley-multicast-ptr: keep the label of an existing name in
MCAST.NET, and otherwise derive one from the registry description, using
the adjustments listed in PURPOSE and LABEL below. The results are checked
against the rules for syntax and uniqueness in the draft.

Usage: propose-labels.py > proposed-labels.csv
"""

import csv
import ipaddress
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

REGISTRY = "https://www.iana.org/assignments/{0}/{0}.xml"
RESOLVER = "https://cloudflare-dns.com/dns-query"
NS = "{http://www.iana.org/assignments}"

IPV6_REGISTRIES = ("node-local", "link-local", "site-local", "variable")
SCOPES = {
    "1": "interface-local", "2": "link-local", "3": "realm-local",
    "4": "admin-local", "5": "site-local", "8": "organization-local",
    "e": "global",
}

# Descriptions that differ, but refer to the same purpose. The key is the
# description converted to a label.
PURPOSE = {
    "all-coap-nodes": "coap",
    "all-core-resource-directories": "core-rd",
    "all-nodes-address": "all-systems",
    "all-routers-address": "all-routers",
    "all-routers-on-this-subnet": "all-routers",
    "all-systems-on-this-subnet": "all-systems",
    "any-private-experiment": "experiment",
    "capwap-ac": "capwap-acs",
    "all-acs-multicast-address": "capwap-acs",
    "all-sip-servers": "sip",
    "mbus-ipv6": "mbus",
    "mdnsv6": "mdns",
    "network-time-protocol-ntp": "ntp",
    "ntp-network-time-protocol": "ntp",
    "ospfigp": "ospf-all",
    "ospfigp-designated-routers": "ospf-designated",
    "ospfigp-ospfigp-all-routers": "ospf-all",
    "ospfigp-ospfigp-designated-routers": "ospf-designated",
    "pfn": "nbc-pfn",
    "pro": "nbc-pro",
    "rip-routers": "rip-routers",
    "rip2-routers": "rip-routers",
    "swapappmulticast": "swapapp",
    "swapapp-multicast": "swapapp",
}

# Labels for descriptions that do not make good ones. The key is the
# purpose, or the description converted to a label.
LABEL = {
    "1451-dot5-802-discovery": "ieee1451-discovery",
    "1451-dot5-802-group-1": "ieee1451-group-1",
    "1451-dot5-802-group-2": "ieee1451-group-2",
    "1451-dot5-802-group-3": "ieee1451-group-3",
    "1451-dot5-802-group-4": "ieee1451-group-4",
    "3gpp-mbms-sach": "mbms-sach",
    "al-mpp-hello": "mpp-hello",
    "all-bbf-access-nodes": "bbf-access-nodes",
    "all-dhcp-relay-agents-and-servers": "dhcp-agents",
    "all-dhcp-servers": "dhcp-servers",
    "all-mldv2-capable-routers": "mldv2-routers",
    "canon-device-control": "canon-device-ctrl",
    "ccnx-not-for-global-routing": "ccnx",
    "cell-broadcast-encapsulation": "cell-broadcast",
    "crestron-autodiscover-config": "crestron-discovery",
    "device-discovery-config": "comtech-discovery",
    "dtcp-announcement": "dtcp",
    "iadt-discovery": "iadt",
    "inter-rfid-reader-protocol": "rfid-reader",
    "intercontinental-exchange-inc": "ice",
    "jdp-java-discovery-protocol": "jdp",
    "link-local-multicast-name-resolution": "llmnr",
    "monitoring-discovery-protocol": "monitoring-discovery",
    "network-virtualization-overlay-nvo-bum-traffic": "nvo-bum",
    "nix-local-binary-caches": "nix-caches",
    "osibytes-pyblox-global-service": "pyblox",
    "ramp-altitudecdn-multicastplus": "ramp-multicastplus",
    "rfc3692-style-experiment": "rfc3692-experiment",
    "safetynet-p-potentially-igmpv1": "safetynet-p",
    "sanyo-denki-co-ltd": "sanyo-denki",
}

# Labels for particular addresses, where the methods above give one that is
# misleading or not unique. These also override existing names.
ADDRESS = {
    "224.0.0.150": "ramp-multicastplus-local",
    "224.0.1.76": "iapp-2",
    "224.0.23.1": "ricoh-device-ctrl-1",
    "224.0.23.2": "ricoh-device-ctrl-2",
    "224.0.23.173": "philips-health-1",
    "224.0.23.174": "philips-health-2",
    "224.1.0.38": "dantz-2",
    "FF01:0:0:0:0:0:0:1": "all-nodes",
    "FF02:0:0:0:0:0:0:1": "all-nodes",
    "FF02:0:0:0:0:0:0:9": "ripng-routers",
    "FF02:0:0:0:0:0:0:F": "upnp-link",
    "FF0X:0:0:0:0:0:0:12E": "ricoh-device-ctrl-1",
    "FF0X:0:0:0:0:0:0:12F": "ricoh-device-ctrl-2",
    "FF0X:0:0:0:0:0:0:135": "philips-health-1",
    "FF0X:0:0:0:0:0:0:136": "philips-health-2",
}

# Alias labels, as listed in the draft.
ALIAS = {
    "224.0.0.1": "all-nodes",
    "FF01:0:0:0:0:0:0:1": "all-systems",
    "FF02:0:0:0:0:0:0:1": "all-systems",
}

NOTE = {
    "224.0.1.65": "iapp.mcast.net has the addresses 224.0.1.65 and 224.0.1.76",
    "224.0.1.76": "iapp.mcast.net has the addresses 224.0.1.65 and 224.0.1.76",
    "224.1.0.38": "dantz.mcast.net is 224.0.1.38, which is unassigned",
    "FF02:0:0:0:0:0:0:9": "Used by RIPng (RFC 2080), not RIP version 2",
}


def fetch(url, headers=None):
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers=headers or {})
            with urllib.request.urlopen(request, timeout=20) as response:
                return response.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def lookup(name, rrtype):
    """Return the RDATA of matching records, or an empty list."""
    query = urllib.parse.urlencode({"name": name, "type": rrtype})
    answer = json.loads(fetch(f"{RESOLVER}?{query}",
                              {"Accept": "application/dns-json"}))
    if answer["Status"] not in (0, 3):
        sys.exit(f"lookup of {name} {rrtype} failed: {answer}")
    code = {"A": 1, "PTR": 12}[rrtype]
    return [r["data"] for r in answer.get("Answer", []) if r["type"] == code]


def to_label(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def assignments(group):
    """Yield registry id, address and description of assigned addresses."""
    root = ET.fromstring(fetch(REGISTRY.format(group)))
    for registry in root.iter(NS + "registry"):
        name = registry.get("id")
        if group.startswith("ipv6") and name not in IPV6_REGISTRIES:
            continue
        for record in registry.findall(NS + "record"):
            address = record.find(NS + "addr")
            description = record.find(NS + "description")
            if address is None or description is None:
                continue
            address = "".join(address.itertext()).strip()
            description = " ".join("".join(description.itertext()).split())
            if re.search(r"[-/]", address):
                continue
            if re.match(r"(unassigned|variable scope)", description, re.I):
                continue
            if re.search(r"^(reserved|deprecated)|\((reserved|deprecated)\)",
                         description, re.I):
                continue
            yield name, address, description


def purpose(description):
    key = to_label(description)
    return PURPOSE.get(key, key)


def choose(address, description, name, name_source):
    """Return a label, and where it came from."""
    if address in ADDRESS:
        return ADDRESS[address], "adjusted"
    if name:
        return name, name_source
    key = purpose(description)
    label = LABEL.get(key, key)
    if label == to_label(description):
        return label, "description"
    return label, "adjusted"


def main():
    v4 = list(assignments("multicast-addresses"))
    v6 = list(assignments("ipv6-multicast-addresses"))
    errors = []

    def existing(address):
        targets = lookup(ipaddress.ip_address(address).reverse_pointer, "PTR")
        match = [re.fullmatch(r"([^.]+)\.mcast\.net\.", t, re.I)
                 for t in targets]
        return match[0].group(1).lower() if match and match[0] else None

    with ThreadPoolExecutor(8) as pool:
        published = dict(zip([a for _, a, _ in v4],
                             pool.map(existing, [a for _, a, _ in v4])))

    rows, by_purpose = [], {}
    for _, address, description in v4:
        name = published[address]
        if name:
            by_purpose.setdefault(purpose(description), name)
        rows.append(["IPv4", address,
                     *choose(address, description, name, "MCAST.NET"),
                     description, NOTE.get(address, "")])
    for _, address, description in v6:
        name = by_purpose.get(purpose(description))
        rows.append(["IPv6", address,
                     *choose(address, description, name, "IPv4 name"),
                     description, NOTE.get(address, "")])

    labels = [row[:3] for row in rows]
    labels += [[row[0], row[1], ALIAS[row[1]]] for row in rows
               if row[1] in ALIAS]
    used = {}
    for family, address, label in labels:
        if not re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?", label) \
                or label[2:4] == "--":
            errors.append(f"{address}: bad syntax: {label}")
        if family == "IPv4":
            names = [label]
            if label in SCOPES.values():
                errors.append(f"{address}: matches a scope label: {label}")
        else:
            scope = address[3].lower()
            scopes = SCOPES if scope == "x" else [scope]
            names = [f"{label}.{SCOPES[s]}" for s in scopes]
        for name in names:
            value = address
            if family == "IPv6":
                value = "ff0*" + address[4:].lower()
            if used.setdefault((family, name), value) != value:
                errors.append(f"{address}: {name} is also "
                              f"{used[(family, name)]}")

    # A new IPv4 label must not match an existing name for another address.
    new = [r for r in labels
           if r[0] == "IPv4" and r[2] != published[r[1]]]
    with ThreadPoolExecutor(8) as pool:
        found = pool.map(lambda r: lookup(f"{r[2]}.mcast.net", "A"), new)
        for row, data in zip(new, found):
            if data and data != [row[1]]:
                errors.append(f"{row[1]}: {row[2]}.mcast.net is {data}")

    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["Family", "Address", "DNS Label", "Alias", "Source",
                  "Description", "Note"])
    for row in rows:
        out.writerow(row[:3] + [ALIAS.get(row[1], "")] + row[3:])
    for error in errors:
        print(error, file=sys.stderr)
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
