
import time
from pathlib import Path

from zabbix_client import ZabbixClient
from incident_collector import TARGET_HOSTS, SEVERITIES
from database import initialize_database
from ticket_manager import generate_tickets
from recovery_tracker import track_recoveries


BASE_DIR = Path(__file__).resolve().parent.parent
CHECKPOINT = BASE_DIR / "data" / "history_checkpoint"


def collect_history(client, hours=24, start=None, end=None):

    now = int(time.time()) if end is None else end

    time_from = (
        now - hours * 3600
        if start is None else start
    )

    incidents = {}

    for host_id, host_name in TARGET_HOSTS.items():

        events = client.call(
            "event.get",
            {
                "output": [
                    "eventid",
                    "objectid",
                    "name",
                    "severity",
                    "clock",
                    "r_eventid"
                ],
                "hostids": [host_id],
                "source": 0,
                "object": 0,
                "value": 1,
                "severities": [2, 3, 4, 5],
                "time_from": time_from,
                "time_till": now,
                "sortfield": "eventid",
                "sortorder": "ASC"
            }
        )

        for event in events:

            incidents[event["eventid"]] = {
                "event_id": event["eventid"],
                "trigger_id": event["objectid"],
                "host": host_name,
                "problem": event["name"],
                "severity": SEVERITIES[str(event["severity"])],
                "created_at": int(event["clock"]),
                "status": "OPEN"
            }

    return list(incidents.values())


def sync_history(client):

    now = int(time.time())

    if CHECKPOINT.exists():

        last_sync = int(CHECKPOINT.read_text().strip())

        if last_sync > now:
            raise RuntimeError("Checkpoint is ahead of system time")

        start = max(0, last_sync - 120)

    else:

        start = now - 86400

    incidents = collect_history(
        client, start=start, end=now
    )

    created, skipped = generate_tickets(incidents)

    temporary = CHECKPOINT.with_suffix(".tmp")
    temporary.write_text(str(now))
    temporary.chmod(0o600)
    temporary.replace(CHECKPOINT)

    print(f"[HISTORY] Events collected: {len(incidents)}")
    print(f"[HISTORY] New tickets: {created}")
    print(f"[HISTORY] Duplicates: {skipped}")
    print("[SUCCESS] Checkpoint updated")

    return created, skipped


if __name__ == "__main__":

    try:
        initialize_database()
        client = ZabbixClient()
        sync_history(client)
        track_recoveries(client)

    except Exception as error:
        print(f"[ERROR] {error}")
        raise SystemExit(1)
