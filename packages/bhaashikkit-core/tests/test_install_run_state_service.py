from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.domain.install import InstallRunRecord, InstallRunStep
from bhaashikkit_core.services.install_run_state_service import InstallRunStateService


def test_install_run_state_service_persists_and_loads_run_records(tmp_path: Path) -> None:
    service = InstallRunStateService(state_root=tmp_path)
    record = InstallRunRecord(
        run_id="run-001",
        project_id="align",
        profile_id="dev-uv",
        backend="uv",
        mode="execute",
        selected_steps=["create", "sync", "verify"],
        ok=True,
        state_before_exists="False",
        state_after_exists="True",
        state_after_changed="true",
        steps=[InstallRunStep(step_name="create", ok=True, state_exists=True, snapshot_changed="true")],
    )

    path = service.save_run(record)
    loaded = service.load_run("align", "run-001")

    assert path.exists() is True
    assert loaded.project_id == "align"
    assert loaded.steps[0].step_name == "create"
    assert service.list_runs("align") == [path]
