# Changelog

All notable changes to BhaashikKit are recorded here.

## Unreleased

### Added

- adapter CLI entrypoints for assimilated projects:
  - `bk-align`
  - `bk-django`
  - `bk-lowres-data`
  - `bk-morph`
  - `bk-py-client`
- `bk-django host-assets`, `runserver`, `check-host`, `plugin-readiness`, and
  `py-client-bridge-readiness` as the first Django-host assimilation surface,
  keeping the host generic-first while making the PyClient desktop handoff
  explicit
- Django host protocol support around `DCE_PLUGIN_APPS` and `DCE_PLUGIN_URLS`,
  plus PyClient-side bridge metadata under `Django/web-host-bridge.toml`
- a reproducible host-side `run-py-client-bridge.sh` helper and matching
  `bk-django run-py-client-bridge` / `bk-django check-py-client-bridge`
  commands for the first actual cross-repo Django plugin path
- `bk-lowres-data storage-assets`, `resolve-base-dir`, `download-all`,
  `download-nllb`, `verify-downloads`, `artifact-inventory`,
  `artifact-readiness`, and
  `consumer-alignment` as the first heavy-artifact-owner adapter surface
- home-directory default heavy-data policy in BhaashikKit for lowres-data,
  replacing any assumption that `/mnt/data` should be canonical
- `bk-align alignment-assets` to surface the sibling alignment repository's
  examples, notebooks, install/test docs, and representative `A3.final` outputs
- `bk-align sentence-demo` and `bk-align file-demo` as project-focused wrappers
  over the documented `bhaashik-align` sentence and file workflows
- `bk-align tokenize-demo`, `bk-align dir-demo`, and `bk-align refine-demo`
  as wrappers over the documented tokenization, directory, and refinement flows
- `bk-align workflow-readiness` as a dependency and integration preflight report
  for neural, statistical, Indic-tokenization, and SSF-backed workflows
- split `bk-align core-readiness`, `bk-align neural-readiness`, and
  `bk-align refinement-readiness` views with more accurate core-dependency
  detection around checkout-local imports
- Align registry UI metadata now marks the hosted Django bridge web surface
- `bk-django run-align-bridge`, `check-align-bridge`, and
  `align-bridge-readiness` for the mounted `BhaashikPyAlign` plugin flow
- SSF registry UI metadata now marks the hosted Django bridge web surface
- `bk-django run-ssf-bridge`, `check-ssf-bridge`, and
  `ssf-bridge-readiness` for the mounted `BhaashikSSFPyAPI` plugin flow
- Morph registry UI metadata now marks the hosted Django bridge web surface
- `bk-django run-morph-bridge`, `check-morph-bridge`, and
  `morph-bridge-readiness` for the mounted `BhaashikMorphologician` plugin flow
- `bk-morph monodix-assets` to surface the offline monodix inputs, parity
  reports, and sibling `ApertiumDataCreator` output references
- `bk-morph build-template-monodix` and `bk-morph validate-reference-dix`
  as project-focused native workflow helpers
- `bk-morph audit-hindi-notation` and `bk-morph compare-upstream-dix`
  as deeper Morph workflow helpers
- `bk-morph parity-workflow` and `bk-morph package-desktop-release`
  as higher-level Morph orchestration helpers
- `bk-morph runtime-smoke` as a runtime-facing analyze/generate workflow helper
- `bk-morph desktop-readiness` as a desktop launch and release preflight summary
- optional `--probe` execution on readiness commands for lightweight real checks
- workspace-aware sibling-project `PYTHONPATH` handling for PyClient launch and
  integration commands
- execute-mode regression coverage for `bk-py-client integration-diagnostics`
- more accurate release-readiness detection for Node/corepack and
  Python-module PyInstaller fallback paths
- concrete remediation command output in readiness reports
- `bk-py-client workspace-assets` to surface the desktop client's frontend,
  packaging, integration, and Django-adjacent repository assets
- `bk-py-client frontend-build` and `bk-py-client package-linux` as
  project-focused native workflow helpers
- `bk-py-client package-windows` and `bk-py-client integration-diagnostics`
  as deeper PyClient workflow helpers
- `bk-py-client launch-shell` and `bk-py-client release-workflow`
  as higher-level PyClient desktop orchestration helpers
- `bk-py-client desktop-readiness` as a launch and packaging preflight summary
- `bk-py-client launch-readiness` and `bk-py-client release-readiness`
  as split desktop preflight views with remediation hints
- `bk-py-client lowres-data-readiness` to connect the desktop/UI layer to the
  shared lowres-data ownership model
- `bk-py-client lowres-data-inventory` to browse the shared lowres artifact
  inventory through the PyClient integration service
- `bk-py-client export-lowres-inventory` to refresh the PyClient frontend
  bridge JSON from the live shared inventory
- `bk-py-client export-integration-status` to refresh the PyClient integration
  health bridge JSON from the live Python layer
- `bk-py-client sync-lowres-bridge` to regenerate lowres-data inventory and
  refresh the PyClient frontend bridge in one workflow
- `bk-py-client sync-frontend-bridges` to regenerate lowres-data inventory and
  refresh both current PyClient frontend bridge JSON files in one workflow
- `checklist` on project adapter CLIs to summarize assimilation completeness
- remediation hints on adapter `checklist` output when checks fail
- `bk adapter-audit` to summarize adapter assimilation status across the registry
- `bk bootstrap-project` to coordinate environment actions and project data
  materialization in one CLI flow
- environment profile coverage for the remaining initial-wave projects:
  - `morph`
  - `kg`
  - `py-client`
  - `syntactic-transfer`
- a regression test that requires registry-declared profiles to match the
  versioned profile files under `profiles/projects`
- layered user and developer documentation:
  - root README
  - quickstart
  - overview
  - documentation index
  - CLI, environment, dependency, registry, and state references
  - implementation status snapshot
- `bk status` unified operational summary
- `--state-root` override for stateful CLI commands so tests and automation can
  isolate persisted state cleanly
- first practical data-package install workflow:
  - `bk plan-data-install`
  - `bk install-data`
  - `bk plan-project-data`
  - `bk install-project-data`
  - local-file source execution with `zip` and `tar.gz` unpack support
  - remote `http` and `https` download execution support in the core data
    service
  - ordered fallback across multiple declared source URLs
  - strict checksum gating for remote-source execution
  - `bk validate-data-sources` audit command for placeholder URLs and checksum gaps
  - the example data registry now uses real in-repo hosted sample artifacts end to end
  - local fallback smoke scripts under scripts/ for environments without workflow push permission
  - Makefile entrypoints for the local registry validation and smoke checks

### Changed

- stateful CLI tests now use isolated temporary state roots instead of the
  shared repository `state/` directory

## v0.0.2 - 2026-04-11

### Added

- workspace foundation for `bhaashikkit-core` and `bhaashikkit-cli`
- project and data registries with schemas and example entries
- environment profile schemas and initial project profiles
- registry loading and schema-aware validation
- install plan generation
- command-driven `conda` and `uv` backends
- environment inspection, snapshot persistence, install-run persistence, and
  history inspection
- initial nested `bhaashik.<domain>` naming alignment across the initial
  project wave

### Notes

- tag created and pushed: `v0.0.2`

## v0.0.1 - 2026-04-11

### Added

- architecture ADRs
- foundation planning documents
- naming audit

### Notes

- tag created and pushed: `v0.0.1`
