# Overview

## What BhaashikKit Is

BhaashikKit is the ecosystem coordination layer for selected Bhaashik projects.
It is modeled more like TeXLive for TeX packages and NLTK's data-management
layer than like a single merged application repository.

Its job is to provide one place for:

- project metadata
- data metadata
- environment profile metadata
- install planning and execution
- shared operational state
- cross-project inspection through one CLI

## What BhaashikKit Is Not

BhaashikKit is not meant to erase project boundaries.

Each project still keeps its own:

- repository
- package
- CLI
- UI
- Python version and environment profile, if needed

That separation is deliberate. Some projects are light Python libraries. Others
have heavier data, UI, or model requirements. BhaashikKit coordinates them
without forcing one runtime or one interpreter on all of them.

## Current Architectural Shape

The implementation currently has two workspace packages:

- `bhaashikkit-core`
  domain models, registry models, services, and environment backends
- `bhaashikkit-cli`
  the general `bk` CLI over the core

Supporting directories:

- `registries/`
  project and data schemas plus example entries
- `profiles/`
  environment profile schemas and project profile files
- `docs/`
  architecture, plans, audits, status, and reference material
- `state/`
  environment snapshots and install-run history

## Current Naming Direction

The canonical top-level namespace is `bhaashik`.

Canonical package direction:

- `bhaashik.ssf`
- `bhaashik.align`
- `bhaashik.morph`
- `bhaashik.trans`
- `bhaashik.kg`
- `bhaashik.py_client`
- `bhaashik.synud`

Legacy distribution names, import names, and native commands are preserved in
registry alias metadata so the transition can remain compatibility-first.

The current consolidation plan tightens this further:

- the family name should appear once at the top level
- short stems are preferred when they stay recognisable
- structure should be used before repetition
- legacy names should move into explicit compatibility layers

## Current Environment Direction

The current projects already use Conda heavily, so Conda remains a supported
first-class path. At the same time, `uv` is now part of the foundation because
it is useful for Python-first workflows and future packaging simplification.

Current policy:

- no single shared Python interpreter across all projects
- multiple per-project profiles are expected
- Conda and `uv` are both valid backend choices

## Current Delivered Operational Model

The current CLI can already:

- inspect projects, data packages, and environment profiles
- validate registries
- build install plans
- dry-run and execute create, sync, and verify steps
- inspect live environment state
- persist environment snapshots
- persist install-run history
- summarize current project status
- coordinate deployment tracks for editable installs, wheelhouse, devpi,
  GitHub Releases, and CI/CD release workflows

That means the repository is already beyond pure design documents. It has a
working coordination core, even though several major user-facing layers still
remain to be built.
