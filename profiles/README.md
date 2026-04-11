# Environment Profiles

This directory holds reusable BhaashikKit environment profile files.

Purpose:

- capture backend-specific environment intent outside project registries
- keep concrete create/sync/verify commands versioned
- provide a bridge between current project-local environment files and future
  BhaashikKit-managed environment orchestration

Layout:

- `schemas/`
  JSON Schema for environment profile files
- `projects/<project-id>/<profile-id>.toml`
  project-specific profile definitions

Current scope:

- `ssf/dev-conda.toml`
  Conda-first development profile derived from the current `BhaashikSSFPyAPI`
  environment file
- `align/dev-uv.toml`
  `uv`-friendly development profile for `BhaashikPyAlign`, preserving the
  existing project packaging while moving the preferred workflow toward `uv`
