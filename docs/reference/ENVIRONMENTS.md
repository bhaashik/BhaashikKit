# Environment Profiles

Environment profiles are versioned TOML files that describe how BhaashikKit
should create, sync, and verify a project environment.

## Why They Exist

They separate environment execution details from:

- project registry metadata
- project-local packaging files
- ad hoc shell notes

This gives BhaashikKit a stable orchestration layer while still allowing the
projects to keep their own packaging conventions.

## Current Layout

- schema:
  [profiles/schemas/environment-profile.schema.json](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/schemas/environment-profile.schema.json)
- project profiles:
  [profiles/projects](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects)

Current example profiles:

- [profiles/projects/ssf/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/ssf/dev-conda.toml)
- [profiles/projects/ssf/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/ssf/dev-uv.toml)
- [profiles/projects/align/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/align/dev-conda.toml)
- [profiles/projects/align/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/align/dev-uv.toml)
- [profiles/projects/lowres-data/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/lowres-data/dev-conda.toml)
- [profiles/projects/lowres-data/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/lowres-data/dev-uv.toml)
- [profiles/projects/lrl-trans/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/lrl-trans/dev-conda.toml)
- [profiles/projects/lrl-trans/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/lrl-trans/dev-uv.toml)
- [profiles/projects/morph/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/morph/dev-conda.toml)
- [profiles/projects/morph/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/morph/dev-uv.toml)
- [profiles/projects/kg/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/kg/dev-conda.toml)
- [profiles/projects/kg/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/kg/dev-uv.toml)
- [profiles/projects/py-client/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/py-client/dev-conda.toml)
- [profiles/projects/py-client/runtime-desktop.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/py-client/runtime-desktop.toml)
- [profiles/projects/syntactic-transfer/dev-conda.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/syntactic-transfer/dev-conda.toml)
- [profiles/projects/syntactic-transfer/dev-uv.toml](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/profiles/projects/syntactic-transfer/dev-uv.toml)

## Current Fields

An environment profile currently includes:

- `project_id`
- `profile_id`
- `backend`
- `python`
- `root_dir`
- `environment_name`
- `manager_file`
- `description`
- resolver metadata:
  - channels
  - conda packages
  - Python packages
  - editable packages
- command lists:
  - `create`
  - `sync`
  - `verify`
- variables

## Current Backends

Implemented:

- `conda`
- `uv`

Current behavior:

- backend adapters derive environment paths
- backend adapters inspect environment state using backend-specific filesystem
  signals
- actual execution still uses versioned command lists from the profile files

## Current Policy

- projects may use different Python versions
- projects do not have to share one interpreter
- Conda remains supported because that is the current baseline across the
  ecosystem
- `uv` is being introduced where it materially improves Python-first workflows

## Operator Guidance

Use `--state-root` when experimenting so environment snapshots and install
history do not mix with your main state tree.

Use:

```bash
bk show-env-profile <project-id> <profile-id>
bk inspect-env <project-id> <profile-id> --state-root /tmp/bk-state
bk status <project-id> --profile <profile-id> --state-root /tmp/bk-state
```
