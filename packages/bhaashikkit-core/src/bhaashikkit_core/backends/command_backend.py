from __future__ import annotations

import shlex
from pathlib import Path

from bhaashikkit_core.domain.environment import EnvInstance, EnvProfile
from bhaashikkit_core.domain.operation import OperationResult
from bhaashikkit_core.domain.process import ProcessRequest
from bhaashikkit_core.domain.project import ProjectSpec
from bhaashikkit_core.services.environment_command_service import EnvironmentCommandService
from bhaashikkit_core.services.process_runner import ProcessRunner


class CommandEnvironmentBackend:
    """Command-driven environment backend based on profile action metadata."""

    name = "command"

    def __init__(self, process_runner: ProcessRunner | None = None, repo_root: Path | None = None) -> None:
        self._process_runner = process_runner or ProcessRunner()
        self._repo_root = repo_root
        self._command_service = EnvironmentCommandService(
            process_runner=self._process_runner,
            repo_root=self._repo_root,
        )

    def create(self, profile: EnvProfile) -> EnvInstance:
        results = self.execute_profile_action(profile, "create")
        if not all(result.ok for result in results):
            raise RuntimeError(f"Failed to create environment for profile '{profile.profile_id}'")
        return self.env_instance_for_profile(profile)

    def remove(self, env: EnvInstance) -> OperationResult:
        return OperationResult(
            ok=False,
            message=f"Remove is not implemented yet for backend '{self.name}'",
        )

    def sync_project(self, env: EnvInstance, project: ProjectSpec) -> OperationResult:
        return OperationResult(
            ok=False,
            message=(
                f"sync_project is not implemented for backend '{self.name}'. "
                "Use profile-based sync commands instead."
            ),
        )

    def run(self, env: EnvInstance, argv: list[str], cwd: Path | None = None) -> OperationResult:
        result = self._process_runner.run(ProcessRequest(argv=argv, cwd=cwd or self._repo_root))
        return OperationResult(
            ok=result.ok,
            message=" ".join(argv),
            stdout=result.stdout,
            stderr=result.stderr,
        )

    def inspect(self, env: EnvInstance) -> dict[str, object]:
        root_exists = env.root_dir.exists()
        python_exists = env.python_executable.exists()
        return {
            "backend": env.backend,
            "root_dir": str(env.root_dir),
            "python_executable": str(env.python_executable),
            "root_dir_exists": root_exists,
            "python_executable_exists": python_exists,
            "exists": root_exists and python_exists,
        }

    def render_profile_action(self, profile: EnvProfile, action: str) -> list[str]:
        return self._command_service.render_commands(profile, action)

    def execute_profile_action(self, profile: EnvProfile, action: str) -> list[OperationResult]:
        return self._command_service.execute_commands(profile, action)

    def env_instance_for_profile(self, profile: EnvProfile) -> EnvInstance:
        python_executable = self._python_executable(profile)
        return EnvInstance(
            project_id=profile.project_id,
            profile_id=profile.profile_id,
            backend=profile.backend,
            root_dir=profile.root_dir,
            python_executable=python_executable,
            exists=profile.root_dir.exists() and python_executable.exists(),
        )

    @staticmethod
    def _python_executable(profile: EnvProfile) -> Path:
        posix_python = profile.root_dir / "bin" / "python"
        if posix_python.exists():
            return posix_python
        windows_python = profile.root_dir / "Scripts" / "python.exe"
        if windows_python.exists():
            return windows_python
        return posix_python
