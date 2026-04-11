from __future__ import annotations

from bhaashikkit_core.domain.environment import EnvInstance
from bhaashikkit_core.backends.command_backend import CommandEnvironmentBackend


class CondaEnvironmentBackend(CommandEnvironmentBackend):
    name = "conda"

    def inspect(self, env: EnvInstance) -> dict[str, object]:
        details = super().inspect(env)
        conda_meta_dir = env.root_dir / "conda-meta"
        details.update(
            {
                "manager": "conda",
                "conda_meta_dir": str(conda_meta_dir),
                "conda_meta_exists": conda_meta_dir.exists(),
                "exists": env.root_dir.exists() and conda_meta_dir.exists() and env.python_executable.exists(),
            }
        )
        return details
