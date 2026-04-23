# CI/CD

The CI/CD track automates validation and release publication.

## Goal

Use a release workflow to verify built artifacts and publish them when the
release checks succeed.

## Expected Workflow Shape

```yaml
name: Release
on:
  push:
    tags:
      - "v*"
```

## Notes

- CI should run tests before building artifacts.
- Release automation should mirror the same order used in the manual release
  tracks.
