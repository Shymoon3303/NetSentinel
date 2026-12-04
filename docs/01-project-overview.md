# Project overview

## NetSentinel

**Enterprise Network Monitoring & Automated Incident Management System**

NetSentinel is an enterprise-style virtual laboratory designed to demonstrate network operations, VoIP service monitoring, incident automation, security hardening and disaster recovery. It extends the NovaConnect Asterisk PBX laboratory with a dedicated network operations centre (NOC).

## Objectives

- Monitor network reachability, server resources and VoIP service health centrally.
- Visualize operational metrics and deliver incident notifications with escalation.
- Convert monitoring events into persistent incident tickets, track recovery and correlate related failures.
- Apply least privilege, encrypted monitoring protocols and repeatable backup procedures.
- Validate recovery using controlled failures and isolated database restoration.

## Scope and stack

The active lab consists of a Windows workstation, a VirtualBox NOC VM and a Chattogram (CTG) PBX VM. A Dhaka PBX entry remains in monitoring inventory but is intentionally offline. Sylhet is not part of the final monitoring integration.

Ubuntu Server, Zabbix 7.0.32, PostgreSQL 18.6, Grafana 13.3.2, Asterisk 22.5.2, SNMPv3, Python 3.14.4, SQLite, Bash, systemd, UFW and Telegram form the implemented stack.

## Demonstrated outcomes

| Outcome | Evidence |
|---|---|
| Centralized visibility | 16 Grafana panels |
| Incident automation | V3 engine, approximately 30 seconds between completed cycles and subsequent starts |
| Fault correlation | 120-second overlap between ICMP and SSH incidents |
| Service isolation | systemd exposure score reduced from 8.5 to 3.0 |
| Database recovery | PostgreSQL restore with 18,681 item records; SQLite recovery checks |
| Backup protection | Daily local backup timer, checksums and encrypted copies on Windows |

This is a laboratory implementation, not a production deployment or availability guarantee. Evidence comes from implementation logs and operator-confirmed tests; not every test has a retained transcript in this documentation.
