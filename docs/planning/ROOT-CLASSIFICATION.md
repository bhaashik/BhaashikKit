# Root Classification For BhaashikKit

## Purpose

This document captures the first concrete classification pass for the current
`BhaashikKit` repository root. The goal is to make the current supported path,
legacy compatibility material, and retained scratch context visually distinct.

This is intentionally conservative. It classifies what is already present now
without forcing the full repo-wide layout migration yet.

## Current Supported Roots

These are the roots that belong to the current supported ecosystem surface:

- `packages/`
  - canonical runtime code for `bhaashikkit-core` and `bhaashikkit-cli`
- `registries/`
  - project and data registry schemas plus current examples
- `profiles/`
  - active environment profile schemas and profile files
- `docs/`
  - current reference, architecture, planning, and status material
- `scripts/`
  - current helper utilities and verification scripts
- `artifacts/`
  - sample and support data used by the current repo
- `README.md`
- `CHANGELOG.md`
- `pyproject.toml`
- `Makefile`
- `LICENSE`
- `ruff.toml`

## Transitional Or Legacy Material

These paths are not removed, but they are better treated as transitional or
legacy-oriented material than as the current supported surface:

- `docs/audits/`
  - historical naming and decision audits
- compatibility aliases inside registries and adapter CLIs
  - these are current runtime bridges, but they are not the desired long-term
    primary path

The broader legacy code that belongs to other repos is already represented in
their own compatibility layers. In this repo, the main job is to classify and
document it rather than duplicate it.

## Scratch And Local-Only Material

These items are not part of the supported runtime:

- `scratch/`
  - retained notes and experiments that should not be committed in future
- `.codex`
  - local tooling metadata
- `.idea/`
  - IDE metadata
- `.pytest_cache/`
  - test cache
- `.venv/`
  - local virtual environment
- `state/`
  - local runtime state generated during development

The new `.gitignore` rules keep these out of future commits where appropriate.

## Current Directory Meaning

The current repo is a coordination repository, not a single product package.

That means the canonical supported code is intentionally split across:

- `packages/bhaashikkit-core/src`
- `packages/bhaashikkit-cli/src`
- package-level `tests/`

This is acceptable for the coordination layer, but the same principle still
applies:

- supported code should be under source roots
- tests should be under test roots
- transitional material should be visually separated
- scratch should not be mixed into current docs or code

## Immediate Follow-Up

The next cleanup steps in this repo are:

1. keep the current planning docs current and visible
2. begin moving any genuinely deprecated docs into a future `docs/legacy/`
   area if they stop being current guidance
3. keep `scratch/` strictly for retained notes and non-product material
4. use the same classification model as the template for the sibling repos

