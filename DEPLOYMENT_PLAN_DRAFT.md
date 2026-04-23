# BhaashikKit Deployment Coordination Draft

## Purpose

This document defines the deployment and distribution tracks that BhaashikKit
coordinates for the ecosystem. It is intentionally cross-project: the same
process can be used by BhaashikKit itself and by individual Bhaashik projects
that want a shared packaging/release workflow.

## Tracks

| Track | Primary use | Current status |
| --- | --- | --- |
| Editable installs | Active development | Supported today through the workspace and per-project editable installs |
| Wheelhouse | Local reproducible testing | Planned and being set up |
| GitHub Releases | External distribution | Planned and being set up |
| devpi | Local/private package index | Planned and being set up |
| CI/CD release workflow | Automated release gating | Planned and being set up |

## Coordination Rules

1. Every project keeps its own source tree, CLI, and UI.
2. Deployment artifacts are produced per project, not from a hidden global
   runtime.
3. Shared coordination happens through BhaashikKit, but projects may also adopt
   the same process locally.
4. Editable installs are for development, not for release validation.
5. Release validation should always include a built artifact path.
6. Legacy packaging paths stay available while migration is in progress, but
   should be isolated and clearly marked.

## Current Setup

BhaashikKit already has the base layers needed to coordinate deployment:

- workspace packages under `packages/`
- a general CLI under `bk`
- project adapter CLIs for selected projects
- registry and profile metadata
- docs and planning structure for shared standards

## Setup Tracks

### 1. Editable Installs

Use editable installs for active development and cross-project coordination.
The workspace should support this path first because it is the fastest way to
validate code changes across the ecosystem.

Recommended commands:

```bash
uv sync
python -m pip install -e packages/bhaashikkit-core
python -m pip install -e packages/bhaashikkit-cli
```

### 2. Wheelhouse

The wheelhouse track is the first step toward reproducible local testing.
Each package should be built as a wheel and copied into a known wheelhouse
directory for clean-environment installs.

Recommended commands:

```bash
python -m build packages/bhaashikkit-core
python -m build packages/bhaashikkit-cli
mkdir -p ~/package-repo/wheelhouse
cp packages/bhaashikkit-core/dist/*.whl ~/package-repo/wheelhouse/
cp packages/bhaashikkit-cli/dist/*.whl ~/package-repo/wheelhouse/
```

### 3. devpi

devpi is the local/private package index track. It is useful when a team needs
a shared package repository without depending on public PyPI.

Recommended commands:

```bash
python3 -m venv ~/venvs/devpi
source ~/venvs/devpi/bin/activate
pip install devpi-server devpi-client
devpi-server --init --serverdir ~/devpi-data
devpi-server --serverdir ~/devpi-data --host 0.0.0.0 --port 3141
devpi use http://localhost:3141
```

### 4. GitHub Releases

GitHub Releases are the distribution track for tagged published artifacts.
This should be used only after a built-wheel or bundle path has been validated
locally.

Recommended commands:

```bash
git tag v0.1.0
git push origin v0.1.0
python -m build
gh release create v0.1.0 dist/*
```

### 5. CI/CD Release Workflow

The CI/CD track should validate the built artifacts and publish them only when
the release checks pass.

Expected workflow shape:

```yaml
name: Release
on:
  push:
    tags:
      - "v*"
```

## Per-Project Use

Projects may adopt the same process independently, but they should keep the
same conceptual order:

1. editable development
2. wheelhouse validation
3. devpi or internal index validation
4. GitHub Release publishing
5. CI/CD automation

## Next Actions

- add dedicated deployment docs under `docs/deployment/`
- expose the deployment tracks through `bk deploy`
- document which project-specific packaging commands feed each track
- add release checks for the current workspace packages first
