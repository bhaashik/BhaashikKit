# CLI Reference

The general CLI entrypoint is `bk`.

Adapter entrypoints currently exposed:

- `bk-align`
- `bk-django`
- `bk-lowres-data`
- `bk-morph`
- `bk-py-client`

## Basic Inspection

```bash
bk version
bk adapter-audit
bk validate-registries
bk validate-data-sources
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

## Adapter CLIs

Adapter CLIs pin the project ID and reuse the same shared orchestration logic.

```bash
bk-align show
bk-align doctor
bk-align alignment-assets
bk-align sentence-demo
bk-align file-demo --src-file data/corpus.eng.tok --tgt-file data/corpus.fra.tok
bk-align tokenize-demo --tokenizer indicnlp
bk-align dir-demo --src-dir data/eng --tgt-dir data/fra --output-root output
bk-align refine-demo --alignment-file output/hindi_bhojpuri.A3.final
bk-align workflow-readiness
bk-align workflow-readiness --probe
bk-align core-readiness
bk-align neural-readiness
bk-align refinement-readiness --probe
bk-align checklist
bk-django show
bk-django doctor
bk-django host-assets
bk-django runserver --port 8000
bk-django check-host
bk-django run-py-client-bridge --port 8000
bk-django check-py-client-bridge
bk-django run-align-bridge --port 8000
bk-django check-align-bridge
bk-django align-bridge-readiness
bk-django run-ssf-bridge --port 8000
bk-django check-ssf-bridge
bk-django ssf-bridge-readiness
bk-django run-morph-bridge --port 8000
bk-django check-morph-bridge
bk-django morph-bridge-readiness
bk-django plugin-readiness
bk-django plugin-readiness --probe
bk-django py-client-bridge-readiness
bk-django checklist
bk-django show-profile runtime-django
bk-django install --profile dev-conda
bk-lowres-data show
bk-lowres-data storage-assets
bk-lowres-data resolve-base-dir
bk-lowres-data download-all
bk-lowres-data download-nllb --models nllb-200-1.3B
bk-lowres-data verify-downloads
bk-lowres-data artifact-inventory
bk-lowres-data artifact-readiness
bk-lowres-data consumer-alignment
bk-lowres-data checklist
bk-morph show
bk-morph doctor
bk-morph monodix-assets
bk-morph build-template-monodix
bk-morph validate-reference-dix
bk-morph audit-hindi-notation
bk-morph compare-upstream-dix /tmp/built.dix --upstream-name bhojpuri-monodix.dix
bk-morph parity-workflow --output output/test-bhojpuri.dix --lt-comp
bk-morph package-desktop-release
bk-morph runtime-smoke --pyfoma
bk-morph desktop-readiness
bk-morph desktop-readiness --probe
bk-morph checklist
bk-morph show-profile dev-uv
bk-morph install --profile dev-uv
bk-py-client workspace-assets
bk-py-client frontend-build
bk-py-client package-linux
bk-py-client package-windows
bk-py-client integration-diagnostics
bk-py-client launch-shell
bk-py-client release-workflow --target windows
bk-py-client desktop-readiness
bk-py-client launch-readiness
bk-py-client release-readiness
bk-py-client lowres-data-readiness
bk-py-client lowres-data-inventory --kind model --present-only
bk-py-client export-lowres-inventory
bk-py-client export-integration-status
bk-py-client sync-lowres-bridge
bk-py-client sync-frontend-bridges
bk-py-client release-readiness --probe
bk-py-client checklist
bk-py-client status --profile runtime-desktop
bk-py-client create-env --profile dev-conda
```

`bk-align alignment-assets` surfaces the key sibling-repository examples,
notebooks, install/test docs, and representative `A3.final` outputs for the
alignment project. `bk-align sentence-demo` and `bk-align file-demo` render or
execute the documented `bhaashik-align` sentence and file workflows directly
from the repository checkout.

`bk-align tokenize-demo`, `bk-align dir-demo`, and `bk-align refine-demo`
extend that adapter surface to the tokenization, nested-directory alignment, and
SSF-backed refinement flows. `bk-align workflow-readiness` reports whether the
current checkout looks ready for core, neural, statistical, Indic-tokenization,
and refinement workflows, with optional lightweight `--probe` imports for the
CLI and SSF integration path.

`bk-align core-readiness`, `bk-align neural-readiness`, and
`bk-align refinement-readiness` narrow that report to the most actionable slices
and distinguish missing core package imports such as `sortedcontainers` from
neural extras or SSF integration gaps. The project metadata now also treats
Align as exposing a hosted web surface through its Django bridge.

`bk-django host-assets` surfaces the current generic Django-host checkout shape:
`manage.py`, `DjangoCoreMainWebSite`, the `main` app, templates/static roots,
environment manifests, and the environment-management helper script. It also
surfaces the mismatch between the current root-level Django checkout and the
backend/frontend/apps split described in some repo docs, because BhaashikKit
should model the active host shape rather than the aspirational one.

`bk-django runserver` and `bk-django check-host` render or execute the generic
Django dev-server and system-check paths with the repo-root `PYTHONPATH` and
`DJANGO_SETTINGS_MODULE` bootstrap set explicitly.

`bk-django plugin-readiness` reports whether the host is ready in two separate
senses: as a generic Django host today, and as a true plugin-style multi-app
host in the future. That keeps the generic reusable pieces separate from the
still-pending app/plugin refactor. `bk-django py-client-bridge-readiness`
reports the current handoff contract to `BhaashikPyClient`, where web-app
integration should target the Django host while desktop packaging and wrapping
continue to flow through PyClient. The current host-side protocol is driven by
`DCE_PLUGIN_APPS` and `DCE_PLUGIN_URLS`, while the desktop-side handoff is
declared in `BhaashikPyClient/Django/web-host-bridge.toml`.

`bk-django run-py-client-bridge` and `bk-django check-py-client-bridge` turn
that protocol into a reproducible cross-repo dev path by injecting the PyClient
bridge plugin app, the matching plugin URL mount, and the sibling
`../BhaashikPyClient/src` import path automatically.

`bk-django run-align-bridge` and `bk-django check-align-bridge` do the same for
the mounted `BhaashikPyAlign` plugin surface, while
`bk-django align-bridge-readiness` validates the declared bridge files, sample
assets, and hosted dashboard.

`bk-django run-ssf-bridge` and `bk-django check-ssf-bridge` mirror the mounted
`BhaashikSSFPyAPI` plugin flow, while `bk-django ssf-bridge-readiness`
validates the declared bridge files, sample SSF assets, and hosted dashboard.

`bk-django run-morph-bridge` and `bk-django check-morph-bridge` mirror the
mounted `BhaashikMorphologician` plugin flow, while
`bk-django morph-bridge-readiness` validates the declared bridge files, sample
runtime assets, and hosted dashboard.

`bk-lowres-data storage-assets` surfaces the config, runtime helper, and
download/verification scripts that currently define heavy artifact acquisition.
`bk-lowres-data resolve-base-dir` renders the canonical BhaashikKit heavy-data
layout for one base directory, and `bk-lowres-data download-all`,
`bk-lowres-data download-nllb`, `bk-lowres-data verify-downloads`, and
`bk-lowres-data artifact-inventory` wrap the native lowres-data scripts with
explicit `BASE_DIR`, `HF_DATASETS_CACHE`, `HF_HOME`, and
`TRANSFORMERS_CACHE` environment values. BhaashikKit now treats
`~/nlp_resources` as the default base directory unless the user overrides it,
and `bk-lowres-data artifact-readiness` reports whether that convention is
aligned with the sibling repository state. `bk-lowres-data consumer-alignment`
audits whether the current sibling consumer projects are declared against the
same shared lowres-data ownership model.

`bk-morph monodix-assets` is the current BhaashikKit-facing bridge for the
offline Apertium pipeline. It surfaces:

- the verified Hindi reference monodix
- the current Python build template
- parity/comparison reports
- upstream `.dix` outputs from the sibling `ApertiumDataCreator` checkout when present

`bk-morph build-template-monodix` and `bk-morph validate-reference-dix` render
the main native Morph CLI workflows by default and execute them only when
`--execute` is passed.

`bk-morph audit-hindi-notation` wraps the notation-audit workflow, and
`bk-morph compare-upstream-dix` wraps semantic `.dix` comparison against a
chosen sibling `ApertiumDataCreator/output/*.dix` reference file.

`bk-morph parity-workflow` renders or executes the default three-step Bhojpuri
parity path:

- build the configured monodix
- validate the built `.dix`
- compare it against a chosen sibling upstream Apertium output

`bk-morph package-desktop-release` renders or executes the documented desktop
bundle plus release-packaging flow from the Morph repository.

`bk-morph runtime-smoke` renders or executes a small monodix runtime workflow
that runs both `analyze-monodix` and `generate-monodix` against the selected
dictionary, with optional `--pyfoma`.

`bk-morph desktop-readiness` reports whether the current checkout has the UI
entrypoint, linguistic assets, packaging metadata, and local tools expected for
desktop launch and release work. It also prints remediation hints when key
pieces are missing. With `--probe`, it also runs a lightweight UI import and
desktop-build dry-run from the checkout. Morph release readiness now keys off
Python-side `PyInstaller` availability because the project invokes it through
Python rather than a shell wrapper. Readiness reports now also emit concrete
next commands derived from the sibling-project packaging docs.

`bk-py-client workspace-assets` surfaces the desktop-client repository assets
that matter to BhaashikKit-driven operations:

- frontend workspace and lockfile
- packaging scripts
- release packaging documentation
- integration-matrix documentation
- annotation override inventory
- Django-side repository presence

`bk-py-client frontend-build` and `bk-py-client package-linux` render the main
frontend and packaging workflows by default and execute them only when
`--execute` is passed.

`bk-py-client package-windows` renders the Windows packaging script, and
`bk-py-client integration-diagnostics` renders or executes the in-repo
integration health diagnostics using a workspace-aware `PYTHONPATH` that also
includes sibling `BhaashikSSFPyAPI` and `BhaashikPyAlign` checkouts when present.
This execute path is now exercised by the BhaashikKit test suite against the
shared sibling-repository workspace layout.

`bk-py-client launch-shell` renders or executes the documented desktop-shell
launch path, and `bk-py-client release-workflow` renders or executes the
frontend-build-plus-packaging flow for either `linux` or `windows`.

`bk-py-client desktop-readiness` reports whether the current checkout has the
basic repository assets, sibling repos, and local tools expected for desktop
launch and packaging work.

`bk-py-client launch-readiness` narrows that report to desktop runtime launch
checks, while `bk-py-client release-readiness` narrows it to frontend and
packaging prerequisites. Both emit remediation hints when important pieces are
missing. With `--probe`, they also run lightweight checkout-local probes for
integration bootstrap or frontend workspace visibility. PyClient release
readiness now distinguishes `node`, `corepack`, `pnpm`, `pyside6-deploy`, and
Python-module `PyInstaller` availability so the fallback packaging paths are
reported more accurately, and it now emits concrete next commands such as
`corepack prepare pnpm@10.7.0 --activate` when those gaps are detected.

`bk-py-client lowres-data-readiness` reports whether the UI-facing repo is
aligned with the same shared `BHAASHIK_LOWRES_DATA_ROOT` policy used by
`NLPLowResLangDataCollection`, `BhaashikLowsResLangTrans`, and
`BilingualEmbeddings`, and whether the canonical lowres-data
`artifact_inventory.json` and PyClient's frontend bridge JSON are available for
shared-resource discovery. Its remediation commands now prefer the one-step
`bk-py-client sync-lowres-bridge` workflow.

`bk-py-client lowres-data-inventory` renders or executes the PyClient-side
inventory browser, which reads the canonical `artifact_inventory.json` and can
filter by resource kind or currently present items.

`bk-py-client export-lowres-inventory` renders or executes the PyClient bridge
exporter so `src/frontend/public/lowres-data-inventory.json` can be refreshed
from the live shared downloader root before frontend dev or packaging flows.

`bk-py-client export-integration-status` renders or executes the PyClient
integration-health bridge exporter so `src/frontend/public/integration-status.json`
can be refreshed from the live Python integration layer.

`bk-py-client sync-lowres-bridge` composes the two managed steps in order:
regenerate the canonical shared `artifact_inventory.json` from
`NLPLowResLangDataCollection`, then refresh PyClient's frontend bridge JSON from
that updated inventory.

`bk-py-client sync-frontend-bridges` is the broader successor workflow: it
regenerates the canonical shared `artifact_inventory.json`, then refreshes both
current PyClient frontend bridge JSON files (`lowres-data-inventory.json` and
`integration-status.json`) from the live Python layer.

`checklist` on each adapter reports a compact assimilation status view over
repository presence, adapter declaration, native commands, profile alignment,
README presence, and desktop-UI declaration. When checks fail, it also prints
remediation hints.

## Adapter Audit

```bash
bk adapter-audit
bk adapter-audit --fail-on-issues
```

This audits every project that declares an adapter command in the registry and
summarizes which projects are fully assimilated versus which still need work.

## Data Packages

```bash
bk list-data
bk list-data --details
bk show-data <package-id>
bk plan-data-install <package-id>
bk install-data <package-id>
bk plan-project-data <project-id>
bk install-project-data <project-id>
bk bootstrap-project <project-id> --profile <profile-id>
```

Examples:

```bash
bk show-data ssf-sample-corpus
bk show-data lrl-trans-base-model
bk plan-data-install ssf-sample-corpus
bk plan-project-data ssf --include-optional
bk bootstrap-project align --profile dev-uv
```

`install-data` supports:

- dry-run by default
- `--execute`
- `--strict-checksum`
- `--data-root <path>`
- `--cache-root <path>`
- `--data-dir <path>`

Current execution support:

- local file sources
- remote `http` and `https` sources
- ordered fallback across multiple declared source URLs
- archive unpack for `zip`
- archive unpack for `tar.gz`

Current limitation:

- registry example URLs are still placeholders, so successful remote execution
  depends on replacing those example sources with real downloadable artifacts
- use `--strict-checksum` when you want remote-source execution to require a
  resolved checksum instead of allowing placeholder example values

Project-level data orchestration supports:

- required package selection by default
- optional package inclusion with `--include-optional`
- dry-run by default
- execution with `--execute`
- strict remote checksum policy with `--strict-checksum`

Registry/source auditing supports:

- `bk validate-data-sources`
- `--fail-on-issues` for CI or release gating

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
bk bootstrap-project <project-id> --profile <profile-id>
```

Useful flags:

- `--execute`
- `--include-optional-data` on `bootstrap-project`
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
bk bootstrap-project ssf --profile dev-conda --include-optional-data --execute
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
- data-package download and unpack are available, but still remain intentionally
  simple compared to a full artifact manager
- status summaries are operational summaries, not yet full health diagnostics
tracks the runnable PyClient and Align bridge helpers plus sibling repo
presence. `bk-django run-align-bridge` and `bk-django check-align-bridge`
mirror the host-side BhaashikPyAlign plugin flow, while
`bk-django align-bridge-readiness` validates the declared bridge files, sample
assets, and hosted dashboard surface.
