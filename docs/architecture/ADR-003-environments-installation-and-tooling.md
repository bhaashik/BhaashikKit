# ADR-003: Environment, Installation, and Tooling Policy

## Status

Accepted

## Date

2026-04-10

## Context

All projects currently use Conda environments. At the same time, the starter notes and
platform design point toward using `uv` in important roles. The ecosystem also includes
projects with different Python interpreter requirements and different dependency profiles,
including native or heavy scientific stacks.

The user explicitly requires:

- no single shared Python interpreter environment for all projects,
- Conda to remain part of the current reality,
- `uv` to be used in important ways,
- an installation order of precedence such as Conda before pip,
- common tooling such as `ruff`, `setuptools`, `pyside6`, and `django` to be available in
  project environments or packaging where needed.

## Decision

The ecosystem will use a multi-backend environment model.

### Core principles

1. Each project may target its own Python version and environment profile.
2. BhaashikKit must never assume a single interpreter environment across all projects.
3. Conda remains a first-class supported backend.
4. `uv` becomes the primary Python package workflow inside supported environments and for
   lightweight pure-Python scenarios.
5. Installation and resolution policy is backend-aware rather than globally uniform.

## Backend policy

### Conda

Conda remains the preferred backend when:

- the project already depends on Conda today,
- native/system/CUDA dependencies are significant,
- reproducible scientific stacks matter more than startup speed,
- desktop packaging or external tools need Conda-managed binaries.

### uv

`uv` is preferred when:

- the dependency graph is primarily Python,
- fast lock, sync, editable install, and workspace operations are needed,
- a project or adapter package is lightweight and pure Python,
- local developer workflows benefit from a unified Python packaging tool.

### pip

`pip` remains a supported installation mechanism inside an active environment but not the
top-level orchestration model.

## Order of precedence

The default installation precedence for a project profile is:

1. create or resolve the environment backend,
2. install interpreter and non-Python/native dependencies via the backend if applicable,
3. install or sync Python packages using `uv` where supported,
4. fall back to `pip` where `uv` is not viable,
5. install data packages through BhaashikKit data services,
6. run post-install verification.

In practical terms:

- Conda may own the environment,
- `uv` may own Python dependency synchronization inside that environment,
- `pip` remains the fallback path for exceptional cases.

## Tooling policy

The following tools are treated as ecosystem standards, but only where relevant:

- `ruff` for linting and formatting policy,
- `setuptools` or another declared build backend for package builds,
- `pyside6` for desktop UI projects,
- `django` for web-hosted projects and plugins,
- Jupyter support where notebooks are part of the project.

These tools should not be forced into every environment unless the project needs them.

## Environment profiles

Every project should define named profiles such as:

- `dev-conda`
- `dev-uv`
- `runtime-cli`
- `runtime-desktop`
- `runtime-django`
- `ci`

The registry should declare which profiles are supported per project.

## Consequences

- The ecosystem remains compatible with current Conda-heavy practice.
- `uv` can still provide consistency and speed for Python packaging operations.
- Projects with different Python versions remain isolated.
- More adapter work is needed to support mixed backend behavior cleanly.

## Rejected Alternatives

### Force all projects onto a single shared Conda environment

Rejected because interpreter versions and dependency stacks differ across projects.

### Replace Conda everywhere with uv immediately

Rejected because some projects likely depend on native/system packaging that still fits
Conda better.

### Use pip as the main orchestration model

Rejected because it is too low-level for the ecosystem management goals.
