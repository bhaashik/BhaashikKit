from __future__ import annotations

from bhaashikkit_core.services.environment_service import EnvironmentService
from bhaashikkit_core.services.install_service import InstallService
from bhaashikkit_core.services.registry_service import RegistryService
from bhaashikkit_core.services.workspace_service import WorkspaceService


class BhaashikKitFacade:
    """Convenience entry point for higher-level consumers."""

    def __init__(
        self,
        registry_service: RegistryService | None = None,
        environment_service: EnvironmentService | None = None,
        install_service: InstallService | None = None,
        workspace_service: WorkspaceService | None = None,
    ) -> None:
        self.registry = registry_service or RegistryService()
        self.environments = environment_service or EnvironmentService()
        self.installs = install_service or InstallService()
        self.workspaces = workspace_service or WorkspaceService()
