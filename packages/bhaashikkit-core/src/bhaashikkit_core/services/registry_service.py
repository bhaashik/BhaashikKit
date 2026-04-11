from __future__ import annotations

import json
import tomllib
from pathlib import Path

from bhaashikkit_core.domain.data_package import DataPackage
from bhaashikkit_core.domain.project import ProjectSpec
from bhaashikkit_core.registry.models import DataPackageRegistryEntry, ProjectRegistryEntry

try:
    from jsonschema import ValidationError as JsonSchemaValidationError
    from jsonschema import validate as jsonschema_validate
except ImportError:  # pragma: no cover - optional at runtime during bootstrap
    JsonSchemaValidationError = None
    jsonschema_validate = None


class RegistryService:
    """Registry service that can load TOML-backed project and data metadata."""

    def __init__(self) -> None:
        self.project_registry_path: Path | None = None
        self.data_registry_path: Path | None = None
        self.project_schema_path: Path | None = None
        self.data_schema_path: Path | None = None
        self._projects: dict[str, ProjectSpec] = {}
        self._data_packages: dict[str, DataPackage] = {}

    def set_registry_paths(
        self,
        project_registry_path: Path | None = None,
        data_registry_path: Path | None = None,
        project_schema_path: Path | None = None,
        data_schema_path: Path | None = None,
    ) -> None:
        self.project_registry_path = project_registry_path
        self.data_registry_path = data_registry_path
        self.project_schema_path = project_schema_path
        self.data_schema_path = data_schema_path

    def register_project(self, project: ProjectSpec) -> None:
        self._projects[project.project_id] = project

    def register_data_package(self, package: DataPackage) -> None:
        self._data_packages[package.package_id] = package

    def clear(self) -> None:
        self._projects.clear()
        self._data_packages.clear()

    def load_projects_from_directory(self, directory: Path | None = None) -> list[ProjectSpec]:
        registry_dir = directory or self.project_registry_path
        if registry_dir is None:
            raise ValueError("Project registry path is not configured")
        schema_path = self._resolve_schema_path(
            explicit_path=self.project_schema_path,
            registry_dir=registry_dir,
            schema_filename="project.schema.json",
        )

        projects: list[ProjectSpec] = []
        for entry_path in sorted(registry_dir.glob("*.toml")):
            payload = self._load_toml(entry_path)
            self._validate_against_schema(entry_path=entry_path, payload=payload, schema_path=schema_path)
            registry_entry = ProjectRegistryEntry.model_validate(payload)
            project = registry_entry.to_domain()
            self.register_project(project)
            projects.append(project)
        return projects

    def load_data_packages_from_directory(self, directory: Path | None = None) -> list[DataPackage]:
        registry_dir = directory or self.data_registry_path
        if registry_dir is None:
            raise ValueError("Data registry path is not configured")
        schema_path = self._resolve_schema_path(
            explicit_path=self.data_schema_path,
            registry_dir=registry_dir,
            schema_filename="data-package.schema.json",
        )

        packages: list[DataPackage] = []
        for entry_path in sorted(registry_dir.glob("*.toml")):
            payload = self._load_toml(entry_path)
            self._validate_against_schema(entry_path=entry_path, payload=payload, schema_path=schema_path)
            registry_entry = DataPackageRegistryEntry.model_validate(payload)
            package = registry_entry.to_domain()
            self.register_data_package(package)
            packages.append(package)
        return packages

    def load_configured_registries(self) -> tuple[list[ProjectSpec], list[DataPackage]]:
        loaded_projects = self.load_projects_from_directory()
        loaded_packages = self.load_data_packages_from_directory()
        return loaded_projects, loaded_packages

    def list_projects(self) -> list[ProjectSpec]:
        return [self._projects[key] for key in sorted(self._projects)]

    def list_data_packages(self) -> list[DataPackage]:
        return [self._data_packages[key] for key in sorted(self._data_packages)]

    def get_project(self, project_id: str) -> ProjectSpec:
        return self._projects[project_id]

    def get_data_package(self, package_id: str) -> DataPackage:
        return self._data_packages[package_id]

    @staticmethod
    def _load_toml(entry_path: Path) -> dict[str, object]:
        with entry_path.open("rb") as handle:
            return tomllib.load(handle)

    @staticmethod
    def _load_json(schema_path: Path) -> dict[str, object]:
        with schema_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _validate_against_schema(
        self,
        entry_path: Path,
        payload: dict[str, object],
        schema_path: Path,
    ) -> None:
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema file not found for registry entry '{entry_path}': {schema_path}")

        if jsonschema_validate is None:
            return

        schema = self._load_json(schema_path)
        try:
            jsonschema_validate(payload, schema)
        except JsonSchemaValidationError as exc:
            raise ValueError(f"Schema validation failed for '{entry_path}': {exc.message}") from exc

    @staticmethod
    def _resolve_schema_path(
        explicit_path: Path | None,
        registry_dir: Path,
        schema_filename: str,
    ) -> Path:
        if explicit_path is not None:
            return explicit_path

        sibling_schema = registry_dir.parent / "schemas" / schema_filename
        if sibling_schema.exists():
            return sibling_schema

        fallback_schema = registry_dir / schema_filename
        return fallback_schema
