from __future__ import annotations

from bhaashikkit_core.domain.environment import EnvInstance
from bhaashikkit_core.backends.command_backend import CommandEnvironmentBackend


class UvEnvironmentBackend(CommandEnvironmentBackend):
    name = "uv"

    def inspect(self, env: EnvInstance) -> dict[str, object]:
        details = super().inspect(env)
        pyvenv_cfg = env.root_dir / "pyvenv.cfg"
        details.update(
            {
                "manager": "uv",
                "pyvenv_cfg": str(pyvenv_cfg),
                "pyvenv_cfg_exists": pyvenv_cfg.exists(),
                "exists": env.root_dir.exists() and pyvenv_cfg.exists() and env.python_executable.exists(),
            }
        )
        return details
