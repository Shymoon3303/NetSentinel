
from datetime import datetime
from zoneinfo import ZoneInfo

from zabbix_client import ZabbixClient
from incident_collector import collect_incidents
from database import initialize_database
from ticket_manager import generate_tickets
from recovery_tracker import track_recoveries
from history_collector import sync_history
from rca_engine import analyze_incidents, generate_rca_report


def run_automation():

    print("=" * 55)
    print("NETSENTINEL - AUTOMATION ENGINE V3")
    print(datetime.now(ZoneInfo("Asia/Dhaka")).isoformat())
    print("=" * 55)

    initialize_database()

    client = ZabbixClient()

    incidents = collect_incidents(client)
    created, skipped = generate_tickets(incidents)

    historical_created, historical_skipped = sync_history(client)

    resolved = track_recoveries(client)

    rca_results = analyze_incidents()
    generate_rca_report(rca_results)

    print("-" * 55)
    print("AUTOMATION SUMMARY")
    print(f"Active incidents    : {len(incidents)}")
    print(f"New active tickets  : {created}")
    print(f"Historical tickets  : {historical_created}")
    print(f"Duplicates          : {skipped + historical_skipped}")
    print(f"Resolved tickets    : {resolved}")
    print(f"RCA correlations    : {len(rca_results)}")
    print("[SUCCESS] Automation cycle completed")


if __name__ == "__main__":

    try:
        run_automation()

    except Exception as error:
        print(f"[ERROR] {error}")
        raise SystemExit(1)
