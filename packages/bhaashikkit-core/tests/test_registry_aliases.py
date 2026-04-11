from __future__ import annotations

import tomllib
from pathlib import Path

from bhaashikkit_core.registry.models import ProjectRegistryEntry
from bhaashikkit_core.services.registry_service import RegistryService


def test_project_registry_entry_preserves_aliases_in_domain_model() -> None:
    entry_path = Path("registries/projects/examples/align.toml")
    with entry_path.open("rb") as handle:
        payload = tomllib.load(handle)

    entry = ProjectRegistryEntry.model_validate(payload)
    project = entry.to_domain()

    assert project.import_name == "bhaashik.align"
    assert project.aliases.import_names == [
        "bhaashik_pyalign",
        "bhaashik_py_align",
        "bhaashik_align",
    ]
    assert project.aliases.distribution_names == ["bhaashik-py-align"]


def test_registry_service_keeps_aliases_on_loaded_projects() -> None:
    service = RegistryService()
    service.set_registry_paths(
        project_registry_path=Path("registries/projects/examples"),
        data_registry_path=Path("registries/data/examples"),
        project_schema_path=Path("registries/projects/schemas/project.schema.json"),
        data_schema_path=Path("registries/data/schemas/data-package.schema.json"),
    )

    service.load_projects_from_directory()
    project = service.get_project("syntactic-transfer")

    assert project.import_name == "bhaashik.synud"
    assert "synud" in project.aliases.import_names
    assert "transfer-annotations" in project.aliases.native_commands
