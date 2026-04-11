from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService
from bhaashikkit_core.services.install_service import InstallService
from bhaashikkit_core.services.registry_service import RegistryService


def test_install_service_builds_plan_from_project_and_env_profile() -> None:
    registry_service = RegistryService()
    registry_service.set_registry_paths(
        project_registry_path=Path("registries/projects/examples"),
        data_registry_path=Path("registries/data/examples"),
        project_schema_path=Path("registries/projects/schemas/project.schema.json"),
        data_schema_path=Path("registries/data/schemas/data-package.schema.json"),
    )
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("ssf")

    env_service = EnvironmentProfileService()
    env_service.load_profiles_from_directory(
        directory=Path("profiles/projects"),
        schema_path=Path("profiles/schemas/environment-profile.schema.json"),
    )
    env_profile = env_service.get_profile("ssf", "dev-conda")

    plan = InstallService().create_plan(project, "dev-conda", env_profile=env_profile)

    assert plan.project_id == "ssf"
    assert plan.backend == "conda"
    assert plan.python_version == "3.11"
    assert plan.environment_name == "bhaashik-ssf"
    assert "conda-forge" in plan.conda_channels
    assert "-e ../BhaashikSSFPyAPI" in plan.python_packages
    assert "ssf-sample-corpus" in plan.data_package_ids
    assert "ssf-course-notebooks" in plan.data_package_ids


def test_install_service_falls_back_to_project_profile_when_env_profile_is_missing() -> None:
    registry_service = RegistryService()
    registry_service.set_registry_paths(
        project_registry_path=Path("registries/projects/examples"),
        data_registry_path=Path("registries/data/examples"),
        project_schema_path=Path("registries/projects/schemas/project.schema.json"),
        data_schema_path=Path("registries/data/schemas/data-package.schema.json"),
    )
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("align")

    plan = InstallService().create_plan(project, "dev-uv")

    assert plan.project_id == "align"
    assert plan.backend == "uv"
    assert plan.python_version == "3.12"
    assert plan.environment_root_dir == project.repository_path / ".bhaashikkit" / "envs" / "dev-uv"
    assert plan.python_packages == ["bhaashik-align"]
