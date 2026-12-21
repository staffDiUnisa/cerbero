#!/usr/bin/env bash
# Nightly PostgreSQL dump on the production VM (run by a systemd timer, see docs/deploy.md).
set -euo pipefail
DEST="${1:-/var/backups/cerbero}"
KEEP_DAYS="${KEEP_DAYS:-14}"
mkdir -p "$DEST"
cd /opt/cerbero
docker compose -f compose.prod.yaml exec -T postgres \
  pg_dump -U cerbero -d cerbero --format=custom >"$DEST/cerbero-$(date +%F).dump"
find "$DEST" -name 'cerbero-*.dump' -mtime +"$KEEP_DAYS" -delete
