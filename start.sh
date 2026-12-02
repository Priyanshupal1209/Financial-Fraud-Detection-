#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
echo "Starting FraudGuard AI on http://127.0.0.1:8000 ..."
python3 run.py
