from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field

from bhaashikkit_core.domain.data_package import DataPackage
from bhaashikkit_core.domain.project import ProjectAliases, ProjectLayout, ProjectProfile, ProjectSpec


class RepositoryConfig(BaseModel):
    name: str = Field(min_length=1)
    path: Path
    url: str | None = None


class PackageConfig(BaseModel):
    distribution_name: str = Field(min_length=1)
    import_name: str = Field(min_length=1)


class CommandsConfig(BaseModel):
    native: list[str] = Field(default_factory=list)
    adapter: str | None = None


class AliasesConfig(BaseModel):
    distribution_names: list[str] = Field(default_factory=list)
    import_names: list[str] = Field(default_factory=list)
    native_commands: list[str] = Field(default_factory=list)


class PythonConfig(BaseModel):
    supported_versions: list[str] = Field(default_factory=list)


class ProjectDataPackagesConfig(BaseModel):
    required: list[str] = Field(default_factory=list)
    optional: list[str] = Field(default_factory=list)


class UiConfig(BaseModel):
    desktop: bool = False
    web: bool = False


class ProjectLayoutConfig(BaseModel):
    config_paths: list[str] = Field(default_factory=list)
    resource_paths: list[str] = Field(default_factory=list)
    notebook_paths: list[str] = Field(default_factory=list)
    example_paths: list[str] = Field(default_factory=list)
    managed_data_paths: list[str] = Field(default_factory=list)


class ProjectRegistryEntry(BaseModel):
    schema_version: str = Field(min_length=1)
    project_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    description: str = ""
    maturity: str = "experimental"
    repository: RepositoryConfig
    package: PackageConfig
    commands: CommandsConfig = Field(default_factory=CommandsConfig)
    aliases: AliasesConfig = Field(default_factory=AliasesConfig)
    python: PythonConfig = Field(default_factory=PythonConfig)
    profiles: list[ProjectProfile] = Field(default_factory=list)
    data_packages: ProjectDataPackagesConfig = Field(default_factory=ProjectDataPackagesConfig)
    ui: UiConfig = Field(default_factory=UiConfig)
    layout: ProjectLayoutConfig = Field(default_factory=ProjectLayoutConfig)
    notebooks: bool = False
    tags: list[str] = Field(default_factory=list)

    def to_domain(self) -> ProjectSpec:
        return ProjectSpec(
            project_id=self.project_id,
            display_name=self.display_name,
            repository_name=self.repository.name,
            repository_path=self.repository.path,
            repository_url=self.repository.url,
            package_name=self.package.distribution_name,
            import_name=self.package.import_name,
            adapter_command=self.commands.adapter,
            description=self.description,
            maturity=self.maturity,
            supported_python_versions=list(self.python.supported_versions),
            native_commands=list(self.commands.native),
            aliases=ProjectAliases(
                distribution_names=list(self.aliases.distribution_names),
                import_names=list(self.aliases.import_names),
                native_commands=list(self.aliases.native_commands),
            ),
            layout=ProjectLayout(
                config_paths=list(self.layout.config_paths),
                resource_paths=list(self.layout.resource_paths),
                notebook_paths=list(self.layout.notebook_paths),
                example_paths=list(self.layout.example_paths),
                managed_data_paths=list(self.layout.managed_data_paths),
            ),
            profiles=list(self.profiles),
            required_data_package_ids=list(self.data_packages.required),
            optional_data_package_ids=list(self.data_packages.optional),
            has_desktop_ui=self.ui.desktop,
            has_web_ui=self.ui.web,
            has_notebooks=self.notebooks,
            tags=list(self.tags),
        )


class InstallConfig(BaseModel):
    destination: str | None = None
    unpack: str | None = None


class DataPackageRegistryEntry(BaseModel):
    schema_version: str = Field(min_length=1)
    package_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    package_type: str = Field(min_length=1)
    description: str = ""
    size_bytes: int | None = Field(default=None, ge=0)
    checksum: str | None = None
    license: str | None = None
    source_urls: list[str] = Field(default_factory=list)
    install: InstallConfig = Field(default_factory=InstallConfig)
    consumers: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)

    def to_domain(self) -> DataPackage:
        return DataPackage(
            package_id=self.package_id,
            display_name=self.display_name,
            version=self.version,
            package_type=self.package_type,
            description=self.description,
            checksum=self.checksum,
            size_bytes=self.size_bytes,
            license_name=self.license,
            source_urls=list(self.source_urls),
            install_destination=self.install.destination,
            unpack_mode=self.install.unpack,
            consumer_project_ids=list(self.consumers),
            tags=list(self.tags),
        )
