# GitHub Releases

GitHub Releases are the distribution track for tagged artifacts.

## Goal

Publish built artifacts only after a local built-artifact path has been
validated.

## Recommended Commands

```bash
git tag v0.1.0
git push origin v0.1.0
python -m build
gh release create v0.1.0 dist/*
```

## Notes

- Release artifacts should be produced from built wheels or bundles.
- Projects may keep compatibility tags while the transition is still active.
