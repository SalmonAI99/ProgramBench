#!/usr/bin/env bash
set -euo pipefail
cd /workspace
cp eval/c99_priv_test.mbt eval/c99_spec.mbt .
exec python3 eval/run_tests.py
