#!/usr/bin/env bash
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
"$ROOT/.venv/bin/python" "$ROOT/scripts/build_questions.py"
"$ROOT/.venv/bin/python" "$ROOT/scripts/build_sample.py"
rm -f "$ROOT/app/data/riaziyar.db"
echo "data rebuilt; db will reseed on next run"
