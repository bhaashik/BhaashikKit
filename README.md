# BhaashikKit

BhaashikKit is the shared ecosystem manager for selected Bhaashik projects.
It is not a replacement for the individual project repositories, packages,
CLIs, or UIs. Its role is to coordinate them through:

- project and data registries
- environment profiles
- install planning and execution
- shared operational state
- a general CLI for cross-project workflows

Current implementation scope:

- workspace packages:
  - `bhaashikkit-core`
  - `bhaashikkit-cli`
- project registry entries for the initial project wave
- first-pass data registry entries for the initial wave
- Conda and `uv` environment profile support
- CLI commands for registry inspection, install planning, environment actions,
  persisted environment state, install-run history, and combined status views
- deployment coordination docs for editable installs, wheelhouse, devpi,
  GitHub Releases, and CI/CD release workflows
- deployment coordination commands under `bk deploy`, including
  `wheelhouse-build`
- adapter CLI entrypoints for selected assimilated projects:
  - `bk-align`
  - `bk-django`
  - `bk-lrldata`
  - `bk-morph`
  - `bk-py-client`
- adapter assimilation auditing through `bk adapter-audit`

This repository currently acts as the coordination layer for projects such as:

- `ssf`
- `align`
- `morph`
- `trans`
- `kg`
- `py-client`
- `syntactic-transfer`

Canonical Python import direction across the ecosystem is now nested under the
shared top-level namespace:

- `bhaashik.ssf`
- `bhaashik.align`
- `bhaashik.morph`
- `bhaashik.trans`
- `bhaashik.kg`
- `bhaashik.py_client`
- `bhaashik.synud`

## Read First

- Quick start: [docs/QUICKSTART.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/QUICKSTART.md)
- Overview: [docs/OVERVIEW.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/OVERVIEW.md)
- Documentation index: [docs/README.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/README.md)
- Deployment options: [docs/deployment/README.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/deployment/README.md)
- Current implementation status: [docs/status/IMPLEMENTATION-STATUS.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/docs/status/IMPLEMENTATION-STATUS.md)
- Changelog: [CHANGELOG.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/CHANGELOG.md)

## Workspace Layout

- `packages/bhaashikkit-core`
  core domain models, registries, services, and backend adapters
- `packages/bhaashikkit-cli`
  general `bk` CLI
- `registries/`
  project and data registry schemas plus example entries
- `profiles/`
  versioned environment profiles
- `docs/`
  architecture, planning, audits, reference docs, and status docs
- `state/`
  persisted environment snapshots and install-run history

## Current CLI Surface

The `bk` CLI currently supports:

- project inspection:
  - `list-projects`
  - `show-project`
- data inspection:
  - `list-data`
  - `show-data`
  - `plan-data-install`
  - `install-data`
  - `plan-project-data`
  - `install-project-data`
  - `bootstrap-project`
- environment profile inspection:
  - `list-env-profiles`
  - `show-env-profile`
- validation and planning:
  - `validate-registries`
  - `plan-install`
- environment actions:
  - `create-env`
  - `sync-env`
  - `verify-env`
  - `inspect-env`
- operational state and history:
  - `show-env-state`
  - `show-install-run`
  - `list-install-runs`
  - `status`
- install flow:
  - `install`
  - `bootstrap-project`
- deployment coordination:
  - `deploy`
  - `deploy wheelhouse-build`

Project adapter CLIs currently exposed:

- `bk-align`
- `bk-django`
- `bk-lrldata`
- `bk-morph`
- `bk-py-client`

For `bk-align`, BhaashikKit can now surface the sibling alignment repository's
key examples, notebooks, install/test docs, and sample `A3.final` outputs
through `bk-align alignment-assets`. It also now exposes project-focused dry-run
workflow helpers such as `bk-align sentence-demo` and `bk-align file-demo`,
which mirror the documented `bhaashik-align` sentence and file workflows from
the repository checkout. It now also exposes `bk-align tokenize-demo`,
`bk-align dir-demo`, `bk-align refine-demo`, and `bk-align workflow-readiness`
so the tokenization, directory alignment, SSF-backed refinement, and dependency
readiness paths are visible from BhaashikKit as well. It now also exposes split
`bk-align core-readiness`, `bk-align neural-readiness`, and
`bk-align refinement-readiness` views so missing core package dependencies are
distinguished from neural-model or SSF-bootstrap gaps. Its registry metadata
now also marks Align as having a hosted web surface, because
`BhaashikPyAlign` now carries a mountable Django bridge app.

For `bk-django`, BhaashikKit now treats `DjangoCoreExtensibleProject` as a
generic Django multi-app host first and a Bhaashik integration surface second.
It exposes `bk-django host-assets`, `bk-django runserver`, and
`bk-django check-host` for the real host checkout, plus
`bk-django plugin-readiness` to distinguish the current generic host baseline
from the still-incomplete plugin-host target shape. It also exposes
`bk-django py-client-bridge-readiness` so the web-host and desktop-handoff
relationship stays explicit: web-app integration should flow through the Django
host, while standalone desktop wrapping should continue to flow through
`BhaashikPyClient`. The current host-side protocol is now configuration-driven
through `DCE_PLUGIN_APPS` and `DCE_PLUGIN_URLS`, and the desktop-side handoff
 is declared in `BhaashikPyClient/Django/web-host-bridge.toml`. The host now
 also carries reproducible `run-py-client-bridge.sh` and
 `run-align-bridge.sh` helpers, and BhaashikKit can render the same flows
 through `bk-django run-py-client-bridge`, `bk-django check-py-client-bridge`,
 `bk-django run-align-bridge`, `bk-django check-align-bridge`,
 `bk-django run-ssf-bridge`, and `bk-django check-ssf-bridge`. It also now
 exposes `bk-django align-bridge-readiness` and
 `bk-django ssf-bridge-readiness`, and `bk-django morph-bridge-readiness`
 alongside the PyClient bridge readiness report.

For `bk-lrldata` (legacy alias: `bk-lowres-data`), BhaashikKit now treats
`NLPLowResLangDataCollection` as the first heavy-artifact owner adapter. It
exposes `bk-lrldata storage-assets`, `bk-lrldata resolve-base-dir`,
`bk-lrldata download-all`, `bk-lrldata download-nllb`,
`bk-lrldata verify-downloads`, `bk-lrldata artifact-inventory`,
`bk-lrldata artifact-readiness`, and `bk-lrldata consumer-alignment`.
The BhaashikKit-side policy is now explicit:
do not hardcode `/mnt/data`-style roots; use a user-provided base directory when
available, and otherwise default to `~/nlp_resources`, keeping datasets, models,
cache, and logs relative to that base. `NLPLowResLangDataCollection` is the
canonical owner of shared downloaded corpora/models, and sibling consumers such
as `BilingualEmbeddings`, `BhaashikLowsResLangTrans`, and `BhaashikPyClient`
should point at the same `BHAASHIK_LOWRES_DATA_ROOT` instead of creating
competing download roots.

For `bk-morph`, BhaashikKit now treats the sibling Java `ApertiumDataCreator`
primarily as an upstream offline artifact producer rather than as a fully
managed runtime. The adapter can surface the key monodix inputs and upstream
reference outputs through `bk-morph monodix-assets`, and it now exposes
project-focused execution helpers such as `bk-morph build-template-monodix`
and `bk-morph validate-reference-dix`. It now also exposes deeper native
workflow helpers such as `bk-morph audit-hindi-notation` and
`bk-morph compare-upstream-dix`, plus higher-level orchestration helpers such
as `bk-morph parity-workflow`, `bk-morph package-desktop-release`, and
`bk-morph runtime-smoke`. It now also exposes `bk-morph desktop-readiness` for
desktop launch and packaging preflight checks, with optional lightweight
`--probe` execution.

For `bk-py-client`, BhaashikKit can now surface the key desktop-client workspace
assets through `bk-py-client workspace-assets`, including frontend, packaging,
integration, and Django-adjacent repository structure. It also exposes
project-focused execution helpers such as `bk-py-client frontend-build` and
`bk-py-client package-linux`. It now also exposes deeper workflow helpers such
as `bk-py-client package-windows` and `bk-py-client integration-diagnostics`,
plus desktop-oriented orchestration helpers such as `bk-py-client launch-shell`
and `bk-py-client release-workflow`. It now also exposes
`bk-py-client desktop-readiness`, `bk-py-client launch-readiness`, and
`bk-py-client release-readiness` to summarize launch and packaging preflight
state from the current checkout with remediation hints and optional lightweight
`--probe` execution. The PyClient launch and diagnostics paths now also use a
workspace-aware `PYTHONPATH` so sibling `BhaashikSSFPyAPI` and `BhaashikPyAlign`
checkouts work directly from the shared repository layout. It now also exposes
`bk-py-client lowres-data-readiness` so the UI layer can report whether it is
aligned with the same shared `BHAASHIK_LOWRES_DATA_ROOT` used by the heavy
data/model consumer repos and whether the canonical lowres-data
`artifact_inventory.json` and the PyClient frontend bridge JSON are available
for UI-facing discovery. It now also
exposes `bk-py-client lowres-data-inventory` so the shared dataset/model
inventory can be browsed directly from the adapter layer, and
`bk-py-client export-lowres-inventory` and `bk-py-client export-integration-status`
so the frontend bridge JSON files can be refreshed from BhaashikKit. It also
now exposes `bk-py-client sync-lowres-bridge` for the lowres-specific refresh
path and `bk-py-client sync-frontend-bridges` to refresh the shared artifact
inventory plus both current frontend bridge files in one managed workflow.

Adapter and project-integration status can now be reviewed across the registry
through `bk adapter-audit`, while each adapter `checklist` command emits
remediation hints when any assimilation check fails.

## Current Environment Strategy

The environment model is deliberately multi-backend:

- Conda remains a supported primary path because the existing projects already
  use it.
- `uv` is now introduced as an important parallel path for Python-first
  workflows.
- BhaashikKit does not assume one shared interpreter across all projects.
  Different projects may use different Python versions and different profiles.

## Current State of the Project

This repository has moved past pure planning. It now has:

- versioned architecture decisions
- a working registry loader with schema-aware validation
- a working environment profile loader
- a working install-plan builder
- command-driven `conda` and `uv` backend adapters
- persisted environment snapshot support
- persisted install-run history support
- a combined status view

The desktop UI, Django integration, data download/extraction execution, richer
backend-native environment management, and higher-level packaging workflows are
still planned work rather than completed implementation.

The example data registry is now backed by real hosted sample artifacts in this
repository for end-to-end validation.

For local environments where workflow updates cannot be pushed or GitHub
workflow permissions are restricted, the same checks can be run through:

- [scripts/data_registry_smoke.sh](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/scripts/data_registry_smoke.sh)
- [scripts/verify_registry_artifacts.py](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/scripts/verify_registry_artifacts.py)
- [Makefile](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/Makefile)

Quick local entrypoints:

- `make verify-registry-artifacts`
- `make validate-data-sources`
- `make smoke-data-registry`
