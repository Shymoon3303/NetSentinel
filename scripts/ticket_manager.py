
from zabbix_client import ZabbixClient
from incident_collector import collect_incidents
from database import get_connection, initialize_database


def generate_tickets(incidents):

    connection = get_connection()

    created = 0
    skipped = 0

    try:

        for incident in incidents:

            cursor = connection.execute("""
                INSERT INTO incidents (
                    event_id,
                    trigger_id,
                    host,
                    problem,
                    severity,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(event_id) DO NOTHING
            """, (
                incident["event_id"],
                incident["trigger_id"],
                incident["host"],
                incident["problem"],
                incident["severity"],
                incident["status"],
                incident["created_at"]
            ))

            if cursor.rowcount == 1:

                ticket_id = cursor.lastrowid
                created += 1

                print("-" * 55)
                print("[NEW TICKET CREATED]")
                print(f"Ticket ID : NS-{ticket_id:06d}")
                print(f"Event ID  : {incident['event_id']}")
                print(f"Host      : {incident['host']}")
                print(f"Problem   : {incident['problem']}")
                print(f"Severity  : {incident['severity']}")
                print(f"Status    : OPEN")

            else:

                skipped += 1

                print(
                    f"[SKIPPED] Event "
                    f"{incident['event_id']} already exists"
                )

        connection.commit()

        return created, skipped

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


if __name__ == "__main__":

    print("=" * 55)
    print("NETSENTINEL - AUTOMATED TICKET MANAGER")
    print("=" * 55)

    try:

        initialize_database()

        client = ZabbixClient()
        incidents = collect_incidents(client)

        print(f"[INFO] Active incidents: {len(incidents)}")

        created, skipped = generate_tickets(incidents)

        print("=" * 55)
        print("EXECUTION SUMMARY")
        print(f"New tickets created : {created}")
        print(f"Duplicates skipped  : {skipped}")
        print("=" * 55)

    except Exception as error:

        print(f"[ERROR] {error}")
        raise SystemExit(1)
