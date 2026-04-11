from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from bhaashikkit_core.domain.environment import EnvCommands, EnvProfile, EnvResolver


class EnvironmentResolverConfig(BaseModel):
    channels: list[str] = Field(default_factory=list)
    conda_packages: list[str] = Field(default_factory=list)
    python_packages: list[str] = Field(default_factory=list)
    editable_packages: list[str] = Field(default_factory=list)


class EnvironmentCommandsConfig(BaseModel):
    create: list[str] = Field(default_factory=list)
    sync: list[str] = Field(default_factory=list)
    verify: list[str] = Field(default_factory=list)


class EnvironmentProfileEntry(BaseModel):
    schema_version: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    profile_id: str = Field(min_length=1)
    backend: str = Field(min_length=1)
    python: str = Field(min_length=1)
    root_dir: Path
    environment_name: str | None = None
    manager_file: Path | None = None
    description: str = ""
    platforms: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    resolver: EnvironmentResolverConfig = Field(default_factory=EnvironmentResolverConfig)
    commands: EnvironmentCommandsConfig = Field(default_factory=EnvironmentCommandsConfig)
    variables: dict[str, str] = Field(default_factory=dict)

    def to_domain(self, source_file: Path | None = None) -> EnvProfile:
        return EnvProfile(
            project_id=self.project_id,
            profile_id=self.profile_id,
            backend=self.backend,
            python=self.python,
            root_dir=self.root_dir,
            environment_name=self.environment_name,
            manager_file=self.manager_file,
            description=self.description,
            platforms=list(self.platforms),
            tags=list(self.tags),
            resolver=EnvResolver(
                channels=list(self.resolver.channels),
                conda_packages=list(self.resolver.conda_packages),
                python_packages=list(self.resolver.python_packages),
                editable_packages=list(self.resolver.editable_packages),
            ),
            commands=EnvCommands(
                create=list(self.commands.create),
                sync=list(self.commands.sync),
                verify=list(self.commands.verify),
            ),
            variables=dict(self.variables),
            source_file=source_file,
        )
