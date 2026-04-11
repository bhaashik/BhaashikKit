from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class EnvResolver(BaseModel):
    channels: list[str] = Field(default_factory=list)
    conda_packages: list[str] = Field(default_factory=list)
    python_packages: list[str] = Field(default_factory=list)
    editable_packages: list[str] = Field(default_factory=list)


class EnvCommands(BaseModel):
    create: list[str] = Field(default_factory=list)
    sync: list[str] = Field(default_factory=list)
    verify: list[str] = Field(default_factory=list)


class EnvProfile(BaseModel):
    project_id: str | None = None
    profile_id: str = Field(min_length=1)
    backend: str = Field(min_length=1)
    python: str = Field(min_length=1)
    root_dir: Path
    environment_name: str | None = None
    manager_file: Path | None = None
    description: str = ""
    platforms: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    resolver: EnvResolver = Field(default_factory=EnvResolver)
    commands: EnvCommands = Field(default_factory=EnvCommands)
    variables: dict[str, str] = Field(default_factory=dict)
    source_file: Path | None = None


class EnvInstance(BaseModel):
    profile_id: str = Field(min_length=1)
    backend: str = Field(min_length=1)
    root_dir: Path
    python_executable: Path
    exists: bool = True
