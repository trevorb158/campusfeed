#!/usr/bin/env bash
# Prints the first line of each tool's version, or MISSING.
show() {
  label="$1"; shift
  printf "%-10s" "$label"
  if command -v "$1" >/dev/null 2>&1; then "$@" 2>&1 | head -n1; else echo "MISSING"; fi
}
show git     git --version
show gh      gh --version
show docker  docker --version
show compose docker compose version
show java    java -version
show javac   javac -version
show node    node -v
show npm     npm -v
show python  python --version
show curl    curl --version
show jq      jq --version
