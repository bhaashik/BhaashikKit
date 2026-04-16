from __future__ import annotations

from typer.testing import CliRunner

from bhaashikkit_cli.adapter_apps import morph_app, py_client_app


runner = CliRunner()


def test_morph_adapter_show_routes_to_project_metadata() -> None:
    result = runner.invoke(morph_app, ["show"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "adapter_command: bk-morph" in result.stdout
    assert "import: bhaashik.morph" in result.stdout


def test_morph_adapter_doctor_routes_to_project_layout_checks() -> None:
    result = runner.invoke(morph_app, ["doctor"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "repository_exists: True" in result.stdout


def test_morph_adapter_profile_routes_to_profile_metadata() -> None:
    result = runner.invoke(morph_app, ["show-profile", "dev-uv"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "profile_id: dev-uv" in result.stdout
    assert "backend: uv" in result.stdout


def test_morph_adapter_monodix_assets_surfaces_offline_references() -> None:
    result = runner.invoke(morph_app, ["monodix-assets"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "hindi_reference_exists: True" in result.stdout
    assert "build_template_exists: True" in result.stdout
    assert "upstream_apertium_output_dir_exists: True" in result.stdout
    assert "bhojpuri-monodix.dix" in result.stdout
    assert "magahi-wx.dix" in result.stdout


def test_py_client_adapter_status_routes_to_project_status() -> None:
    result = runner.invoke(py_client_app, ["status", "--profile", "runtime-desktop"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "profile_id: runtime-desktop" in result.stdout
    assert "backend: conda" in result.stdout


def test_py_client_adapter_workspace_assets_surfaces_repo_specific_artifacts() -> None:
    result = runner.invoke(py_client_app, ["workspace-assets"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "frontend_dir_exists: True" in result.stdout
    assert "frontend_package_json_exists: True" in result.stdout
    assert "linux_packaging_script_exists: True" in result.stdout
    assert "release_packaging_doc_exists: True" in result.stdout
    assert "integration_matrix_exists: True" in result.stdout
    assert "django_dir_exists: True" in result.stdout


def test_py_client_adapter_install_dry_run_routes_to_shared_install_flow() -> None:
    result = runner.invoke(py_client_app, ["install", "--profile", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "project_id: py-client" in result.stdout
    assert "profile_id: dev-conda" in result.stdout
