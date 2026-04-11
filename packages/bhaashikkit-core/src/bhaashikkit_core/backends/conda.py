from __future__ import annotations

from bhaashikkit_core.backends.command_backend import CommandEnvironmentBackend


class CondaEnvironmentBackend(CommandEnvironmentBackend):
    name = "conda"
