# Monitoring implementation

## Monitoring platform

Zabbix runs on the NOC VM with PostgreSQL as its backend and Nginx serving the web interface at port 8080. The database is bound to loopback. Zabbix frontend access is restricted to the host-only management path.

## Discovery and host monitoring

Two discovery rules, `NetSentinel - ICMP Discovery` and `NetSentinel - SNMPv3 Discovery`, were configured for addresses 192.168.56.10–192.168.56.30 at one-minute intervals. SNMP discovery and the associated host registration workflow were verified using CTG. Linux monitoring templates supply general server metrics.

The CTG SNMPv3 configuration uses authPriv with SHA-256 authentication and AES-128 privacy. Passive Zabbix agent communication uses TLS-PSK. Actual authentication secrets are intentionally excluded.

## Service checks

| Check | Implementation |
|---|---|
| CTG reachability | ICMP |
| CTG SSH | `net.tcp.service[ssh,192.168.56.20,22]` |
| NOC web service | `net.tcp.service[http,192.168.56.40,8080]` |
| PostgreSQL | `net.tcp.service[tcp,127.0.0.1,5432]` |
| Asterisk process | SNMP process walk with dependent process-count item |
| Nginx process | SNMP process monitoring |
| CTG agent and SNMP availability | Zabbix availability monitoring |

SSH, HTTP and Asterisk failure/recovery checks were exercised during implementation. PostgreSQL TCP availability was verified without deliberately stopping the live database. Typical custom service checks use a 30-second interval; actual notification delay depends on trigger expressions and evaluation.

## Custom VoIP monitoring

Scripts under `/opt/netsentinel/scripts/` collect Asterisk CLI metrics through narrowly scoped sudo permissions and Zabbix UserParameters. Custom metric polling was configured at 10 seconds.

- `asterisk_metrics.sh`: active calls, active channels and processed calls.
- `sip_registration.sh`: total, registered and unregistered contacts and extension-specific status.
- `sip_trunk.sh`: Dhaka and Sylhet trunk status.

The CTG softphone extensions are 2001 (MicroSIP) and 2002 (Linphone). Live test calls verified active-call and channel metrics. The parser was corrected to support singular and plural Asterisk CLI output. A registered contact is not proof of endpoint reachability; processed-call counters are relative to Asterisk uptime. Unavailable legacy trunks are expected in the final limited lab.
