#!/usr/bin/env bash
# Creates .env with random passwords if it doesn't exist yet. Never overwrites.
set -e
cd "$(dirname "$0")/.."
if [ -f .env ]; then echo ".env already exists - leaving it alone"; exit 0; fi
rand() { tr -dc 'A-Za-z0-9' </dev/urandom | head -c 24; }
command -v openssl >/dev/null 2>&1 || { echo "openssl is required to generate a JWT signing key" >&2; exit 1; }
cat > .env <<EOF
MYSQL_ROOT_PASSWORD=$(rand)
MYSQL_DATABASE=campusfeed
MYSQL_USER=campusfeed
MYSQL_PASSWORD=$(rand)
JWT_SECRET=$(openssl rand -base64 32 | tr -d '\n')
EOF
chmod 600 .env
echo ".env created with random database passwords and a random JWT signing key"
