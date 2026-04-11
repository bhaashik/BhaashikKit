from __future__ import annotations

import shlex
from pathlib import Path

from bhaashikkit_core.domain.environment import EnvProfile
from bhaashikkit_core.domain.operation import OperationResult
from bhaashikkit_core.domain.process import ProcessRequest
from bhaashikkit_core.services.process_runner import ProcessRunner


class EnvironmentCommandService:
    """Renders and optionally executes profile-defined environment commands."""

    def __init__(self, process_runner: ProcessRunner | None = None, repo_root: Path | None = None) -> None:
        self._process_runner = process_runner or ProcessRunner()
        self._repo_root = repo_root

    def render_commands(self, profile: EnvProfile, action: str) -> list[str]:
        command_templates = self._command_templates(profile, action)
        substitutions = self._substitutions(profile)
        return [template.format_map(substitutions) for template in command_templates]

    def execute_commands(self, profile: EnvProfile, action: str) -> list[OperationResult]:
        results: list[OperationResult] = []
        for command in self.render_commands(profile, action):
            process_result = self._process_runner.run(
                ProcessRequest(
                    argv=shlex.split(command),
                    cwd=self._repo_root,
                )
            )
            results.append(
                OperationResult(
                    ok=process_result.ok,
                    message=command,
                    stdout=process_result.stdout,
                    stderr=process_result.stderr,
                )
            )
            if not process_result.ok:
                break
        return results

    @staticmethod
    def _command_templates(profile: EnvProfile, action: str) -> list[str]:
        if action == "create":
            return profile.commands.create
        if action == "sync":
            return profile.commands.sync
        if action == "verify":
            return profile.commands.verify
        raise KeyError(f"Unsupported profile command action '{action}'")

    @staticmethod
    def _substitutions(profile: EnvProfile) -> dict[str, str]:
        substitutions = {
            "env_root": str(profile.root_dir),
            "profile_id": profile.profile_id,
            "project_id": profile.project_id or "",
        }
        substitutions.update(profile.variables)
        return substitutions
