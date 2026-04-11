# Dependencies

This document summarizes the current dependency picture of BhaashikKit itself.

## Workspace Root

Current root metadata is in [pyproject.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/pyproject.toml).

The root defines:

- workspace members:
  - `packages/bhaashikkit-core`
  - `packages/bhaashikkit-cli`
- development tools:
  - `build`
  - `pytest`
  - `ruff`

## `bhaashikkit-core`

Package metadata:

- [packages/bhaashikkit-core/pyproject.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/packages/bhaashikkit-core/pyproject.toml)

Current direct dependencies:

- `jsonschema`
- `platformdirs`
- `pydantic`
- `typing-extensions`

Purpose:

- schema-aware registry loading
- typed domain and registry models
- core services and backend adapters

## `bhaashikkit-cli`

Package metadata:

- [packages/bhaashikkit-cli/pyproject.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/packages/bhaashikkit-cli/pyproject.toml)

Current direct dependencies:

- `bhaashikkit-core`
- `rich`
- `typer`

Purpose:

- general cross-project CLI

## Tooling Direction

Current agreed direction across the broader ecosystem:

- `ruff`
- `setuptools`
- `PySide6`
- `django`

Important clarification:

- those are not all runtime dependencies of BhaashikKit itself today
- they are ecosystem-level tooling and framework expectations across projects
- GUI and Django dependencies should remain out of the core package unless and
  until those layers are actually added here

## Environment-Level Dependencies

Project environment dependencies are not centralized only in package metadata.
They are also expressed through versioned environment profiles in:

- [profiles/README.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/README.md)
- [docs/reference/ENVIRONMENTS.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/reference/ENVIRONMENTS.md)

That split is intentional. Package metadata describes BhaashikKit packages.
Environment profiles describe how BhaashikKit should operate project
environments.
