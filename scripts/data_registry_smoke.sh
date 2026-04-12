#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

python_bin="${PYTHON_BIN:-python}"
data_root="${DATA_ROOT:-/tmp/bk-script-data}"
cache_root="${CACHE_ROOT:-/tmp/bk-script-cache}"

export PYTHONPATH="packages/bhaashikkit-core/src:packages/bhaashikkit-cli/src"

"$python_bin" scripts/verify_registry_artifacts.py

"$python_bin" - <<'PY'
from typer.testing import CliRunner
from bhaashikkit_cli.main import app

runner = CliRunner()
result = runner.invoke(app, ["validate-data-sources", "--fail-on-issues"])
print(result.stdout, end="")
raise SystemExit(result.exit_code)
PY

rm -rf "$data_root" "$cache_root"

"$python_bin" - <<PY
from pathlib import Path
from typer.testing import CliRunner
from bhaashikkit_cli.main import app

runner = CliRunner()
result = runner.invoke(
    app,
    [
        "install-data",
        "ssf-sample-corpus",
        "--execute",
        "--strict-checksum",
        "--data-root",
        "${data_root}",
        "--cache-root",
        "${cache_root}",
    ],
)
print(result.stdout, end="")
if result.exit_code != 0:
    raise SystemExit(result.exit_code)
if not Path("${data_root}/datasets/ssf-sample-corpus/1.0.0/corpus/example.ssf").exists():
    raise SystemExit("missing installed sample corpus file")
if not Path("${data_root}/datasets/ssf-sample-corpus/1.0.0/bhaashikkit-data.json").exists():
    raise SystemExit("missing installed data manifest")
PY
