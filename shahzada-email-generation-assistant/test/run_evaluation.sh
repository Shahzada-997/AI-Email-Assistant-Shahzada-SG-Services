#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
python3 -m ensurepip --upgrade >/dev/null 2>&1 || true
python3 -m pip install -r requirements.txt --quiet
mkdir -p outputs
if [ ! -f .env ]; then
  python3 scripts/configure_api.py
fi
python3 scripts/run_evaluation.py
