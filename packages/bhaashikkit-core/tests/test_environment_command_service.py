from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.domain.environment import EnvCommands, EnvProfile
from bhaashikkit_core.services.environment_command_service import EnvironmentCommandService
from bhaashikkit_core.services.process_runner import ProcessRunner


class StubProcessRunner(ProcessRunner):
    def __init__(self) -> None:
        self.calls: list[tuple[list[str], Path | None]] = []

    def run(self, request):  # type: ignore[override]
        self.calls.append((request.argv, request.cwd))
        from bhaashikkit_core.domain.process import ProcessResult

        return ProcessResult(ok=True, returncode=0, message="ok")


def test_environment_command_service_renders_env_root_substitutions() -> None:
    profile = EnvProfile(
        project_id="align",
        profile_id="dev-uv",
        backend="uv",
        python="3.12",
        root_dir=Path(".bhaashikkit/envs/align/dev-uv"),
        commands=EnvCommands(sync=["uv venv {env_root}", "echo {project_id}:{profile_id}"]),
    )

    commands = EnvironmentCommandService().render_commands(profile, "sync")

    assert commands == [
        "uv venv .bhaashikkit/envs/align/dev-uv",
        "echo align:dev-uv",
    ]


def test_environment_command_service_executes_rendered_commands_in_repo_root() -> None:
    runner = StubProcessRunner()
    profile = EnvProfile(
        project_id="ssf",
        profile_id="dev-conda",
        backend="conda",
        python="3.11",
        root_dir=Path(".bhaashikkit/envs/ssf/dev-conda"),
        commands=EnvCommands(create=["conda env create -p {env_root}"]),
    )

    service = EnvironmentCommandService(process_runner=runner, repo_root=Path("/tmp/bhaashik-root"))
    results = service.execute_commands(profile, "create")

    assert len(results) == 1
    assert results[0].ok is True
    assert runner.calls == [
        (["conda", "env", "create", "-p", ".bhaashikkit/envs/ssf/dev-conda"], Path("/tmp/bhaashik-root"))
    ]
