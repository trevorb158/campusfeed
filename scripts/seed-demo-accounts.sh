#!/usr/bin/env bash
# Seed local demonstration accounts after the backend has applied Flyway migrations.
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose exec -T mysql sh -c \
  'MYSQL_PWD="$MYSQL_PASSWORD" exec mysql --user="$MYSQL_USER" --database="$MYSQL_DATABASE" --batch' \
  < scripts/seed-demo-accounts.sql
