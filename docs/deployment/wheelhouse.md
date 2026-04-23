# Wheelhouse

The wheelhouse track is the first reproducible built-artifact path.

## Goal

Build wheels locally and install them in a clean environment without relying on
editable installs.

## Coordination Commands

```bash
bk deploy wheelhouse
bk deploy wheelhouse-build --wheelhouse-dir ~/package-repo/wheelhouse
```

## Recommended Commands

```bash
python -m build --wheel --outdir ~/package-repo/wheelhouse packages/bhaashikkit-core
python -m build --wheel --outdir ~/package-repo/wheelhouse packages/bhaashikkit-cli
```

## Notes

- This is the first step toward release validation.
- `bk deploy wheelhouse-build` uses the workspace package list in
  `pyproject.toml` so the wheelhouse stays aligned with the current workspace
  members.
- Individual projects can mirror the same flow once they have their own wheel
  build metadata stabilized.
