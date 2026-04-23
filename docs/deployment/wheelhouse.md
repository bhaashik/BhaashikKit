# Wheelhouse

The wheelhouse track is the first reproducible built-artifact path.

## Goal

Build wheels locally and install them in a clean environment without relying on
editable installs.

## Recommended Commands

```bash
python -m build packages/bhaashikkit-core
python -m build packages/bhaashikkit-cli
mkdir -p ~/package-repo/wheelhouse
cp packages/bhaashikkit-core/dist/*.whl ~/package-repo/wheelhouse/
cp packages/bhaashikkit-cli/dist/*.whl ~/package-repo/wheelhouse/
```

## Notes

- This is the first step toward release validation.
- Individual projects can mirror the same flow once they have their own wheel
  build metadata stabilized.
