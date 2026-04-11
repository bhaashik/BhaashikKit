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


def test_conda_backend_inspect_checks_conda_meta_layout(tmp_path: Path) -> None:
    env_root = tmp_path / "conda-env"
    (env_root / "conda-meta").mkdir(parents=True)
    (env_root / "bin").mkdir(parents=True)
    (env_root / "bin" / "python").write_text("", encoding="utf-8")

    backend = CondaEnvironmentBackend(repo_root=Path("/tmp/bhaashik-root"))
    env = backend.env_instance_for_profile(
        EnvProfile(
            project_id="ssf",
            profile_id="dev-conda",
            backend="conda",
            python="3.11",
            root_dir=env_root,
        )
    )

    details = backend.inspect(env)

    assert details["manager"] == "conda"
    assert details["conda_meta_exists"] is True
    assert details["exists"] is True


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


def test_uv_backend_inspect_checks_pyvenv_layout(tmp_path: Path) -> None:
    env_root = tmp_path / "uv-env"
    env_root.mkdir(parents=True)
    (env_root / "pyvenv.cfg").write_text("", encoding="utf-8")
    (env_root / "bin").mkdir(parents=True)
    (env_root / "bin" / "python").write_text("", encoding="utf-8")

    backend = UvEnvironmentBackend(repo_root=Path("/tmp/bhaashik-root"))
    env = backend.env_instance_for_profile(
        EnvProfile(
            project_id="align",
            profile_id="dev-uv",
            backend="uv",
            python="3.12",
            root_dir=env_root,
        )
    )

    details = backend.inspect(env)

    assert details["manager"] == "uv"
    assert details["pyvenv_cfg_exists"] is True
    assert details["exists"] is True
