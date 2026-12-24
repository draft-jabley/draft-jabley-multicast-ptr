---
title: "DNS Names for Multicast Addresses"
abbrev: "DNS Names for Multicast"
category: std

docname: draft-jabley-multicast-ptr-latest
submissiontype: IETF
number:
date:
consensus: true
updates: 3307, 5771, 7346
v: 3
area: "Operations and Management"
workgroup: "MBONE Deployment"
keyword:
 - dns
 - multicast
 - mcast.arpa
 - reverse mapping
venue:
  group: "MBONE Deployment"
  type: "Working Group"
  mail: "mboned@ietf.org"
  arch: "https://mailarchive.ietf.org/arch/browse/mboned/"
  github: "draft-jabley/draft-jabley-multicast-ptr"
  latest: "https://draft-jabley.github.io/draft-jabley-multicast-ptr/draft-jabley-multicast-ptr.html"

author:
 -
    fullname: Joe Abley
    organization: Cloudflare
    email: jabley@cloudflare.com
 -
    fullname: Tim Wicinski
    email: tjw.ietf@gmail.com
 -
    fullname: Peter Koch
    organization: DENIC eG
    email: pk@DENIC.DE
 -
    fullname: Leo Vegoda
    email: leo@vegoda.org

normative:
  IANA-IPV4:
    title: "IPv4 Multicast Address Space Registry"
    author:
      - org: IANA
    target: https://www.iana.org/assignments/multicast-addresses
  IANA-IPV6:
    title: "IPv6 Multicast Address Space Registry"
    author:
      - org: IANA
    target: https://www.iana.org/assignments/ipv6-multicast-addresses

informative:
  DNAME-ROOT:
    title: "Report on the Assessment of Security and Stability Implications of the Use of DNAME Resource Records in the Root Zone of the DNS"
    author:
      - org: Bond Internet Systems
    date: 2011-05
    target: https://www.icann.org/en/system/files/files/report-bond-internet-systems-24may11-en.pdf

--- abstract

At the time of writing, some of the IPv4 multicast addresses assigned by
the IANA have names in the Domain Name System (DNS), but many do not, and
no IPv6 multicast address has one.

This document adds a DNS label to the IANA's multicast address
registries, and specifies how those labels are used to publish names for
individually assigned multicast addresses in both address families. The
names are published in a new domain, MCAST.ARPA, which replaces MCAST.NET.
This document updates RFC 3307, RFC 5771 and RFC 7346.

--- middle

# Introduction {#intro}

The DNS {{!RFC1034}} {{!RFC1035}} provides for the mapping of IPv4
addresses to names using PTR records under IN-ADDR.ARPA. The same
approach is specified for IPv6 addresses, using IP6.ARPA, in
{{!RFC3596}}.

Multicast addresses that are permanently assigned are assigned by the
IANA, and recorded in the registries {{IANA-IPV4}} and {{IANA-IPV6}}.
Those addresses turn up in packet captures, router configuration and
the output of diagnostic tools, where a name is easier to recognise
than a number.

Some assigned IPv4 multicast addresses have names in the MCAST.NET
domain, and corresponding PTR records. Publication of those names is not
part of the assignment process specified in {{!RFC5771}}, and many
assignments have no name. No IPv6 multicast address has one. The
situation in December 2026 is described in {{current}}.

This document makes the name part of the assignment. Each individually
assigned address has a DNS label in the registry, and the DNS is
populated from the registry. Names for both address families are
published in a new domain, MCAST.ARPA. Names in MCAST.NET continue to
resolve, as described in {{mcast-net}}.

# Conventions and Definitions

{::boilerplate bcp14-tagged}

This document uses DNS terminology as defined in {{!RFC9499}}. Domain
names that appear in the text without a trailing dot are fully
qualified.

Assigned address:
: A single multicast address recorded in {{IANA-IPV4}} or {{IANA-IPV6}} as
  assigned for a particular purpose. Addresses that are recorded as
  reserved, unassigned or deprecated are not assigned addresses.

Address label:
: The DNS label recorded in a registry for an assigned address.

Alias label:
: A second DNS label recorded in a registry for an assigned address, as
  described in {{aliases}}.

Scope label:
: The DNS label recorded in a registry for an IPv6 multicast scope.

Fixed-scope address:
: An IPv6 assigned address whose registration specifies one scope.

Variable-scope address:
: An IPv6 assigned address whose registration is valid in all scopes,
  written with an "X" in place of the scope value, as in FF0X::101.

# Which Addresses Have Names {#eligible}

Each assigned address MUST have an address label, and has a name
constructed from it as described in {{naming}}, with the exceptions below.

The following MUST NOT have an address label, and have no name as a result
of this document:

- registrations of more than one address, whether written as a range or
  as a prefix;

- IPv4 relative addresses used with scoped multicast ranges, which are
  offsets and not addresses;

- IPv6 permanent group identifiers ({{Section 4.2 of !RFC3307}}) and
  dynamic group identifiers {{?RFC10028}}, which are not addresses;

- registry entries whose only purpose is to refer to a registration made
  elsewhere, such as those with the description "variable scope
  allocation"; and

- assigned addresses for which the designated expert has agreed that
  publishing a name would be undesirable.

# Address Labels {#labels}

## Syntax {#syntax}

An address label MUST be between 1 and 63 characters long, and MUST consist
only of ASCII letters, digits and hyphens. It MUST NOT begin or end with a
hyphen, following the syntax for host names in {{!RFC1123}}, and MUST NOT
have hyphens in both the third and fourth positions, since such labels
are reserved by {{!RFC5890}}. Address labels are compared without regard
to case.

## Uniqueness {#unique}

An IPv4 address label MUST be unique among all the registries in
{{IANA-IPV4}}. It MUST NOT be the same as any scope label, since IPv4 names
and scope labels appear at the same level in MCAST.ARPA. If it matches a name
that already exists beneath MCAST.NET, including one that has been
preserved as described in {{mcast-net}}, that name MUST already have the
address concerned.

An IPv6 address label MUST be unique within each scope. The label of a
variable-scope address is used in every scope, and so MUST differ from
the label of every other variable-scope address and, except as described
below, of every fixed-scope address. Fixed-scope addresses with different
scopes MAY share a label.

If a fixed-scope address and a variable-scope address are the same address
once the scope of the former is substituted for the "X" in the latter,
the two registrations MUST have the same address label.

Where IPv4 and IPv6 addresses have been assigned for the same purpose,
they SHOULD have the same address label. The exceptions are described in
{{aliases}}.

The rules in {{syntax}} and in this section apply to alias labels
({{aliases}}) as well as address labels. In particular, an address label
for one address MUST NOT be the same as an alias label for another, wherever
two address labels would not be allowed to be the same.

A program that checks a proposed label against these rules is included in
{{checker}}.

## Choosing a Label {#choosing}

An applicant for a multicast address SHOULD propose an address label as
part of the application. The label SHOULD be recognisable to somebody who
knows the protocol or application concerned, but not the address. If the
applicant proposes no label, or one that does not meet the requirements
of {{labels}}, the IANA chooses one in consultation with the
designated expert.

The designated expert checks that the label is not misleading. A label
that suggests an association with an unrelated protocol, product or
organisation SHOULD be refused.

Some addresses are assigned by Standards Action or IESG Approval rather
than by Expert Review. A document that requests such an assignment MUST
include the address label in its request. In the absence of a designated
expert, those checks are part of the review of the document.

An address label SHOULD NOT be changed once it has been published, since
names constructed from it may have been copied into configuration. When an
assignment is removed, its label MUST NOT be used for a different
purpose for at least a year. This follows the period in {{Section 12.2 of
!RFC5771}} during which an address that is returned when a temporary
assignment ends is not assigned to anybody else.

## Aliases {#aliases}

The IPv4 address 224.0.0.1 and the IPv6 addresses FF01::1 and FF02::1 were
assigned for the same purpose, but are commonly known by different names:
"all-systems" for IPv4 and "all-nodes" for IPv6. Each of these addresses
has the name that its users expect as its address label, and the other
name as an alias label:

| Address   | Address Label | Alias Label |
|:----------|:--------------|:------------|
| 224.0.0.1 | all-systems   | all-nodes   |
| FF01::1   | all-nodes     | all-systems |
| FF02::1   | all-nodes     | all-systems |
{: title="Alias Labels"}

Alias labels exist only to accommodate current practice when the registries
are first populated with labels. Others MUST NOT be assigned.

# Naming Scheme {#naming}

## IPv4 Multicast Addresses

The name of an IPv4 assigned address is its address label followed by
MCAST.ARPA. There MUST be one A record at that name, containing the
address, and one PTR record for the address, containing the name.

## IPv6 Multicast Addresses {#naming6}

The name of an IPv6 assigned address is its address label, followed by
the scope label for its scope, followed by MCAST.ARPA. There MUST be one
AAAA record at that name, containing the address, and one PTR record for
the address, containing the name.

A variable-scope address has one name for each scope that has a scope
label, since addresses that differ only in their scope identify different
groups {{!RFC4291}}.

Scope labels are specified in {{scope-labels}}.

## Names Constructed from Alias Labels {#alias-names}

An alias label is used to construct a name in the same way as an address
label. There MUST be one A or AAAA record at that name, containing the same
address. A name constructed from an alias label MUST NOT be the target of
a PTR record, so each address maps to exactly one name.

## Existing Names in MCAST.NET {#mcast-net}

Names in MCAST.NET have been in use for many years, and appear in
software, configuration and specifications. For example, SIP user agents
can register using the name "sip.mcast.net" ({{Section 10.2.6 of
?RFC3261}}). These names MUST continue to resolve, by means of a DNAME record
{{!RFC6672}} at MCAST.NET whose target is MCAST.ARPA. Software that does
not understand DNAME records can use the CNAME record that a name server
synthesises when it responds to a query. Those CNAME records are not
published in the zone.

For this to work, every name beneath MCAST.NET needs a counterpart in
MCAST.ARPA. Any that do not correspond to a label in the registry MUST also
be published in MCAST.ARPA, with the same records, but new names of that
kind MUST NOT be added. A name constructed from the label of a new
assignment also resolves beneath MCAST.NET, which does no harm.

New uses of names in MCAST.NET are NOT RECOMMENDED. This document does not
specify a date after which they will stop working.

# Examples {#examples}

## An IPv4 Address

The address 224.0.1.1 is assigned for use by the Network Time Protocol.
With the address label "ntp", the records are:

~~~ dns-zone
$ORIGIN mcast.arpa.
ntp             IN  A     224.0.1.1

$ORIGIN 224.in-addr.arpa.
1.1.0           IN  PTR   ntp.mcast.arpa.
~~~

## A Fixed-Scope IPv6 Address

The link-local address FF02::1:6 is assigned for use by the Babel routing
protocol. With the address label "babel", the records are:

~~~ dns-zone
$ORIGIN mcast.arpa.
babel.link-local        IN  AAAA  ff02::1:6

$ORIGIN 0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.2.0.f.f.ip6.arpa.
6.0.0.0.1.0.0.0         IN  PTR   babel.link-local.mcast.arpa.
~~~

## A Variable-Scope IPv6 Address

The variable-scope address FF0X::101 is assigned for use by the Network
Time Protocol. With the address label "ntp", the forward records are:

~~~ dns-zone
$ORIGIN mcast.arpa.
ntp.interface-local     IN  AAAA  ff01::101
ntp.link-local          IN  AAAA  ff02::101
ntp.realm-local         IN  AAAA  ff03::101
ntp.admin-local         IN  AAAA  ff04::101
ntp.site-local          IN  AAAA  ff05::101
ntp.organization-local  IN  AAAA  ff08::101
ntp.global              IN  AAAA  ff0e::101
~~~

There is a PTR record for each of the seven addresses. The one for the
site-local address is:

~~~ dns-zone
$ORIGIN 0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.0.5.0.f.f.ip6.arpa.
1.0.1.0.0.0.0.0         IN  PTR   ntp.site-local.mcast.arpa.
~~~

# Operational Considerations

The names specified in this document are intended mainly for the
convenience of people. Protocols and applications that use assigned
multicast addresses are generally better served by using the addresses
directly, since doing so does not depend on the DNS. Those that already
use names in MCAST.NET are not affected.

Zones generated from the registries should be small. In December 2026
the registries contained around 340 IPv4 addresses and around 830 IPv6
addresses, counting variable-scope addresses once for each scope, that
would have names according to {{eligible}}.

Operators who use multicast addresses that are not assigned by the IANA,
such as those in 239.0.0.0/8 {{?RFC2365}}, may want to provide reverse mapping for
them locally. This document does not specify how to do so.

# Security Considerations {#security}

A name obtained from a PTR record identifies what an address was assigned
for. It says nothing about who is sending traffic to the group, or
whether that traffic is what the name suggests, and is not suitable as
the basis of a security policy.

Software that looks up a name to find out which group to join relies on
the integrity of the answer. An attacker who can change the answer can
direct the software to a different group.

The IANA is requested in {{zones}} and {{transition}} to sign the zones
involved using DNSSEC {{!RFC9364}}, which allows a validating resolver to
detect names that have been tampered with.

Labels are chosen in part by applicants, and might be chosen to mislead.
The review described in {{choosing}} is intended to catch this. The
restricted syntax of labels avoids the problems that arise when software
displays arbitrary data received from the DNS.

Looking up an address in the DNS discloses an interest in that address to
the resolver, and possibly to others. This can reveal which protocols are
in use on a network, including those whose traffic never leaves a link.
This is already true of reverse mapping queries for multicast addresses,
whether or not the response contains a name.

The contents of the zones are derived from public registries, and there is
no need to protect them from enumeration.

# IANA Considerations {#iana}

## Address Labels in the Multicast Registries {#iana-labels}

This document updates {{!RFC5771}} and {{!RFC3307}} to make an address
label part of the registration of an assigned address, as described in
{{eligible}} and {{labels}}. The registration policies in those documents
are otherwise unchanged.

The IANA is requested to add a "DNS Label" column to each registry in
{{IANA-IPV4}} and {{IANA-IPV6}} that contains assigned addresses, and to
add a corresponding field to its application forms. The column is empty
for registrations that have no address label. Where there is also an alias
label, it follows the address label in the same column.

The IANA is requested to populate the new column for existing assigned
addresses, as follows:

1. If the address already has a PTR record whose target is a name in
   MCAST.NET, use the first label of that name, provided that it meets
   the requirements of {{labels}}.

2. Otherwise, choose a label that meets those requirements. The choice is
   at the discretion of the IANA, which may consult the designated experts.

3. Add the alias labels listed in {{aliases}}.

{{initial}} lists the existing labels, and suggests labels for the
remaining addresses. The suggestions are intended to save the IANA some
work. They are no more than suggestions, and the IANA is free to choose
different labels. There is no need to contact the registrants of existing
assignments first.

## Scope Labels {#scope-labels}

This document updates {{!RFC7346}} to add a scope label to each assigned
scope. The IANA is requested to add a "DNS Label" column to the "IPv6
Multicast Address Scopes" registry, with the following contents. The
column is empty for scopes that are reserved or unassigned.

| Value | Description              | DNS Label          |
|:------|:-------------------------|:-------------------|
| 1     | Interface-Local scope    | interface-local    |
| 2     | Link-Local scope         | link-local         |
| 3     | Realm-Local scope        | realm-local        |
| 4     | Admin-Local scope        | admin-local        |
| 5     | Site-Local scope         | site-local         |
| 8     | Organization-Local scope | organization-local |
| E     | Global scope             | global             |
{: title="Scope Labels"}

A document that assigns a new scope MUST also specify a scope label for
it, which MUST be unique in the registry, follow the same syntax as an
address label, and differ from every IPv4 address label and alias label.

## The MCAST.ARPA Domain {#mcast-arpa}

The IANA is requested to create the MCAST.ARPA domain, following the
procedures in {{!RFC3172}}. The information required by {{Section 3 of
RFC3172}} is as follows:

Name of the subdomain:
: MCAST.ARPA

Administration:
: The zone is administered by the IANA, and generated from the registries
  in {{IANA-IPV4}} and {{IANA-IPV6}}.

Criteria for entries:
: The zone contains the names constructed from labels in the registries as
  described in {{naming}}, the existing names from MCAST.NET that are
  preserved as described in {{mcast-net}}, and no others except those
  needed for the operation of the zone.

## DNS Zones {#zones}

The IANA is requested to:

- sign the MCAST.ARPA zone, and publish a secure delegation to it in the
  ARPA zone;

- publish the names described in {{naming}} in the MCAST.ARPA zone,
  including the existing names in MCAST.NET that do not correspond to a
  label in the registry;

- publish PTR records for IPv4 assigned addresses in the reverse mapping
  zones for multicast addresses beneath IN-ADDR.ARPA, and change the
  targets of existing PTR records from names in MCAST.NET to the
  corresponding names in MCAST.ARPA;

- publish PTR records for IPv6 assigned addresses beneath
  0.F.F.IP6.ARPA, which corresponds to FF00::/12 and so to every
  permanently assigned IPv6 multicast address, in such a way that they
  can be validated using DNSSEC;

- leave in place any delegations beneath 233.IN-ADDR.ARPA for reverse
  mapping of GLOP addresses {{?RFC3180}}, which are the responsibility of
  the operators to whom those addresses belong; and

- update all of these zones promptly when the corresponding
  registrations are added, changed or removed.

The arrangement of zone cuts, the choice of name servers and the
selection of DNSSEC parameters are left to the IANA.

## Transition from MCAST.NET {#transition}

Once MCAST.ARPA has been populated, including with the existing names
described in {{mcast-net}}, the IANA is requested to remove all names
beneath MCAST.NET and to add this record to the MCAST.NET zone:

~~~ dns-zone
mcast.net.      IN  DNAME  mcast.arpa.
~~~

No records can exist beneath the owner of a DNAME record ({{Section 2.4 of
RFC6672}}), so both changes need to be made in the same version of the
zone. Making them separately would cause names to stop resolving.

Other records at MCAST.NET itself are not affected. The IANA is requested
to retain the registration of MCAST.NET, and to continue to sign and
serve the zone.

The IANA is also requested to change the note in {{IANA-IPV4}} that says
that addresses are listed in the DNS under MCAST.NET, so that it refers to
MCAST.ARPA and to this document.

--- back

# Design Rationale {#rationale}

This appendix is not normative.

## Why MCAST.ARPA

The ARPA domain exists for infrastructure of this kind. {{RFC3172}} says
that infrastructure domains elsewhere in the DNS should be considered for
migration into ARPA "as and when appropriate", and the move of MCAST.NET
was proposed in the MBONED working group between 2007 and 2011
{{?I-D.ietf-mboned-mcast-arpa}}. That proposal, referred to below as the
earlier MBONED proposal, has expired and was not published as an RFC.

Names for IPv6 addresses have to be put somewhere, and this document
changes how names for IPv4 addresses are managed. This is a good
opportunity to put them all in the right place, and the DNAME record means
that nobody has to change anything as a result.

The alternative would be to add the labels to the registries, and to keep
using MCAST.NET. That avoids the need for a new domain beneath ARPA, but it
would put new infrastructure for IPv6 in a place that {{RFC3172}} advises
against, and leave the names for IPv4 there indefinitely. Moving later
would be more work, since there would be more names to move.

## Why a DNAME Record

A DNAME record at MCAST.NET keeps every existing name working without
maintaining the same records in two zones. That is only useful if names
can still be resolved, including by resolvers that do not support DNAME.

A study commissioned by ICANN in 2011 {{DNAME-ROOT}} tested the use of
DNAME records in the root zone with several resolvers. They differed in
how they handled DNAME, but names were resolved in every case, and a
resolver with no support for DNAME used the synthesised CNAME record. An
experiment in 2013, described in {{Appendix A of ?RFC7535}}, tested more
than 300,000 clients across the Internet, and found no evidence of a
consistent failure to resolve names that are redirected using DNAME. There
is no reason to think that DNAME is less suitable for this purpose now
than it was then.

## Why 0.F.F.IP6.ARPA

An IPv6 multicast address has four flag bits and four scope bits after the
first octet {{RFC4291}}. In a permanently assigned address the flags are
all zero, so all such addresses, in every scope, have PTR records beneath
0.F.F.IP6.ARPA. Transient addresses have at least one flag set. They
include those based on unicast prefixes {{?RFC3306}} and those that embed
the address of a rendezvous point {{?RFC3956}}, both of which are derived
from the addressing of a particular network and are too numerous to list.
None of those is in the zone, whose contents are limited to what is in the
registries.

## Why One Domain for Both Address Families

An earlier version of this document used MCAST6.ARPA for IPv6. A single
domain needs one addition to the ARPA zone and one zone to be operated,
and is easier to remember. The cost is that an IPv4 address label cannot
be the same as a scope label, which is not much of a constraint.

## Why the Scope Is Part of the Name

If the scope were left out, one name would have an address record for
every scope, and anybody who used the name would be given addresses in
scopes that they did not want. PTR records for addresses in different
scopes would also have the same target, hiding a distinction that matters
to somebody trying to work out where a packet might go.

One consequence is that a name for an IPv4 address does not also have an
AAAA record, even if an IPv6 address has been assigned for the same
purpose. The earlier MBONED proposal allowed a name to have both, and
{{?RFC3678}} suggests that an application might use such a name to choose
a group. An application that does this for IPv6 has to choose a scope, and
the choice is better made in the name than left to the order of records in
a response.

## Why Names Are Not Limited to Particular Blocks

The earlier MBONED proposal limited names to addresses in 224.0.0.0/24
and 224.0.1.0/24 for IPv4, and in FF01::/16 and FF02::/16 for IPv6. This
document has no such limit. The IANA registries contain individually
assigned addresses in other blocks, including every variable-scope IPv6
address, and those are no less useful to somebody reading a packet
capture. The registration is what matters, not the block it is in.

## Why There Are Aliases, but Only a Few

Somebody who knows the IPv6 all-nodes address by that name should not be
surprised by what the DNS calls it, and nor should somebody who knows that
224.0.0.1 is called "all-systems", which is the name that it already has.
Publishing both names in both address families lets either be used.

More than one name for an address makes it less obvious that two people are
talking about the same thing, and invites arguments about which name should
be the target of the PTR record. New assignments have no existing practice
to accommodate, and so no need for an alias.

## Why Ranges Have No Names

Some registrations cover tens of thousands of addresses, or more, and in
the case of variable-scope registrations each of those is repeated in
every scope. Wildcard records could give every address in a range the same
name, but that name could not usefully be mapped back to an address, and
wildcards cannot represent a range that does not end on a convenient
boundary.

## Why Labels Are Not Simply Derived from Descriptions

The descriptions in the registries were written for people. Many contain
spaces and punctuation, some are long, and a few are used for more than
one address. Automatic conversion would produce some poor names that could
not easily be changed later.

# Reverse Mapping in December 2026 {#current}

These observations were made on 23 December 2026.

The zones MCAST.NET and 224.IN-ADDR.ARPA are signed, and can be validated
from the root zone. The Local Network Control Block, 224.0.0.0/24, had 65
registrations of single addresses, of which 23 had PTR records: 224.0.0.0
to 224.0.0.2, 224.0.0.4 to 224.0.0.22, and 224.0.0.251. Among those with
no PTR record were 224.0.0.102 (HSRP), 224.0.0.111 (Babel), 224.0.0.252
(Link-local Multicast Name Resolution) and 224.0.0.121
(ALL_V4_RIFT_ROUTERS).

The name F.F.IP6.ARPA did not exist, and so there was no reverse mapping
for any IPv6 multicast address.

# Initial Address Labels {#initial}

This appendix is not normative.

It lists a label for each address that was an assigned address on 23
December 2026, for use by the IANA as described in {{iana-labels}}. The
disposition of each label is one of the following:

existing:
: The address already has this name in MCAST.NET.

matching:
: The label is suggested because it is the existing label of the IPv4
  address that was assigned for the same purpose.

proposed:
: The label is a suggestion, based on the description of the assignment in
  the registry.

alias:
: The label is an alias label, specified in {{aliases}}.

In two cases an existing name could not be used. The name "iapp.mcast.net"
has both 224.0.1.65 and 224.0.1.76 as addresses, and those are separate
assignments, so a different label is suggested for the second. With those
labels, "iapp.mcast.net" would have only the first address. The name
"dantz.mcast.net" has the address 224.0.1.38, which is unassigned, and so
a different label is suggested for 224.1.0.38, which is the address that
the registry describes as "dantz". Those two addresses look alike, but are
different.

The list is also available as a CSV file, with the description of each
assignment, in the "labels" directory of
<https://github.com/draft-jabley/draft-jabley-multicast-ptr>. Comments on
it are welcome, especially from registrants. This paragraph is intended to
be removed before publication.

## IPv4 Addresses

~~~
{::include labels/initial-ipv4.table}
~~~

## IPv6 Addresses

An "X" in an address stands for each scope that has a scope label.

~~~
{::include labels/initial-ipv6.table}
~~~

# Example Label Checker {#checker}

This appendix is not normative.

The following script, written in Python 3 using only its standard library,
checks a label proposed for a new assignment. It retrieves the current
contents of {{IANA-IPV4}} and {{IANA-IPV6}}, including the scopes, and
applies the rules for syntax and uniqueness in {{labels}}. It uses the DNS
to find out whether a label for an IPv4 address matches an existing name in
MCAST.NET. This also works after the transition in {{transition}}, when it
finds names that have been preserved in MCAST.ARPA.

The script reads labels from the "DNS Label" column described in
{{iana-labels}}. Until the registries have that column, labels can be read
from a file instead.

Some of the requirements call for judgement and are not checked: whether a
label is recognisable, whether it is misleading, and whether addresses that
share a label were assigned for the same purpose. The script prints a note
if a label is also used in the other address family. It also has no way of
knowing about labels of assignments that have been removed.

~~~ python
{::include labels/check-label.py}
~~~
{: sourcecode-markers="true" sourcecode-name="check-label.py"}

For example, using the labels in {{initial}}, the label
"babel" can be used for a new site-local address, but not for a
variable-scope address:

~~~
$ check-label.py -l proposed-labels.csv FF05::200 babel
note: also used for 224.0.0.111, which should have the same purpose
acceptable
$ check-label.py -l proposed-labels.csv FF0X::200 babel
note: also used for 224.0.0.111, which should have the same purpose
not acceptable: already used for FF02:0:0:0:0:0:1:6
~~~

# Change History

This section is intended to be removed before publication.

## draft-jabley-multicast-ptr-01

Changed the title, which was "DNS Reverse Mapping for Multicast
Addresses", and rewrote most of the text to make it shorter.

Names for IPv6 addresses are now in MCAST.ARPA, along with those for IPv4,
and MCAST6.ARPA is no longer proposed. Names in MCAST.NET now continue
to resolve by means of a DNAME record, and those that do not correspond
to a label in the registry are preserved.

The rules for names now use the key words in BCP 14.

The IPv6 multicast scope registry that this document proposed was created
by RFC 7346 in 2014, so this document now adds a column to it. Scope
labels follow the names in that registry.

Specified which registrations have names, and that ranges do not. Added
rules for the syntax, uniqueness and choice of labels, which had been left
to the discretion of the IANA. The all-systems and all-nodes addresses have
aliases, but no others do.

Added a list of labels for existing assignments. Those that are not already
in use are suggestions, and the choice is left to the IANA.

Now updates RFC 3307, RFC 5771 and RFC 7346. Changed the intended status
to Standards Track, since RFC 3172 expects a Standards Track document for
a new domain under ARPA.

Added a script that checks a proposed label against the rules.

Added Operational Considerations, Security Considerations with some
content, a design rationale and a description of the current state of the
DNS.

Added Tim Wicinski, Peter Koch and Leo Vegoda as authors.

# Acknowledgments
{:numbered="false"}

This document follows earlier work in the MBONED working group by Peter
Koch and Leo Vegoda, which proposed the MCAST.ARPA domain, and would have
made names in the DNS a mandatory part of some IPv4 multicast address
assignments.

This document was prepared with the help of two AI tools. Claude Code
(Claude Opus 5.6, Anthropic) was used to explore ideas, to research prior
work, to check statements about other documents and IANA registries, and
to check the document for internal consistency. Lumo (Lumo Max 2.0,
Proton) was used for an independent review of the document before
submission. The text and example code were written and edited by the authors and by both
tools, and it is difficult to assess precisely how much each contributed.
The authors reviewed the final text and are responsible for its content.
