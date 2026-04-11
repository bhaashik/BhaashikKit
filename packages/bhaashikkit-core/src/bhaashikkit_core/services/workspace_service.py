from __future__ import annotations

from bhaashikkit_core.domain.workspace import Workspace


class WorkspaceService:
    """Manages BhaashikKit workspaces in memory for the initial skeleton phase."""

    def __init__(self) -> None:
        self._workspaces: dict[str, Workspace] = {}

    def register_workspace(self, workspace: Workspace) -> None:
        self._workspaces[workspace.workspace_id] = workspace

    def list_workspaces(self) -> list[Workspace]:
        return [self._workspaces[key] for key in sorted(self._workspaces)]

    def get_workspace(self, workspace_id: str) -> Workspace:
        return self._workspaces[workspace_id]
