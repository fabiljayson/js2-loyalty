#!/bin/sh
set -eu

: "${POSTGRES_DB:?POSTGRES_DB is required}"
: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${BACKUP_DIR:=/backups}"
: "${BACKUP_RETENTION_DAYS:=14}"

mkdir -p "$BACKUP_DIR"
stamp=$(date +%Y%m%d%H%M%S)
file="$BACKUP_DIR/js2loyalty_${stamp}.dump"

pg_dump -Fc -f "$file" "$POSTGRES_DB" || exit 1
find "$BACKUP_DIR" -name 'js2loyalty_*.dump' -mtime "+$BACKUP_RETENTION_DAYS" -delete
