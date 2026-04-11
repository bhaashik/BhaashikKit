from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.domain.environment import EnvInstance
from bhaashikkit_core.services.environment_state_service import EnvironmentStateService


def test_environment_state_service_persists_and_loads_snapshot(tmp_path: Path) -> None:
    service = EnvironmentStateService(state_root=tmp_path)
    env = EnvInstance(
        project_id="align",
        profile_id="dev-uv",
        backend="uv",
        root_dir=Path(".bhaashikkit/envs/align/dev-uv"),
        python_executable=Path(".bhaashikkit/envs/align/dev-uv/bin/python"),
        exists=False,
    )

    saved = service.save_snapshot(
        env,
        {
            "backend": "uv",
            "exists": False,
            "pyvenv_cfg_exists": False,
        },
    )
    loaded = service.load_snapshot("align", "dev-uv")

    assert saved.project_id == "align"
    assert loaded.profile_id == "dev-uv"
    assert loaded.backend == "uv"
    assert loaded.details["pyvenv_cfg_exists"] is False
    assert service.has_snapshot("align", "dev-uv") is True
