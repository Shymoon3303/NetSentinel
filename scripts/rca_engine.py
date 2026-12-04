
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from database import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
TIMEZONE = ZoneInfo("Asia/Dhaka")


def calculate_overlap(first, second, now):

    start = max(
        first["created_at"],
        second["created_at"]
    )

    end = min(
        first["resolved_at"] or now,
        second["resolved_at"] or now
    )

    return max(0, end - start)


def analyze_incidents():

    connection = get_connection()

    try:
        incidents = connection.execute("""
            SELECT *
            FROM incidents
            ORDER BY created_at
        """).fetchall()

    finally:
        connection.close()

    now = int(datetime.now().timestamp())
    results = []

    for root in incidents:

        name = root["problem"].lower()

        if "icmp" not in name:
            continue

        related = []

        for symptom in incidents:

            if symptom["event_id"] == root["event_id"]:
                continue

            if symptom["host"] != root["host"]:
                continue

            problem = symptom["problem"].lower()

            if not any(word in problem for word in
                       ["ssh", "snmp", "agent"]):
                continue

            overlap = calculate_overlap(
                root, symptom, now
            )

            if overlap > 0:

                related.append({
                    "ticket_id": symptom["ticket_id"],
                    "problem": symptom["problem"],
                    "overlap": overlap
                })

        if related:

            results.append({
                "root_ticket": root["ticket_id"],
                "host": root["host"],
                "root_cause": "Probable network connectivity failure",
                "status": root["status"],
                "related": related,
                "recommendation": (
                    "Investigate network interface, "
                    "routing, firewall and host availability."
                )
            })

    return results


def generate_rca_report(results):

    now = datetime.now(TIMEZONE)

    lines = [
        "=" * 60,
        "NETSENTINEL - ROOT CAUSE ANALYSIS REPORT",
        "=" * 60,
        f"Generated: {now.isoformat()}",
        f"Correlated incidents: {len(results)}"
    ]

    for result in results:

        lines.extend([
            "-" * 60,
            "[CORRELATION DETECTED]",
            f"Host: {result['host']}",
            f"Primary ticket: NS-{result['root_ticket']:06d}",
            f"Probable root cause: {result['root_cause']}",
            f"Status: {result['status']}",
            "Related symptoms:"
        ])

        for symptom in result["related"]:

            lines.append(
                f"  NS-{symptom['ticket_id']:06d} | "
                f"{symptom['problem']} | "
                f"Overlap: {symptom['overlap']} seconds"
            )

        lines.extend([
            "Evidence: Same host and overlapping failures",
            f"Recommendation: {result['recommendation']}"
        ])

    if not results:
        lines.append("[INFO] No correlated incidents found")

    lines.append("=" * 60)

    report = "\n".join(lines)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_file = REPORT_DIR / "rca_latest.txt"
    report_file.write_text(report, encoding="utf-8")

    print(report)
    print(f"[SUCCESS] RCA report saved: {report_file}")


if __name__ == "__main__":

    try:
        results = analyze_incidents()
        generate_rca_report(results)

    except Exception as error:
        print(f"[ERROR] {error}")
        raise SystemExit(1)

