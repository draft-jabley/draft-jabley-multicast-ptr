<!-- regenerate: off (background section added by hand) -->

# DNS Reverse Mapping for Multicast Addresses

This is the working area for the individual Internet-Draft, "DNS Reverse Mapping for Multicast Addresses".

* [Editor's Copy](https://draft-jabley.github.io/draft-jabley-multicast-ptr/#go.draft-jabley-multicast-ptr.html)
* [Datatracker Page](https://datatracker.ietf.org/doc/draft-jabley-multicast-ptr)
* [Individual Draft](https://datatracker.ietf.org/doc/html/draft-jabley-multicast-ptr)
* [Compare Editor's Copy to Individual Draft](https://draft-jabley.github.io/draft-jabley-multicast-ptr/#go.draft-jabley-multicast-ptr.diff)

## Background

Some multicast addresses assigned by the IANA have names in the DNS. Most
do not, and no IPv6 multicast address does. This document describes a
small change to the IANA registries that would fix that.

The -00 revision was submitted in October 2013 and presented to
[mboned at IETF 88](https://www.ietf.org/proceedings/88/slides/slides-88-dnsop-7.pdf)
and [dnsop at IETF 90](https://www.ietf.org/proceedings/90/slides/slides-90-dnsop-9.pdf).
A -01 was prepared in July 2014 but never submitted; it is in the history
of this repository, along with the original slides. Work resumed in
December 2026.

## Contributing

See the
[guidelines for contributions](https://github.com/draft-jabley/draft-jabley-multicast-ptr/blob/main/CONTRIBUTING.md).

The contributing file also has tips on how to make contributions, if you
don't already know how to do that.

## Command Line Usage

Formatted text and HTML versions of the draft can be built using `make`.

```sh
$ make
```

Command line usage requires that you have the necessary software installed.  See
[the instructions](https://github.com/martinthomson/i-d-template/blob/main/doc/SETUP.md).
