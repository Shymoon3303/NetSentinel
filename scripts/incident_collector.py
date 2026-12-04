
from datetime import datetime
from zabbix_client import ZabbixClient


TARGET_HOSTS = {
    "10084": "Zabbix server",
    "10684": "ctg-pbx-01"
}

SEVERITIES = {
    "0": "NOT CLASSIFIED",
    "1": "INFORMATION",
    "2": "WARNING",
    "3": "AVERAGE",
    "4": "HIGH",
    "5": "DISASTER"
}


def collect_incidents(client):

    incidents = []

    for host_id, host_name in TARGET_HOSTS.items():

        problems = client.call(
            "problem.get",
            {
                "output": [
                    "eventid",
                    "objectid",
                    "name",
                    "severity",
                    "clock",
                    "acknowledged"
                ],
                "hostids": [host_id],
                "source": 0,
                "object": 0,
                "recent": False,
                "severities": [2, 3, 4, 5],
                "sortfield": "eventid",
                "sortorder": "DESC"
            }
        )

        for problem in problems:

            incident = {
                "event_id": problem["eventid"],
                "trigger_id": problem["objectid"],
                "host": host_name,
                "problem": problem["name"],
                "severity": SEVERITIES[str(problem["severity"])],
                "created_at": int(problem["clock"]),
                "status": "OPEN"
            }

            incidents.append(incident)

    return incidents


if __name__ == "__main__":

    print("=" * 55)
    print("NETSENTINEL - ACTIVE INCIDENT COLLECTOR")
    print("=" * 55)

    try:
        client = ZabbixClient()

        incidents = collect_incidents(client)

        print("[SUCCESS] Incident collection completed")
        print(f"[INFO] Active incidents: {len(incidents)}")

        if not incidents:
            print("[OK] No active incidents found")

        for incident in incidents:

            created = datetime.fromtimestamp(
                incident["created_at"]
            ).astimezone()

            print("-" * 55)
            print(f"Event ID : {incident['event_id']}")
            print(f"Host     : {incident['host']}")
            print(f"Problem  : {incident['problem']}")
            print(f"Severity : {incident['severity']}")
            print(f"Detected : {created.isoformat()}")
            print(f"Status   : {incident['status']}")

    except Exception as error:
        print(f"[ERROR] {error}")
        raise SystemExit(1)
