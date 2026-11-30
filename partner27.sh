#!/bin/bash

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"

exec "$BASE_DIR/.venv/bin/python" -u "$BASE_DIR/driver.py" "$@"

