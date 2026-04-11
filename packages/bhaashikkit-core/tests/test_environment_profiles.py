from __future__ import annotations

from pathlib import Path

from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService


def test_environment_profile_service_loads_conda_and_uv_profiles() -> None:
    service = EnvironmentProfileService()
    profiles = service.load_profiles_from_directory(
        directory=Path("profiles/projects"),
        schema_path=Path("profiles/schemas/environment-profile.schema.json"),
    )

    loaded_ids = {(profile.project_id, profile.profile_id) for profile in profiles}

    assert ("ssf", "dev-conda") in loaded_ids
    assert ("align", "dev-uv") in loaded_ids


def test_environment_profile_service_preserves_profile_metadata() -> None:
    service = EnvironmentProfileService()
    service.load_profiles_from_directory(
        directory=Path("profiles/projects"),
        schema_path=Path("profiles/schemas/environment-profile.schema.json"),
    )

    ssf_profile = service.get_profile("ssf", "dev-conda")
    align_profile = service.get_profile("align", "dev-uv")

    assert ssf_profile.backend == "conda"
    assert ssf_profile.manager_file == Path("../BhaashikSSFPyAPI/environment.yml")
    assert "conda-forge" in ssf_profile.resolver.channels
    assert "-e ../BhaashikSSFPyAPI" in ssf_profile.resolver.python_packages

    assert align_profile.backend == "uv"
    assert align_profile.environment_name == "bhaashik-pyalign"
    assert "../BhaashikPyAlign" in align_profile.resolver.editable_packages
    assert any(command.startswith("uv sync") for command in align_profile.commands.sync)
