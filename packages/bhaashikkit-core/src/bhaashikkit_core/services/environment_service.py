from __future__ import annotations

from bhaashikkit_core.backends.base import EnvironmentBackend
from bhaashikkit_core.domain.environment import EnvInstance, EnvProfile
from bhaashikkit_core.domain.operation import OperationResult


class EnvironmentService:
    """Coordinates backend-specific environment actions."""

    def __init__(self) -> None:
        self._backends: dict[str, EnvironmentBackend] = {}

    def register_backend(self, backend: EnvironmentBackend) -> None:
        self._backends[backend.name] = backend

    def list_backends(self) -> list[str]:
        return sorted(self._backends)

    def create_environment(self, profile: EnvProfile) -> EnvInstance:
        backend = self._require_backend(profile.backend)
        return backend.create(profile)

    def inspect_environment(self, env: EnvInstance) -> dict[str, object]:
        backend = self._require_backend(env.backend)
        return backend.inspect(env)

    def remove_environment(self, env: EnvInstance) -> OperationResult:
        backend = self._require_backend(env.backend)
        return backend.remove(env)

    def _require_backend(self, backend_name: str) -> EnvironmentBackend:
        try:
            return self._backends[backend_name]
        except KeyError as exc:
            available = ", ".join(sorted(self._backends)) or "none"
            raise KeyError(f"Unknown backend '{backend_name}'. Available backends: {available}") from exc
