# Registries

BhaashikKit currently uses separate registries for projects and data packages.

## Why Separate Registries

Projects and data packages change at different rates and have different
responsibilities.

Project entries describe:

- repository identity
- canonical package/import naming
- CLI metadata
- preferred environment profiles
- config/resource/notebook/example/data layout metadata
- supported Python versions
- UI/notebook flags
- related data package IDs

Data entries describe:

- package identity
- package type
- version
- install destination
- source URLs
- checksum and license metadata
- consumer projects

## Current Layout

- registry overview:
  [registries/README.md](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/registries/README.md)
- project schema:
  [registries/projects/schemas/project.schema.json](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/registries/projects/schemas/project.schema.json)
- data schema:
  [registries/data/schemas/data-package.schema.json](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/registries/data/schemas/data-package.schema.json)

Example entries:

- projects:
  [registries/projects/examples](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/registries/projects/examples)
- data:
  [registries/data/examples](/data/projects/Bhaashik/Bhaashik-Projects-Shortlist/BhaashikKit/registries/data/examples)

## Current Coverage

Current project registry coverage includes the initial wave:

- `align`
- `kg`
- `lowres-data`
- `lrl-trans`
- `morph`
- `py-client`
- `ssf`
- `syntactic-transfer`

Current data registry coverage is first-pass coverage for the initial wave and
includes datasets, models, and notebook-support entries.

## Alias Metadata

Project registry entries preserve:

- canonical names
- legacy distribution aliases
- legacy import aliases
- legacy native command aliases

This is important because the ecosystem is in active naming migration toward
the shared `bhaashik.<domain>` namespace direction.

## Layout Metadata

Project entries can also preserve concrete repository layout hints for later
automation:

- `config_paths`
- `resource_paths`
- `notebook_paths`
- `example_paths`
- `managed_data_paths`

These are currently used as inspection metadata, but they are intended to drive
future BhaashikKit tasks such as config discovery, notebook indexing, and
project-specific data-root setup.

## Current CLI Support

```bash
bk validate-registries
bk list-projects --details
bk show-project <project-id>
bk list-data --details
bk show-data <package-id>
```

## Current Limitation

The registries are currently executable metadata for inspection and planning.
They are now partially used for local data-package materialization, but are not
yet fully used for:

- remote data download execution
- dependency resolution across projects
