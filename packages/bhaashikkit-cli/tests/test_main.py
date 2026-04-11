from __future__ import annotations

from typer.testing import CliRunner

from bhaashikkit_cli.main import app


runner = CliRunner()


def test_list_projects_details_shows_alias_metadata() -> None:
    result = runner.invoke(app, ["list-projects", "--details"])

    assert result.exit_code == 0
    assert "align" in result.stdout
    assert "bhaashik.align" in result.stdout
    assert "bhaashik_pyalign" in result.stdout


def test_show_project_displays_aliases_and_profiles() -> None:
    result = runner.invoke(app, ["show-project", "syntactic-transfer"])

    assert result.exit_code == 0
    assert "project_id: syntactic-transfer" in result.stdout
    assert "import: bhaashik.synud" in result.stdout
    assert "alias_import_names: synud, bhaashik_synud" in result.stdout
    assert "alias_native_commands: synud, transfer-annotations" in result.stdout


def test_show_project_fails_for_unknown_project() -> None:
    result = runner.invoke(app, ["show-project", "missing-project"])

    assert result.exit_code == 1


def test_list_data_details_shows_install_and_consumer_metadata() -> None:
    result = runner.invoke(app, ["list-data", "--details"])

    assert result.exit_code == 0
    assert "ssf-sample-corpus" in result.stdout
    assert "datasets/ssf-sample-corpus/1.0.0" in result.stdout
    assert "ssf" in result.stdout


def test_show_data_displays_package_metadata() -> None:
    result = runner.invoke(app, ["show-data", "lrl-trans-base-model"])

    assert result.exit_code == 0
    assert "package_id: lrl-trans-base-model" in result.stdout
    assert "type: model" in result.stdout
    assert "install_destination: models/lrl-trans-base-model/1.0.0" in result.stdout
    assert "consumers: lrl-trans" in result.stdout


def test_show_data_fails_for_unknown_package() -> None:
    result = runner.invoke(app, ["show-data", "missing-package"])

    assert result.exit_code == 1


def test_list_env_profiles_details_shows_backend_and_manager_file() -> None:
    result = runner.invoke(app, ["list-env-profiles", "--details"])

    assert result.exit_code == 0
    assert "ssf\tdev-conda\tconda\t3.11" in result.stdout
    assert "../BhaashikSSFPyAPI/environment.yml" in result.stdout
    assert "align\tdev-uv\tuv\t3.12" in result.stdout


def test_show_env_profile_displays_resolver_and_command_metadata() -> None:
    result = runner.invoke(app, ["show-env-profile", "align", "dev-uv"])

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "backend: uv" in result.stdout
    assert "environment_name: bhaashik-pyalign" in result.stdout
    assert "resolver_editable_packages: ../BhaashikPyAlign" in result.stdout
    assert "commands_sync: uv sync --project ../BhaashikPyAlign --extra dev --extra indic" in result.stdout


def test_show_env_profile_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["show-env-profile", "align", "missing-profile"])

    assert result.exit_code == 1


def test_plan_install_displays_combined_project_and_env_profile_metadata() -> None:
    result = runner.invoke(app, ["plan-install", "ssf", "dev-conda"])

    assert result.exit_code == 0
    assert "project_id: ssf" in result.stdout
    assert "backend: conda" in result.stdout
    assert "environment_name: bhaashik-ssf" in result.stdout
    assert "python_packages: tomli>=2.0.0" in result.stdout
    assert "data_packages: ssf-sample-corpus, ssf-course-notebooks" in result.stdout


def test_plan_install_fails_for_unknown_project() -> None:
    result = runner.invoke(app, ["plan-install", "missing-project", "dev-conda"])

    assert result.exit_code == 1


def test_plan_install_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["plan-install", "ssf", "missing-profile"])

    assert result.exit_code == 1


def test_create_env_dry_run_renders_profile_commands() -> None:
    result = runner.invoke(app, ["create-env", "align", "dev-uv"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "action: create" in result.stdout
    assert "- uv venv --python 3.12 .bhaashikkit/envs/align/dev-uv" in result.stdout


def test_sync_env_dry_run_renders_profile_commands() -> None:
    result = runner.invoke(app, ["sync-env", "ssf", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "action: sync" in result.stdout
    assert "- conda env update -f ../BhaashikSSFPyAPI/environment.yml --prune" in result.stdout


def test_create_env_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["create-env", "align", "missing-profile"])

    assert result.exit_code == 1


def test_verify_env_dry_run_renders_profile_commands() -> None:
    result = runner.invoke(app, ["verify-env", "align", "dev-uv"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "action: verify" in result.stdout
    assert '- uv run --project ../BhaashikPyAlign python -c "import bhaashik.align; print(bhaashik.align.__version__)"' in result.stdout


def test_install_dry_run_displays_create_sync_and_verify_steps() -> None:
    result = runner.invoke(app, ["install", "ssf", "--profile", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "project_id: ssf" in result.stdout
    assert "create_commands:" in result.stdout
    assert "sync_commands:" in result.stdout
    assert "verify_commands:" in result.stdout
    assert "- conda env create -f ../BhaashikSSFPyAPI/environment.yml" in result.stdout


def test_install_fails_for_unknown_project() -> None:
    result = runner.invoke(app, ["install", "missing-project", "--profile", "dev-conda"])

    assert result.exit_code == 1


def test_install_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["install", "ssf", "--profile", "missing-profile"])

    assert result.exit_code == 1
