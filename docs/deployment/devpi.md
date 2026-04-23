# devpi

devpi is the local/private package index option.

## Goal

Support team-local package publication and installation without depending on
public PyPI.

## Recommended Commands

```bash
python3 -m venv ~/venvs/devpi
source ~/venvs/devpi/bin/activate
pip install devpi-server devpi-client
devpi-server --init --serverdir ~/devpi-data
devpi-server --serverdir ~/devpi-data --host 0.0.0.0 --port 3141
devpi use http://localhost:3141
```

## Notes

- devpi becomes useful once wheelhouse output is already stable.
- Each project can publish its own package set into the same index strategy.
