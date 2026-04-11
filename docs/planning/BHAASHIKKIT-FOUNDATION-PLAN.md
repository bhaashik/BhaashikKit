# BhaashikKit Foundation Plan

## Purpose

This document translates the initial BhaashikKit notes into an execution plan for the
shared Bhaashik ecosystem manager.

BhaashikKit is not the replacement for every Bhaashik project. It is the common layer for:

- project discovery and registration,
- shared installation and synchronization workflows,
- environment orchestration,
- data and artifact management,
- cross-project conventions,
- unified desktop and Django/web integration.

## Strategic Goals

The platform should optimize for extreme ease of use in both modes:

1. development, research, and experimentation,
2. normal use by users who mainly want a working tool.

The platform should also make it easy to assimilate later Bhaashik projects with minimal
special-case work.

## Non-Negotiable Principles

1. Projects remain distinct even when managed by the same ecosystem.
2. There is no single Python interpreter environment for the whole ecosystem.
3. Projects keep their own package internals, native CLIs, and domain logic.
4. BhaashikKit owns ecosystem concerns, not project-specific scientific behavior.
5. Code packages and data packages are managed separately.
6. The public developer experience should feel unified across projects.

## Canonical Decisions

The following decisions are fixed for the foundation phase:

1. BhaashikKit is a modular shared platform, not a mandatory monolith.
2. The full BhaashikKit stack is not bundled into every project by default.
3. A thin integration layer may be included by projects that want BhaashikKit-aware
   behavior.
4. The ecosystem moves toward unified `bhaashik.<domain>` Python namespaces and aligned CLI/data
   naming.
5. Conda remains supported and important.
6. `uv` is adopted as an important Python packaging and sync tool.
7. `pip` remains a fallback installation path inside active environments.
8. Desktop and web UIs must reuse the same backend services and design conventions.
9. The web-hosted integration point is `DjangoCoreExtensibleProject`.
10. Notebook structure is part of the platform standards.

## Reference Architecture

### Package layers

The target package layout should evolve toward:

- `bhaashikkit-core`
- `bhaashikkit-cli`
- `bhaashikkit-data`
- `bhaashikkit-desktop`
- `bhaashikkit-django`
- `bhaashikkit-project-<project-id>` adapter packages

### Core domain objects

The backend should define explicit domain models for:

- `Workspace`
- `Distribution`
- `ProjectSpec`
- `ProjectProfile`
- `DependencyEdge`
- `EnvProfile`
- `EnvInstance`
- `DataPackage`
- `DataCollection`
- `ArtifactSpec`
- `InstallPlan`
- `OperationResult`
- `PluginDescriptor`

### Core service modules

The backend should converge on service boundaries such as:

- `RegistryService`
- `WorkspaceService`
- `EnvironmentService`
- `InstallService`
- `SyncService`
- `DataManagerService`
- `ArtifactService`
- `CommandService`
- `PluginService`
- `NotebookIndexService`
- `ProcessRunner`

### Environment backends

The backend should support pluggable environment adapters:

- `CondaBackend`
- `UvBackend`
- `VenvBackend` later if needed

The backend adapter controls environment creation and inspection. Python package sync may
still use `uv` inside a Conda-managed environment where appropriate.

## Cross-Project Standards

### Python package namespace

All projects should move toward canonical public import namespaces under:

- `bhaashik.<domain>`
- `bhaashik.<domain>.<subdomain>`

Legacy imports should be retained temporarily through compatibility shims where necessary.

### Distribution and repository naming

Preferred conventions:

- repo names may keep established historical names while transition is ongoing,
- published package names should move toward `bhaashik-<domain>`,
- internal adapter packages should use `bhaashikkit-project-<project-id>`.

Repository naming policy:

- current GitHub repository names remain valid for now,
- code structure, import namespaces, packaging metadata, and PyPI naming should start
  moving to the canonical standard immediately,
- if safer migration isolation is needed, new repository copies may be created and used as
  the refactoring targets,
- repository names should remain descriptive and use Java-style capitalized words,
- whether every repository should retain the `Bhaashik` prefix is still an open decision.

### CLI naming

CLI naming should become consistent at three levels:

1. `bk` for general ecosystem operations
2. `bk-<project-id>` for BhaashikKit project adapters
3. project-native commands for direct standalone usage

Where existing commands are already in use, add aliases first and rename later.

### Class, function, and variable naming

Code style should follow:

- Java-style class names,
- constructor naming aligned with those classes,
- Pythonic variable names.

Function naming still needs a final ecosystem decision. Until then:

- prefer Pythonic function names in new code,
- avoid mixing radically different function naming styles within the same module,
- document exceptions where a project already exposes a stable public API using another
  convention.

### Data naming and layout

Shared data, models, and artifacts should use canonical layouts:

- `datasets/<data-package-id>/<version>/`
- `models/<data-package-id>/<version>/`
- `artifacts/<project-id>/<artifact-kind>/<version>/`
- `cache/downloads/`
- `state/`
- `logs/`

Every data package should declare:

- ID
- version
- checksum
- source URL or mirror list
- license/attribution
- unpack/install rule
- compatibility constraints
- owning or consuming project IDs

First-release scope for BhaashikKit data packages:

- datasets from all current target projects except `BhaashikPyClient` and
  `DjangoCoreExtensibleProject`
- models from all current target projects wherever applicable

### Config and state naming

Config/state should be separated clearly:

- package defaults in source control,
- environment profiles in versioned config,
- user overrides in user-space config,
- runtime state in managed state storage.

Recommended names:

- `defaults.toml`
- `profiles/<profile-id>.toml`
- `overrides.toml`
- `state.json`

### Notebook standards

Notebook structure should support different audiences:

- `notebooks/intro/`
- `notebooks/learning/`
- `notebooks/research/`
- `notebooks/dev/`

Publishing policy:

- beginner and intro notebooks should be suitable for public GitHub use,
- curated teaching/research notebooks may also be mirrored to Hugging Face,
- notebooks must declare required data and environment profile metadata.

## UI Strategy

### Design-system goals

All project UIs should share:

- a common design language,
- consistent navigation patterns where practical,
- consistent typography, color tokens, spacing, and iconography,
- common status, progress, and error presentation,
- common terminology for install, sync, data, models, and artifacts.

Project-specific workflows can differ, but the shell and system interactions should not
feel unrelated.

### Desktop strategy

Preferred long-term target:

- one portable Bhaashik desktop executable,
- plugin-driven project panels or modules,
- shared config and cache handling,
- ability to launch project-specific views and commands.

This does not mean every project must abandon its own desktop interface. It means the
shared manager should be able to host or launch them coherently.

### Web strategy

`DjangoCoreExtensibleProject` is the web host.

The web side should provide:

- a reusable BhaashikKit Django app,
- shared templates/components/services,
- hooks for project-specific apps,
- a consistent admin and operations interface,
- registry-driven project discovery.

## Environment and Tooling Strategy

### Why not one environment

Projects may require:

- different Python versions,
- incompatible dependencies,
- different native toolchains,
- different GPU or system-library assumptions.

Therefore, BhaashikKit must manage multiple named environment profiles rather than one
global environment.

### Default backend guidance

Use Conda when:

- the project already depends on Conda,
- the project needs native dependencies or complex scientific stacks,
- the team is already operating it that way.

Use `uv` when:

- syncing Python dependencies,
- managing lightweight adapters or pure-Python packages,
- building workspace-style developer flows,
- locking Python dependency state.

Use `pip` when:

- a backend-specific fallback is needed,
- an environment already exists and simple installation is enough.

### Tooling baseline

The ecosystem baseline should include, where relevant:

- `ruff`
- `setuptools` or another declared build backend
- `pyside6`
- `django`
- Jupyter support

These should be profile-driven rather than blindly installed into every project.

## Registry Strategy

Two registries are required from the beginning.

### Project registry

Each project entry should include:

- canonical project ID
- display name
- repository path and/or URL
- Python package/import names
- distribution name
- CLI commands
- supported Python versions
- supported environment profiles
- required and optional data packages
- UI capabilities
- notebook availability
- maturity/support level

### Data registry

Each data entry should include:

- data package ID
- display name
- version
- type: dataset, model, artifact, sample, notebook support data
- size
- checksum
- mirrors
- destination policy
- unpack rule
- license
- consumers

## Initial Project Assimilation Wave

The first wave should cover a representative set:

1. `BhaashikSSFPyAPI`
2. `BhaashikPyAlign`
3. `BhaashikMorphologician`
4. `BhaashikLowsResLangTrans`
5. `SyntheticWrdAlignedUDTB`
6. `BhaashikKG`
7. `BhaashikPyClient`

This set covers:

- API/library projects,
- alignment and morphology,
- translation and synthetic data generation,
- data-heavy workflows,
- GUI consumption.

## Milestones

### Milestone 0: Architecture freeze

Deliverables:

- ADR set for platform role, naming, environments, and integration model
- glossary of canonical project IDs
- first pass at package, CLI, and data naming conventions

Exit criteria:

- no unresolved ambiguity about whether BhaashikKit is mandatory, bundled, or standalone
- no unresolved ambiguity about single vs multiple environments

### Milestone 1: Skeleton backend

Deliverables:

- workspace package structure
- domain models
- registry schema definitions
- JSON/TOML state persistence
- process runner abstraction
- `CondaBackend` and `UvBackend` skeletons
- initial `bk` CLI

Exit criteria:

- one command can list registered projects
- one command can inspect environment profiles
- one command can validate registry files

### Milestone 2: Registry and naming normalization

Deliverables:

- canonical project registry entries for initial project wave
- data registry starter entries
- naming audit across target repositories
- migration mapping from legacy package/import/CLI names to canonical names

Exit criteria:

- every initial project has a canonical ID and naming map
- registry schema supports both current and target names during transition

### Milestone 3: Shared data manager

Deliverables:

- local data root policy
- downloader
- checksum verification
- unpack/install rules
- mirror support
- artifact metadata
- project-to-data dependency resolution

Exit criteria:

- at least one dataset and one model package can be installed reproducibly
- a project can declare and resolve its required data packages

### Milestone 4: Project adapters

Deliverables:

- adapter packages for 2 to 3 representative projects
- adapter CLI wrappers
- project-specific registry metadata
- compatibility tests for standalone and BhaashikKit-managed usage

Exit criteria:

- a project can be used directly through its native CLI
- the same project can also be installed and invoked through BhaashikKit

### Milestone 5: Desktop integration

Deliverables:

- desktop shell
- plugin loading for project modules
- environment/data install views
- logs/status/progress views
- portable packaging proof of concept

Exit criteria:

- one portable desktop build can discover registered projects and run basic operations

### Milestone 6: Django integration

Deliverables:

- reusable BhaashikKit Django app
- integration into `DjangoCoreExtensibleProject`
- shared admin/ops views
- project app extension hooks

Exit criteria:

- the Django host can list projects, data packages, and environment profiles through the
  shared backend

### Milestone 7: Notebook and teaching asset standardization

Deliverables:

- notebook directory convention
- metadata convention for required environments/data
- public publishing workflow for GitHub and Hugging Face

Exit criteria:

- at least one project has intro, learning, and dev notebook examples following the
  standard

## Workstreams

The implementation can proceed in parallel across these workstreams:

1. architecture and ADRs
2. core backend skeleton
3. registry schema design
4. naming and migration audit
5. shared data manager
6. adapter onboarding
7. desktop shell
8. Django integration
9. notebook/public-learning assets

## Immediate Next Actions

1. Replace the current placeholder `pyproject.toml` with a workspace-oriented root layout.
2. Create the `bhaashikkit-core` package skeleton and domain models.
3. Create `registries/projects/` and `registries/data/` with schema examples.
4. Produce a project ID and naming audit for the initial project wave.
5. Define environment profile files for at least one Conda-first project and one
   `uv`-friendly project.
6. Extend the implemented namespace migration from `BhaashikSSFPyAPI` and
   `BhaashikPyAlign` into the remaining initial-wave projects.
7. Document UI design tokens and host/plugin boundaries before broad UI implementation.

## Open Questions To Resolve Soon

These do not block the foundation documents, but they should be resolved early:

1. Should repository renaming happen later in place, or should new repository copies become
   the canonical migration targets from the start?
2. Should every repository retain the `Bhaashik` prefix, or should branding be decoupled
   from some repository names?
3. Should function naming be fully Pythonic, Java-style, or mixed by layer?
4. Which portable desktop packaging route is preferred for the long term?
5. Which projects need Django plugins in the first wave versus simple backend service
   access?
6. Which public notebooks should be published first for GitHub and Hugging Face?
