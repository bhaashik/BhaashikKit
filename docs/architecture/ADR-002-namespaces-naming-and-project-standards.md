# ADR-002: Unified Namespaces, Naming, and Cross-Project Standards

## Status

Accepted

## Date

2026-04-10

## Context

The Bhaashik projects already show partial convergence in naming, but it is not yet
systematic. A unified developer-facing namespace and consistent naming conventions are
important because:

- the main audience includes developers and beginners,
- multiple repositories are meant to feel like one ecosystem,
- BhaashikKit needs predictable integration points,
- data, config, and CLI discovery should be automatable.

The user explicitly wants consistent names for:

- Python packages and APIs,
- data directories and files,
- configuration files,
- CLIs,
- UI look and feel.

## Decision

The ecosystem will adopt a strict naming standard that distinguishes between:

1. the public Bhaashik namespace,
2. the project identifier,
3. the distribution/package name,
4. the CLI command name,
5. data package identifiers,
6. config and runtime file conventions.

## Standards

### Python import namespace

Public Python packages should converge toward:

- `bhaashik.<domain>`
- `bhaashik.<domain>.<subdomain>` where needed

Examples:

- `bhaashik.ssf`
- `bhaashik.align`
- `bhaashik.morph`
- `bhaashik.trans`
- `bhaashik.kg`

The top-level `bhaashik` package should be the common root everywhere across the ecosystem.
Nested package naming should remain explicit and descriptive, similar to Java-style package
hierarchies, while still using valid Python package/module structure.

New code should use the unified namespace directly.

Existing code should be refactored gradually and may keep compatibility shims during the
transition.

This refactor should begin immediately for code structure, package metadata, and future
PyPI publishing targets even if repository names remain unchanged for now.

Where a flat compatibility name is still needed, joined stems are preferred over mixed
separator variants. For example, use `pyalign` rather than `py-align` or `py_align` in
new alias names.

### Distribution/package names

Published distribution names should follow one of:

- `bhaashik-<domain>`
- `bhaashik-<domain>-<subdomain>`

Internal meta-packages should use:

- `bhaashikkit-*`

### Repository names

Existing GitHub repository names may remain as they are during the transition.

If a safer migration path is needed, new repository copies may be created and used as the
canonical refactoring targets while the original repositories remain available as backup.

Repository names should remain descriptive and use Java-style capitalized words. They may
be shortened moderately where clarity is preserved.

Whether every repository should retain the `Bhaashik` prefix remains an open branding and
ecosystem decision.

### Project identifiers

Each project must have a canonical machine-readable ID, for example:

- `ssf`
- `align`
- `morph`
- `lrl-trans`
- `kg`
- `syntactic-transfer`

This ID is used in registries, adapter packages, and cross-project references.

### CLI names

Each project keeps its own native CLI, but names should converge on:

- general ecosystem CLI: `bk`
- project adapters via BhaashikKit: `bk-<project-id>`
- native project CLIs should preferably use `bhaashik-<project-id>` or an already
  established equivalent

Consistency matters more than forcing immediate renames. Introduce aliases where needed.

### Class, constructor, function, and variable names

The ecosystem should use:

- Java-style class names
- constructor naming aligned with class naming conventions
- Pythonic variable names

Function naming is not fully fixed yet. Until that decision is made, new code should
prefer Pythonic function names unless a project already has a strong established
convention that would make local consistency worse.

### Data naming

Shared data managed by BhaashikKit must use normalized IDs and a predictable layout.

Naming rules:

- lowercase ASCII
- hyphen-separated identifiers for package IDs
- versioned directories
- explicit splits or roles in filenames
- no ambiguous ad hoc folder names such as `new`, `final2`, or `misc`

Recommended layout:

- `datasets/<data-package-id>/<version>/`
- `models/<data-package-id>/<version>/`
- `artifacts/<project-id>/<artifact-kind>/<version>/`
- `samples/<project-id>/<version>/`

### Config naming

Config files should distinguish between:

- package defaults,
- environment profiles,
- user overrides,
- runtime state.

Recommended naming:

- `defaults.toml`
- `profiles/<profile-id>.toml`
- `overrides.toml`
- `state.json`

Project-local config names should move toward:

- `<project-id>.toml`
- `<project-id>.yaml`

and avoid highly project-specific arbitrary names unless justified.

### Notebook naming

Notebooks should be organized for progressive use:

- `notebooks/intro/`
- `notebooks/learning/`
- `notebooks/research/`
- `notebooks/dev/`

Notebook filenames should start with ordered prefixes:

- `01-getting-started.ipynb`
- `02-basic-workflow.ipynb`

## Consequences

- Cross-project imports, examples, and docs become easier to teach and automate.
- Registry-driven discovery becomes practical.
- Refactoring effort will be required across repositories.
- Backward-compatibility aliases will be necessary for some time.

## Migration Policy

Migration should happen in phases:

1. define canonical names,
2. add aliases and deprecation warnings,
3. update docs and examples,
4. refactor internal imports,
5. remove legacy names only after downstream consumers are updated.
