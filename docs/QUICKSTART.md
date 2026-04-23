# Quickstart

This quickstart is for the current state of BhaashikKit as implemented in this
repository, not for the future full platform.

## Prerequisites

- Python `3.11` to `3.14`
- the workspace checkout of this repository
- the current local sibling-project layout expected by the example registries
  and profiles

## Create A Local Development Environment

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e packages/bhaashikkit-core -e packages/bhaashikkit-cli pytest
```

If you want schema validation during registry loading, also ensure
`jsonschema` is installed. It is already declared by `bhaashikkit-core`.

## Try The CLI

```bash
bk version
bk adapter-audit
bk deploy status
bk validate-registries
bk validate-data-sources
bk list-projects --details
bk list-data --details
bk list-env-profiles --details
```

Project-focused adapter entrypoints are also available for already assimilated
projects:

```bash
bk-align show
bk-align alignment-assets
bk-align sentence-demo
bk-align file-demo
bk-align tokenize-demo
bk-align dir-demo
bk-align refine-demo
bk-align workflow-readiness
bk-align workflow-readiness --probe
bk-align core-readiness
bk-align neural-readiness
bk-align refinement-readiness --probe
bk-django show
bk-django host-assets
bk-django runserver --port 8000
bk-django check-host
bk-django plugin-readiness
bk-django run-align-bridge --port 8000
bk-django check-align-bridge
bk-django align-bridge-readiness
bk-django run-ssf-bridge --port 8000
bk-django check-ssf-bridge
bk-django ssf-bridge-readiness
bk-django run-morph-bridge --port 8000
bk-django check-morph-bridge
bk-django morph-bridge-readiness
bk-django py-client-bridge-readiness
bk-django checklist
bk-lrldata storage-assets
bk-lrldata resolve-base-dir
bk-lrldata download-all
bk-lrldata download-nllb --models nllb-200-1.3B
bk-lrldata artifact-inventory
bk-lrldata artifact-readiness
bk-lrldata consumer-alignment
bk-align checklist
bk-morph show
bk-morph monodix-assets
bk-morph build-template-monodix
bk-morph audit-hindi-notation
bk-morph parity-workflow
bk-morph runtime-smoke
bk-morph desktop-readiness
bk-morph desktop-readiness --probe
bk-morph checklist
bk-morph install --profile dev-uv
bk-py-client workspace-assets
bk-py-client frontend-build
bk-py-client integration-diagnostics
bk-py-client launch-shell
bk-py-client desktop-readiness
bk-py-client launch-readiness
bk-py-client release-readiness
bk-py-client lowres-data-readiness
bk-py-client lowres-data-inventory --kind model --present-only
bk-py-client export-lowres-inventory
bk-py-client export-integration-status
bk-py-client sync-lowres-bridge
bk-py-client sync-frontend-bridges
bk-py-client launch-readiness --probe
bk-py-client checklist
bk-py-client status --profile runtime-desktop
```

## Deployment Coordination

The shared deployment draft is now coordinated through `bk deploy`:

```bash
bk deploy editable
bk deploy wheelhouse
bk deploy wheelhouse-build --wheelhouse-dir ~/package-repo/wheelhouse
bk deploy devpi
bk deploy github-releases
bk deploy ci-cd
```

## Inspect A Project

```bash
bk show-project align
bk show-data lrl-trans-base-model
bk show-env-profile align dev-uv
```

## Plan A Data Install

```bash
bk plan-data-install ssf-sample-corpus
bk install-data ssf-sample-corpus
bk plan-project-data ssf --include-optional
```

Important:

- current example registry URLs are still placeholders, so remote execution may
  fail even though the core service now supports `http` and `https` downloads
- add `--strict-checksum` when you want remote-source installs to require a
  resolved checksum instead of placeholder example values
- use `--data-root` and `--cache-root` when testing local package materialization

## Build An Install Plan

```bash
bk plan-install align dev-uv
bk plan-install ssf dev-conda
```

## Dry-Run An Install

```bash
bk install align --profile dev-uv
bk install ssf --profile dev-conda
bk install align --profile dev-uv --verify-only
```

## Bootstrap A Project

Use one command when you want both the environment workflow and the project
data packages coordinated together.

```bash
bk bootstrap-project align --profile dev-uv
bk bootstrap-project ssf --profile dev-conda --include-optional-data
bk bootstrap-project align --profile dev-uv --execute --data-root /tmp/bk-data
```

## Inspect State Safely

Use a dedicated state root if you do not want to mix your local experiments
with the repository default `state/` tree.

```bash
bk inspect-env align dev-uv --state-root /tmp/bk-state
bk show-env-state align dev-uv --state-root /tmp/bk-state
bk status align --profile dev-uv --state-root /tmp/bk-state
```

## Execute A Profile Workflow

Execution is real command execution. Use a safe profile or a temporary state
root if you are testing.

```bash
bk create-env align dev-uv --execute
bk sync-env align dev-uv --execute
bk verify-env align dev-uv --execute
```

Or run the combined flow:

```bash
bk install align --profile dev-uv --execute --state-root /tmp/bk-state
```

## What Exists Today

Implemented:

- registry loading and validation
- data and project inspection
- environment profile loading
- install planning
- command-driven Conda and `uv` execution
- environment inspection and state persistence
- install-run recording and status summaries

Not implemented yet:

- desktop GUI
- richer backend-native environment management
- release packaging for end users
