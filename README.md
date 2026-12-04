# NetSentinel

### Enterprise Network Monitoring & Automated Incident Management System

![Platform](https://img.shields.io/badge/Platform-Ubuntu_Server-E95420)
![Monitoring](https://img.shields.io/badge/Monitoring-Zabbix-D40000)
![Visualization](https://img.shields.io/badge/Visualization-Grafana-F46800)
![Automation](https://img.shields.io/badge/Automation-Python-3776AB)
![VoIP](https://img.shields.io/badge/VoIP-Asterisk-555555)
![Scope](https://img.shields.io/badge/Scope-Enterprise--style_Lab-blue)

## Overview

NetSentinel is an enterprise-style Network Operations Center (NOC) laboratory built to demonstrate centralized infrastructure monitoring, VoIP service visibility, automated incident management, fault correlation, security hardening, and disaster recovery.

The project extends the NovaConnect Asterisk PBX laboratory with a dedicated monitoring and automation server. It integrates Zabbix, Grafana, PostgreSQL, Python, SQLite, and Telegram into a unified operational workflow relevant to ISP, IPTSP, and NOC environments.

The implementation was developed on an Intel Core i3-1215U laptop with 8 GB RAM using Oracle VirtualBox. It is a functional laboratory implementation, not a production deployment.

## Key Features

- Centralized ICMP, SSH, HTTP, SNMPv3, and Zabbix agent monitoring.
- Network discovery and Linux infrastructure performance monitoring.
- Live Asterisk call, channel, SIP registration, and trunk-status metrics.
- A 16-panel Grafana NOC dashboard.
- Zabbix-native Telegram problem, escalation, and recovery notifications.
- Python-based incident collection, historical synchronization, persistent ticketing, and recovery tracking.
- Deterministic, rule-based root cause analysis (RCA).
- TXT and CSV incident reporting with mean time to recovery (MTTR).
- Restricted network access, key-based SSH, protected monitoring protocols, and systemd service isolation.
- Scheduled database/configuration backups, integrity checks, encrypted external copies, and isolated restore validation.

## Demonstrated Results

| Metric | Recorded laboratory result |
| --- | --- |
| Grafana dashboard panels | 16 |
| Recorded incidents | 22 |
| Resolved incidents at report generation | 22 |
| Open incidents at report generation | 0 |
| Reported MTTR | 1h 32m 23s |
| ICMP/SSH incident overlap | 120 seconds |
| Automation timer | Approximately 30 seconds after the previous cycle completes |
| systemd exposure score | 8.5 to 3.0 (64.7% score decrease) |
| Restored PostgreSQL item records | 18,681 |

The incident statistics are from the December 4, 2026 laboratory report. They include controlled tests and historical lab events, not production service-level measurements. Resolution status is tracked by the automation engine; automatic repair is not implemented. The systemd score is a tool-specific exposure metric, not a measured reduction in cyberattack probability.

## Network Topology

![NetSentinel network topology](diagrams/network-topology.png)

| Node | Address | Role |
| --- | --- | --- |
| Windows workstation | 192.168.56.1 | Administration and SIP softphones |
| netsentinel-noc-01 | 192.168.56.40 | Monitoring, visualization and automation |
| ctg-pbx-01 | 192.168.56.20 | Active Asterisk PBX under monitoring |
| dhaka-pbx-01 | 192.168.56.10 | Intentionally offline inventory node |
| CTG voice VLAN 20 | 10.10.20.20/24 | Configured; active voice path not verified |

The host-only management subnet is `192.168.56.0/24`. Each active VM has a separate NAT adapter for outbound internet access. Final SIP/RTP testing used the host-only network. Sylhet was excluded from final monitoring integration.

### Communication Paths

| Source | Destination | Protocol / port |
| --- | --- | --- |
| Windows | NOC | SSH TCP 22; Zabbix TCP 8080; Grafana TCP 3000 |
| NOC | CTG PBX | ICMP; SSH TCP 22; SNMPv3 UDP 161; passive agent TCP 10050 (TLS-PSK) |
| Windows softphones | CTG PBX | SIP UDP 5060; RTP UDP 10000–20000 |
| NOC | Telegram | HTTPS TCP 443 |
| NOC local services | PostgreSQL | TCP 5432 (loopback) |

## System Architecture

![NetSentinel system architecture](diagrams/system-architecture.png)

Zabbix collects infrastructure and PBX metrics and stores monitoring data in PostgreSQL. Grafana visualizes metrics through the Zabbix data source. Zabbix independently handles Telegram alerting and escalation. The Python engine retrieves monitoring events through the Zabbix API, manages incident records in SQLite, and produces RCA reports.

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Virtualization and operating system | Oracle VirtualBox, Ubuntu Server, Windows host |
| Monitoring | Zabbix 7.0.32, SNMPv3, Zabbix Agent |
| Visualization | Grafana 13.3.2, Zabbix data source plugin |
| Telephony | Asterisk 22.5.2, PJSIP, MicroSIP, Linphone |
| Automation | Python 3.14.4 (lab version), Bash, systemd |
| Databases | PostgreSQL 18.6, SQLite |
| Security | UFW, Ed25519 SSH, TLS-PSK, SNMPv3 authPriv |
| Notifications and backup | Telegram, OpenSSL, SCP, SHA-256 |

## Monitoring and VoIP

The monitoring layer tracks CPU, memory, swap, disk, network traffic, reachability, and service availability. Custom Bash scripts and Zabbix UserParameters collect Asterisk metrics, with custom VoIP polling configured at 10-second intervals.

The lab uses MicroSIP extension 2001 and Linphone extension 2002. Live calls were used to validate call and channel monitoring. SIP registration indicates registered contacts, not guaranteed endpoint reachability. Trunk-status collection is implemented, but unavailable legacy trunks are expected in the final limited lab.

### Grafana NOC Dashboard

![Complete Grafana NOC dashboard](screenshots/107-grafana-complete-noc-dashboard.png)

The dashboard includes VoIP statistics (6 panels), service health (6), CPU and memory (2), network traffic (1), and incident visibility (1). Grafana uses a dedicated read-only Zabbix API account.

### Alerting and Escalation

Zabbix sends Telegram problem and recovery notifications for selected hosts at Warning severity or higher. High-severity or higher incidents are eligible for escalation at approximately five and ten minutes. Notification delivery depends on the running NOC and internet connectivity.

## Python Incident Automation Engine V3

The non-root automation service runs through a systemd timer. It collects active problems, synchronizes historical events, creates duplicate-resistant incident tickets, tracks recovery events, and correlates related failures. State persists in SQLite.

| Script | Responsibility |
| --- | --- |
| `automation_engine.py` | Automation cycle orchestration |
| `zabbix_client.py` | Zabbix JSON-RPC API communication |
| `incident_collector.py` | Active incident collection |
| `history_collector.py` | Historical synchronization and checkpoint |
| `database.py` | SQLite initialization and access |
| `ticket_manager.py` | Idempotent ticket creation |
| `recovery_tracker.py` | Recovery status and duration tracking |
| `rca_engine.py` | Rule-based correlation and RCA reporting |
| `report_generator.py` | Manually invoked TXT/CSV incident reporting |

```mermaid
flowchart TD
    A[Zabbix monitoring events] --> B[Python API client]
    B --> C[Active incident collection and history sync]
    C --> D[Persistent incident tickets in SQLite]
    D --> E[Recovery tracking]
    E --> F[Rule-based RCA]
    F --> G[Automatic RCA report]
    D --> H[Manual TXT and CSV reporting]
    A --> I[Zabbix Telegram alerts and escalation]
```

## Root Cause Analysis: Controlled Failure Case

| Field | Recorded evidence |
| --- | --- |
| Monitored host | ctg-pbx-01 |
| Primary incident | NS-000012: ICMP connectivity failure |
| Related incident | NS-000010: SSH service down |
| Overlap | 120 seconds |
| Probable root cause | Network connectivity failure |
| Final status | Resolved |

The RCA engine identified overlapping failures on the same host and recommended investigating the interface, routing, firewall, and host availability. This is deterministic correlation, not AI-based diagnosis or proof of causality in arbitrary incidents.

### Generated Reports

- [Incident summary and MTTR report](reports/incident-report.txt)
- [Incident history CSV](reports/incident-report.csv)
- [Root cause analysis report](reports/root-cause-analysis.txt)

## Security Hardening

- Default-deny incoming UFW policy with scoped management and monitoring rules.
- Ed25519 SSH key authentication; password and root SSH login disabled.
- SNMPv3 authPriv using SHA-256 authentication and AES-128 privacy.
- TLS-PSK protection for passive Zabbix agent communication.
- Dedicated API accounts with restricted methods and host-group permissions.
- Non-root systemd execution with filesystem, capability, namespace, and device restrictions.
- Credentials stored separately from source code.

The web frontend and API use HTTP inside the isolated lab; HTTPS is required before considering a production deployment. Public repository examples must not contain real secrets or unredacted sensitive screenshots.

## Backup and Disaster Recovery

A daily systemd timer is configured for 03:00 Asia/Dhaka with approximately seven-day age-based retention. The backup script collects PostgreSQL logical dumps, global roles, SQLite database copies, selected configuration archives, and SHA-256 checksums.

The backup service was manually triggered and validated. PostgreSQL was restored into an isolated test database without overwriting the live system. SQLite integrity and configuration archive readability were also checked.

| Restored PostgreSQL table | Rows |
| --- | ---: |
| hosts | 410 |
| items | 18,681 |
| triggers | 6,981 |
| events | 1,302 |

Host rows include templates and inventory objects, not 410 physical devices. External encrypted archives were transferred to Windows via SCP. Full server rebuild, independent offsite recovery, and unattended overnight execution were not verified. VirtualBox snapshots support rollback but are not independent backups.

## Repository Structure

```text
.
|-- configs/          # Sanitized service, firewall and backup configurations
|-- dashboards/       # Grafana dashboard JSON export
|-- diagrams/         # Network topology and system architecture
|-- docs/             # Detailed technical documentation
|-- reports/          # Generated laboratory incident and RCA reports
|-- screenshots/      # Implementation and validation evidence
|-- scripts/          # Python automation and Bash VoIP monitoring
|-- .gitignore        # Secret and runtime artifact exclusions
|-- requirements.txt  # Python dependency notes
`-- README.md
```

## Documentation

| Topic | Document |
| --- | --- |
| Project scope and objectives | [Project overview](docs/01-project-overview.md) |
| Network design and addressing | [Network infrastructure](docs/02-network-infrastructure.md) |
| Monitoring and VoIP implementation | [Monitoring implementation](docs/03-monitoring-implementation.md) |
| Visualization and notification workflows | [Dashboard and alerting](docs/04-dashboard-and-alerting.md) |
| Python automation and ticket lifecycle | [Incident automation](docs/05-incident-automation.md) |
| Controlled failure and correlation | [Root cause analysis](docs/06-root-cause-analysis.md) |
| Access control and isolation | [Security hardening](docs/07-security-hardening.md) |
| Backup and recovery tests | [Disaster recovery](docs/08-disaster-recovery.md) |
| Technical boundaries and roadmap | [Limitations and future work](docs/09-limitations-and-future-work.md) |

## Reproduction and Deployment Requirements

This repository is an implementation portfolio and reference, not a one-command installer. Reproduction requires an Ubuntu-based NOC and Asterisk environment, Zabbix with PostgreSQL, Grafana with its Zabbix plugin, and a configured network and monitoring inventory.

The Python automation uses standard-library modules only. Python 3.14.4 was used in the lab; `zoneinfo` requires Python 3.9 or newer, but full compatibility with older versions was not tested. Linux timezone data must be available.

Before deploying, adapt the API URL, target host IDs, directory paths, service users, firewall rules, data source identifiers, and systemd settings to the target environment. Provision API tokens, SSH keys, SNMPv3 secrets, TLS-PSKs, and Telegram credentials securely outside the repository. Review backup and firewall scripts before executing them on any host. Do not run lab-specific configurations unchanged on production systems.

## Limitations and Future Work

- Extend active monitoring to independent branch PBXs and validate inter-site SIP trunks.
- Verify tagged VLAN 20 voice traffic and segmented routing.
- Enable HTTPS for management and API traffic.
- Improve RCA with dependency-aware correlation and bounded analysis windows.
- Independently test missed-event history recovery and automate incident report scheduling.
- Validate unattended backups, authenticated encrypted offsite copies, and full VM restoration.
- Evaluate redundancy, performance under load, and formal security testing.

## Skills Demonstrated

Network operations, Linux administration, TCP/IP troubleshooting, SNMPv3, SIP/RTP and Asterisk monitoring, API integration, Python and Bash scripting, SQL and incident lifecycle management, dashboard design, alert escalation, least-privilege security, and backup/restore validation.

---

**Project status:** Functional enterprise-style laboratory implementation with documented validation and known limitations.
