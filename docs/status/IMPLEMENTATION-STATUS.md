# Implementation Status

Last updated: `2026-04-19`

## Summary

BhaashikKit is no longer only a planning repository. It now has a working core
for registry loading, environment profiles, install planning, command-driven
environment execution, persisted state, install-run history, and operational
status summaries.

## Implemented

### Foundation And Architecture

- architecture ADRs are written and versioned
- foundation plan is written
- initial naming audit is written
- canonical nested import direction is documented as `bhaashik.<domain>`

### Workspace And Packages

- workspace root defined in [pyproject.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/pyproject.toml)
- `bhaashikkit-core` package exists
- `bhaashikkit-cli` package exists
- adapter CLI wrappers now exist for:
  - `bk-align`
  - `bk-django`
  - `bk-lrldata`
  - `bk-morph`
  - `bk-py-client`
- `bk-django` now exposes generic Django-host asset discovery, dev-server and
  system-check workflow helpers, plugin-host readiness reporting, and explicit
  PyClient desktop-handoff readiness checks against the new host protocol and
  PyClient bridge-manifest files
- `bk-django` now also exposes a reproducible PyClient bridge launch/check flow
  so the first real cross-repo Django plugin path can be exercised without
  manual environment exports
- `bk-lrldata` now exposes storage-asset discovery, canonical base-dir
  resolution, wrapped download/verification commands, and artifact-policy
  readiness reporting for the heavy data/model acquisition project
- `bk-lrldata` now also exposes artifact-inventory generation so sibling
  consumer repos can inspect a canonical shared-root snapshot
- `bk-lrldata` now also exposes consumer-alignment reporting across the
  shared heavy-artifact consumer repos
- `bk-align` now exposes alignment asset discovery for examples, notebooks,
  install/test docs, and representative `A3.final` outputs
- `bk-align` now exposes project-focused dry-run workflow helpers for the
  documented sentence and file alignment flows
- `bk-align` now also exposes tokenize, directory-alignment, and refinement
  workflow helpers plus readiness reporting for neural, statistical, Indic, and
  SSF-backed alignment paths
- `bk-align` now also exposes split core, neural, and refinement readiness
  views so package-dependency failures are separated from neural or SSF gaps
- `bk-align` is now also modeled as exposing a hosted web surface through a
  mountable Django bridge in the sibling `BhaashikPyAlign` repo
- `bk-django` now also exposes runnable Align-bridge host commands and
  readiness reporting alongside the existing PyClient bridge workflow
- `ssf` is now also modeled as exposing a hosted web surface through a
  mountable Django bridge in the sibling `BhaashikSSFPyAPI` repo
- `bk-django` now also exposes runnable SSF-bridge host commands and
  readiness reporting alongside the existing PyClient and Align bridge flows
- `morph` is now also modeled as exposing a hosted web surface through a
  mountable Django bridge in the sibling `BhaashikMorphologician` repo
- `bk-django` now also exposes runnable Morph-bridge host commands and
  readiness reporting alongside the existing PyClient, Align, and SSF bridge flows
- `bk-morph` now exposes offline monodix asset and upstream Apertium output
  discovery for the Morph/Apertium workflow boundary
- `bk-morph` now exposes project-focused execution helpers for template monodix
  build and reference-dix validation
- `bk-morph` now exposes deeper native workflow helpers for Hindi-notation
  audit and upstream `.dix` comparison
- `bk-morph` now exposes higher-level workflow helpers for Bhojpuri parity
  runs and desktop release packaging
- `bk-morph` now exposes a runtime smoke workflow over analyze/generate
  monodix commands
- `bk-morph` now exposes desktop readiness reporting for launch and packaging
  preflight checks, including optional lightweight probes
- `bk-py-client` now exposes workspace asset discovery for frontend, packaging,
  integration, and Django-adjacent repository structure
- `bk-py-client` now exposes project-focused execution helpers for frontend
  build and Linux packaging
- `bk-py-client` now exposes deeper workflow helpers for Windows packaging and
  in-repo integration diagnostics
- `bk-py-client` now exposes desktop launch and target-aware release workflow
  orchestration helpers
- `bk-py-client` now exposes desktop readiness reporting for launch and release
  preflight checks
- `bk-py-client` now also exposes split launch-readiness and release-readiness
  views with remediation hints and optional lightweight probes
- `bk-py-client` now also exposes lowres-data-readiness so the desktop/UI layer
  can report alignment with the shared `BHAASHIK_LOWRES_DATA_ROOT` model and
  the presence of the frontend bridge JSON
- `bk-py-client` now also exposes lowres-data-inventory so the shared
  downloader-owned dataset/model inventory can be browsed from the adapter layer
- `bk-py-client` now also exposes export-lowres-inventory so the PyClient
  frontend bridge JSON can be refreshed from BhaashikKit
- `bk-py-client` now also exposes export-integration-status so the PyClient
  integration-health bridge JSON can be refreshed from BhaashikKit
- `bk-py-client` now also exposes sync-lowres-bridge so lowres-data inventory
  regeneration and PyClient frontend bridge refresh can run as one workflow
- `bk-py-client` now also exposes sync-frontend-bridges so both current
  frontend bridge JSON files can be refreshed in one managed workflow
- `bk deploy` now exposes deployment coordination tracks for editable
  installs, wheelhouse, devpi, GitHub Releases, and CI/CD release workflows,
  with a real `bk deploy wheelhouse-build` path for workspace wheel builds
- `bk-py-client` launch and integration commands now use a workspace-aware
  sibling-project import path for local checkout execution
- `bk-py-client integration-diagnostics --execute` now has regression coverage
  against the shared workspace layout
- readiness checks now distinguish PATH tools from Python-module packaging
  availability and Node/corepack frontend bootstrapping paths
- readiness reports now emit concrete remediation commands derived from the
  sibling-project packaging docs
- adapter CLIs now expose project assimilation checklist summaries
- adapter checklists now emit remediation hints when checks fail
- `bk adapter-audit` now summarizes assimilation status across all projects
  that declare adapter CLIs

### Registries

- project registry schema exists
- data registry schema exists
- example project entries exist for the initial project wave
- first-pass data package entries exist for the initial wave
- schema-aware loading is implemented

### Environment Profiles

- profile schema exists
- initial Conda and `uv` profiles exist
- profile loading and validation are implemented

### Install And Execution

- install plans are generated from project plus profile metadata
- dry-run install flow exists
- execute install flow exists
- dry-run and execute data-package install flow exists for local-file sources
- step filtering exists:
  - `--verify-only`
  - `--skip-create`
  - `--skip-sync`
  - `--skip-verify`
- backend adapters exist for:
  - `conda`
  - `uv`

### State And Status

- environment inspection exists
- environment snapshots are persisted
- install-run records are persisted
- install-run history can be listed and inspected
- unified status summary exists
- state isolation via `--state-root` exists

### Data Packages

- data-package install planning exists
- local-file materialization exists
- remote `http` and `https` download execution exists
- `zip` and `tar.gz` unpack execution exists
- install manifests are written for materialized data packages
- project-level required and optional data-package orchestration exists
- strict checksum gating for remote-source execution exists
- registry/source auditing for placeholder URLs and checksum gaps exists

### Ecosystem Naming Migration

The following sibling projects have already received compatibility-first
canonical namespace work:

- `BhaashikKG`
- `BhaashikPyAlign`
- `BhaashikMorphologician`
- `BhaashikLowsResLangTrans`
- `BhaashikSSFPyAPI`
- `BhaashikPyClient`
- `SyntheticWrdAlignedUDTB`

## Partially Implemented

- environment backends are backend-aware for inspection, but execution is still
  command-driven from profile files
- data packages can be materialized from local and remote sources, but richer
  checksum policy and lifecycle management are not yet implemented as full CLI
  operations
- status is operationally useful, but not yet a full diagnostic or remediation
  layer

## Not Implemented Yet

- desktop GUI
- portable single-executable desktop distribution
- full data artifact management
- richer backend-native environment introspection and mutation
- project onboarding automation for new Bhaashik projects
- notebook publishing and synchronization workflows

## Next Consolidation Target

The current bridge-heavy PyClient and host stack is the next main stabilization
target. The detailed plan is documented in:

- [docs/planning/PYCLIENT-UI-AND-HOST-CONVERGENCE-PLAN.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/planning/PYCLIENT-UI-AND-HOST-CONVERGENCE-PLAN.md)

That plan keeps the desktop shell, the embedded web frontend, and the generic
Django host aligned while the remaining project dashboards are added one by
one.

## Current Initial-Wave Coverage

Projects currently present in the project registry:

- `align`
- `kg`
- `lrl-trans`
- `morph`
- `py-client`
- `ssf`
- `syntactic-transfer`

Environment profiles currently present across the initial wave:

- `align/dev-conda`
- `align/dev-uv`
- `kg/dev-conda`
- `kg/dev-uv`
- `lowres-data/dev-conda`
- `lowres-data/dev-uv`
- `lrl-trans/dev-conda`
- `lrl-trans/dev-uv`
- `morph/dev-conda`
- `morph/dev-uv`
- `py-client/dev-conda`
- `py-client/runtime-desktop`
- `ssf/dev-conda`
- `ssf/dev-uv`
- `syntactic-transfer/dev-conda`
- `syntactic-transfer/dev-uv`

## Immediate Next Work

The next sensible steps after the current state are:

- execute the consolidation and safe-usable-state plan in
  [docs/planning/CONSOLIDATION-AND-SAFE-STATE-PLAN.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/planning/CONSOLIDATION-AND-SAFE-STATE-PLAN.md)
- work through the repo inventory and naming map in
  [docs/planning/REPO-INVENTORY.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/planning/REPO-INVENTORY.md)
- normalize current-vs-legacy repo structure across the active ecosystem
- move remaining compatibility material into explicit legacy layers
- tighten CLI, GUI, and web help so the supported workflow is self-guiding
- continue improving status reporting and registry/profile validation once the
  structural split is in place
