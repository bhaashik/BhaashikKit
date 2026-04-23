# PyClient UI And Host Convergence Plan

## Purpose

This plan defines the next consolidation phase for `BhaashikPyClient` and its
web-host companion, `DjangoCoreExtensibleProject`.

The goals are:

- keep PyClient aligned with the same current / legacy / scratch discipline
  used across the other refactored repos
- keep the desktop shell as the primary user-facing product for local use
- extend PyClient so it can surface other Bhaashik projects as desktop and web
  UI surfaces where that is reasonable
- keep Django host concerns generic-first, while still making the Bhaashik web
  apps usable through the host protocol
- keep names short, structural, and recognisable, with the family prefix shown
  once at the top level

This is a coordination plan. It does not rename the current runtime package on
its own. The current bridge-heavy state remains usable while the plan is
implemented.

## Current State Snapshot

PyClient already has the following delivered pieces:

- a PySide6 desktop shell
- an embedded React / TypeScript frontend
- a shared lowres-data inventory browser
- live integration-health panels
- a desktop bridge to the generic Django host
- a mountable Django plugin app for PyClient-specific web views
- a workflow for exporting frontend bridge JSON from the live Python layer
- a coordination-level adapter surface in BhaashikKit

The Django host already has:

- a generic plugin-host protocol
- env-driven plugin app registration
- env-driven URL mounting
- runnable bridge helpers for PyClient, Align, SSF, and Morph

That means the next step is not to invent a new host model. The next step is to
consolidate PyClient around a stable shell-and-bridge architecture and make the
UI surfaces for the other projects fit that architecture.

## Naming Direction

The family name should stay visible once at the top level.

Preferred direction:

- `bhaashik.pyclient`
- `bhaashik.align`
- `bhaashik.ssf`
- `bhaashik.morph`
- `bhaashik.lowres`
- `bhaashik.trans`
- `bhaashik.kg`

PyClient currently uses `bhaashik_py_client` as the canonical runtime package.
That is acceptable as a transition point, but the long-term structure should
avoid repeating the family prefix in multiple layers.

Rules:

- keep public names short where practical
- prefer structural separation over long repeated names
- keep the compatibility namespace until downstream consumers are migrated
- emit warnings on legacy import and legacy launch paths

## Target Shape For PyClient

The repo should converge toward a visible split like this:

```text
repo/
  src/
    bhaashik_py_client/
      core/
      desktop/
      web/
      integrations/
      bridge/
      legacy/
    frontend/
    scripts/
    resources/
    fonts/
  tests/
  docs/
    current/
    legacy/
  scratch/
  pyproject.toml
  README.md
  CHANGELOG.md
```

The exact package names can evolve, but the meaning should be stable:

- `core/` contains the reusable current runtime logic
- `desktop/` contains shell-specific UI and launch code
- `web/` contains React-facing or Django-facing UI contracts
- `integrations/` contains project-specific bridges and inventory views
- `bridge/` contains the current Django mountable app and export helpers
- `legacy/` contains compatibility shims and deprecated adapters

Keep the current `src/frontend/` tree as the web app root, but do not let it
become a generic dumping ground for unrelated code. If a piece is generic and
reusable, isolate it explicitly.

## PyClient Role Model

PyClient should be treated as:

1. the desktop shell for local use
2. the user-facing browser for project state, bridge data, and lightweight
   diagnostics
3. the packaging and distribution front end for desktop outputs
4. the UI wrapper that can launch or display other Bhaashik project surfaces

PyClient should not become:

- the owner of the underlying scientific algorithms
- a duplicate data/model downloader
- a replacement for the Django host
- a place where every project-specific detail is hardcoded into the shell

## Host And Bridge Model

The web side should keep using `DjangoCoreExtensibleProject` as the generic
host.

Current host rules:

- the host stays generic-first
- plugin apps and URLs are mounted through the env-driven protocol
- bridge helpers are kept runnable and reproducible
- host-specific naming stays generic where possible

PyClient rules:

- PyClient owns the desktop shell and the project-specific bridge app
- PyClient exports bridge JSON or structured payloads for its frontend panels
- PyClient can mount or display other project surfaces, but should not own the
  core logic of those projects

## Planned UI Expansion

The current lowres inventory and integration-status panels are the first
pattern. The next PyClient UI work should extend that pattern to the other
assimilated projects.

Planned UI surfaces, in order of likely usefulness:

1. `Align`
   - show alignment examples and readiness
   - show bridge status and sample payloads
   - link to the core alignment CLI workflows

2. `SSF`
   - show parsed tree previews and CoNLL-U views
   - show bridge status and sample conversions
   - link to the shared SSF API workflows

3. `Morph`
   - show monodix/runtime readiness
   - show offline Apertium-derived artifacts
   - link to desktop packaging and bridge workflows

4. `NLPLowResLangDataCollection`
   - continue to show inventory, readiness, and shared artifact state
   - keep the UI focused on discovery, not downloading from multiple places

5. `BhaashikLowsResLangTrans`
   - show data-root alignment, model readiness, and workflow status
   - keep large training and download steps outside the shell UI

6. `BilingualEmbeddings`
   - show shared artifact consumption and model/runtime readiness
   - keep heavy model work in its own repo

7. `BhaashikKG`
   - show backend service health and cross-project integration state
   - expose only high-level operational controls in PyClient

8. `SyntheticWrdAlignedUDTB`
   - show corpus and alignment previews if and when that repo is integrated

The principle is:

- PyClient may present a project
- PyClient may launch or inspect a project
- PyClient should not reimplement the project

## Planned Web Expansion

The web side should keep following the same structure as the desktop shell:

- current panels are the current supported web surface
- bridge payloads are explicit, versioned, and documented
- the Django bridge app remains mountable and small
- common web UI pieces should live in a reusable frontend layer where possible
- project-specific pages should remain in project-specific bridge modules

For the Django-hosted web app:

- keep the host generic-first
- keep plugin registration explicit
- keep plugin URLs explicit
- keep the bridge dashboard usable without requiring the desktop app
- keep help text and failure guidance visible in the page itself

The web host should not drift into a bespoke Bhaashik-only monolith.

## Documentation And Help

PyClient should provide help at three levels:

1. overall application help
2. mode or panel help
3. action or subcommand help

The same structure should exist for:

- desktop help menu
- web help/about pages
- CLI help text
- error messages and remediation hints

User-facing guidance should cover:

- what the panel or command does
- what data it expects
- what the next step is if something is missing
- where to find the project-native workflow if PyClient is only a wrapper

## Legacy And Scratch Policy

Legacy material that is still needed should move under an explicit legacy
structure and keep working.

Legacy should include:

- old import paths
- old launch helpers
- old bridge aliases
- old docs that are still useful but no longer canonical

Scratch should include:

- abandoned experiments
- temporary bridge exports
- local notes and retained context not meant for current use

Scratch should be ignored by git where appropriate and should not be treated as
current product surface.

## CLI Plan

PyClient should remain independently usable, but its CLI should also fit the
ecosystem model:

- a clear main CLI for project-local operations
- subcommands for desktop launch, bridge export, diagnostics, packaging, and
  readiness
- mode-specific help with examples
- clear errors when a sibling repo or optional tool is missing

The preferred CLI behavior is:

- do not fail on help output because an optional dependency is missing
- keep dry-run modes available
- keep execute modes explicit
- keep bridge export commands separate from packaging commands

## Phase Plan

### Phase 0 - Baseline And Freeze

- commit and push the current bridge-heavy state
- tag a pre-consolidation baseline
- inventory current desktop, web, bridge, docs, and legacy paths

### Phase 1 - Current / Legacy / Scratch Classification

- classify current package roots
- classify docs as current or legacy
- classify scripts and packaging helpers
- put stale material into scratch
- keep IDE files where the IDE expects them

### Phase 2 - Current Package And UI Layout

- keep the current runtime package as the canonical supported surface
- separate reusable core logic from shell/UI glue
- separate bridge code from desktop packaging code
- keep frontend assets and generated artifacts clearly distinct

### Phase 3 - Desktop UI Expansion

- add project panels one by one
- keep the lowres inventory browser as the pattern for shared-resource panels
- add project dashboards for Align, SSF, Morph, and the heavy consumer repos
- keep the shell discoverable for non-developer users

### Phase 4 - Django Host Convergence

- keep host protocol generic
- keep host helpers runnable
- align bridge manifests and URLs with the host contract
- add a small number of well-defined plugin views per project

### Phase 5 - Documentation And Help Overhaul

- keep current docs concise and current-first
- move deprecated guidance into legacy docs
- expand CLI and UI help text with examples
- keep error guidance actionable

### Phase 6 - Compatibility Cleanup

- keep legacy imports and aliases working
- add warnings to legacy paths
- remove old compatibility only after the new path has held stable long enough

## Success Criteria

The PyClient slice is in a safe usable state when:

- the desktop shell is usable without obscure setup steps
- the web bridge is usable through the generic Django host
- current docs describe only current behavior
- legacy paths are visible and warning-enabled
- scratch material is clearly non-product
- the CLI and UI both explain how to use the project
- other Bhaashik repos can surface themselves in PyClient without duplicating
  core logic

## Near-Term Next Work

The next implementation step should be to turn this plan into a repo-local
migration checklist in `BhaashikPyClient`, then execute the simplest UI
consolidation slice:

1. tighten current-vs-legacy docs
2. standardize help surfaces
3. add the next project dashboard panel using the existing bridge pattern
4. keep the Django host contract aligned while doing so

