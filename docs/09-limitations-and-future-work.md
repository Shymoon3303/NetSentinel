# Limitations and future work

## Current boundaries

NetSentinel is a resource-constrained enterprise-style lab. Its results demonstrate implementation skills rather than production-scale capacity, service-level guarantees or high availability.

| Limitation | Suggested improvement |
|---|---|
| Only NOC and CTG actively tested | Add independently operating branch PBXs and validate inter-site monitoring |
| Dhaka intentionally offline; Sylhet excluded | Reintegrate branch nodes and validate trunk behavior |
| VLAN 20 configured but voice path unverified | Validate tagged traffic and segmented SIP/RTP routing |
| HTTP web/API transport in host-only lab | Deploy HTTPS with trusted certificates and validate clients |
| Rule-based RCA | Add dependency-aware correlation and bounded analysis windows |
| Historical event capture not isolated in a dedicated missed-event test | Pause polling and verify recovery of a short-lived event from history |
| Local incident reports manually invoked | Schedule report generation with retention |
| One NOC server | Evaluate redundancy and failure-domain separation |
| Daily backup timer configured; overnight execution not observed | Verify scheduled runs and alert on backup failures |
| Manual external backup on same laptop | Automate authenticated encrypted offsite copies |
| Database and archive recovery only | Rebuild isolated replacement VMs and validate end-to-end services |
| No formal performance or penetration testing | Measure throughput, detection latency, resource use and security under load |

## Portfolio integrity

Use actual screenshots and measured values. Do not describe rule-based RCA as AI, registered contacts as proven reachable endpoints, restored host rows as physical devices, or exposure-score improvement as a percentage reduction in actual security risk. Do not claim continuous monitoring while the lab is powered off.

Keep raw backups, API tokens, Telegram bot tokens, database credentials, SNMP secrets, PSKs, SSH private keys and unredacted screenshots outside the public repository. Publish sanitized examples only. Review repository history before publication and rotate any previously exposed credentials.

## Completion status

Technical phases 1–11 were completed in the lab and final combined snapshots were operator-confirmed. Phase 12 organizes documentation, diagrams, sanitized source, evidence and portfolio presentation. The generated diagrams need two corrections before publication: separate NAT from the host-only network and show Telegram notification delivery from Zabbix only (not from Python). Documentation here describes the implemented behavior rather than the erroneous diagram arrows.
