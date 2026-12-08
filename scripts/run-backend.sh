#!/usr/bin/env bash
# Loads .env into the environment, then starts the Spring Boot API natively.
set -e
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "No .env found - run ./scripts/init-env.sh first"; exit 1; }
set -a; source .env; set +a
cd backend
./mvnw spring-boot:run
