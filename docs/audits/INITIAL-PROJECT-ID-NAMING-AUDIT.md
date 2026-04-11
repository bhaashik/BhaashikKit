# Initial Project ID and Naming Audit

## Purpose

This audit records the current naming state of the initial BhaashikKit project wave and
maps each project to a canonical BhaashikKit project ID, package name, import path, and
CLI direction.

The goal is not to rename everything immediately. The goal is to establish:

1. what is already aligned,
2. what needs package/import refactoring,
3. what needs CLI aliasing,
4. what should remain as compatibility names during transition.

## Scope

This audit covers the initial project assimilation wave already named in the foundation
plan:

1. `BhaashikSSFPyAPI`
2. `BhaashikPyAlign`
3. `BhaashikMorphologician`
4. `BhaashikLowsResLangTrans`
5. `SyntheticWrdAlignedUDTB`
6. `BhaashikKG`
7. `BhaashikPyClient`

It does not yet include later candidates such as `BilingualEmbeddings` or
`DjangoCoreExtensibleProject`.

## Naming Policy Baseline

The audit uses the current foundation decisions:

- GitHub repository names may remain as they are for now.
- Published package names should move toward short descriptive `bhaashik-*` names.
- Public Python imports should move toward `bhaashik.<domain>` or
  `bhaashik.<domain>.<subdomain>`.
- General ecosystem CLI remains `bk`.
- BhaashikKit adapter CLIs should follow `bk-<project-id>`.
- Native project CLIs should converge on descriptive `bhaashik-*` commands where practical.

## Audit Summary

### Status legend

- `Aligned`: current naming is already close to the target model
- `Mostly aligned`: minor cleanup or alias work is needed
- `Mixed`: significant divergence exists but migration path is straightforward
- `Misaligned`: naming should be refactored deliberately early

### Project matrix

| Project ID | Current Repo | Current Dist Name | Current Import / Top-Level Package | Current Native CLI | Canonical Dist | Canonical Import | Canonical Adapter CLI | Status | Notes |
|---|---|---|---|---|---|---|---|---|---|
| `ssf` | `BhaashikSSFPyAPI` | `bhaashik-ssf` | `bhaashik_ssf` | none declared in `pyproject.toml` | `bhaashik-ssf` | `bhaashik.ssf` | `bk-ssf` | Mostly aligned | Canonical nested import is now implemented with a compatibility layer for `bhaashik_ssf`. |
| `align` | `BhaashikPyAlign` | `bhaashik-py-align` | `bhaashik_py_align` | `bhaashik-align` | `bhaashik-align` | `bhaashik.align` | `bk-align` | Mostly aligned | Canonical nested import is implemented; flat compatibility names should normalize to `pyalign` where a flat stem is still needed. |
| `morph` | `BhaashikMorphologician` | `bhaashik-morphologician` | `bhaashik_morph` | `bhaashik-morph`, `bhaashik-morph-ui` | `bhaashik-morph` | `bhaashik.morph` | `bk-morph` | Mostly aligned | Dist cleanup is done; import should standardize on nested namespace. |
| `lrl-trans` | `BhaashikLowsResLangTrans` | `bhaashik-lowres-lang-trans` | `bhaashik.lowres_lang_trans` | multiple `bhaashik-*` commands | `bhaashik-lrl-trans` | `bhaashik.trans` | `bk-lrl-trans` | Mixed | Repo typo remains, but canonical nested import should be shorter and clearer. |
| `syntactic-transfer` | `SyntheticWrdAlignedUDTB` | `bhaashik-synud` | `synud` | `synud`, `transfer-annotations`, others | `bhaashik-syntactic-transfer` or `bhaashik-synud` | `bhaashik.synud` | `bk-syntactic-transfer` | Mixed | Canonical nested import and Bhaashik-prefixed CLI entrypoints are now implemented; final distribution naming is still the remaining policy choice. |
| `kg` | `BhaashikKG` | `bhaashik-kg` | `indic_kg_agent` | `bhaashikkg`, `bhaashikkg-gui` | `bhaashik-kg` | `bhaashik.kg` | `bk-kg` | Mixed | Dist name is correct and nested namespace is now implemented with compatibility aliases. |
| `py-client` | `BhaashikPyClient` | `bhaashik-py-client` | `bhaashik_py_client` | `bhaashik-py-client` | `bhaashik-py-client` | `bhaashik.py_client` | `bk-py-client` | Mostly aligned | Canonical nested import is now implemented with a compatibility layer for `bhaashik_py_client`. |

## Per-Project Findings

### 1. `ssf`

Observed state:

- repository: `BhaashikSSFPyAPI`
- distribution: `bhaashik-ssf`
- import: `bhaashik_ssf`
- future canonical import: `bhaashik.ssf`
- setuptools discovery includes `bhaashik_ssf*`

Assessment:

- This is already the cleanest example in the current wave.
- The repo remains descriptive while package/import names are already close to the target.

Recommended action:

- keep repo name unchanged for now
- keep `bhaashik-ssf`
- move canonical imports toward `bhaashik.ssf`
- preserve `bhaashik_ssf` as a compatibility alias during transition
- add a native CLI only if genuinely useful
- register BhaashikKit adapter CLI as `bk-ssf`

### 2. `align`

Observed state:

- repository: `BhaashikPyAlign`
- distribution: `bhaashik-py-align`
- import: `bhaashik_py_align`
- native CLI: `bhaashik-align`
- package layout is flat at repo root, not `src/`

Assessment:

- The CLI is already better than the package naming.
- The `py` fragment is unnecessary in the public package/import naming.
- The package layout should eventually move to `src/`.
- Flat compatibility aliases should normalize to `pyalign` rather than `py-align` or
  `py_align`.

Recommended action:

- canonical project ID: `align`
- target distribution: `bhaashik-align`
- target import: `bhaashik.align`
- keep `bhaashik-py-align` and `bhaashik_py_align` as legacy compatibility aliases during
  migration
- prefer `bhaashik_pyalign` over new split flat aliases where a flat compatibility import
  is still useful
- adopt `bk-align` as the BhaashikKit adapter command

### 3. `morph`

Observed state:

- repository: `BhaashikMorphologician`
- distribution: `bhaashik-morphologician`
- import: `bhaashik_morph`
- canonical nested import: `bhaashik.morph`
- native CLIs: `bhaashik-morph`, `bhaashik-morph-ui`

Assessment:

- Import naming is already on target.
- CLI naming is already on target.
- Distribution name is more verbose than needed.

Recommended action:

- canonical project ID: `morph`
- shorten public distribution name to `bhaashik-morph`
- keep repo name unchanged for now
- maintain `bhaashik-morphologician` as compatibility metadata only if needed

### 4. `lrl-trans`

Observed state:

- repository: `BhaashikLowsResLangTrans`
- distribution: `bhaashik-lowres-lang-trans`
- import: `bhaashik.lowres_lang_trans`
- native CLIs already use descriptive `bhaashik-*` commands
- repo name also contains an existing typo noted in project docs

Assessment:

- This project already points toward an ecosystem namespace strategy.
- The new target should simplify that nested namespace to a shorter canonical path under
  `bhaashik`.
- The repo name and package name are both too long and one is misspelled.

Recommended action:

- canonical project ID: `lrl-trans`
- target distribution: `bhaashik-lrl-trans`
- target import: `bhaashik.trans`
- keep current CLI command family, but align internal imports over time
- preserve `bhaashik.lowres_lang_trans` as a compatibility layer during transition

### 5. `syntactic-transfer`

Observed state:

- repository: `SyntheticWrdAlignedUDTB`
- distribution: `bhaashik-synud`
- import: `synud`
- native CLIs: `synud`, `transfer-annotations`, `setup-environment`, and others
- egg-info history shows both legacy and Bhaashik-oriented packaging traces

Assessment:

- This is still the most policy-sensitive project in the initial wave.
- The short `synud` name is useful, but it hides the Bhaashik ecosystem connection.
- The repo name is very descriptive but disconnected from dist/import/CLI naming.
- Canonical nested imports under `bhaashik.synud` are now implemented.
- Canonical Bhaashik-prefixed CLI entrypoints are now implemented.

Recommended action:

- keep canonical project ID as `syntactic-transfer` in BhaashikKit registries
- keep canonical import as `bhaashik.synud`
- preserve `synud` as a compatibility import and native CLI alias during migration
- keep Bhaashik-prefixed native entrypoints for the canonical command surface
- decide whether the long-term public distribution should stay `bhaashik-synud` or move to
  `bhaashik-syntactic-transfer`
- keep `bk-syntactic-transfer` as the BhaashikKit adapter command

### 6. `kg`

Observed state:

- repository: `BhaashikKG`
- distribution: `bhaashik-kg`
- import: `indic_kg_agent`
- native CLI: `bhaashikkg`

Assessment:

- The published package name is already correct.
- The import path and native CLI are the main outliers.
- This is a good candidate for early refactoring because the conceptual target is clear.

Recommended action:

- canonical project ID: `kg`
- target import: `bhaashik.kg`
- target native CLI: `bhaashik-kg`
- keep `indic_kg_agent` and `bhaashikkg` as compatibility aliases temporarily

### 7. `py-client`

Observed state:

- repository: `BhaashikPyClient`
- distribution: `bhaashik-py-client`
- import: `bhaashik_py_client`
- native CLI: `bhaashik-py-client`

Assessment:

- This is structurally aligned already.
- The main open question is whether `py-client` remains the long-term public name or later
  becomes just `client`.

Recommended action:

- canonical project ID: `py-client`
- keep current dist/import/CLI for now
- revisit whether `py` should remain in the public name after broader ecosystem naming is
  stabilized

## Cross-Project Findings

### What is already working

- Most projects already use lowercase hyphenated distribution names.
- The shared `bhaashik` top-level namespace is now emerging as the consistent package root.
- Several native CLIs already start with `bhaashik-`.
- Repositories remain descriptive even when the package names become shorter.

### Main inconsistency patterns

1. `repo name != distribution name != import name != CLI name`
2. some projects still use flat imports such as `bhaashik_ssf` or `bhaashik_morph`, while
   the new canonical direction is nested packages under `bhaashik.*`
3. some projects still expose non-Bhaashik compatibility imports such as `synud` and
   `indic_kg_agent`
4. some public names still include transitional fragments such as `py` or long historical
   descriptors
5. source layout is inconsistent: some projects use `src/`, some do not

## Recommended Migration Order

### Phase A: registry-first normalization

Do first:

- assign canonical project IDs
- register current and target names side by side in BhaashikKit registries
- add `bk-<project-id>` adapter CLI names in registry metadata

### Phase B: easy naming wins

Do next:

- keep repo names unchanged
- shorten distribution names where the target is obvious
- add compatibility CLI aliases
- standardize `src/` layout where practical

Best candidates:

- `ssf`
- `morph`
- `py-client`

### Phase C: medium refactors

Do after the registry model is stable:

- `align` from `bhaashik-py-align` / `bhaashik_py_align` toward `bhaashik-align` /
  `bhaashik.align`, with `bhaashik_pyalign` as the preferred flat compatibility alias
- `kg` from `indic_kg_agent` toward `bhaashik.kg`
- `lrl-trans` from `bhaashik.lowres_lang_trans` toward `bhaashik.trans`

### Phase D: remaining policy-dependent packaging cleanup

Do only after naming policy choices are finalized:

- `SyntheticWrdAlignedUDTB` / `synud`

This project now has a clear import and CLI migration path, but the final public
distribution name should be fixed before broader packaging cleanup continues.

## Proposed Canonical IDs and Targets

| Canonical ID | Target Dist | Target Import | Target Adapter CLI |
|---|---|---|---|
| `ssf` | `bhaashik-ssf` | `bhaashik.ssf` | `bk-ssf` |
| `align` | `bhaashik-align` | `bhaashik.align` | `bk-align` |
| `morph` | `bhaashik-morph` | `bhaashik.morph` | `bk-morph` |
| `lrl-trans` | `bhaashik-lrl-trans` | `bhaashik.trans` | `bk-lrl-trans` |
| `syntactic-transfer` | `bhaashik-synud` or `bhaashik-syntactic-transfer` | `bhaashik.synud` | `bk-syntactic-transfer` |
| `kg` | `bhaashik-kg` | `bhaashik.kg` | `bk-kg` |
| `py-client` | `bhaashik-py-client` | `bhaashik.py_client` | `bk-py-client` |

## Immediate Follow-Up Work

1. Add canonical registry entries for the full initial project wave, not just `ssf`.
2. Record current-name and target-name aliases in registry metadata.
3. Decide the final canonical public distribution name for `SyntheticWrdAlignedUDTB`.
4. Add canonical nested `bhaashik.<domain>` import targets for the remaining projects not
   yet updated.
5. Start actual package/import refactoring with `kg`, `align`, and `morph`.
