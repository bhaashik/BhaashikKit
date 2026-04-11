from __future__ import annotations

from pathlib import Path
from typing import Protocol

from bhaashikkit_core.domain.environment import EnvInstance, EnvProfile
from bhaashikkit_core.domain.operation import OperationResult
from bhaashikkit_core.domain.project import ProjectSpec


class EnvironmentBackend(Protocol):
    """Backend contract for environment lifecycle and package sync operations."""

    name: str

    def create(self, profile: EnvProfile) -> EnvInstance:
        ...

    def remove(self, env: EnvInstance) -> OperationResult:
        ...

    def sync_project(self, env: EnvInstance, project: ProjectSpec) -> OperationResult:
        ...

    def run(self, env: EnvInstance, argv: list[str], cwd: Path | None = None) -> OperationResult:
        ...

    def inspect(self, env: EnvInstance) -> dict[str, object]:
        ...
