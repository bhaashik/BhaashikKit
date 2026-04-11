# State And Status

BhaashikKit currently persists two operational state categories:

- environment snapshots
- install-run records

## Environment Snapshots

Environment snapshots record the observed state of a project/profile
environment after inspection.

Current path layout:

- `state/environments/<project-id>/<profile-id>.json`

Snapshots currently store:

- project and profile identity
- backend
- environment root path
- Python executable path
- current existence flag
- backend inspection details

Current commands:

```bash
bk inspect-env <project-id> <profile-id>
bk show-env-state <project-id> <profile-id>
```

## Install-Run Records

Install-run records capture the outcome of an executed `bk install` flow.

Current path layout:

- `state/install-runs/<project-id>/<run-id>.json`

Current fields include:

- run ID
- project and profile identity
- backend
- selected steps
- overall success
- before/after environment state flags
- per-step result summaries

Current commands:

```bash
bk list-install-runs <project-id>
bk show-install-run <project-id> <run-id>
```

## Unified Status View

The current operational summary command is:

```bash
bk status <project-id> --profile <profile-id>
```

It combines:

- live environment inspection
- last saved environment snapshot
- recent install-run history
- a compact health summary

Current health values include:

- `env-missing`
- `env-present-no-snapshot`
- `env-changed-since-snapshot`
- `last-install-failed`
- `ok`

## State Isolation

All stateful commands now support:

```bash
--state-root <path>
```

Use that when:

- testing
- running temporary experiments
- isolating one operator workflow from another
- avoiding collisions with the repository default `state/` tree

Example:

```bash
bk install align --profile dev-uv --execute --state-root /tmp/bk-state
bk status align --profile dev-uv --state-root /tmp/bk-state
```
