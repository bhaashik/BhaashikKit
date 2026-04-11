from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.backends.conda import CondaEnvironmentBackend
from bhaashikkit_core.backends.uv import UvEnvironmentBackend
from bhaashikkit_core.domain.environment import EnvCommands, EnvProfile
from bhaashikkit_core.services.process_runner import ProcessRunner


class StubProcessRunner(ProcessRunner):
    def __init__(self) -> None:
        self.calls: list[list[str]] = []

    def run(self, request):  # type: ignore[override]
        self.calls.append(request.argv)
        from bhaashikkit_core.domain.process import ProcessResult

        return ProcessResult(ok=True, returncode=0, message="ok")


def test_conda_backend_renders_profile_commands() -> None:
    backend = CondaEnvironmentBackend(repo_root=Path("/tmp/bhaashik-root"))
    profile = EnvProfile(
        project_id="ssf",
        profile_id="dev-conda",
        backend="conda",
        python="3.11",
        root_dir=Path(".bhaashikkit/envs/ssf/dev-conda"),
        commands=EnvCommands(sync=["conda env update -p {env_root} --prune"]),
    )

    assert backend.render_profile_action(profile, "sync") == [
        "conda env update -p .bhaashikkit/envs/ssf/dev-conda --prune"
    ]


def test_uv_backend_execute_profile_action_uses_process_runner() -> None:
    runner = StubProcessRunner()
    backend = UvEnvironmentBackend(process_runner=runner, repo_root=Path("/tmp/bhaashik-root"))
    profile = EnvProfile(
        project_id="align",
        profile_id="dev-uv",
        backend="uv",
        python="3.12",
        root_dir=Path(".bhaashikkit/envs/align/dev-uv"),
        commands=EnvCommands(create=["uv venv --python 3.12 {env_root}"]),
    )

    results = backend.execute_profile_action(profile, "create")

    assert len(results) == 1
    assert results[0].ok is True
    assert runner.calls == [["uv", "venv", "--python", "3.12", ".bhaashikkit/envs/align/dev-uv"]]
