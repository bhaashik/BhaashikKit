PYTHON ?= python

.PHONY: help verify-registry-artifacts validate-data-sources smoke-data-registry

help:
	@printf '%s\n' \
	  'Available targets:' \
	  '  make verify-registry-artifacts  Verify local fallback artifact sizes and checksums' \
	  '  make validate-data-sources      Run bk validate-data-sources --fail-on-issues' \
	  '  make smoke-data-registry        Run the full local data-registry smoke check'

verify-registry-artifacts:
	$(PYTHON) scripts/verify_registry_artifacts.py

validate-data-sources:
	PYTHONPATH=packages/bhaashikkit-core/src:packages/bhaashikkit-cli/src $(PYTHON) -c 'from typer.testing import CliRunner; from bhaashikkit_cli.main import app; runner = CliRunner(); result = runner.invoke(app, ["validate-data-sources", "--fail-on-issues"]); print(result.stdout, end=""); raise SystemExit(result.exit_code)'

smoke-data-registry:
	PYTHON_BIN="$(PYTHON)" bash scripts/data_registry_smoke.sh
