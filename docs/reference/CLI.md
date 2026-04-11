# CLI Reference

The general CLI entrypoint is `bk`.

## Basic Inspection

```bash
bk version
bk validate-registries
```

## Projects

```bash
bk list-projects
bk list-projects --details
bk show-project <project-id>
```

Examples:

```bash
bk show-project align
bk show-project syntactic-transfer
```

## Data Packages

```bash
bk list-data
bk list-data --details
bk show-data <package-id>
bk plan-data-install <package-id>
bk install-data <package-id>
```

Examples:

```bash
bk show-data ssf-sample-corpus
bk show-data lrl-trans-base-model
bk plan-data-install ssf-sample-corpus
```

`install-data` supports:

- dry-run by default
- `--execute` for local-file sources
- `--data-root <path>`
- `--cache-root <path>`
- `--data-dir <path>`

Current execution support:

- local file sources
- archive unpack for `zip`
- archive unpack for `tar.gz`

Current non-support:

- remote download from `http` or `https`

## Environment Profiles

```bash
bk list-env-profiles
bk list-env-profiles --details
bk show-env-profile <project-id> <profile-id>
```

Examples:

```bash
bk show-env-profile ssf dev-conda
bk show-env-profile align dev-uv
```

## Install Planning

```bash
bk plan-install <project-id> <profile-id>
```

Examples:

```bash
bk plan-install align dev-uv
bk plan-install ssf dev-conda
```

## Environment Actions

These commands render or execute the versioned profile commands.

```bash
bk create-env <project-id> <profile-id>
bk sync-env <project-id> <profile-id>
bk verify-env <project-id> <profile-id>
```

Add `--execute` to run them instead of only printing the commands.

## Install Flow

```bash
bk install <project-id> --profile <profile-id>
```

Useful flags:

- `--execute`
- `--verify-only`
- `--skip-create`
- `--skip-sync`
- `--skip-verify`
- `--state-root <path>`
- `--profiles-dir <path>`
- `--projects-dir <path>`

Examples:

```bash
bk install align --profile dev-uv
bk install align --profile dev-uv --execute --state-root /tmp/bk-state
bk install ssf --profile dev-conda --skip-create --skip-verify
```

## Environment State

```bash
bk inspect-env <project-id> <profile-id>
bk show-env-state <project-id> <profile-id>
bk status <project-id> --profile <profile-id>
```

Useful flags:

- `--persist/--no-persist` on `inspect-env`
- `--compare-live/--no-compare-live` on `show-env-state`
- `--state-root <path>` on all stateful commands

Examples:

```bash
bk inspect-env align dev-uv --state-root /tmp/bk-state
bk show-env-state align dev-uv --state-root /tmp/bk-state
bk status align --profile dev-uv --state-root /tmp/bk-state
```

## Install-Run History

```bash
bk list-install-runs <project-id>
bk show-install-run <project-id> <run-id>
```

Useful flags:

- `--limit <n>`
- `--failed-only`
- `--state-root <path>`

## Current Limitations

Current CLI behavior is intentionally conservative:

- create, sync, and verify are still driven by versioned profile command lists
- data packages are described in registries but not yet downloaded or unpacked
  by the CLI
- status summaries are operational summaries, not yet full health diagnostics
