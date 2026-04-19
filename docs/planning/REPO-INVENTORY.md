# Repo Inventory And Naming Map

## Purpose

This document is the working inventory for the consolidation phase. It maps the
active Bhaashik repos to their current role, their proposed short canonical
stem, and the main separation work each repo needs next.

This is an inventory document, not a rename commit. It records the direction so
we can refactor safely and consistently.

## Naming Rule In This Phase

The `bhaashik` family name should appear once at the top level. Below that, use
short stems where they remain recognisable.

Preferred stems are short, Pythonic, and structure-friendly:

- `kit`
- `align`
- `ssf`
- `morph`
- `lowres`
- `trans`
- `kg`
- `pyclient`
- `djangohost`
- `synud`

Where a short stem is not yet safe to use everywhere, keep the legacy name as a
compatibility alias and document the canonical direction.

## First-Wave Active Repos

The first-wave set is the group we have already been assimilating and bridging
with BhaashikKit:

- `BhaashikKit`
- `DjangoCoreExtensibleProject`
- `BhaashikPyClient`
- `BhaashikPyAlign`
- `BhaashikSSFPyAPI`
- `BhaashikMorphologician`
- `NLPLowResLangDataCollection`
- `BilingualEmbeddings`
- `BhaashikLowsResLangTrans`
- `BhaashikKG`

## Working Map

| Repo | Primary role | Proposed short stem | Current supported surface | Legacy compatibility to keep | Consolidation priority |
| --- | --- | --- | --- | --- | --- |
| `BhaashikKit` | ecosystem coordinator and policy layer | `kit` | `bk`, registries, profiles, adapters, audits | adapter aliases, historical docs | define and enforce the consolidation rules |
| `DjangoCoreExtensibleProject` | generic web host and plugin host | `djangohost` | Django host, plugin protocol, bridge runners | root-level monolith layout until split is complete | make host app/plugin structure current-first |
| `BhaashikPyClient` | desktop and web UI integration layer | `pyclient` | desktop shell, frontend, Django bridge, shared bridge JSON | older bridge helper names and legacy launch paths | normalize UI/help surfaces and package layout |
| `BhaashikPyAlign` | alignment library and hosted bridge | `align` | core alignment API, Django bridge, examples, tests | legacy top-level import shim | split current API from compatibility wrappers |
| `BhaashikSSFPyAPI` | SSF/tree-structure API and hosted bridge | `ssf` | canonical `bhaashik.ssf` package, Django bridge, tests | `bhaashik_ssf` compatibility namespace | finish current-vs-legacy package split |
| `BhaashikMorphologician` | morphology and FST workflow layer | `morph` | canonical `bhaashik.morph` package, monodix runtime, Django bridge | legacy monodix/runtime aliases | isolate supported runtime from compatibility layers |
| `NLPLowResLangDataCollection` | shared data/model acquisition owner | `lowres` | downloads, inventory generation, base-dir resolver | older hardcoded path guidance and historical docs | standardize current artifact root and remove path drift |
| `BilingualEmbeddings` | embedding/model heavy consumer | `embed` | training and model workflows, shared artifact consumption | legacy path assumptions and old download locations | make it a clean consumer of the shared artifact root |
| `BhaashikLowsResLangTrans` | translation heavy consumer | `trans` | training/inference/eval workflows, shared artifact consumption | legacy path assumptions and duplicate downloads | make it a clean consumer of the shared artifact root |
| `BhaashikKG` | all-encompassing backend / agentic integration | `kg` | backend orchestration and cross-project integration | legacy backend assumptions if any remain | keep it as a consumer of stable contracts, not internals |

## Current Directory Separation Guidance

### Current roots that should stay visible

These are current, supported roots in the coordination repo:

- `packages/`
- `docs/`
- `profiles/`
- `registries/`
- `scripts/`
- `state/`
- `artifacts/`

### Current roots that already behave like compatibility or generated material

These should eventually be pushed into explicit legacy or scratch areas:

- ad hoc local notes
- platform starter drafts
- generated backups
- temporary migration artifacts
- local environment caches

### Scratch direction

The scratch tree should exist as a local retained-context area only. It should
be ignored for future commits and not treated as part of the supported runtime.

## Per-Repo Consolidation Notes

### BhaashikKit

- keep `bk` as the main ecosystem CLI
- keep adapter CLIs thin
- keep registry/profile/status artifacts current-first
- keep the planning material, but separate current and legacy documents more
  visibly

### DjangoCoreExtensibleProject

- make the plugin-host contract the current path
- move any aspirational old layout references into legacy docs
- keep bridge helpers current and runnable
- avoid mixing generic-host docs with host-plugin docs in the same root page

### BhaashikPyClient

- keep the current desktop and web bridge surfaces as the canonical UI path
- move historical bridge notes and old helper aliases into legacy areas
- keep the help and diagnostics flows strong enough for non-developer users

### BhaashikPyAlign, BhaashikSSFPyAPI, BhaashikMorphologician

- keep the canonical `bhaashik.<domain>` packages current
- keep top-level compatibility namespaces only as legacy shims
- separate runtime/package code from bridge and demo code if they are still
  mixed

### NLPLowResLangDataCollection

- keep the base-dir resolver and inventory generation current
- remove path drift
- ensure consumers use the same shared root
- move old `/mnt/data/...` guidance to legacy docs only

### BilingualEmbeddings and BhaashikLowsResLangTrans

- make them explicit consumers of the shared lowres artifact root
- stop ad hoc downloads into repo-local paths
- keep derived artifacts local only when they are genuinely project-specific

### BhaashikKG

- keep it above the lower-level shared contracts
- avoid direct dependency on internal paths from the other repos

## Immediate Next Steps

1. classify current files in each repo as current, legacy, or scratch
2. move compatibility code into explicit legacy trees where possible
3. separate current docs from legacy docs
4. add scratch handling rules and `.gitignore` entries where needed
5. tighten CLI and help structure after the path split is visible

