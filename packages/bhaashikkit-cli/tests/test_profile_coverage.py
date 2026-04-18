from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from bhaashikkit_cli.main import app
from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService
from bhaashikkit_core.services.registry_service import RegistryService


runner = CliRunner()


def test_environment_profile_files_cover_registry_declared_profiles() -> None:
    registry_service = RegistryService()
    repo_root = Path(__file__).resolve().parents[3]
    registry_service.set_registry_paths(
        project_registry_path=repo_root / "registries" / "projects" / "examples",
        data_registry_path=repo_root / "registries" / "data" / "examples",
        project_schema_path=repo_root / "registries" / "projects" / "schemas" / "project.schema.json",
        data_schema_path=repo_root / "registries" / "data" / "schemas" / "data-package.schema.json",
    )
    projects = registry_service.load_projects_from_directory()

    profile_service = EnvironmentProfileService()
    profiles = profile_service.load_profiles_from_directory(
        directory=repo_root / "profiles" / "projects",
        schema_path=repo_root / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    declared_profiles = {
        (project.project_id, profile.profile_id)
        for project in projects
        for profile in project.profiles
    }
    loaded_profiles = {(profile.project_id, profile.profile_id) for profile in profiles}

    assert declared_profiles == loaded_profiles


def test_list_env_profiles_includes_full_initial_wave_coverage() -> None:
    result = runner.invoke(app, ["list-env-profiles", "--details"])

    assert result.exit_code == 0
    assert "django\truntime-django\tconda\t3.12\tdjango-main-runtime\t../DjangoCoreExtensibleProject/environment-main.yml" in result.stdout
    assert "morph\tdev-conda\tconda\t3.11\tbhaashik-morph\t../BhaashikMorphologician/pyproject.toml" in result.stdout
    assert "kg\tdev-uv\tuv\t3.11\tbhaashik-kg\t../BhaashikKG/pyproject.toml" in result.stdout
    assert "py-client\truntime-desktop\tconda\t3.13\tbhaashik-py-client-runtime\t../BhaashikPyClient/pyproject.toml" in result.stdout
    assert "syntactic-transfer\tdev-conda\tconda\t3.11\tbhaashik-synud\t../SyntheticWrdAlignedUDTB/environment.yml" in result.stdout


def test_show_env_profile_supports_new_initial_wave_profiles() -> None:
    result = runner.invoke(app, ["show-env-profile", "django", "runtime-django"])

    assert result.exit_code == 0
    assert "project_id: django" in result.stdout
    assert "profile_id: runtime-django" in result.stdout
    assert "backend: conda" in result.stdout
    assert "commands_verify: conda run -p {env_root} python ../DjangoCoreExtensibleProject/manage.py check" in result.stdout

    result = runner.invoke(app, ["show-env-profile", "syntactic-transfer", "dev-uv"])

    assert result.exit_code == 0
    assert "project_id: syntactic-transfer" in result.stdout
    assert "backend: uv" in result.stdout
    assert "environment_name: bhaashik-synud" in result.stdout
    assert "commands_sync: uv sync --project ../SyntheticWrdAlignedUDTB --group dev" in result.stdout

    result = runner.invoke(app, ["show-env-profile", "py-client", "runtime-desktop"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "profile_id: runtime-desktop" in result.stdout
    assert "commands_sync: conda run -p {env_root} pip install ../BhaashikPyClient[release]" in result.stdout
