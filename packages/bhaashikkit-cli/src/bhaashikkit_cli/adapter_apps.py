from __future__ import annotations

import shlex
import shutil
from pathlib import Path

import typer

from bhaashikkit_core.domain.process import ProcessRequest
from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService
from bhaashikkit_core.services.process_runner import ProcessRunner
from bhaashikkit_cli.adapter_audit import build_adapter_checklist_report, render_adapter_checklist_report
from bhaashikkit_cli.main import (
    _build_registry_service,
    _repo_root,
    _resolve_repo_path,
    create_env,
    doctor_project,
    inspect_env,
    install_project,
    list_env_profiles,
    plan_install,
    show_env_profile,
    show_project,
    show_status,
    sync_env,
    verify_env,
)


def _run_project_command(
    *,
    repo_root: Path,
    argv: list[str],
    execute: bool,
    env: dict[str, str] | None = None,
) -> None:
    command = " ".join(shlex.quote(arg) for arg in argv)
    typer.echo(f"cwd: {repo_root}")
    typer.echo(f"command: {command}")
    if env:
        typer.echo(f"env: {', '.join(f'{key}={value}' for key, value in sorted(env.items()))}")
    if not execute:
        typer.echo("mode: dry-run")
        return

    result = ProcessRunner().run(ProcessRequest(argv=argv, cwd=repo_root, env=env or {}))
    typer.echo("mode: execute")
    typer.echo(f"ok: {result.ok}")
    typer.echo(f"returncode: {result.returncode}")
    if result.stdout:
        typer.echo(f"stdout: {result.stdout.strip()}")
    if result.stderr:
        typer.echo(f"stderr: {result.stderr.strip()}")
    if not result.ok:
        raise typer.Exit(code=1)


def _run_project_workflow(
    *,
    repo_root: Path,
    steps: list[tuple[str, list[str], dict[str, str] | None]],
    execute: bool,
) -> None:
    typer.echo(f"cwd: {repo_root}")
    typer.echo(f"workflow_steps: {len(steps)}")
    for index, (label, argv, env) in enumerate(steps, start=1):
        command = " ".join(shlex.quote(arg) for arg in argv)
        typer.echo(f"step_{index}_label: {label}")
        typer.echo(f"step_{index}_command: {command}")
        if env:
            typer.echo(
                f"step_{index}_env: {', '.join(f'{key}={value}' for key, value in sorted(env.items()))}"
            )

    if not execute:
        typer.echo("mode: dry-run")
        return

    for index, (label, argv, env) in enumerate(steps, start=1):
        typer.echo(f"running_step: {index}/{len(steps)} ({label})")
        result = ProcessRunner().run(ProcessRequest(argv=argv, cwd=repo_root, env=env or {}))
        typer.echo(f"step_{index}_ok: {result.ok}")
        typer.echo(f"step_{index}_returncode: {result.returncode}")
        if result.stdout:
            typer.echo(f"step_{index}_stdout: {result.stdout.strip()}")
        if result.stderr:
            typer.echo(f"step_{index}_stderr: {result.stderr.strip()}")
        if not result.ok:
            raise typer.Exit(code=1)

    typer.echo("mode: execute")


def _load_project(project_id: str, projects_dir: Path | None = None):
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    return registry_service.get_project(project_id)


def _load_profiles():
    service = EnvironmentProfileService()
    return service.load_profiles_from_directory(
        directory=_repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )


def build_project_adapter_app(*, project_id: str, help_text: str) -> typer.Typer:
    app = typer.Typer(help=help_text, no_args_is_help=True)

    @app.command("version")
    def version() -> None:
        """Show the BhaashikKit CLI version."""
        from bhaashikkit_cli import __version__

        typer.echo(__version__)

    @app.command("show")
    def show(
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
    ) -> None:
        """Show registry metadata for the adapter project."""
        show_project(project_id, projects_dir=projects_dir)

    @app.command("doctor")
    def doctor(
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
    ) -> None:
        """Inspect repository and layout paths for the adapter project."""
        doctor_project(project_id, projects_dir=projects_dir)

    @app.command("profiles")
    def profiles(
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
    ) -> None:
        """List environment profiles and highlight entries for the adapter project."""
        list_env_profiles(profiles_dir=profiles_dir, details=True)

    @app.command("show-profile")
    def profile(
        profile_id: str,
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
    ) -> None:
        """Show detailed metadata for one adapter-project profile."""
        show_env_profile(project_id, profile_id, profiles_dir=profiles_dir)

    @app.command("plan-install")
    def adapter_plan_install(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to use."),
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
    ) -> None:
        """Build an install plan for the adapter project."""
        plan_install(project_id, profile_id, projects_dir=projects_dir, profiles_dir=profiles_dir)

    @app.command("create-env")
    def adapter_create_env(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to use."),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        execute: bool = typer.Option(
            False,
            "--execute",
            help="Run the commands instead of only printing them.",
        ),
    ) -> None:
        """Render or execute the create step for the adapter project."""
        create_env(project_id, profile_id, profiles_dir=profiles_dir, execute=execute)

    @app.command("sync-env")
    def adapter_sync_env(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to use."),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        execute: bool = typer.Option(
            False,
            "--execute",
            help="Run the commands instead of only printing them.",
        ),
    ) -> None:
        """Render or execute the sync step for the adapter project."""
        sync_env(project_id, profile_id, profiles_dir=profiles_dir, execute=execute)

    @app.command("verify-env")
    def adapter_verify_env(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to use."),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        execute: bool = typer.Option(
            False,
            "--execute",
            help="Run the commands instead of only printing them.",
        ),
    ) -> None:
        """Render or execute the verify step for the adapter project."""
        verify_env(project_id, profile_id, profiles_dir=profiles_dir, execute=execute)

    @app.command("inspect-env")
    def adapter_inspect_env(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to inspect."),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        state_root: Path | None = typer.Option(
            None,
            "--state-root",
            help="Directory where BhaashikKit persists environment and install state.",
        ),
        persist: bool = typer.Option(
            False,
            "--persist",
            help="Persist the inspected snapshot under the state root.",
        ),
    ) -> None:
        """Inspect the adapter-project environment."""
        inspect_env(
            project_id,
            profile_id,
            profiles_dir=profiles_dir,
            state_root=state_root,
            persist=persist,
        )

    @app.command("status")
    def adapter_status(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to inspect."),
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        run_limit: int = typer.Option(
            3,
            "--run-limit",
            min=1,
            help="Maximum number of recent install runs to summarize.",
        ),
        state_root: Path | None = typer.Option(
            None,
            "--state-root",
            help="Directory where BhaashikKit persists environment and install state.",
        ),
    ) -> None:
        """Show the combined operational status for the adapter project."""
        show_status(
            project_id,
            profile_id=profile_id,
            projects_dir=projects_dir,
            profiles_dir=profiles_dir,
            run_limit=run_limit,
            state_root=state_root,
        )

    @app.command("install")
    def adapter_install(
        profile_id: str = typer.Option(..., "--profile", help="Environment profile to use."),
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
        profiles_dir: Path | None = typer.Option(
            None,
            "--profiles-dir",
            help="Directory containing environment profile TOML entries.",
        ),
        execute: bool = typer.Option(
            False,
            "--execute",
            help="Run create, sync, and verify steps instead of only printing the plan.",
        ),
        skip_create: bool = typer.Option(False, "--skip-create", help="Skip the create step."),
        skip_sync: bool = typer.Option(False, "--skip-sync", help="Skip the sync step."),
        skip_verify: bool = typer.Option(False, "--skip-verify", help="Skip the verify step."),
        verify_only: bool = typer.Option(
            False,
            "--verify-only",
            help="Run or render only the verify step.",
        ),
        state_root: Path | None = typer.Option(
            None,
            "--state-root",
            help="Directory where BhaashikKit should persist environment and install state.",
        ),
    ) -> None:
        """Run the shared install flow for the adapter project."""
        install_project(
            project_id,
            profile_id=profile_id,
            projects_dir=projects_dir,
            profiles_dir=profiles_dir,
            execute=execute,
            skip_create=skip_create,
            skip_sync=skip_sync,
            skip_verify=skip_verify,
            verify_only=verify_only,
            state_root=state_root,
        )

    @app.command("checklist")
    def checklist(
        projects_dir: Path | None = typer.Option(
            None,
            "--projects-dir",
            help="Directory containing project registry TOML entries.",
        ),
    ) -> None:
        """Show assimilation checklist status for the adapter project."""
        project = _load_project(project_id, projects_dir=projects_dir)
        repo_root = _resolve_repo_path(project.repository_path)
        profiles = [profile for profile in _load_profiles() if profile.project_id == project_id]
        report = build_adapter_checklist_report(project=project, profiles=profiles, repo_root=repo_root)
        typer.echo("\n".join(render_adapter_checklist_report(report)))

    return app


morph_app = build_project_adapter_app(
    project_id="morph",
    help_text="BhaashikKit adapter CLI for the Bhaashik Morph project.",
)

py_client_app = build_project_adapter_app(
    project_id="py-client",
    help_text="BhaashikKit adapter CLI for the Bhaashik Py Client project.",
)


@morph_app.command("monodix-assets")
def morph_monodix_assets(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the key offline monodix assets and upstream Apertium reference outputs."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("morph")
    repo_root = _resolve_repo_path(project.repository_path)

    hindi_reference = repo_root / "input" / "hindi" / "apertium-hin.hin.dix"
    build_template = repo_root / "configs" / "apertium-build.template.toml"
    bhojpuri_report = repo_root / "reports" / "APERTIUM_BHOJPURI_COMPARISON_2026-04-09.md"
    multi_language_report = repo_root / "reports" / "APERTIUM_MULTI_LANGUAGE_COMPARISON_2026-04-09.md"
    upstream_output_dir = (repo_root.parent / "ApertiumDataCreator" / "output").resolve()
    upstream_outputs = sorted(path.name for path in upstream_output_dir.glob("*.dix")) if upstream_output_dir.exists() else []

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"hindi_reference_dix: {hindi_reference}",
        f"hindi_reference_exists: {hindi_reference.exists()}",
        f"build_template: {build_template}",
        f"build_template_exists: {build_template.exists()}",
        f"bhojpuri_comparison_report: {bhojpuri_report}",
        f"bhojpuri_comparison_report_exists: {bhojpuri_report.exists()}",
        f"multi_language_comparison_report: {multi_language_report}",
        f"multi_language_comparison_report_exists: {multi_language_report.exists()}",
        f"upstream_apertium_output_dir: {upstream_output_dir}",
        f"upstream_apertium_output_dir_exists: {upstream_output_dir.exists()}",
        f"upstream_apertium_outputs: {', '.join(upstream_outputs) if upstream_outputs else '-'}",
    ]
    typer.echo("\n".join(lines))


@morph_app.command("build-template-monodix")
def morph_build_template_monodix(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the build command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the default Morph monodix build template command."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=[
            "python",
            "-m",
            "bhaashik_morph.cli.main",
            "build-monodix",
            "--config",
            "configs/apertium-build.template.toml",
        ],
        execute=execute,
        env={"PYTHONPATH": "src"},
    )


@morph_app.command("validate-reference-dix")
def morph_validate_reference_dix(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the validation command instead of only printing it.",
    ),
    lt_comp: bool = typer.Option(
        False,
        "--lt-comp",
        help="Also request lt-comp validation.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute validation for the verified Hindi reference monodix."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "validate-dix",
        "input/hindi/apertium-hin.hin.dix",
    ]
    if lt_comp:
        argv.append("--lt-comp")
    _run_project_command(repo_root=repo_root, argv=argv, execute=execute, env={"PYTHONPATH": "src"})


@morph_app.command("audit-hindi-notation")
def morph_audit_hindi_notation(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the notation audit instead of only printing the command.",
    ),
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output report path relative to the Morph repository.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the Morph Hindi notation audit workflow."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "audit-hindi-notation",
    ]
    if output is not None:
        argv.extend(["--output", str(output)])
    _run_project_command(repo_root=repo_root, argv=argv, execute=execute, env={"PYTHONPATH": "src"})


@morph_app.command("compare-upstream-dix")
def morph_compare_upstream_dix(
    built_dix: Path,
    upstream_name: str = typer.Option(
        "bhojpuri-monodix.dix",
        "--upstream-name",
        help="Filename from the sibling ApertiumDataCreator/output directory.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the comparison instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute semantic comparison against a sibling Apertium reference .dix."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    upstream_output_dir = (repo_root.parent / "ApertiumDataCreator" / "output").resolve()
    argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "compare-dix",
        str(built_dix),
        str(upstream_output_dir / upstream_name),
    ]
    _run_project_command(repo_root=repo_root, argv=argv, execute=execute, env={"PYTHONPATH": "src"})


@morph_app.command("parity-workflow")
def morph_parity_workflow(
    output: Path = typer.Option(
        Path("output/bhojpuri-monodix.dix"),
        "--output",
        help="Built .dix output path relative to the Morph repository.",
    ),
    config: Path = typer.Option(
        Path("configs/apertium-build.template.toml"),
        "--config",
        help="Build config path relative to the Morph repository.",
    ),
    upstream_name: str = typer.Option(
        "bhojpuri-monodix.dix",
        "--upstream-name",
        help="Sibling Apertium reference file from ApertiumDataCreator/output.",
    ),
    lt_comp: bool = typer.Option(
        False,
        "--lt-comp",
        help="Include lt-comp validation in the validation step.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the full build/validate/compare workflow instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the default Bhojpuri parity workflow against upstream Apertium output."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    upstream_output_dir = (repo_root.parent / "ApertiumDataCreator" / "output").resolve()

    validate_argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "validate-dix",
        str(output),
    ]
    if lt_comp:
        validate_argv.append("--lt-comp")

    steps = [
        (
            "build-template-monodix",
            [
                "python",
                "-m",
                "bhaashik_morph.cli.main",
                "build-monodix",
                "--config",
                str(config),
                "--output",
                str(output),
            ],
            {"PYTHONPATH": "src"},
        ),
        ("validate-built-dix", validate_argv, {"PYTHONPATH": "src"}),
        (
            "compare-upstream-dix",
            [
                "python",
                "-m",
                "bhaashik_morph.cli.main",
                "compare-dix",
                str(output),
                str(upstream_output_dir / upstream_name),
            ],
            {"PYTHONPATH": "src"},
        ),
    ]
    _run_project_workflow(repo_root=repo_root, steps=steps, execute=execute)


@morph_app.command("package-desktop-release")
def morph_package_desktop_release(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the Morph desktop build and packaging workflow instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented Morph desktop release workflow."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    steps = [
        (
            "build-desktop-client",
            [
                "python",
                "-m",
                "bhaashik_morph.cli.main",
                "build-desktop-client",
            ],
            {"PYTHONPATH": "src"},
        ),
        (
            "package-desktop-release",
            [
                "python",
                "-m",
                "bhaashik_morph.cli.main",
                "package-desktop-release",
            ],
            {"PYTHONPATH": "src"},
        ),
    ]
    _run_project_workflow(repo_root=repo_root, steps=steps, execute=execute)


@morph_app.command("runtime-smoke")
def morph_runtime_smoke(
    dix: Path = typer.Option(
        Path("input/hindi/apertium-hin.hin.dix"),
        "--dix",
        help="Monodix file to use for the runtime smoke workflow.",
    ),
    surface: str = typer.Option(
        "भारत",
        "--surface",
        help="Surface form to analyze.",
    ),
    lemma: str = typer.Option(
        "भारत",
        "--lemma",
        help="Lemma to generate from.",
    ),
    tags: str = typer.Option(
        "np|top|sg",
        "--tags",
        help="Tag bundle to use for generation.",
    ),
    pyfoma: bool = typer.Option(
        False,
        "--pyfoma",
        help="Use the optional PyFoma runtime path for both steps.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the runtime smoke workflow instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute a small analyze-plus-generate runtime workflow against a monodix."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    analyze_argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "analyze-monodix",
        str(dix),
        surface,
    ]
    generate_argv = [
        "python",
        "-m",
        "bhaashik_morph.cli.main",
        "generate-monodix",
        str(dix),
        lemma,
        "--tags",
        tags,
    ]
    if pyfoma:
        analyze_argv.append("--pyfoma")
        generate_argv.append("--pyfoma")

    steps = [
        ("analyze-monodix", analyze_argv, {"PYTHONPATH": "src"}),
        ("generate-monodix", generate_argv, {"PYTHONPATH": "src"}),
    ]
    _run_project_workflow(repo_root=repo_root, steps=steps, execute=execute)


@py_client_app.command("workspace-assets")
def py_client_workspace_assets(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the key frontend, packaging, and integration assets for BhaashikPyClient."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("py-client")
    repo_root = _resolve_repo_path(project.repository_path)

    frontend_dir = repo_root / "src" / "frontend"
    frontend_package_json = frontend_dir / "package.json"
    frontend_lockfile = frontend_dir / "pnpm-lock.yaml"
    linux_packaging = repo_root / "src" / "scripts" / "package-linux.sh"
    windows_packaging = repo_root / "src" / "scripts" / "package-windows.ps1"
    release_doc = repo_root / "docs" / "release" / "packaging.md"
    integration_matrix = repo_root / "docs" / "architecture" / "integration-matrix.md"
    props_overrides = repo_root / "src" / "props_overrides" / "annotation-inventories.toml"
    django_dir = repo_root / "Django"

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"frontend_dir: {frontend_dir}",
        f"frontend_dir_exists: {frontend_dir.exists()}",
        f"frontend_package_json: {frontend_package_json}",
        f"frontend_package_json_exists: {frontend_package_json.exists()}",
        f"frontend_lockfile: {frontend_lockfile}",
        f"frontend_lockfile_exists: {frontend_lockfile.exists()}",
        f"linux_packaging_script: {linux_packaging}",
        f"linux_packaging_script_exists: {linux_packaging.exists()}",
        f"windows_packaging_script: {windows_packaging}",
        f"windows_packaging_script_exists: {windows_packaging.exists()}",
        f"release_packaging_doc: {release_doc}",
        f"release_packaging_doc_exists: {release_doc.exists()}",
        f"integration_matrix: {integration_matrix}",
        f"integration_matrix_exists: {integration_matrix.exists()}",
        f"annotation_override_inventory: {props_overrides}",
        f"annotation_override_inventory_exists: {props_overrides.exists()}",
        f"django_dir: {django_dir}",
        f"django_dir_exists: {django_dir.exists()}",
    ]
    typer.echo("\n".join(lines))


@py_client_app.command("frontend-build")
def py_client_frontend_build(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the frontend build command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the PyClient frontend build command."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["pnpm", "--dir", "src/frontend", "build"],
        execute=execute,
    )


@py_client_app.command("package-linux")
def py_client_package_linux(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the Linux packaging script instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the PyClient Linux packaging workflow."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["bash", "src/scripts/package-linux.sh"],
        execute=execute,
    )


@py_client_app.command("package-windows")
def py_client_package_windows(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the Windows packaging script instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the PyClient Windows packaging workflow."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["pwsh", "-File", "src/scripts/package-windows.ps1"],
        execute=execute,
    )


@py_client_app.command("integration-diagnostics")
def py_client_integration_diagnostics(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the integration diagnostics instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute PyClient integration diagnostics from the repository checkout."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = [
        "python",
        "-c",
        "from bhaashik_py_client.services import IntegrationService; print(IntegrationService().format_diagnostics())",
    ]
    _run_project_command(repo_root=repo_root, argv=argv, execute=execute, env={"PYTHONPATH": "src"})


@py_client_app.command("launch-shell")
def py_client_launch_shell(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the desktop shell instead of only printing the launch command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented desktop shell launch path."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "-m", "bhaashik_py_client"],
        execute=execute,
        env={"PYTHONPATH": "src"},
    )


@py_client_app.command("release-workflow")
def py_client_release_workflow(
    target: str = typer.Option(
        "linux",
        "--target",
        help="Packaging target to prepare.",
        case_sensitive=False,
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the full frontend-plus-packaging workflow instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented PyClient release workflow for one desktop target."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    normalized_target = target.lower()
    if normalized_target not in {"linux", "windows"}:
        raise typer.BadParameter("target must be one of: linux, windows")

    packaging_step = (
        "package-linux",
        ["bash", "src/scripts/package-linux.sh"],
        None,
    )
    if normalized_target == "windows":
        packaging_step = (
            "package-windows",
            ["pwsh", "-File", "src/scripts/package-windows.ps1"],
            None,
        )

    steps = [
        ("frontend-build", ["pnpm", "--dir", "src/frontend", "build"], None),
        packaging_step,
    ]
    _run_project_workflow(repo_root=repo_root, steps=steps, execute=execute)


@py_client_app.command("desktop-readiness")
def py_client_desktop_readiness(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current checkout looks ready for launch and desktop packaging work."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)

    frontend_dir = repo_root / "src" / "frontend"
    frontend_node_modules = frontend_dir / "node_modules"
    frontend_dist = frontend_dir / "dist"
    main_module = repo_root / "src" / "bhaashik_py_client" / "__main__.py"
    fonts_dir = repo_root / "src" / "fonts"
    resources_dir = repo_root / "src" / "resources"
    props_overrides_dir = repo_root / "src" / "props_overrides"
    release_doc = repo_root / "docs" / "release" / "packaging.md"
    ssf_repo = (repo_root.parent / "BhaashikSSFPyAPI").resolve()
    pyalign_repo = (repo_root.parent / "BhaashikPyAlign").resolve()

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"launch_entry_exists: {main_module.exists()}",
        f"frontend_dir_exists: {frontend_dir.exists()}",
        f"frontend_node_modules_exists: {frontend_node_modules.exists()}",
        f"frontend_dist_exists: {frontend_dist.exists()}",
        f"fonts_dir_exists: {fonts_dir.exists()}",
        f"resources_dir_exists: {resources_dir.exists()}",
        f"props_overrides_dir_exists: {props_overrides_dir.exists()}",
        f"release_packaging_doc_exists: {release_doc.exists()}",
        f"sibling_ssf_repo_exists: {ssf_repo.exists()}",
        f"sibling_pyalign_repo_exists: {pyalign_repo.exists()}",
        f"tool_python: {shutil.which('python') is not None}",
        f"tool_pnpm: {shutil.which('pnpm') is not None}",
        f"tool_pyside6_deploy: {shutil.which('pyside6-deploy') is not None}",
        f"tool_pyinstaller: {shutil.which('pyinstaller') is not None}",
    ]

    launch_ready = all(
        [
            main_module.exists(),
            fonts_dir.exists(),
            resources_dir.exists(),
            props_overrides_dir.exists(),
            ssf_repo.exists(),
        ]
    )
    release_ready = all(
        [
            frontend_dir.exists(),
            release_doc.exists(),
            shutil.which("python") is not None,
            shutil.which("pnpm") is not None,
            shutil.which("pyside6-deploy") is not None or shutil.which("pyinstaller") is not None,
        ]
    )
    lines.extend(
        [
            f"launch_ready: {launch_ready}",
            f"release_ready: {release_ready}",
        ]
    )
    typer.echo("\n".join(lines))
