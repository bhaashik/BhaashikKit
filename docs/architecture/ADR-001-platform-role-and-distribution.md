# ADR-001: Platform Role and Distribution Model

## Status

Accepted

## Date

2026-04-10

## Context

BhaashikKit is intended to coordinate a family of Bhaashik projects rather than replace
their individual packages, UIs, or CLIs. The existing notes already point toward a
workspace-style manager with a desktop frontend, a Django integration path, and a data
manager similar to NLTK.

The core uncertainty is whether BhaashikKit should:

1. be a full standalone ecosystem manager,
2. be bundled into every project, or
3. be split into a shared core plus optional integrations.

The ecosystem also already contains:

- per-project packaging and release flows,
- per-project CLIs,
- project-specific UI needs,
- both lightweight libraries and heavy data/model projects,
- a future unified desktop client and a unified Django host application.

## Decision

BhaashikKit will be the shared ecosystem management layer for the Bhaashik project family.

It will be implemented as a modular platform with:

1. a shared core package for registry, installation, environment orchestration, and data
   management,
2. a general CLI for cross-project operations,
3. optional thin per-project adapters or plugins,
4. optional UI frontends over the same backend services,
5. no requirement that a single-project user must install BhaashikKit.

The full BhaashikKit stack will not be bundled into every project by default.

Instead, projects may optionally depend on a thin integration layer if they want direct
access to BhaashikKit-managed services.

## Consequences

### Positive

- Single-project users can continue using the project directly through its own package and
  CLI.
- Multi-project users get a coherent ecosystem manager for installation, updates,
  dependency inspection, and shared data.
- The platform can support both desktop and Django/web modes without duplicating backend
  logic.
- Heavy dependencies from GUI or web layers do not leak into the minimal core.
- New projects can be assimilated by adding metadata and adapters rather than redesigning
  the whole platform.

### Negative

- The platform must maintain explicit boundaries between project-owned features and
  BhaashikKit-owned features.
- Adapter/plugin maintenance becomes an ongoing responsibility.
- Some commands will exist both in project-native CLIs and in BhaashikKit wrappers.

## Scope Boundary

BhaashikKit owns ecosystem-level concerns:

- project and data registries,
- environment profiles and orchestration,
- install/update/remove/sync flows,
- shared data, cache, and artifact locations,
- compatibility rules and provenance metadata,
- unified API surface for frontends and adapters.

Individual projects continue to own:

- domain-specific algorithms and scientific logic,
- their own package internals,
- their own standalone CLI semantics,
- their own project-specific UIs and workflows.

## Distribution Model

The platform should be released in layers:

1. `bhaashikkit-core`
2. `bhaashikkit-cli`
3. `bhaashikkit-data`
4. `bhaashikkit-desktop`
5. `bhaashikkit-django`
6. `bhaashikkit-project-<project-id>` adapters where justified

This allows minimal installs for developers and heavier installs only where needed.

## Rejected Alternatives

### Bundle the full platform into every project

Rejected because it duplicates overhead, couples unrelated release cycles, and forces
single-project users into an ecosystem install path.

### Make BhaashikKit mandatory for every project install

Rejected because projects already have their own packaging and CLI workflows, and some
users will only want one project.

### Build only a GUI manager

Rejected because the backend services, registries, environment rules, and data manager are
the real platform asset. GUIs should consume that backend, not define it.
