from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class ProjectProfile(BaseModel):
    profile_id: str = Field(min_length=1)
    backend: str = Field(min_length=1)
    python: str = Field(min_length=1)
    optional: bool = False


class ProjectAliases(BaseModel):
    distribution_names: list[str] = Field(default_factory=list)
    import_names: list[str] = Field(default_factory=list)
    native_commands: list[str] = Field(default_factory=list)


class ProjectLayout(BaseModel):
    config_paths: list[str] = Field(default_factory=list)
    resource_paths: list[str] = Field(default_factory=list)
    notebook_paths: list[str] = Field(default_factory=list)
    example_paths: list[str] = Field(default_factory=list)
    managed_data_paths: list[str] = Field(default_factory=list)


class ProjectSpec(BaseModel):
    project_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    repository_name: str = Field(min_length=1)
    repository_path: Path
    repository_url: str | None = None
    package_name: str = Field(min_length=1)
    import_name: str = Field(min_length=1)
    adapter_command: str | None = None
    description: str = ""
    maturity: str = "experimental"
    supported_python_versions: list[str] = Field(default_factory=list)
    native_commands: list[str] = Field(default_factory=list)
    aliases: ProjectAliases = Field(default_factory=ProjectAliases)
    layout: ProjectLayout = Field(default_factory=ProjectLayout)
    profiles: list[ProjectProfile] = Field(default_factory=list)
    required_data_package_ids: list[str] = Field(default_factory=list)
    optional_data_package_ids: list[str] = Field(default_factory=list)
    has_desktop_ui: bool = False
    has_web_ui: bool = False
    has_notebooks: bool = False
    tags: list[str] = Field(default_factory=list)
