# Security hardening

## Network access control

Both VMs use UFW with default incoming deny and outgoing allow. NOC inbound TCP 22, 8080 and 3000 is restricted to the Windows host (192.168.56.1) on enp0s8. PostgreSQL is bound to loopback; no inbound host-only database rule is needed. CTG permits SSH from the Windows host and NOC, SNMP and passive Zabbix agent from the NOC, and SIP/RTP from the host-only subnet. These rules are tailored to the lab rather than public internet exposure.

NOC firewall activation used a temporary rollback timer and a fresh SSH connection test. CTG firewall rules were already in place.

## Authentication and authorization

- Dedicated Ed25519 SSH key with key-based login verified on both servers; password login and root SSH login disabled, maximum authentication attempts reduced to three.
- SNMPv3 authPriv and Zabbix agent TLS-PSK for protected monitoring communication.
- Restricted sudo permissions for Asterisk monitoring scripts.
- Dedicated Zabbix API accounts with read host-group permissions and separate method allow lists.

Automation allows `host.get`, `problem.get`, and `event.get`. The unauthenticated `apiinfo.version` call is not part of the authenticated allow list. An `item.get` rejection and normal automation execution were operator-confirmed. Grafana allows hostgroup, host, item, history, trend, trigger, problem, event and value-map retrieval methods required by its dashboard; dashboard functionality was operator-confirmed.

## Service isolation

The automation service runs as `nocadmin`, with no new privileges, an empty capability bounding set, private devices and temporary files, kernel protections, restricted namespaces and address families, and `ProtectSystem=strict`. Writable exceptions are limited to automation data, reports and logs. The API token, incident database and checkpoint had mode 600. Network access remains necessary for the API.

| systemd-analyze security | Score |
|---|---|
| Before | 8.5 (EXPOSED) |
| After | 3.0 (OK) |
| Relative score decrease | 64.7% |

This is a tool-specific exposure score, not a measured reduction in attack probability or a penetration test. HTTP frontend/API traffic is still unencrypted within the isolated lab. Credentials that may have appeared in earlier private screenshots must be rotated before reuse or public deployment; screenshots containing secrets must not be published.
