# ADR-004: CLI, UI, Data, and Integration Model

## Status

Accepted

## Date

2026-04-10

## Context

The ecosystem needs:

- consistent CLI behavior across projects,
- a shared data manager similar to NLTK,
- a coherent visual system across desktop and web UIs,
- one desktop experience that can ideally ship as a portable executable,
- a Django-based host application for web integration,
- easy onboarding for future Bhaashik projects.

The user has also clarified that:

- project UIs should keep a consistent look and feel,
- `DjangoCoreExtensibleProject` is intended to be the core Django host,
- desktop GUI should preferably be one portable executable,
- projects remain distinct even when integrated into the same ecosystem.

## Decision

The platform will use one backend service layer with multiple interaction surfaces:

1. general CLI,
2. per-project adapter CLIs,
3. desktop UI,
4. Django/web integration,
5. Python API for in-process consumers.

All of these must consume the same core services instead of duplicating orchestration
logic.

## CLI model

### General CLI

The general CLI will expose cross-project operations such as:

- `bk list`
- `bk install`
- `bk update`
- `bk remove`
- `bk env`
- `bk data`
- `bk doctor`
- `bk run`

### Adapter CLIs

Per-project adapter CLIs may provide concise wrappers such as:

- `bk-ssf`
- `bk-align`
- `bk-morph`

These exist for convenience and to reduce friction for project-focused users.

### Native project CLIs

Projects retain their own native CLIs. BhaashikKit must not break that independence.

## UI model

### Desktop

The preferred desktop direction is one portable Bhaashik desktop executable that can:

- discover installed projects and adapters,
- manage environments and data packages,
- launch project-specific workflows,
- load shared configuration and user state,
- preserve a unified Bhaashik visual design system.

Project-specific desktop views should plug into this shell where practical.

### Web

The web-hosted integration point is `DjangoCoreExtensibleProject`.

BhaashikKit should provide a reusable Django app or service layer that can be plugged into
that host project. Other project web apps should align with the host project's design
system and extension model rather than inventing separate shells.

## Data model

Code packages and data packages are separate registries.

BhaashikKit owns the lifecycle of shared datasets, models, caches, and reusable artifacts.

Projects may still produce local working outputs, but reusable data should be normalized
into BhaashikKit-managed locations and metadata.

## Notebook model

Notebook support is part of the ecosystem, not an afterthought.

Projects that benefit from notebooks should follow a common structure:

- `notebooks/intro/`
- `notebooks/learning/`
- `notebooks/research/`
- `notebooks/dev/`

Selected notebooks can be published publicly on GitHub and Hugging Face when appropriate.

## Future project assimilation

A new Bhaashik project should be assimilated by:

1. assigning a canonical project ID,
2. defining package, CLI, and data naming,
3. adding project and data registry entries,
4. declaring supported environment profiles,
5. adding an adapter only if shared orchestration is useful,
6. aligning UI and notebook conventions where relevant.

## Consequences

- The ecosystem becomes easier to use for both end users and developers.
- The desktop and web layers remain consistent instead of drifting.
- New projects can join through a repeatable integration process.
- Initial work is higher because standards and registries must be designed before broad
  implementation.
