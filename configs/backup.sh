
#!/bin/bash

set -euo pipefail
umask 077

BACKUP_ROOT="/var/backups/netsentinel"
STAMP=$(TZ=Asia/Dhaka date +%Y%m%d_%H%M%S)
DEST="$BACKUP_ROOT/backup_$STAMP"
WORK=$(mktemp -d "$BACKUP_ROOT/.pending_XXXXXXXX")

trap 'rm -rf -- "$WORK"' EXIT

echo "[INFO] NetSentinel backup started"

# PostgreSQL database
runuser -u postgres -- pg_dump -Fc zabbix \
    > "$WORK/zabbix.dump"

runuser -u postgres -- pg_dumpall --globals-only \
    > "$WORK/postgresql_globals.sql"

pg_restore -l "$WORK/zabbix.dump" > /dev/null

echo "[SUCCESS] PostgreSQL backup completed"

# SQLite databases
python3 - "$WORK" <<'PY'
import sqlite3
import sys
from pathlib import Path

destination = Path(sys.argv[1])

databases = {
    "/opt/netsentinel/automation/data/incidents.db":
        "incidents.db",
    "/var/lib/grafana/grafana.db":
        "grafana.db"
}

for source, filename in databases.items():
    with sqlite3.connect(
        f"file:{source}?mode=ro", uri=True
    ) as src:
        with sqlite3.connect(destination / filename) as dst:
            src.backup(dst)

            result = dst.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            if result != "ok":
                raise RuntimeError(result)

    print(f"[SUCCESS] {filename} backup verified")
PY

# Configuration and automation files
tar -czf "$WORK/configurations.tar.gz" \
    -C / \
    etc/zabbix \
    etc/grafana \
    etc/nginx \
    etc/postgresql \
    etc/ssh \
    etc/ufw \
    etc/systemd/system \
    opt/netsentinel/automation/scripts \
    opt/netsentinel/automation/config \
    opt/netsentinel/backup

echo "[SUCCESS] Configuration backup completed"

# Integrity verification
(
    cd "$WORK"
    sha256sum *.dump *.db *.sql *.tar.gz > SHA256SUMS
    sha256sum -c SHA256SUMS
)

# Publish completed backup
mv "$WORK" "$DEST"
trap - EXIT

# Remove expired completed backups
find "$BACKUP_ROOT" \
    -mindepth 1 -maxdepth 1 \
    -type d -name 'backup_*' \
    -mtime +7 \
    -exec rm -rf -- {} +

echo "[SUCCESS] Backup completed: $DEST"
