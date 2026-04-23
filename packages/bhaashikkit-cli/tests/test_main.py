from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from bhaashikkit_cli.main import app


runner = CliRunner()


def test_list_projects_details_shows_alias_metadata() -> None:
    result = runner.invoke(app, ["list-projects", "--details"])

    assert result.exit_code == 0
    assert "align" in result.stdout
    assert "bhaashik.align" in result.stdout
    assert "bhaashik_pyalign" in result.stdout
    assert "lowres-data" in result.stdout
    assert "bhaashik.lowres_data" in result.stdout


def test_show_project_displays_aliases_and_profiles() -> None:
    result = runner.invoke(app, ["show-project", "syntactic-transfer"])

    assert result.exit_code == 0
    assert "project_id: syntactic-transfer" in result.stdout
    assert "import: bhaashik.synud" in result.stdout
    assert "alias_import_names: synud, bhaashik_synud" in result.stdout
    assert "alias_native_commands: synud, transfer-annotations" in result.stdout


def test_show_project_displays_layout_and_data_metadata() -> None:
    result = runner.invoke(app, ["show-project", "align"])

    assert result.exit_code == 0
    assert "config_paths: -" in result.stdout
    assert "notebook_paths: notebooks" in result.stdout
    assert "example_paths: examples" in result.stdout
    assert "managed_data_paths: tmp" in result.stdout
    assert "required_data: align-parallel-corpus" in result.stdout
    assert "optional_data: align-awesome-model" in result.stdout


def test_show_project_displays_current_native_command_surface() -> None:
    result = runner.invoke(app, ["show-project", "ssf"])

    assert result.exit_code == 0
    assert "native_commands: bhaashik-ssf, bhaashik-ssf-query, bhaashik-ssf-setup" in result.stdout

    result = runner.invoke(app, ["show-project", "lowres-data"])

    assert result.exit_code == 0
    assert "adapter_command: bk-lrldata" in result.stdout
    assert "bhaashik-download-samanantar" in result.stdout
    assert "bhaashik-download-nllb" in result.stdout


def test_doctor_project_reports_layout_paths() -> None:
    result = runner.invoke(app, ["doctor-project", "ssf"])

    assert result.exit_code == 0
    assert "project_id: ssf" in result.stdout
    assert "config_paths: src/bhaashik_ssf/config [dir]" in result.stdout
    assert "resource_paths: src/bhaashik_ssf/props [dir]" in result.stdout

    result = runner.invoke(app, ["doctor-project", "align"])

    assert result.exit_code == 0
    assert "notebook_paths: notebooks [dir]" in result.stdout
    assert "managed_data_paths: tmp [dir]" in result.stdout

    result = runner.invoke(app, ["doctor-project", "lowres-data"])

    assert result.exit_code == 0
    assert "config_paths: config [dir]" in result.stdout


def test_adapter_audit_reports_assimilated_project_summary() -> None:
    result = runner.invoke(app, ["adapter-audit"])

    assert result.exit_code == 0
    assert "projects_checked: 9" in result.stdout
    assert "projects_ok: 9" in result.stdout
    assert "projects_needing_work: 0" in result.stdout
    assert "- django: ok:6/6" in result.stdout
    assert "- morph: ok:6/6" in result.stdout
    assert "- py-client: ok:6/6" in result.stdout
    assert "- kg: ok:6/6" in result.stdout
    assert "- lrl-trans: ok:6/6" in result.stdout
    assert "- align: ok:6/6" in result.stdout
    assert "- lowres-data: ok:6/6" in result.stdout
    assert "- ssf: ok:6/6" in result.stdout
    assert "- syntactic-transfer: ok:6/6" in result.stdout


def test_adapter_audit_can_fail_on_issues() -> None:
    result = runner.invoke(app, ["adapter-audit", "--fail-on-issues"])

    assert result.exit_code == 0


def test_doctor_project_fails_for_unknown_project() -> None:
    result = runner.invoke(app, ["doctor-project", "missing-project"])

    assert result.exit_code == 1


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


def test_validate_data_sources_reports_placeholder_registry_issues() -> None:
    result = runner.invoke(app, ["validate-data-sources"])

    assert result.exit_code == 0
    assert "packages_checked: 12" in result.stdout
    assert "packages_with_issues: 0" in result.stdout


def test_validate_data_sources_can_fail_on_issues() -> None:
    result = runner.invoke(app, ["validate-data-sources", "--fail-on-issues"])

    assert result.exit_code == 0


def test_deployment_status_lists_all_tracks() -> None:
    result = runner.invoke(app, ["deploy", "status"])

    assert result.exit_code == 0
    assert "wheelhouse_dir:" in result.stdout
    assert "editable: supported today" in result.stdout
    assert "wheelhouse: being set up" in result.stdout
    assert "devpi: being set up" in result.stdout
    assert "github-releases: being set up" in result.stdout
    assert "ci-cd: being set up" in result.stdout


def test_deployment_editable_shows_setup_commands() -> None:
    result = runner.invoke(app, ["deploy", "editable"])

    assert result.exit_code == 0
    assert "uv sync" in result.stdout
    assert "python -m pip install -e packages/bhaashikkit-core" in result.stdout
    assert "python -m pip install -e packages/bhaashikkit-cli" in result.stdout


def test_deployment_wheelhouse_shows_setup_commands() -> None:
    result = runner.invoke(app, ["deploy", "wheelhouse"])

    assert result.exit_code == 0
    assert "python -m build --wheel --outdir" in result.stdout
    assert "mkdir -p" in result.stdout


def test_deployment_wheelhouse_build_reports_built_packages(tmp_path: Path, monkeypatch) -> None:
    from bhaashikkit_cli import deployment as deployment_module

    built_commands: list[list[str]] = []

    def fake_run(command: list[str], check: bool) -> None:
        built_commands.append(command)
        assert check is True

    monkeypatch.setattr(deployment_module, "_workspace_member_paths", lambda: [Path("/tmp/core"), Path("/tmp/cli")])
    monkeypatch.setattr(deployment_module.subprocess, "run", fake_run)

    result = runner.invoke(
        app,
        [
            "deploy",
            "wheelhouse-build",
            "--wheelhouse-dir",
            str(tmp_path / "wheelhouse"),
        ],
    )

    assert result.exit_code == 0
    assert "workspace_packages_built: 2" in result.stdout
    assert "- /tmp/core" in result.stdout
    assert "- /tmp/cli" in result.stdout
    assert len(built_commands) == 2
    assert built_commands[0][:4] == ["python", "-m", "build", "--wheel"]


def test_plan_data_install_displays_local_install_metadata(tmp_path: Path) -> None:
    source_zip = tmp_path / "sample.zip"
    import zipfile

    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    data_dir = tmp_path / "data-registry"
    data_dir.mkdir()
    (data_dir / "local-sample.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'package_id = "local-sample"',
                'display_name = "Local Sample"',
                'version = "1.0.0"',
                'package_type = "dataset"',
                f'source_urls = ["{source_zip.as_posix()}"]',
                "",
                "[install]",
                'destination = "datasets/local-sample/1.0.0"',
                'unpack = "zip"',
            ]
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "plan-data-install",
            "local-sample",
            "--data-dir",
            str(data_dir),
            "--data-root",
            str(tmp_path / "data-root"),
            "--cache-root",
            str(tmp_path / "cache-root"),
        ],
    )

    assert result.exit_code == 0
    assert "package_id: local-sample" in result.stdout
    assert "source_kind: local-file" in result.stdout
    assert "supported_for_execute: True" in result.stdout


def test_install_data_execute_materializes_local_archive(tmp_path: Path) -> None:
    source_zip = tmp_path / "sample.zip"
    import zipfile

    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    data_dir = tmp_path / "data-registry"
    data_dir.mkdir()
    (data_dir / "local-sample.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'package_id = "local-sample"',
                'display_name = "Local Sample"',
                'version = "1.0.0"',
                'package_type = "dataset"',
                f'source_urls = ["{source_zip.as_posix()}"]',
                "",
                "[install]",
                'destination = "datasets/local-sample/1.0.0"',
                'unpack = "zip"',
            ]
        ),
        encoding="utf-8",
    )
    data_root = tmp_path / "data-root"
    cache_root = tmp_path / "cache-root"

    result = runner.invoke(
        app,
        [
            "install-data",
            "local-sample",
            "--data-dir",
            str(data_dir),
            "--data-root",
            str(data_root),
            "--cache-root",
            str(cache_root),
            "--execute",
        ],
    )

    assert result.exit_code == 0
    assert "ok: True" in result.stdout
    assert (data_root / "datasets" / "local-sample" / "1.0.0" / "payload" / "example.txt").exists()
    assert (data_root / "datasets" / "local-sample" / "1.0.0" / "bhaashikkit-data.json").exists()


def test_plan_data_install_marks_remote_registry_package_as_executable() -> None:
    result = runner.invoke(app, ["plan-data-install", "lrl-trans-base-model"])

    assert result.exit_code == 0
    assert "package_id: lrl-trans-base-model" in result.stdout
    assert "source_kind: remote-url" in result.stdout
    assert "supported_for_execute: True" in result.stdout
    assert "checksum_status: resolved" in result.stdout


def test_plan_data_install_strict_checksum_blocks_placeholder_remote_package() -> None:
    result = runner.invoke(app, ["plan-data-install", "align-awesome-model", "--strict-checksum"])

    assert result.exit_code == 0
    assert "package_id: align-awesome-model" in result.stdout
    assert "checksum_status: resolved" in result.stdout
    assert "strict_checksum: True" in result.stdout
    assert "supported_for_execute: True" in result.stdout


def test_plan_project_data_lists_required_and_optional_packages(tmp_path: Path) -> None:
    import zipfile

    source_zip = tmp_path / "sample.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    projects_dir = tmp_path / "projects"
    data_dir = tmp_path / "data"
    projects_dir.mkdir()
    data_dir.mkdir()

    (projects_dir / "demo.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'display_name = "Demo Project"',
                "",
                "[repository]",
                'name = "DemoRepo"',
                'path = "../DemoRepo"',
                "",
                "[package]",
                'distribution_name = "bhaashik-demo"',
                'import_name = "bhaashik.demo"',
                "",
                "[[profiles]]",
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                "",
                "[data_packages]",
                'required = ["demo-required"]',
                'optional = ["demo-optional"]',
            ]
        ),
        encoding="utf-8",
    )
    for package_id in ("demo-required", "demo-optional"):
        (data_dir / f"{package_id}.toml").write_text(
            "\n".join(
                [
                    'schema_version = "0.1"',
                    f'package_id = "{package_id}"',
                    f'display_name = "{package_id}"',
                    'version = "1.0.0"',
                    'package_type = "dataset"',
                    f'source_urls = ["{source_zip.as_posix()}"]',
                    "",
                    "[install]",
                    f'destination = "datasets/{package_id}/1.0.0"',
                    'unpack = "zip"',
                ]
            ),
            encoding="utf-8",
        )

    result = runner.invoke(
        app,
        [
            "plan-project-data",
            "demo",
            "--projects-dir",
            str(projects_dir),
            "--data-dir",
            str(data_dir),
            "--include-optional",
            "--data-root",
            str(tmp_path / "data-root"),
            "--cache-root",
            str(tmp_path / "cache-root"),
        ],
    )

    assert result.exit_code == 0
    assert "project_id: demo" in result.stdout
    assert "package_ids: demo-required, demo-optional" in result.stdout
    assert "- demo-required: local-file:missing:True" in result.stdout
    assert "- demo-optional: local-file:missing:True" in result.stdout


def test_install_project_data_execute_materializes_required_packages(tmp_path: Path) -> None:
    import zipfile

    source_zip = tmp_path / "sample.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    projects_dir = tmp_path / "projects"
    data_dir = tmp_path / "data"
    projects_dir.mkdir()
    data_dir.mkdir()

    (projects_dir / "demo.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'display_name = "Demo Project"',
                "",
                "[repository]",
                'name = "DemoRepo"',
                'path = "../DemoRepo"',
                "",
                "[package]",
                'distribution_name = "bhaashik-demo"',
                'import_name = "bhaashik.demo"',
                "",
                "[[profiles]]",
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                "",
                "[data_packages]",
                'required = ["demo-required"]',
                'optional = ["demo-optional"]',
            ]
        ),
        encoding="utf-8",
    )
    for package_id in ("demo-required", "demo-optional"):
        (data_dir / f"{package_id}.toml").write_text(
            "\n".join(
                [
                    'schema_version = "0.1"',
                    f'package_id = "{package_id}"',
                    f'display_name = "{package_id}"',
                    'version = "1.0.0"',
                    'package_type = "dataset"',
                    f'source_urls = ["{source_zip.as_posix()}"]',
                    "",
                    "[install]",
                    f'destination = "datasets/{package_id}/1.0.0"',
                    'unpack = "zip"',
                ]
            ),
            encoding="utf-8",
        )

    data_root = tmp_path / "data-root"
    result = runner.invoke(
        app,
        [
            "install-project-data",
            "demo",
            "--projects-dir",
            str(projects_dir),
            "--data-dir",
            str(data_dir),
            "--data-root",
            str(data_root),
            "--cache-root",
            str(tmp_path / "cache-root"),
            "--execute",
        ],
    )

    assert result.exit_code == 0
    assert "project_id: demo" in result.stdout
    assert "package_id: demo-required" in result.stdout
    assert (data_root / "datasets" / "demo-required" / "1.0.0" / "payload" / "example.txt").exists()
    assert not (data_root / "datasets" / "demo-optional").exists()


def test_bootstrap_project_dry_run_combines_env_and_data_plan(tmp_path: Path) -> None:
    import zipfile

    source_zip = tmp_path / "sample.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    projects_dir = tmp_path / "projects"
    data_dir = tmp_path / "data"
    profiles_dir = tmp_path / "profiles"
    projects_dir.mkdir()
    data_dir.mkdir()
    (profiles_dir / "demo").mkdir(parents=True)

    (projects_dir / "demo.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'display_name = "Demo Project"',
                "",
                "[repository]",
                'name = "DemoRepo"',
                f'path = "{tmp_path.as_posix()}"',
                "",
                "[package]",
                'distribution_name = "bhaashik-demo"',
                'import_name = "bhaashik.demo"',
                "",
                "[[profiles]]",
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                "",
                "[data_packages]",
                'required = ["demo-required"]',
                'optional = ["demo-optional"]',
            ]
        ),
        encoding="utf-8",
    )
    for package_id in ("demo-required", "demo-optional"):
        (data_dir / f"{package_id}.toml").write_text(
            "\n".join(
                [
                    'schema_version = "0.1"',
                    f'package_id = "{package_id}"',
                    f'display_name = "{package_id}"',
                    'version = "1.0.0"',
                    'package_type = "dataset"',
                    f'source_urls = ["{source_zip.as_posix()}"]',
                    "",
                    "[install]",
                    f'destination = "datasets/{package_id}/1.0.0"',
                    'unpack = "zip"',
                ]
            ),
            encoding="utf-8",
        )

    (profiles_dir / "demo" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{(tmp_path / "env").as_posix()}"',
                'environment_name = "demo-env"',
                "",
                "[commands]",
                'create = ["python -c \\"print(\'create-ok\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "bootstrap-project",
            "demo",
            "--profile",
            "dev-uv",
            "--projects-dir",
            str(projects_dir),
            "--data-dir",
            str(data_dir),
            "--profiles-dir",
            str(profiles_dir),
            "--include-optional-data",
            "--data-root",
            str(tmp_path / "data-root"),
            "--cache-root",
            str(tmp_path / "cache-root"),
        ],
    )

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "selected_steps: create, sync, verify" in result.stdout
    assert "data_packages: demo-required, demo-optional" in result.stdout
    assert "data_plan:" in result.stdout


def test_bootstrap_project_execute_runs_env_and_data(tmp_path: Path) -> None:
    import zipfile

    source_zip = tmp_path / "sample.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("payload/example.txt", "payload")

    projects_dir = tmp_path / "projects"
    data_dir = tmp_path / "data"
    profiles_dir = tmp_path / "profiles"
    env_root = tmp_path / "env"
    state_root = tmp_path / "state"
    projects_dir.mkdir()
    data_dir.mkdir()
    (profiles_dir / "demo").mkdir(parents=True)

    (projects_dir / "demo.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'display_name = "Demo Project"',
                "",
                "[repository]",
                'name = "DemoRepo"',
                f'path = "{tmp_path.as_posix()}"',
                "",
                "[package]",
                'distribution_name = "bhaashik-demo"',
                'import_name = "bhaashik.demo"',
                "",
                "[[profiles]]",
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                "",
                "[data_packages]",
                'required = ["demo-required"]',
            ]
        ),
        encoding="utf-8",
    )
    (data_dir / "demo-required.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'package_id = "demo-required"',
                'display_name = "demo-required"',
                'version = "1.0.0"',
                'package_type = "dataset"',
                f'source_urls = ["{source_zip.as_posix()}"]',
                "",
                "[install]",
                'destination = "datasets/demo-required/1.0.0"',
                'unpack = "zip"',
            ]
        ),
        encoding="utf-8",
    )
    (profiles_dir / "demo" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "demo"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{env_root.as_posix()}"',
                'environment_name = "demo-env"',
                "",
                "[commands]",
                'create = ["python -c \\"from pathlib import Path; root = Path(r\'{env_root}\'); (root / \'bin\').mkdir(parents=True, exist_ok=True); (root / \'bin\' / \'python\').write_text(\'\'); (root / \'pyvenv.cfg\').write_text(\'\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "bootstrap-project",
            "demo",
            "--profile",
            "dev-uv",
            "--projects-dir",
            str(projects_dir),
            "--data-dir",
            str(data_dir),
            "--profiles-dir",
            str(profiles_dir),
            "--data-root",
            str(tmp_path / "data-root"),
            "--cache-root",
            str(tmp_path / "cache-root"),
            "--state-root",
            str(state_root),
            "--execute",
        ],
    )

    assert result.exit_code == 0
    assert "mode: execute" in result.stdout
    assert "summary_env_ok: True" in result.stdout
    assert "summary_data_ok: True" in result.stdout
    assert "summary_run_id: " in result.stdout
    assert "summary_run_path: " in result.stdout
    assert (tmp_path / "data-root" / "datasets" / "demo-required" / "1.0.0" / "payload" / "example.txt").exists()

    run_id = None
    for line in result.stdout.splitlines():
        if line.startswith("summary_run_id: "):
            run_id = line.split(": ", 1)[1]
            break

    assert run_id is not None
    show_result = runner.invoke(
        app,
        ["show-install-run", "demo", run_id, "--state-root", str(state_root)],
    )
    assert show_result.exit_code == 0
    assert "selected_steps: create, sync, verify, data:demo-required" in show_result.stdout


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


def test_inspect_env_displays_backend_native_env_details() -> None:
    result = runner.invoke(app, ["inspect-env", "ssf", "dev-conda"])

    assert result.exit_code == 0
    assert "project_id: ssf" in result.stdout
    assert "backend: conda" in result.stdout
    assert "environment_root_dir: .bhaashikkit/envs/ssf/dev-conda" in result.stdout
    assert "python_executable: .bhaashikkit/envs/ssf/dev-conda/bin/python" in result.stdout
    assert "inspection_exists: False" in result.stdout
    assert "snapshot_changed: " in result.stdout
    assert "snapshot_path: " in result.stdout


def test_inspect_env_supports_no_persist_mode() -> None:
    result = runner.invoke(app, ["inspect-env", "align", "dev-uv", "--no-persist"])

    assert result.exit_code == 0
    assert "snapshot_path: -" in result.stdout


def test_show_env_state_reads_persisted_snapshot(tmp_path: Path) -> None:
    state_root = tmp_path / "state"
    inspect_result = runner.invoke(
        app,
        ["inspect-env", "align", "dev-uv", "--state-root", str(state_root)],
    )
    assert inspect_result.exit_code == 0

    first_snapshot_path = None
    for line in inspect_result.stdout.splitlines():
        if line.startswith("snapshot_path: "):
            first_snapshot_path = Path(line.split(": ", 1)[1])
            break
    first_snapshot_text = first_snapshot_path.read_text(encoding="utf-8") if first_snapshot_path else None

    result = runner.invoke(
        app,
        ["show-env-state", "align", "dev-uv", "--state-root", str(state_root)],
    )

    assert result.exit_code == 0
    assert "project_id: align" in result.stdout
    assert "profile_id: dev-uv" in result.stdout
    assert "backend: uv" in result.stdout
    assert "live_exists: False" in result.stdout
    assert "live_changed_since_snapshot: false" in result.stdout
    assert "snapshot_path: " in result.stdout
    assert first_snapshot_path is not None
    assert first_snapshot_path.read_text(encoding="utf-8") == first_snapshot_text


def test_show_env_state_fails_when_snapshot_is_missing() -> None:
    result = runner.invoke(app, ["show-env-state", "missing-project", "missing-profile"])

    assert result.exit_code == 1


def test_inspect_env_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["inspect-env", "ssf", "missing-profile"])

    assert result.exit_code == 1


def test_install_dry_run_displays_create_sync_and_verify_steps() -> None:
    result = runner.invoke(app, ["install", "ssf", "--profile", "dev-conda"])

    assert result.exit_code == 0
    assert "mode: dry-run" in result.stdout
    assert "project_id: ssf" in result.stdout
    assert "selected_steps: create, sync, verify" in result.stdout
    assert "create_commands:" in result.stdout
    assert "sync_commands:" in result.stdout
    assert "verify_commands:" in result.stdout
    assert "- conda env create -f ../BhaashikSSFPyAPI/environment.yml" in result.stdout


def test_install_verify_only_limits_dry_run_to_verify_step() -> None:
    result = runner.invoke(app, ["install", "align", "--profile", "dev-uv", "--verify-only"])

    assert result.exit_code == 0
    assert "selected_steps: verify" in result.stdout
    assert "verify_commands:" in result.stdout
    assert "create_commands:" not in result.stdout
    assert "sync_commands:" not in result.stdout


def test_install_skip_flags_filter_selected_steps() -> None:
    result = runner.invoke(
        app,
        ["install", "ssf", "--profile", "dev-conda", "--skip-create", "--skip-verify"],
    )

    assert result.exit_code == 0
    assert "selected_steps: sync" in result.stdout
    assert "sync_commands:" in result.stdout
    assert "create_commands:" not in result.stdout
    assert "verify_commands:" not in result.stdout


def test_install_fails_for_unknown_project() -> None:
    result = runner.invoke(app, ["install", "missing-project", "--profile", "dev-conda"])

    assert result.exit_code == 1


def test_install_fails_for_unknown_profile() -> None:
    result = runner.invoke(app, ["install", "ssf", "--profile", "missing-profile"])

    assert result.exit_code == 1


def test_install_fails_when_all_steps_are_skipped() -> None:
    result = runner.invoke(
        app,
        ["install", "ssf", "--profile", "dev-conda", "--skip-create", "--skip-sync", "--skip-verify"],
    )

    assert result.exit_code != 0


def test_install_execute_reports_environment_state_changes(tmp_path: Path) -> None:
    env_root = tmp_path / "align-exec-env"
    profiles_dir = tmp_path / "profiles"
    state_root = tmp_path / "state"
    (profiles_dir / "align").mkdir(parents=True)
    (profiles_dir / "align" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "align"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{env_root.as_posix()}"',
                'environment_name = "bhaashik-pyalign"',
                'description = "Temporary execute-test profile"',
                "",
                "[commands]",
                'create = ["python -c \\"from pathlib import Path; root = Path(r\'{env_root}\'); (root / \'bin\').mkdir(parents=True, exist_ok=True); (root / \'bin\' / \'python\').write_text(\'\'); (root / \'pyvenv.cfg\').write_text(\'\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        [
            "install",
            "align",
            "--profile",
            "dev-uv",
            "--profiles-dir",
            str(profiles_dir),
            "--state-root",
            str(state_root),
            "--execute",
        ],
    )

    assert result.exit_code == 0
    assert "mode: execute" in result.stdout
    assert "state_before_exists: " in result.stdout
    assert "step: create" in result.stdout
    assert "  state_exists: True" in result.stdout
    assert "summary_state_after_exists: True" in result.stdout
    assert "summary_run_id: " in result.stdout
    assert "summary_run_path: " in result.stdout


def test_show_install_run_reads_persisted_run_record(tmp_path: Path) -> None:
    env_root = tmp_path / "align-run-env"
    profiles_dir = tmp_path / "profiles"
    state_root = tmp_path / "state"
    (profiles_dir / "align").mkdir(parents=True)
    (profiles_dir / "align" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "align"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{env_root.as_posix()}"',
                'environment_name = "bhaashik-pyalign"',
                'description = "Temporary run-record profile"',
                "",
                "[commands]",
                'create = ["python -c \\"from pathlib import Path; root = Path(r\'{env_root}\'); (root / \'bin\').mkdir(parents=True, exist_ok=True); (root / \'bin\' / \'python\').write_text(\'\'); (root / \'pyvenv.cfg\').write_text(\'\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    install_result = runner.invoke(
        app,
        [
            "install",
            "align",
            "--profile",
            "dev-uv",
            "--profiles-dir",
            str(profiles_dir),
            "--state-root",
            str(state_root),
            "--execute",
        ],
    )
    assert install_result.exit_code == 0

    run_id = None
    for line in install_result.stdout.splitlines():
        if line.startswith("summary_run_id: "):
            run_id = line.split(": ", 1)[1]
            break

    assert run_id is not None
    show_result = runner.invoke(
        app,
        ["show-install-run", "align", run_id, "--state-root", str(state_root)],
    )

    assert show_result.exit_code == 0
    assert f"run_id: {run_id}" in show_result.stdout
    assert "project_id: align" in show_result.stdout
    assert "backend: uv" in show_result.stdout
    assert "selected_steps: create, sync, verify" in show_result.stdout


def test_list_install_runs_lists_persisted_run_records(tmp_path: Path) -> None:
    env_root = tmp_path / "align-list-env"
    profiles_dir = tmp_path / "profiles"
    state_root = tmp_path / "state"
    (profiles_dir / "align").mkdir(parents=True)
    (profiles_dir / "align" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "align"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{env_root.as_posix()}"',
                'environment_name = "bhaashik-pyalign"',
                'description = "Temporary list-run profile"',
                "",
                "[commands]",
                'create = ["python -c \\"from pathlib import Path; root = Path(r\'{env_root}\'); (root / \'bin\').mkdir(parents=True, exist_ok=True); (root / \'bin\' / \'python\').write_text(\'\'); (root / \'pyvenv.cfg\').write_text(\'\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    install_result = runner.invoke(
        app,
        [
            "install",
            "align",
            "--profile",
            "dev-uv",
            "--profiles-dir",
            str(profiles_dir),
            "--state-root",
            str(state_root),
            "--execute",
        ],
    )
    assert install_result.exit_code == 0

    result = runner.invoke(
        app,
        ["list-install-runs", "align", "--limit", "1", "--state-root", str(state_root)],
    )

    assert result.exit_code == 0
    assert "\tdev-uv\tuv\tTrue\tcreate, sync, verify" in result.stdout


def test_status_reports_combined_live_snapshot_and_run_state(tmp_path: Path) -> None:
    env_root = tmp_path / "align-status-env"
    profiles_dir = tmp_path / "profiles"
    state_root = tmp_path / "state"
    (profiles_dir / "align").mkdir(parents=True)
    (profiles_dir / "align" / "dev-uv.toml").write_text(
        "\n".join(
            [
                'schema_version = "0.1"',
                'project_id = "align"',
                'profile_id = "dev-uv"',
                'backend = "uv"',
                'python = "3.12"',
                f'root_dir = "{env_root.as_posix()}"',
                'environment_name = "bhaashik-pyalign"',
                'description = "Temporary status profile"',
                "",
                "[commands]",
                'create = ["python -c \\"from pathlib import Path; root = Path(r\'{env_root}\'); (root / \'bin\').mkdir(parents=True, exist_ok=True); (root / \'bin\' / \'python\').write_text(\'\'); (root / \'pyvenv.cfg\').write_text(\'\')\\""]',
                'sync = ["python -c \\"print(\'sync-ok\')\\""]',
                'verify = ["python -c \\"print(\'verify-ok\')\\""]',
            ]
        ),
        encoding="utf-8",
    )

    install_result = runner.invoke(
        app,
        [
            "install",
            "align",
            "--profile",
            "dev-uv",
            "--profiles-dir",
            str(profiles_dir),
            "--state-root",
            str(state_root),
            "--execute",
        ],
    )
    assert install_result.exit_code == 0

    status_result = runner.invoke(
        app,
        [
            "status",
            "align",
            "--profile",
            "dev-uv",
            "--profiles-dir",
            str(profiles_dir),
            "--state-root",
            str(state_root),
        ],
    )

    assert status_result.exit_code == 0
    assert "project_id: align" in status_result.stdout
    assert "profile_id: dev-uv" in status_result.stdout
    assert "health: ok" in status_result.stdout
    assert "repository_exists: True" in status_result.stdout
    assert "layout_paths_checked: 4" in status_result.stdout
    assert "layout_missing_count: 0" in status_result.stdout
    assert "required_data: align-parallel-corpus" in status_result.stdout
    assert "optional_data: align-awesome-model" in status_result.stdout
    assert "live_exists: True" in status_result.stdout
    assert "recent_runs_count: 1" in status_result.stdout
    assert "recent_runs: " in status_result.stdout
