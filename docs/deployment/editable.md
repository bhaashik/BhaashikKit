# Editable Installs

Editable installs are the development-time deployment mode.

## Goal

Keep code changes visible immediately while multiple Bhaashik projects are
under active development.

## Current Support

BhaashikKit already uses a workspace layout that supports editable installs for
the workspace packages.

## Recommended Commands

```bash
uv sync
python -m pip install -e packages/bhaashikkit-core
python -m pip install -e packages/bhaashikkit-cli
```

## Use In Individual Projects

Individual projects can use the same pattern for their own source trees while
keeping their canonical package names and compatibility shims separate.
