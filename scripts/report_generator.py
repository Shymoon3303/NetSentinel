
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from database import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
TIMEZONE = ZoneInfo("Asia/Dhaka")


def format_time(timestamp):

    if timestamp is None:
        return ""

    return datetime.fromtimestamp(
        timestamp, TIMEZONE
    ).strftime("%Y-%m-%d %H:%M:%S")


def format_duration(seconds):

    if seconds is None:
        return "N/A"

    hours, remainder = divmod(int(seconds), 3600)
    minutes, seconds = divmod(remainder, 60)

    return f"{hours}h {minutes}m {seconds}s"


def generate_report():

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    connection = get_connection()

    try:

        summary = connection.execute("""
            SELECT
                COUNT(*) AS total,
                COUNT(CASE WHEN status = 'OPEN'
                    THEN 1 END) AS open_count,
                COUNT(CASE WHEN status = 'RESOLVED'
                    THEN 1 END) AS resolved_count,
                AVG(CASE WHEN status = 'RESOLVED'
                    THEN duration_seconds END) AS mttr
            FROM incidents
        """).fetchone()

        severity_data = connection.execute("""
            SELECT severity, COUNT(*) AS total
            FROM incidents
            GROUP BY severity
        """).fetchall()

        host_data = connection.execute("""
            SELECT host, COUNT(*) AS total
            FROM incidents
            GROUP BY host
        """).fetchall()

        incidents = connection.execute("""
            SELECT *
            FROM incidents
            ORDER BY created_at DESC
        """).fetchall()

    finally:
        connection.close()

    now = datetime.now(TIMEZONE)
    timestamp = now.strftime("%Y%m%d_%H%M%S")

    lines = [
        "=" * 55,
        "NETSENTINEL - NOC INCIDENT REPORT",
        "=" * 55,
        f"Generated: {now.isoformat()}",
        "",
        "INCIDENT SUMMARY",
        "-" * 55,
        f"Total incidents    : {summary['total']}",
        f"Open incidents     : {summary['open_count']}",
        f"Resolved incidents : {summary['resolved_count']}",
        f"MTTR               : {format_duration(summary['mttr'])}",
        "",
        "SEVERITY DISTRIBUTION",
        "-" * 55
    ]

    for row in severity_data:
        lines.append(
            f"{row['severity']}: {row['total']}"
        )

    lines.extend([
        "",
        "HOST-WISE INCIDENTS",
        "-" * 55
    ])

    for row in host_data:
        lines.append(
            f"{row['host']}: {row['total']}"
        )

    lines.extend([
        "",
        "DETAILED INCIDENT HISTORY",
        "-" * 55
    ])

    for incident in incidents:

        lines.extend([
            f"Ticket: NS-{incident['ticket_id']:06d}",
            f"Host: {incident['host']}",
            f"Problem: {incident['problem']}",
            f"Severity: {incident['severity']}",
            f"Status: {incident['status']}",
            f"Detected: {format_time(incident['created_at'])}",
            f"Resolved: {format_time(incident['resolved_at'])}",
            f"Duration: {format_duration(incident['duration_seconds'])}",
            "-" * 55
        ])

    report_text = "\n".join(lines)

    text_file = REPORT_DIR / f"incident_report_{timestamp}.txt"
    csv_file = REPORT_DIR / f"incident_report_{timestamp}.csv"

    text_file.write_text(report_text, encoding="utf-8")

    with csv_file.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "Ticket ID",
            "Event ID",
            "Host",
            "Problem",
            "Severity",
            "Status",
            "Detected At (BDT)",
            "Resolved At (BDT)",
            "Duration Seconds"
        ])

        for incident in incidents:

            writer.writerow([
                f"NS-{incident['ticket_id']:06d}",
                incident["event_id"],
                incident["host"],
                incident["problem"],
                incident["severity"],
                incident["status"],
                format_time(incident["created_at"]),
                format_time(incident["resolved_at"]),
                incident["duration_seconds"]
            ])

    print(report_text)
    print(f"\n[SUCCESS] Text report: {text_file}")
    print(f"[SUCCESS] CSV report: {csv_file}")


if __name__ == "__main__":
    generate_report()
