from __future__ import annotations

import json
from pathlib import Path

from bhaashikkit_core.domain.environment import EnvInstance, EnvStateSnapshot


class EnvironmentStateService:
    """Persists environment inspection snapshots under BhaashikKit-managed state."""

    def __init__(self, state_root: Path) -> None:
        self._state_root = state_root

    def snapshot_path(self, project_id: str, profile_id: str) -> Path:
        return self._state_root / "environments" / project_id / f"{profile_id}.json"

    def build_snapshot(self, env: EnvInstance, details: dict[str, object]) -> EnvStateSnapshot:
        project_id = env.project_id or "unknown-project"
        return EnvStateSnapshot(
            project_id=project_id,
            profile_id=env.profile_id,
            backend=env.backend,
            root_dir=env.root_dir,
            python_executable=env.python_executable,
            exists=bool(details.get("exists", env.exists)),
            details=dict(details),
        )

    def save_snapshot(self, env: EnvInstance, details: dict[str, object]) -> EnvStateSnapshot:
        snapshot = self.build_snapshot(env, details)
        snapshot_path = self.snapshot_path(snapshot.project_id, snapshot.profile_id)
        snapshot_path.parent.mkdir(parents=True, exist_ok=True)
        snapshot_path.write_text(snapshot.model_dump_json(indent=2), encoding="utf-8")
        return snapshot

    def load_snapshot(self, project_id: str, profile_id: str) -> EnvStateSnapshot:
        snapshot_path = self.snapshot_path(project_id, profile_id)
        payload = json.loads(snapshot_path.read_text(encoding="utf-8"))
        return EnvStateSnapshot.model_validate(payload)

    def has_snapshot(self, project_id: str, profile_id: str) -> bool:
        return self.snapshot_path(project_id, profile_id).exists()
