#!/bin/bash
# Backup script
BACKUP_DIR="./backups"
mkdir -p "$BACKUP_DIR"
DATE=$(date +%Y%m%d_%H%M%S)
docker exec $(docker compose ps -q postgres) pg_dump -U postgres tand_e > "$BACKUP_DIR/tand_e_$DATE.sql"
echo "✅ Backup saved: $BACKUP_DIR/tand_e_$DATE.sql"