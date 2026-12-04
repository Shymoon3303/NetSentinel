# Network infrastructure

## Laboratory topology

| Node | Interface | Address | Role |
|---|---|---|---|
| Windows workstation | Host-only adapter | 192.168.56.1 | Administration and softphones |
| netsentinel-noc-01 | enp0s8 | 192.168.56.40 | Monitoring and automation |
| ctg-pbx-01 | enp0s8 | 192.168.56.20 | Monitored PBX |
| CTG voice VLAN | enp0s9.20 | 10.10.20.20/24 | Configured VLAN 20 |
| NOC and CTG | enp0s3 | 10.0.2.15 (each) | Separate per-VM NAT |
| Dhaka PBX | Host-only | 192.168.56.10 | Intentionally offline |

The host-only subnet is 192.168.56.0/24. NAT provides outbound internet access independently of the host-only management network. Identical NAT addresses do not imply that the VMs share a NAT subnet accessible to each other. VLAN 20 is configured, but the final voice traffic path through that VLAN was not verified. SIP test calls used the host-only network.

## Communication paths

| Initiator | Destination | Protocol / port | Purpose |
|---|---|---|---|
| Windows | NOC | TCP 22 | SSH administration |
| Windows | NOC | TCP 8080, 3000 | Zabbix and Grafana web access |
| NOC | CTG | ICMP | Reachability |
| NOC | CTG | TCP 22 | SSH service check |
| NOC | CTG | UDP 161 | SNMPv3 polling |
| NOC | CTG | TCP 10050 | Passive Zabbix agent, TLS-PSK |
| Windows softphones | CTG | UDP 5060, 10000–20000 | SIP and RTP |
| NOC | Telegram | HTTPS TCP 443 | Notifications |
| NOC local services | PostgreSQL | TCP 5432 | Local database access |

## Resource constraints

The lab was built on an 8 GB RAM laptop with an Intel Core i3-1215U processor. The NOC VM was configured with 1536 MiB RAM and a 30 GB virtual disk. Only the NOC and CTG VMs were used for final active testing. This reduced resource contention while preserving the monitoring and incident workflows.

The topology image is maintained separately under `diagrams/`. NAT links must terminate at the corresponding VM interfaces, not at the host-only network bus.
