#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
python3 -m ensurepip --upgrade >/dev/null 2>&1 || true
python3 -m pip install -r requirements.txt --quiet
mkdir -p outputs
python3 -m streamlit run app/main.py
