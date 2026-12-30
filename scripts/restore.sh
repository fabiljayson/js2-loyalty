#!/bin/sh
set -eu

: "${POSTGRES_DB:?POSTGRES_DB is required}"
: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${1:?usage: restore.sh /path/to/backup.dump}"

pg_restore --clean --if-exists -d "$POSTGRES_DB" "$1"
