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


def test_morph_adapter_build_template_monodix_dry_run() -> None:
    result = runner.invoke(morph_app, ["build-template-monodix"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "build-monodix --config configs/apertium-build.template.toml" in result.stdout


def test_morph_adapter_validate_reference_dix_dry_run() -> None:
    result = runner.invoke(morph_app, ["validate-reference-dix", "--lt-comp"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "validate-dix input/hindi/apertium-hin.hin.dix --lt-comp" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout


def test_morph_adapter_audit_hindi_notation_dry_run() -> None:
    result = runner.invoke(morph_app, ["audit-hindi-notation", "--output", "reports/test-audit.txt"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "audit-hindi-notation --output reports/test-audit.txt" in result.stdout


def test_morph_adapter_compare_upstream_dix_dry_run() -> None:
    result = runner.invoke(
        morph_app,
        [
            "compare-upstream-dix",
            "/tmp/built.dix",
            "--upstream-name",
            "magahi-wx.dix",
        ],
    )

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "compare-dix /tmp/built.dix" in result.stdout
    assert "ApertiumDataCreator/output/magahi-wx.dix" in result.stdout


def test_morph_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(morph_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: morph" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=True, web=False)" in result.stdout
    assert "hint_count: 0" in result.stdout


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


def test_py_client_adapter_frontend_build_dry_run() -> None:
    result = runner.invoke(py_client_app, ["frontend-build"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "pnpm --dir src/frontend build" in result.stdout


def test_py_client_adapter_package_linux_dry_run() -> None:
    result = runner.invoke(py_client_app, ["package-linux"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "bash src/scripts/package-linux.sh" in result.stdout


def test_py_client_adapter_package_windows_dry_run() -> None:
    result = runner.invoke(py_client_app, ["package-windows"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "pwsh -File src/scripts/package-windows.ps1" in result.stdout


def test_py_client_adapter_integration_diagnostics_dry_run() -> None:
    result = runner.invoke(py_client_app, ["integration-diagnostics"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "from bhaashik_py_client.services import IntegrationService" in result.stdout
    assert "env: PYTHONPATH=src" in result.stdout


def test_py_client_adapter_checklist_reports_ok_status() -> None:
    result = runner.invoke(py_client_app, ["checklist"])

    assert result.exit_code == 0
    assert "project_id: py-client" in result.stdout
    assert "health: ok" in result.stdout
    assert "- profile_registry_alignment: True" in result.stdout
    assert "- ui_metadata_present: True (desktop=True, web=False)" in result.stdout
    assert "hint_count: 0" in result.stdout


def test_py_client_adapter_install_dry_run_routes_to_shared_install_flow() -> None:
    result = runner.invoke(py_client_app, ["install", "--profile", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "project_id: py-client" in result.stdout
    assert "profile_id: dev-conda" in result.stdout
