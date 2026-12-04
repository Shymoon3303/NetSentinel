# Incident automation

## Design

Python Automation Engine V3 runs as a non-root systemd oneshot service. A timer starts the next cycle approximately 30 seconds after the previous cycle becomes inactive. The client uses Python standard-library HTTP and JSON functionality with a Zabbix API bearer token. SQLite stores persistent incident records.

| Module | Responsibility |
|---|---|
| `zabbix_client.py` | JSON-RPC API communication |
| `incident_collector.py` | Active problems for the NOC and CTG hosts |
| `database.py` | SQLite initialization and connection |
| `ticket_manager.py` | Idempotent ticket creation |
| `recovery_tracker.py` | Confirm recovery events and update tickets |
| `history_collector.py` | Historical problem events and persistent checkpoint |
| `report_generator.py` | TXT and CSV incident reports |
| `rca_engine.py` | Rule-based incident correlation and RCA report |
| `automation_engine.py` | V3 orchestration |

## Ticket lifecycle

1. Retrieve active warning-or-higher problems for the two target hosts.
2. Insert an incident with a unique Zabbix event ID and OPEN status. Existing IDs are skipped.
3. Retrieve historical problem events and insert missing tickets.
4. Resolve open tickets using confirmed Zabbix recovery-event IDs and timestamps.
5. Analyze overlapping incidents and refresh `reports/rca_latest.txt`.

Ticket identifiers are formatted as `NS-000012`, for example. Records include event ID, trigger ID, host, problem, severity, creation time, resolution time and duration. A missing problem is not automatically assumed to be recovered.

## Historical synchronization

The first synchronization uses a 24-hour lookback. Later cycles read `data/history_checkpoint` and overlap the previous checkpoint by 120 seconds. The checkpoint is updated through a temporary file and replacement after ticket insertion. Unique event IDs prevent duplicate tickets. A verification run skipped 22 existing event records and successfully created the checkpoint.

This mechanism improves capture of events that occur between polls, subject to Zabbix event retention and API availability. A dedicated short-lived missed-event test was not performed.

## Execution and reporting

The installed paths are `/opt/netsentinel/automation`, `data/incidents.db`, and `reports/`. The systemd journal confirmed V3 execution, successful checkpoint updates and one RCA correlation. The incident report generator produces TXT and CSV summaries, including mean resolution duration for locally recorded resolved tickets. General report generation is manually invoked; RCA output is automatically refreshed each cycle. API credentials are stored separately with mode 600 and are not distributed.
