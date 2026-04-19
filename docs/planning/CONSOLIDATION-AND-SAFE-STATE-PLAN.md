# Consolidation And Safe-Usable-State Plan

## Purpose

This document defines the next stabilization phase for the Bhaashik ecosystem.
The goal is not more feature assimilation. The goal is to turn the current
multi-repo state into a clearly organized, safely usable, and consistently
navigable family of projects.

The current ecosystem already has substantial working surface area:

- ecosystem coordination in `BhaashikKit`
- shared runtime hosting in `DjangoCoreExtensibleProject`
- hosted web surfaces in `BhaashikPyClient`, `BhaashikPyAlign`,
  `BhaashikSSFPyAPI`, and `BhaashikMorphologician`
- heavy-artifact ownership in `NLPLowResLangDataCollection`
- heavy consumers in `BilingualEmbeddings` and `BhaashikLowsResLangTrans`

That means the next work is consolidation, not more discovery.

## Stabilization Goals

The refactor should make the ecosystem feel simple from the outside while
preserving the current compatibility bridges on the inside.

The target state is:

- one canonical family namespace
- one canonical directory meaning per repo
- one clear current path per feature
- legacy material segregated and warned
- scratch material separated and ignored
- concise names with structure instead of repetition
- strong help text for CLI, GUI, and web entrypoints

## Naming Policy

### Top-level family name

The family name `bhaashik` appears once at the top level.

Below that, avoid repeating `bhaashik` unless there is a strong technical or
packaging reason.

Preferred shape:

- `bhaashik.align`
- `bhaashik.ssf`
- `bhaashik.morph`
- `bhaashik.trans`
- `bhaashik.kg`
- `bhaashik.pyclient`
- `bhaashik.djangohost`

The specific short stem may vary if clarity benefits from a slightly longer
name, but the family root should not be repeated repeatedly in every package
layer.

### Short names

Prefer short package and module stems where they remain recognisable:

- `align`
- `ssf`
- `morph`
- `trans`
- `kg`
- `pyclient`
- `lowres`
- `synud`
- `djangohost`

Practical rules:

- aim for 5 to 9 characters where sensible
- do not sacrifice readability just to shorten a name
- use structure and dotted namespaces before adding more words
- keep public import names Pythonic
- keep display names human readable in docs and UI

### Consistency rules

The same naming logic should apply across:

- Python packages
- adapter packages
- CLI entrypoints
- registry IDs
- environment profile IDs
- data package IDs
- folder names

Where the current ecosystem already has stable compatibility names, keep them as
aliases during the transition, but only one canonical name should remain in the
current path.

## Target Directory Shape

Every actively maintained repo should converge toward a shape like this:

```text
repo/
  src/
    <canonical runtime packages>
    legacy/
      <compatibility shims and deprecated entry paths>
  tests/
  docs/
    current/
    legacy/
  config/
    current/
    legacy/
  packaging/
    current/
    legacy/
  scripts/
    current/
    legacy/
  scratch/
  pyproject.toml
  README.md
  CHANGELOG.md
```

The important distinction is not the exact folder names. It is the meaning:

- `src/` contains only directly supported runtime code
- `src/legacy/` contains compatibility code that still works
- `tests/` contains current and legacy behavior checks
- `docs/current/` contains current guidance only
- `docs/legacy/` contains deprecated or transitional guidance
- `scratch/` contains retained context that is not part of the supported product

## Legacy Policy

Legacy code is allowed during the refactor, but it must be obvious.

Rules:

- legacy paths remain functional during the transition
- legacy imports and CLI aliases emit warnings
- legacy docs are visibly separated from current docs
- legacy config examples are not mixed into current root files
- legacy support is temporary, not an equal peer of the current path

Warning policy:

- Python imports should warn on use
- CLI compatibility commands should print a deprecation notice
- GUI and web surfaces should indicate that a path is legacy where practical
- docs should state that a page or file is transitional

## Scratch Policy

The repo root may include a `scratch/` tree for:

- notes
- experiments
- generated context
- temporary migration artifacts
- files useful for backup or review but not for supported use

Rules:

- `scratch/` is not part of the supported runtime
- `scratch/` is excluded from future commits through `.gitignore`
- `scratch/` should not be imported by supported code
- `scratch/` should be clearly separated from current and legacy paths

## CLI Policy

Each project should have:

- independently usable native CLI commands
- one main CLI where practical
- modes or grouped subcommands
- structured help at the overall, mode, and subcommand levels
- examples in help output

Preferred CLI shape:

```text
tool [global-options] <mode> <subcommand> [options]
```

CLI rules:

- top-level help shows the main modes
- mode help shows subcommands and examples
- subcommand help shows direct examples and common failure guidance
- error messages should suggest the next useful command when possible
- adapter CLIs should remain thin wrappers over shared orchestration logic

## GUI And Web Help Policy

Desktop and web frontends should provide help at the same structural levels as
the CLIs.

Minimum expectations:

- application-level help/about/usage entrypoint
- mode or panel-specific help
- subcommand-like help for actions and workflows
- contextual hints for errors and required inputs
- hover or context-menu help where it improves discoverability

The product should work for:

- developers
- researchers
- technically trained users
- non-developer users
- users on Windows or other desktop environments who need explicit guidance

## Repo Role Strategy

The consolidation phase should treat each repo as having a primary role.

### Coordination and policy

- `BhaashikKit`

### Web host and plugin host

- `DjangoCoreExtensibleProject`

### UI and desktop integration

- `BhaashikPyClient`

### Data and artifact ownership

- `NLPLowResLangDataCollection`

### Alignment, SSF, morphology, translation, embeddings, KG

- `BhaashikPyAlign`
- `BhaashikSSFPyAPI`
- `BhaashikMorphologician`
- `BhaashikLowsResLangTrans`
- `BilingualEmbeddings`
- `BhaashikKG`

These roles are not exclusive forever, but they are the right starting point for
separation of concerns.

## Consolidation Phases

### Phase 0: Baseline And Freeze

Purpose:
- preserve the current working state before structural moves

Actions:

- commit and push current state in each active repo
- create a baseline tag for each repo
- record current supported commands and package entrypoints
- inventory known compatibility shims and scratch material

Exit criteria:

- every active repo has a tagged baseline
- no ambiguity remains about the current runnable state

### Phase 1: Current-Vs-Legacy Split

Purpose:
- make the product surface visually clean before deeper moves

Actions:

- classify files as current, legacy, or scratch
- move transitional code into `src/legacy/` where feasible
- move deprecated docs/config/scripts into matching `legacy/` trees
- keep legacy paths working
- emit warnings when legacy paths are used

Exit criteria:

- current paths are easy to spot
- legacy paths are clearly separated
- scratch material no longer looks first-class

### Phase 2: Canonical Naming Normalization

Purpose:
- make the namespace and package story consistent across all repos

Actions:

- normalize canonical Python package names toward `bhaashik.<domain>`
- shorten stems where practical without losing clarity
- align registry IDs, adapter IDs, CLI IDs, and docs
- keep aliases for compatibility during transition

Exit criteria:

- every major project has a canonical short name
- legacy names are retained only as compatibility aliases

### Phase 3: Layout Normalization

Purpose:
- give every repo the same mental model

Actions:

- put supported code in `src/`
- put tests in `tests/`
- move current docs/config/package helpers into canonical current directories
- quarantine transitional and deprecated material
- add `.gitignore` rules for scratch material

Exit criteria:

- supported code and tests are easy to find in every repo
- root clutter is reduced to canonical project files

### Phase 4: CLI And Help Consolidation

Purpose:
- make tools self-explanatory

Actions:

- organize CLIs into stable modes and subcommands
- write overall, mode-specific, and subcommand-specific help
- add worked examples
- ensure errors point to the next useful command

Exit criteria:

- a user can discover each major workflow from `--help`
- adapter CLIs and native CLIs follow the same help structure

### Phase 5: GUI And Web Help Consolidation

Purpose:
- make the user experience self-guiding

Actions:

- add help/about/usage surfaces to desktop apps and web apps
- add contextual hints and remediation
- standardize terminology across projects

Exit criteria:

- the main user workflows are discoverable without source code
- error states are explainable in place

### Phase 6: Cross-Repo Dependency Cleanup

Purpose:
- stop accidental duplication and make shared concerns reusable

Actions:

- move shared concerns into the right owning repo
- make consumers depend on shared contracts rather than ad hoc copies
- reduce repeated artifact downloads and repeated configuration

Exit criteria:

- ownership boundaries are explicit
- repeated code/data/config is minimized

### Phase 7: Stable Period And Legacy Removal

Purpose:
- remove the compatibility burden only after the new shape has proven stable

Actions:

- run thorough automated testing
- perform human validation
- keep the new layout stable for a review period
- remove selected legacy material only after it is clearly safe

Exit criteria:

- the stable layout is proven
- legacy removal is safe and deliberate

## Recommended Execution Order

Use this order for the consolidation wave:

1. `BhaashikKit`
2. `DjangoCoreExtensibleProject`
3. `BhaashikPyClient`
4. `BhaashikSSFPyAPI`
5. `BhaashikPyAlign`
6. `BhaashikMorphologician`
7. `NLPLowResLangDataCollection`
8. `BilingualEmbeddings`
9. `BhaashikLowsResLangTrans`
10. `BhaashikKG`

The first six are the best starting point because they already define the
ecosystem’s coordination, host, bridge, and compatibility patterns.

## Migration Checklist Per Repo

For each repo, the refactor should ask:

- what is current and supported?
- what is legacy but still needed?
- what is scratch and should not be committed in future?
- what should live under `src/`?
- what should live under `src/legacy/`?
- what should live under `docs/current/`?
- what should live under `docs/legacy/`?
- what should live under `config/current/`?
- what should be represented only as a compatibility alias?

## Success Criteria

The consolidation phase is successful when:

- the family namespace is visibly singular
- supported paths are obvious
- legacy paths still work but are clearly marked
- scratch material is separated
- CLIs are self-helping
- GUI and web surfaces are self-helping
- current docs describe only the current supported behavior
- the ecosystem is easier to navigate, not harder

