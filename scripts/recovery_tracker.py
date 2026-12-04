
from datetime import datetime
from zabbix_client import ZabbixClient
from database import get_connection


def track_recoveries(client):

    connection = get_connection()
    resolved_count = 0

    try:

        tickets = connection.execute("""
            SELECT *
            FROM incidents
            WHERE status = 'OPEN'
        """).fetchall()

        print(f"[INFO] Open tickets: {len(tickets)}")

        for ticket in tickets:

            events = client.call(
                "event.get",
                {
                    "output": ["eventid", "r_eventid"],
                    "eventids": [ticket["event_id"]],
                    "source": 0,
                    "object": 0
                }
            )

            if not events:
                print(
                    f"[WARNING] Event {ticket['event_id']} "
                    "not found. Ticket unchanged."
                )
                continue

            recovery_id = events[0].get("r_eventid", "0")

            if str(recovery_id) == "0":

                print(
                    f"[OPEN] NS-{ticket['ticket_id']:06d} "
                    "is still unresolved"
                )
                continue

            recovery_events = client.call(
                "event.get",
                {
                    "output": ["eventid", "clock"],
                    "eventids": [recovery_id],
                    "source": 0,
                    "object": 0
                }
            )

            if not recovery_events:
                print("[WARNING] Recovery event unavailable")
                continue

            resolved_at = int(recovery_events[0]["clock"])

            duration = resolved_at - ticket["created_at"]

            if duration < 0:
                print("[WARNING] Invalid recovery timestamp")
                continue

            connection.execute("""
                UPDATE incidents
                SET status = 'RESOLVED',
                    resolved_at = ?,
                    duration_seconds = ?
                WHERE ticket_id = ?
                  AND status = 'OPEN'
            """, (
                resolved_at,
                duration,
                ticket["ticket_id"]
            ))

            resolved_count += 1

            print("-" * 55)
            print("[INCIDENT RESOLVED]")
            print(f"Ticket ID : NS-{ticket['ticket_id']:06d}")
            print(f"Host      : {ticket['host']}")
            print(f"Problem   : {ticket['problem']}")
            print(f"Status    : RESOLVED")
            print(f"Duration  : {duration} seconds")
            print(
                "Recovered :",
                datetime.fromtimestamp(
                    resolved_at
                ).astimezone().isoformat()
            )

        connection.commit()

        return resolved_count

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":

    print("=" * 55)
    print("NETSENTINEL - INCIDENT RECOVERY TRACKER")
    print("=" * 55)

    try:

        client = ZabbixClient()

        resolved = track_recoveries(client)

        print("=" * 55)
        print(f"Tickets resolved: {resolved}")
        print("=" * 55)

    except Exception as error:

        print(f"[ERROR] {error}")
        raise SystemExit(1)
