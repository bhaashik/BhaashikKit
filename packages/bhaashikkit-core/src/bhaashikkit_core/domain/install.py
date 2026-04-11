from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class InstallPlan(BaseModel):
    project_id: str = Field(min_length=1)
    environment_profile_id: str = Field(min_length=1)
    backend: str = Field(min_length=1)
    python_version: str = Field(min_length=1)
    environment_root_dir: Path
    environment_name: str | None = None
    manager_file: Path | None = None
    description: str = ""
    conda_channels: list[str] = Field(default_factory=list)
    conda_packages: list[str] = Field(default_factory=list)
    python_packages: list[str] = Field(default_factory=list)
    editable_packages: list[str] = Field(default_factory=list)
    data_package_ids: list[str] = Field(default_factory=list)
    verification_commands: list[str] = Field(default_factory=list)
    editable: bool = True
