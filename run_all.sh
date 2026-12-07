#!/usr/bin/env bash
# Reproduces Tables 2-9, Figures 2, 3, 5, 6 and the numerical statements of the text, and checks them.
set -euo pipefail
cd "$(dirname "$0")"
python3 scripts/tables.py
python3 scripts/verify.py
python3 scripts/figures.py
python3 scripts/claims.py
