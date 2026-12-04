# Root cause analysis

## Controlled network failure

On 4 December 2026, the CTG host-only interface was deliberately brought down to simulate a network connectivity incident. A temporary recovery timer and console access provided a recovery path. The network was restored and monitoring recovered.

## Recorded incidents (Asia/Dhaka)

| Ticket | Problem | Severity | Start | Recovery | Duration |
|---|---|---|---|---|---|
| NS-000012 | Linux: Unavailable by ICMP ping | High | 22:05:34 | 22:07:34 | 120 s |
| NS-000010 | SSH Service Down on CTG PBX | Average | 22:04:49 | 22:07:46 | 177 s |

Both incidents were resolved on `ctg-pbx-01`. The intersection of the two incident intervals was 120 seconds. Different detection and recovery times reflect monitoring and trigger timing; they are not necessarily the exact physical outage duration.

## Correlation algorithm

The RCA engine searches for ICMP-related incidents and related SSH, SNMP or agent symptoms on the same host. A candidate is associated only when its active interval overlaps the primary incident. For two intervals, overlap is `max(0, min(end1, end2) - max(start1, start2))`; the current time can serve as the end of an open incident.

The verified case produced one correlation, with NS-000012 as the primary ticket and NS-000010 as the related symptom. The reported probable cause was network connectivity failure. Recommendations included checking interfaces, routing, firewall and host availability.

## Interpretation

The controlled intervention supports the inferred cause in this particular experiment. In general, overlapping incidents do not establish causality. The engine is deterministic and rule-based, not machine learning or predictive analytics. It does not distinguish every possible cause of packet loss or service failure. SNMP and agent failures were not separately observed in this specific network-outage result.

The final V3 journal confirmed automatic generation of `rca_latest.txt` with the same 120-second correlation. The report includes historical resolved incidents and is not a count of current outages.
