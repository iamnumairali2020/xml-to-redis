#!/usr/bin/env bash
set -e

VERBOSE_FLAG=""
XML_PATH=""

# Parse arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
    -v|--verbose)
      VERBOSE_FLAG="-v"
      shift
      ;;
    *)
      XML_PATH="$1"
      shift
      ;;
  esac
done

if [[ -z "$XML_PATH" ]]; then
  echo "Usage: $0 [-v] /path/to/xml"
  exit 1
fi

if [[ ! -f "$XML_PATH" ]]; then
  echo "Error: File '$XML_PATH' does not exist."
  exit 1
fi

# Resolve absolute path so Docker volume mounting works from anywhere
ABS_XML_PATH="$(cd "$(dirname "$XML_PATH")" && pwd)/$(basename "$XML_PATH")"

# Run exporter via docker-compose, mounting the XML file into /data/config.xml
docker compose run --rm -T \
  -v "$ABS_XML_PATH:/data/config.xml:ro" \
  exporter $VERBOSE_FLAG /data/config.xml