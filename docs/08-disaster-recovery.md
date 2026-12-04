# Disaster recovery

## Backup policy

The NOC backup service is scheduled daily at 03:00 Asia/Dhaka with a persistent systemd timer. The local destination is `/var/backups/netsentinel/`, restricted to root. Completed backups are subject to approximate seven-day age-based cleanup, not a strict seven-copy retention policy.

A Bash script creates a temporary backup directory, checks artifacts and publishes the completed directory. The systemd ExecStart explicitly invokes `/bin/bash` after a direct execution format error was encountered and corrected.

| Artifact | Contents |
|---|---|
| `zabbix.dump` | PostgreSQL custom-format logical dump |
| `postgresql_globals.sql` | PostgreSQL global roles and related objects |
| `incidents.db` | SQLite online backup of incident records |
| `grafana.db` | SQLite online backup of Grafana data |
| `configurations.tar.gz` | Selected NOC configurations, automation scripts and backup script |
| `SHA256SUMS` | Integrity checksums |

The databases are backed up separately, not as a synchronized application-wide snapshot. The configuration archive contains secrets and must remain private. The daily service was manually triggered successfully; actual overnight scheduled execution was not independently observed.

## Restore validation

PostgreSQL was restored into an isolated `netsentinel_restore_test` database using `pg_restore` without overwriting the live database. The restored queries returned:

| Table | Rows |
|---|---:|
| hosts | 410 |
| items | 18,681 |
| triggers | 6,981 |
| events | 1,302 |

Host rows include templates and other inventory objects, not 410 physical devices. The live database was 83 MB and the restored database 79 MB; logical reconstruction and ongoing writes can explain size differences. Counts demonstrate data accessibility but do not establish exact equality with every source table. SQLite copies were restored into in-memory databases and checked for integrity and accessible tables. Configuration archive readability was verified and the temporary PostgreSQL database was removed, as confirmed by the operator.

## External copies and snapshots

NOC and CTG archives were encrypted with OpenSSL AES-256-CBC, salt and PBKDF2 (200,000 iterations), transferred by SCP using SSH key authentication, and checked using SHA-256. Decryption and archive readability were operator-confirmed. Copies are stored on the Windows D drive, outside the guest VMs. CBC encryption alone does not provide authenticated encryption; checksums detect accidental corruption but do not establish authenticity against an attacker.

Combined powered-off VirtualBox snapshots were taken after Phase 11. They provide convenient rollback but are not independent backups. Full server restoration, Grafana application restart from restored data, CTG rebuild and offsite disaster recovery were not tested. External copies are manual and share the laptop failure domain. The NOC archive does not include every runtime artifact, such as the virtual environment, historical checkpoint or generated reports; these require reconstruction or separate preservation.
