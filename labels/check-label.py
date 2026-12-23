#!/usr/bin/env python3
#
# Check a DNS label proposed for a new multicast address assignment
# against the rules in draft-jabley-multicast-ptr, using the current
# contents of the IANA registries.
#
# usage: check-label.py [-l labels.csv] address label
#
# The address is written as in the registry, e.g. 224.0.1.1 or
# FF0X::101. The -l option names a file with "Address", "DNS Label"
# and "Alias" columns, for addresses with no label in the registry.

import argparse
import csv
import ipaddress
import re
import socket
import sys
import urllib.request

IANA = "https://www.iana.org/assignments/"
# 10 is for SSM, and 13 is for relative addresses
IPV4 = ["multicast-addresses/multicast-addresses-%d" % n
        for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12)]
IPV6 = ["ipv6-multicast-addresses/" + name for name in
        ("node-local", "link-local", "site-local", "variable")]
SCOPES = "ipv6-multicast-addresses/ipv6-scope"
SKIP = re.compile(r"unassigned|reserved|deprecated|variable scope"
                  r"|.*\((reserved|deprecated)", re.I)


def rows(name):
    with urllib.request.urlopen(IANA + name + ".csv") as f:
        return list(csv.DictReader(f.read().decode().splitlines()))


def parse(text):
    # return (scope, address); scope is "" for IPv4, "X" for variable
    text = text.strip().upper()
    if ":" not in text:
        ip = ipaddress.IPv4Address(text)
        if not ip.is_multicast:
            raise ValueError("%s is not a multicast address" % text)
        return "", int(ip)
    m = re.fullmatch("FF0([0-9A-FX])(:.*)", text)
    if not m:
        raise ValueError("%s is not FF00::/12 or FF0X::" % text)
    return m[1], int(ipaddress.IPv6Address("FF00" + m[2]))


def known_labels(extra):
    # return {address: (text, [address label, alias label, ...])}
    known, missing = {}, []
    for row in [r for name in IPV4 + IPV6 for r in rows(name)]:
        text = row["Address(es)"]
        if re.search("[-/]", text) or SKIP.match(row["Description"]):
            continue
        key = parse(text)
        labels = (row.get("DNS Label") or "").lower().split()
        labels = labels or extra.get(key, [])
        if labels:
            known[key] = (text, labels)
        else:
            missing.append(text)
    return known, missing


def in_mcast_net(label):
    try:
        found = socket.getaddrinfo(label + ".mcast.net.", None,
                                   socket.AF_INET)
    except socket.gaierror:
        # make sure that this is not because the DNS is unavailable
        if label == "ntp" or not in_mcast_net("ntp"):
            sys.exit("cannot look up names in MCAST.NET")
        return set()
    return {int(ipaddress.IPv4Address(f[4][0])) for f in found}


def check(address, label, known, scopes):
    # yield a description of each rule that is broken
    scope, ip = address
    if not re.fullmatch("[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?", label):
        yield "not 1 to 63 letters, digits and interior hyphens"
        return
    if label[2:4] == "--":
        yield "hyphens in both the third and fourth positions"
    if address in known and known[address][1][0] != label:
        yield "the address has the label " + known[address][1][0]
    if not scope:
        if label in scopes:
            yield "the same as a scope label"
        if ip not in (in_mcast_net(label) or {ip}):
            yield "used in MCAST.NET for a different address"
    for (other_scope, other_ip), (text, labels) in known.items():
        if (other_scope, other_ip) == address:
            continue
        if other_scope != scope and (
                "X" not in (scope, other_scope)
                or "" in (scope, other_scope)):
            continue  # different address families or fixed scopes
        if other_ip != ip and label in labels:
            yield "already used for " + text
        if other_ip == ip and label != labels[0]:
            yield "%s is the same address, with the label %s" % (
                text, labels[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-l", metavar="labels.csv")
    ap.add_argument("address", type=parse)
    ap.add_argument("label", type=str.lower)
    args = ap.parse_args()

    extra = {}
    if args.l:
        with open(args.l, newline="") as f:
            for r in csv.DictReader(f):
                labels = r["DNS Label"] + " " + r["Alias"]
                extra[parse(r["Address"])] = labels.lower().split()
    known, missing = known_labels(extra)
    scopes = {(r.get("DNS Label") or r["Name"].replace(" scope", ""))
              .lower() for r in rows(SCOPES)
              if r["Name"].endswith(" scope")}

    if missing:
        print("warning: no label known for", ", ".join(missing))
    for text, labels in known.values():
        if args.label in labels and \
                (":" in text) != bool(args.address[0]):
            print("note: also used for %s, which should have the "
                  "same purpose" % text)
    problems = list(check(args.address, args.label, known, scopes))
    for problem in problems:
        print("not acceptable:", problem)
    if not problems:
        print("acceptable")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
