# Dashboard and alerting

## Grafana

The `NetSentinel — Enterprise NOC Dashboard` contains 16 panels across five functional sections:

| Section | Panels |
|---|---|
| VoIP statistics | Active calls, active channels, processed calls, total/registered/unregistered SIP extensions (6) |
| Service health | SSH, HTTP, PostgreSQL, Zabbix agent, Asterisk and SNMP availability (6) |
| Resource utilization | CPU and memory (2) |
| Network traffic | Incoming and outgoing traffic on enp0s8 in one panel (1) |
| Incident visibility | Zabbix Problems (1) |

The Grafana Zabbix plugin uses the `NetSentinel-Zabbix` data source with a dedicated read-only API account. Direct database access is disabled. CPU thresholds were configured at 70% and 90%, and memory thresholds at 75% and 90%. These are lab thresholds, not measured production baselines.

## Notifications

Zabbix sends Telegram notifications directly through its media integration. Python does not send Telegram notifications. Gmail SMTP was investigated but connections to ports 587 and 465 did not succeed; the precise cause was not established. Telegram HTTPS was selected and verified instead.

| Action | Behavior |
|---|---|
| Automated NOC Alerts | Warning or higher for selected NOC/CTG hosts; immediate problem and recovery messages |
| Critical Incident Escalation | High or higher for selected hosts; escalation at approximately 5 and 10 minutes |

A dedicated NOC operator account receives alerts. Escalation and recovery messages were confirmed during controlled testing. Delivery depends on the running NOC server, internet access and Telegram availability.

## Access restrictions

Grafana is bound to 192.168.56.40:3000. The Windows host is allowed through the NOC firewall; the Grafana API account has a separate method allow list and read permissions for relevant host groups. All dashboard sections were operator-confirmed after role assignment. Dashboard exports must be reviewed for credentials and sensitive identifiers before publication.
