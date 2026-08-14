#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_dir"

python3 -m py_compile data_agent/agent.py data_agent/__init__.py

python3 - <<'PY'
from pathlib import Path

required = {
    "data_agent/agent.py",
    "data_agent/__init__.py",
    "data_agent/requirements.txt",
    ".env.example",
    ".gitignore",
    "README.md",
    "LICENSE",
}
missing = sorted(path for path in required if not Path(path).is_file())
if missing:
    raise SystemExit("Missing required files: " + ", ".join(missing))

requirements = Path("data_agent/requirements.txt").read_text().splitlines()
for dependency in ("google-adk==2.4.*", "mcp==1.29.*"):
    if dependency not in requirements:
        raise SystemExit(f"Missing dependency pin: {dependency}")

agent = Path("data_agent/agent.py").read_text()
for marker in (
    "https://bigquery.googleapis.com/mcp",
    "bigquery-public-data.new_york_citibike",
    '"execute_sql_readonly"',
):
    if marker not in agent:
        raise SystemExit(f"Missing expected agent configuration: {marker}")

print("Repository checks passed.")
PY
