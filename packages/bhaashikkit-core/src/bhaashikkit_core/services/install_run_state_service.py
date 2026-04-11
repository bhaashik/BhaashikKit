from __future__ import annotations

import json
from pathlib import Path

from bhaashikkit_core.domain.install import InstallRunRecord


class InstallRunStateService:
    """Persists install-run records under BhaashikKit-managed state."""

    def __init__(self, state_root: Path) -> None:
        self._state_root = state_root

    def run_path(self, project_id: str, run_id: str) -> Path:
        return self._state_root / "install-runs" / project_id / f"{run_id}.json"

    def save_run(self, record: InstallRunRecord) -> Path:
        path = self.run_path(record.project_id, record.run_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(record.model_dump_json(indent=2), encoding="utf-8")
        return path

    def list_runs(self, project_id: str) -> list[Path]:
        run_dir = self._state_root / "install-runs" / project_id
        if not run_dir.exists():
            return []
        return sorted(run_dir.glob("*.json"))

    def load_run(self, project_id: str, run_id: str) -> InstallRunRecord:
        path = self.run_path(project_id, run_id)
        payload = json.loads(path.read_text(encoding="utf-8"))
        return InstallRunRecord.model_validate(payload)
