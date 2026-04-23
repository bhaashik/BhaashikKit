from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse
from uuid import uuid4

import typer

from bhaashikkit_cli.adapter_audit import build_adapter_checklist_report, render_adapter_audit_summary
from bhaashikkit_cli.deployment import deploy_app
from bhaashikkit_core.backends.conda import CondaEnvironmentBackend
from bhaashikkit_core.backends.uv import UvEnvironmentBackend
from bhaashikkit_core.services.data_package_service import DataPackageService
from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService
from bhaashikkit_core.services.environment_state_service import EnvironmentStateService
from bhaashikkit_core.services.install_service import InstallService
from bhaashikkit_core.services.install_run_state_service import InstallRunStateService
from bhaashikkit_core.services.registry_service import RegistryService

app = typer.Typer(
    help="BhaashikKit general CLI.",
    no_args_is_help=True,
)
app.add_typer(deploy_app, name="deploy")


@app.command()
def version() -> None:
    """Show the BhaashikKit CLI version."""
    from bhaashikkit_cli import __version__

    typer.echo(__version__)


@app.command("list-projects")
def list_projects(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
    details: bool = typer.Option(
        False,
        "--details",
        help="Show canonical import and alias metadata for each project.",
    ),
) -> None:
    """List registered Bhaashik projects from the project registry."""
    service = _build_registry_service(projects_dir=projects_dir)
    projects = service.load_projects_from_directory()
    for project in projects:
        if details:
            alias_imports = _format_aliases(project.aliases.import_names)
            typer.echo(
                f"{project.project_id}\t{project.display_name}\t{project.package_name}"
                f"\t{project.import_name}\t{alias_imports}"
            )
            continue

        typer.echo(f"{project.project_id}\t{project.display_name}\t{project.package_name}")


@app.command("show-project")
def show_project(
    project_id: str,
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show detailed metadata for a single Bhaashik project."""
    service = _build_registry_service(projects_dir=projects_dir)
    service.load_projects_from_directory()

    try:
        project = service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    lines = [
        f"project_id: {project.project_id}",
        f"display_name: {project.display_name}",
        f"distribution: {project.package_name}",
        f"import: {project.import_name}",
        f"repository: {project.repository_name}",
        f"repository_path: {project.repository_path}",
        f"adapter_command: {project.adapter_command or '-'}",
        f"native_commands: {_format_aliases(project.native_commands)}",
        f"alias_distribution_names: {_format_aliases(project.aliases.distribution_names)}",
        f"alias_import_names: {_format_aliases(project.aliases.import_names)}",
        f"alias_native_commands: {_format_aliases(project.aliases.native_commands)}",
        f"config_paths: {_format_aliases(project.layout.config_paths)}",
        f"resource_paths: {_format_aliases(project.layout.resource_paths)}",
        f"notebook_paths: {_format_aliases(project.layout.notebook_paths)}",
        f"example_paths: {_format_aliases(project.layout.example_paths)}",
        f"managed_data_paths: {_format_aliases(project.layout.managed_data_paths)}",
        f"python_versions: {_format_aliases(project.supported_python_versions)}",
        f"required_data: {_format_aliases(project.required_data_package_ids)}",
        f"optional_data: {_format_aliases(project.optional_data_package_ids)}",
        f"profiles: {_format_profiles(project)}",
        f"ui: desktop={project.has_desktop_ui}, web={project.has_web_ui}",
        f"notebooks: {project.has_notebooks}",
        f"tags: {_format_aliases(project.tags)}",
    ]
    typer.echo("\n".join(lines))


@app.command("doctor-project")
def doctor_project(
    project_id: str,
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Inspect the configured layout paths for a single Bhaashik project."""
    service = _build_registry_service(projects_dir=projects_dir)
    service.load_projects_from_directory()

    try:
        project = service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    repo_root = _resolve_repo_path(project.repository_path)
    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"repository_exists: {repo_root.exists()}",
    ]
    for label, relative_path, kind in _iter_project_layout_checks(project):
        if relative_path is None:
            lines.append(f"{label}: -")
            continue
        lines.append(f"{label}: {relative_path} [{kind}]")
    typer.echo("\n".join(lines))


@app.command("adapter-audit")
def adapter_audit(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
    fail_on_issues: bool = typer.Option(
        False,
        "--fail-on-issues",
        help="Exit with status 1 if any adapter project needs work.",
    ),
) -> None:
    """Summarize adapter assimilation status across projects that declare adapter CLIs."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    projects = registry_service.load_projects_from_directory()

    env_service = _build_environment_profile_service()
    profiles = env_service.load_profiles_from_directory(
        directory=_repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )
    profiles_by_project: dict[str, list[object]] = {}
    for profile in profiles:
        profiles_by_project.setdefault(profile.project_id or "", []).append(profile)

    reports = [
        build_adapter_checklist_report(
            project=project,
            profiles=profiles_by_project.get(project.project_id, []),
            repo_root=_resolve_repo_path(project.repository_path),
        )
        for project in projects
        if project.adapter_command
    ]
    typer.echo("\n".join(render_adapter_audit_summary(reports)))
    if fail_on_issues and any(report["health"] != "ok" for report in reports):
        raise typer.Exit(code=1)


@app.command("list-data")
def list_data_packages(
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    details: bool = typer.Option(
        False,
        "--details",
        help="Show install, consumer, and source metadata for each data package.",
    ),
) -> None:
    """List registered BhaashikKit data packages from the data registry."""
    service = _build_registry_service(data_dir=data_dir)
    packages = service.load_data_packages_from_directory()
    for package in packages:
        if details:
            consumers = _format_aliases(package.consumer_project_ids)
            typer.echo(
                f"{package.package_id}\t{package.package_type}\t{package.version}"
                f"\t{package.install_destination or '-'}\t{consumers}"
            )
            continue

        typer.echo(f"{package.package_id}\t{package.package_type}\t{package.version}")


def _iter_project_layout_checks(project):
    for label, paths in (
        ("config_paths", project.layout.config_paths),
        ("resource_paths", project.layout.resource_paths),
        ("notebook_paths", project.layout.notebook_paths),
        ("example_paths", project.layout.example_paths),
        ("managed_data_paths", project.layout.managed_data_paths),
    ):
        if not paths:
            yield label, None, "-"
            continue

        for relative_path in paths:
            absolute_path = _resolve_repo_path(project.repository_path) / relative_path
            kind = "dir" if absolute_path.is_dir() else "file" if absolute_path.is_file() else "missing"
            yield label, relative_path, kind


@app.command("show-data")
def show_data_package(
    package_id: str,
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
) -> None:
    """Show detailed metadata for a single BhaashikKit data package."""
    service = _build_registry_service(data_dir=data_dir)
    service.load_data_packages_from_directory()

    try:
        package = service.get_data_package(package_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    lines = [
        f"package_id: {package.package_id}",
        f"display_name: {package.display_name}",
        f"version: {package.version}",
        f"type: {package.package_type}",
        f"description: {package.description or '-'}",
        f"size_bytes: {package.size_bytes if package.size_bytes is not None else '-'}",
        f"checksum: {package.checksum or '-'}",
        f"license: {package.license_name or '-'}",
        f"install_destination: {package.install_destination or '-'}",
        f"unpack_mode: {package.unpack_mode or '-'}",
        f"consumers: {_format_aliases(package.consumer_project_ids)}",
        f"source_urls: {_format_aliases(package.source_urls)}",
        f"tags: {_format_aliases(package.tags)}",
    ]
    typer.echo("\n".join(lines))


@app.command("plan-data-install")
def plan_data_install(
    package_id: str,
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    data_root: Path | None = typer.Option(
        None,
        "--data-root",
        help="Root directory where BhaashikKit should install data packages.",
    ),
    cache_root: Path | None = typer.Option(
        None,
        "--cache-root",
        help="Root directory where BhaashikKit should stage source archives.",
    ),
    strict_checksum: bool = typer.Option(
        False,
        "--strict-checksum",
        help="Require a resolved checksum for packages with remote sources.",
    ),
) -> None:
    """Build and print a data-package install plan."""
    registry_service = _build_registry_service(data_dir=data_dir)
    registry_service.load_data_packages_from_directory()

    try:
        package = registry_service.get_data_package(package_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    service = DataPackageService(workspace_root=_repo_root())
    plan = service.create_install_plan(
        package,
        data_root=_resolve_data_root(data_root),
        cache_root=_resolve_cache_root(cache_root),
        strict_checksum=strict_checksum,
    )
    lines = [
        f"package_id: {plan.package_id}",
        f"version: {plan.version}",
        f"type: {plan.package_type}",
        f"source_urls: {_format_aliases(plan.source_urls)}",
        f"source_url: {plan.source_url}",
        f"source_kind: {plan.source_kind}",
        f"source_path: {plan.source_path or '-'}",
        f"cache_path: {plan.cache_path}",
        f"install_path: {plan.install_path}",
        f"unpack_mode: {plan.unpack_mode or '-'}",
        f"checksum: {plan.checksum or '-'}",
        f"checksum_status: {plan.checksum_status}",
        f"strict_checksum: {plan.strict_checksum}",
        f"supported_for_execute: {plan.supported_for_execute}",
        f"support_reason: {plan.support_reason or '-'}",
        f"actions: {_format_aliases(plan.actions)}",
    ]
    typer.echo("\n".join(lines))


@app.command("install-data")
def install_data(
    package_id: str,
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    data_root: Path | None = typer.Option(
        None,
        "--data-root",
        help="Root directory where BhaashikKit should install data packages.",
    ),
    cache_root: Path | None = typer.Option(
        None,
        "--cache-root",
        help="Root directory where BhaashikKit should stage source archives.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Materialize the package instead of only printing the plan.",
    ),
    strict_checksum: bool = typer.Option(
        False,
        "--strict-checksum",
        help="Require a resolved checksum for packages with remote sources.",
    ),
) -> None:
    """Dry-run or execute a BhaashikKit data-package install."""
    registry_service = _build_registry_service(data_dir=data_dir)
    registry_service.load_data_packages_from_directory()

    try:
        package = registry_service.get_data_package(package_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    service = DataPackageService(workspace_root=_repo_root())
    plan = service.create_install_plan(
        package,
        data_root=_resolve_data_root(data_root),
        cache_root=_resolve_cache_root(cache_root),
        strict_checksum=strict_checksum,
    )
    if not execute:
        typer.echo("mode: dry-run")
        typer.echo(f"package_id: {plan.package_id}")
        typer.echo(f"source_urls: {_format_aliases(plan.source_urls)}")
        typer.echo(f"source_kind: {plan.source_kind}")
        typer.echo(f"checksum_status: {plan.checksum_status}")
        typer.echo(f"strict_checksum: {plan.strict_checksum}")
        typer.echo(f"cache_path: {plan.cache_path}")
        typer.echo(f"install_path: {plan.install_path}")
        typer.echo(f"supported_for_execute: {plan.supported_for_execute}")
        typer.echo("actions:")
        for action in plan.actions:
            typer.echo(f"- {action}")
        return

    result = service.install_package(plan)
    typer.echo("mode: execute")
    typer.echo(f"package_id: {result.package_id}")
    typer.echo(f"ok: {result.ok}")
    typer.echo(f"cache_path: {result.cache_path or '-'}")
    typer.echo(f"install_path: {result.install_path or '-'}")
    typer.echo(f"manifest_path: {result.manifest_path or '-'}")
    typer.echo(f"message: {result.message}")
    if not result.ok:
        raise typer.Exit(code=1)


@app.command("plan-project-data")
def plan_project_data(
    project_id: str,
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    include_optional: bool = typer.Option(
        False,
        "--include-optional",
        help="Include optional project data packages in addition to required ones.",
    ),
    data_root: Path | None = typer.Option(
        None,
        "--data-root",
        help="Root directory where BhaashikKit should install data packages.",
    ),
    cache_root: Path | None = typer.Option(
        None,
        "--cache-root",
        help="Root directory where BhaashikKit should stage source archives.",
    ),
    strict_checksum: bool = typer.Option(
        False,
        "--strict-checksum",
        help="Require resolved checksums for packages with remote sources.",
    ),
) -> None:
    """Build and print data-package install plans for a project."""
    registry_service = _build_registry_service(projects_dir=projects_dir, data_dir=data_dir)
    registry_service.load_projects_from_directory()
    registry_service.load_data_packages_from_directory()

    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    package_ids = list(project.required_data_package_ids)
    if include_optional:
        package_ids.extend(project.optional_data_package_ids)

    typer.echo(f"project_id: {project.project_id}")
    typer.echo(f"include_optional: {include_optional}")
    typer.echo(f"package_ids: {_format_aliases(package_ids)}")

    service = DataPackageService(workspace_root=_repo_root())
    for package_id in package_ids:
        package = registry_service.get_data_package(package_id)
        plan = service.create_install_plan(
            package,
            data_root=_resolve_data_root(data_root),
            cache_root=_resolve_cache_root(cache_root),
            strict_checksum=strict_checksum,
        )
        typer.echo(
            f"- {plan.package_id}: {plan.source_kind}:{plan.checksum_status}:{plan.supported_for_execute}"
            f" -> {plan.install_path}"
        )


@app.command("install-project-data")
def install_project_data(
    project_id: str,
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    include_optional: bool = typer.Option(
        False,
        "--include-optional",
        help="Include optional project data packages in addition to required ones.",
    ),
    data_root: Path | None = typer.Option(
        None,
        "--data-root",
        help="Root directory where BhaashikKit should install data packages.",
    ),
    cache_root: Path | None = typer.Option(
        None,
        "--cache-root",
        help="Root directory where BhaashikKit should stage source archives.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Materialize the selected project data packages instead of only printing them.",
    ),
    strict_checksum: bool = typer.Option(
        False,
        "--strict-checksum",
        help="Require resolved checksums for packages with remote sources.",
    ),
) -> None:
    """Dry-run or execute data-package installs for a project."""
    registry_service = _build_registry_service(projects_dir=projects_dir, data_dir=data_dir)
    registry_service.load_projects_from_directory()
    registry_service.load_data_packages_from_directory()

    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    package_ids = list(project.required_data_package_ids)
    if include_optional:
        package_ids.extend(project.optional_data_package_ids)

    service = DataPackageService(workspace_root=_repo_root())
    plans = [
        service.create_install_plan(
            registry_service.get_data_package(package_id),
            data_root=_resolve_data_root(data_root),
            cache_root=_resolve_cache_root(cache_root),
            strict_checksum=strict_checksum,
        )
        for package_id in package_ids
    ]

    if not execute:
        typer.echo("mode: dry-run")
        typer.echo(f"project_id: {project.project_id}")
        typer.echo(f"include_optional: {include_optional}")
        typer.echo(f"strict_checksum: {strict_checksum}")
        typer.echo(f"package_ids: {_format_aliases(package_ids)}")
        for plan in plans:
            typer.echo(
                f"- {plan.package_id}: {plan.source_kind}:{plan.checksum_status}:{plan.supported_for_execute}"
                f" -> {plan.install_path}"
            )
        return

    typer.echo("mode: execute")
    typer.echo(f"project_id: {project.project_id}")
    typer.echo(f"include_optional: {include_optional}")
    typer.echo(f"strict_checksum: {strict_checksum}")
    ok = True
    for plan in plans:
        result = service.install_package(plan)
        typer.echo(f"package_id: {result.package_id}")
        typer.echo(f"  ok: {result.ok}")
        typer.echo(f"  install_path: {result.install_path or '-'}")
        typer.echo(f"  message: {result.message}")
        ok = ok and result.ok
    if not ok:
        raise typer.Exit(code=1)


@app.command("bootstrap-project")
def bootstrap_project(
    project_id: str,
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
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    include_optional_data: bool = typer.Option(
        False,
        "--include-optional-data",
        help="Include optional project data packages in addition to required ones.",
    ),
    data_root: Path | None = typer.Option(
        None,
        "--data-root",
        help="Root directory where BhaashikKit should install data packages.",
    ),
    cache_root: Path | None = typer.Option(
        None,
        "--cache-root",
        help="Root directory where BhaashikKit should stage source archives.",
    ),
    strict_checksum: bool = typer.Option(
        False,
        "--strict-checksum",
        help="Require resolved checksums for packages with remote sources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the environment steps and data installs instead of only printing the plan.",
    ),
    skip_create: bool = typer.Option(
        False,
        "--skip-create",
        help="Skip the create step.",
    ),
    skip_sync: bool = typer.Option(
        False,
        "--skip-sync",
        help="Skip the sync step.",
    ),
    skip_verify: bool = typer.Option(
        False,
        "--skip-verify",
        help="Skip the verify step.",
    ),
    verify_only: bool = typer.Option(
        False,
        "--verify-only",
        help="Run or render only the verify step.",
    ),
    state_root: Path | None = typer.Option(
        None,
        "--state-root",
        help="Directory where BhaashikKit should persist bootstrap state.",
    ),
) -> None:
    """Coordinate environment setup and project data installs in one flow."""
    registry_service = _build_registry_service(projects_dir=projects_dir, data_dir=data_dir)
    registry_service.load_projects_from_directory()
    registry_service.load_data_packages_from_directory()

    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )
    try:
        env_profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    plan = InstallService().create_plan(project, profile_id, env_profile=env_profile)
    backend = _build_environment_backend(env_profile.backend)
    selected_steps = _select_install_steps(
        verify_only=verify_only,
        skip_create=skip_create,
        skip_sync=skip_sync,
        skip_verify=skip_verify,
    )

    package_ids = list(project.required_data_package_ids)
    if include_optional_data:
        package_ids.extend(project.optional_data_package_ids)

    data_service = DataPackageService(workspace_root=_repo_root())
    data_plans = []
    for package_id in package_ids:
        package = registry_service.get_data_package(package_id)
        data_plans.append(
            data_service.create_install_plan(
                package,
                data_root=_resolve_data_root(data_root),
                cache_root=_resolve_cache_root(cache_root),
                strict_checksum=strict_checksum,
            )
        )

    if not execute:
        typer.echo("mode: dry-run")
        typer.echo(f"project_id: {project.project_id}")
        typer.echo(f"profile_id: {plan.environment_profile_id}")
        typer.echo(f"backend: {plan.backend}")
        typer.echo(f"repository_exists: {_resolve_repo_path(project.repository_path).exists()}")
        typer.echo(f"selected_steps: {_format_aliases(selected_steps)}")
        typer.echo(f"data_packages: {_format_aliases(package_ids)}")
        for step_name in selected_steps:
            typer.echo(f"{step_name}_commands:")
            for command in backend.render_profile_action(env_profile, step_name):
                typer.echo(f"- {command}")
        typer.echo("data_plan:")
        for data_plan in data_plans:
            typer.echo(
                f"- {data_plan.package_id}: {data_plan.source_kind}:{data_plan.checksum_status}:"
                f"{data_plan.supported_for_execute} -> {data_plan.install_path}"
            )
        return

    typer.echo("mode: execute")
    typer.echo(f"project_id: {project.project_id}")
    typer.echo(f"profile_id: {plan.environment_profile_id}")
    typer.echo(f"backend: {plan.backend}")
    typer.echo(f"selected_steps: {_format_aliases(selected_steps)}")
    run_id = uuid4().hex[:12]
    run_service = InstallRunStateService(state_root=_resolve_state_root(state_root))
    _, _, previous_exists, before_snapshot_changed, before_snapshot_path = _inspect_and_persist_env_state(
        project_id=project_id,
        profile_id=profile_id,
        profile=env_profile,
        backend=backend,
        persist=True,
        state_root=state_root,
    )
    typer.echo(f"state_before_exists: {previous_exists}")
    typer.echo(f"state_before_snapshot_changed: {before_snapshot_changed}")
    typer.echo(f"state_before_snapshot_path: {before_snapshot_path}")
    env_ok = True
    final_state_exists = "-"
    final_state_changed = "-"
    recorded_steps: list[dict[str, object]] = []
    for step_name in selected_steps:
        typer.echo(f"step: {step_name}")
        results = backend.execute_profile_action(env_profile, step_name)
        step_ok = all(result.ok for result in results)
        for index, result in enumerate(results, start=1):
            typer.echo(f"  result_{index}_ok: {result.ok}")
            typer.echo(f"  result_{index}_command: {result.message}")
        _, post_details, _, post_snapshot_changed, post_snapshot_path = _inspect_and_persist_env_state(
            project_id=project_id,
            profile_id=profile_id,
            profile=env_profile,
            backend=backend,
            persist=True,
            state_root=state_root,
        )
        typer.echo(f"  step_ok: {step_ok}")
        typer.echo(f"  state_exists: {post_details.get('exists', '-')}")
        typer.echo(f"  state_snapshot_changed: {post_snapshot_changed}")
        typer.echo(f"  state_snapshot_path: {post_snapshot_path}")
        final_state_exists = str(post_details.get("exists", "-"))
        final_state_changed = post_snapshot_changed
        recorded_steps.append(
            {
                "step_name": step_name,
                "ok": step_ok,
                "state_exists": bool(post_details.get("exists", False)),
                "snapshot_changed": post_snapshot_changed,
            }
        )
        if not step_ok:
            env_ok = False
            break

    if not env_ok:
        run_path = run_service.save_run(
            _build_install_run_record(
                run_id=run_id,
                plan=plan,
                mode="execute",
                selected_steps=[*selected_steps, *[f"data:{package_id}" for package_id in package_ids]],
                ok=False,
                state_before_exists=previous_exists,
                state_after_exists=final_state_exists,
                state_after_changed=final_state_changed,
                recorded_steps=recorded_steps,
            )
        )
        typer.echo("summary_env_ok: False")
        typer.echo("summary_data_ok: False")
        typer.echo(f"summary_run_id: {run_id}")
        typer.echo(f"summary_run_path: {run_path}")
        raise typer.Exit(code=1)

    data_ok = True
    for data_plan in data_plans:
        typer.echo(f"data_package: {data_plan.package_id}")
        result = data_service.install_package(data_plan)
        typer.echo(f"  ok: {result.ok}")
        typer.echo(f"  install_path: {result.install_path or '-'}")
        typer.echo(f"  manifest_path: {result.manifest_path or '-'}")
        typer.echo(f"  message: {result.message}")
        recorded_steps.append(
            {
                "step_name": f"data:{data_plan.package_id}",
                "ok": result.ok,
                "state_exists": None,
                "snapshot_changed": None,
            }
        )
        if not result.ok:
            data_ok = False
            break

    run_path = run_service.save_run(
        _build_install_run_record(
            run_id=run_id,
            plan=plan,
            mode="execute",
            selected_steps=[*selected_steps, *[f"data:{package_id}" for package_id in package_ids]],
            ok=env_ok and data_ok,
            state_before_exists=previous_exists,
            state_after_exists=final_state_exists,
            state_after_changed=final_state_changed,
            recorded_steps=recorded_steps,
        )
    )
    typer.echo(f"summary_env_ok: {env_ok}")
    typer.echo(f"summary_data_ok: {data_ok}")
    typer.echo(f"summary_data_packages: {_format_aliases(package_ids)}")
    typer.echo(f"summary_run_id: {run_id}")
    typer.echo(f"summary_run_path: {run_path}")
    if not data_ok:
        raise typer.Exit(code=1)


@app.command("list-env-profiles")
def list_env_profiles(
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
    details: bool = typer.Option(
        False,
        "--details",
        help="Show environment name, manager file, and tags for each profile.",
    ),
) -> None:
    """List environment profiles managed by BhaashikKit."""
    service = _build_environment_profile_service()
    profiles = service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )
    for profile in profiles:
        if details:
            typer.echo(
                f"{profile.project_id}\t{profile.profile_id}\t{profile.backend}\t{profile.python}"
                f"\t{profile.environment_name or '-'}\t{profile.manager_file or '-'}"
            )
            continue

        typer.echo(f"{profile.project_id}\t{profile.profile_id}\t{profile.backend}\t{profile.python}")


@app.command("show-env-profile")
def show_env_profile(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
) -> None:
    """Show detailed metadata for a single BhaashikKit environment profile."""
    service = _build_environment_profile_service()
    service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    try:
        profile = service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    lines = [
        f"project_id: {profile.project_id or '-'}",
        f"profile_id: {profile.profile_id}",
        f"backend: {profile.backend}",
        f"python: {profile.python}",
        f"root_dir: {profile.root_dir}",
        f"environment_name: {profile.environment_name or '-'}",
        f"manager_file: {profile.manager_file or '-'}",
        f"description: {profile.description or '-'}",
        f"platforms: {_format_aliases(profile.platforms)}",
        f"tags: {_format_aliases(profile.tags)}",
        f"resolver_channels: {_format_aliases(profile.resolver.channels)}",
        f"resolver_conda_packages: {_format_aliases(profile.resolver.conda_packages)}",
        f"resolver_python_packages: {_format_aliases(profile.resolver.python_packages)}",
        f"resolver_editable_packages: {_format_aliases(profile.resolver.editable_packages)}",
        f"commands_create: {_format_aliases(profile.commands.create)}",
        f"commands_sync: {_format_aliases(profile.commands.sync)}",
        f"commands_verify: {_format_aliases(profile.commands.verify)}",
        f"variables: {_format_mapping(profile.variables)}",
        f"source_file: {profile.source_file or '-'}",
    ]
    typer.echo("\n".join(lines))


@app.command("validate-registries")
def validate_registries(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
) -> None:
    """Load and validate both project and data registries."""
    service = _build_registry_service(projects_dir=projects_dir, data_dir=data_dir)
    projects, packages = service.load_configured_registries()
    typer.echo(f"Validated {len(projects)} project entries and {len(packages)} data entries.")


@app.command("validate-data-sources")
def validate_data_sources(
    data_dir: Path | None = typer.Option(
        None,
        "--data-dir",
        help="Directory containing data registry TOML entries.",
    ),
    fail_on_issues: bool = typer.Option(
        False,
        "--fail-on-issues",
        help="Exit with status 1 if any data-source issues are detected.",
    ),
) -> None:
    """Audit data registry entries for placeholder sources and weak checksum metadata."""
    service = _build_registry_service(data_dir=data_dir)
    packages = service.load_data_packages_from_directory()

    issue_count = 0
    for package in packages:
        issues = _data_source_issues(package)
        if not issues:
            continue
        issue_count += 1
        typer.echo(f"{package.package_id}\t{'; '.join(issues)}")

    typer.echo(f"packages_checked: {len(packages)}")
    typer.echo(f"packages_with_issues: {issue_count}")
    if fail_on_issues and issue_count > 0:
        raise typer.Exit(code=1)


@app.command("plan-install")
def plan_install(
    project_id: str,
    profile_id: str,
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
    """Build and print an install plan for a project/profile pair."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()

    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    try:
        env_profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    plan = InstallService().create_plan(project, profile_id, env_profile=env_profile)
    lines = [
        f"project_id: {plan.project_id}",
        f"profile_id: {plan.environment_profile_id}",
        f"backend: {plan.backend}",
        f"python_version: {plan.python_version}",
        f"environment_root_dir: {plan.environment_root_dir}",
        f"environment_name: {plan.environment_name or '-'}",
        f"manager_file: {plan.manager_file or '-'}",
        f"description: {plan.description or '-'}",
        f"conda_channels: {_format_aliases(plan.conda_channels)}",
        f"conda_packages: {_format_aliases(plan.conda_packages)}",
        f"python_packages: {_format_aliases(plan.python_packages)}",
        f"editable_packages: {_format_aliases(plan.editable_packages)}",
        f"data_packages: {_format_aliases(plan.data_package_ids)}",
        f"verification_commands: {_format_aliases(plan.verification_commands)}",
        f"editable: {plan.editable}",
    ]
    typer.echo("\n".join(lines))


@app.command("create-env")
def create_env(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the rendered commands instead of only printing them.",
    ),
) -> None:
    """Render or execute the create commands for an environment profile."""
    _run_env_profile_action(
        project_id=project_id,
        profile_id=profile_id,
        action="create",
        profiles_dir=profiles_dir,
        execute=execute,
    )


@app.command("sync-env")
def sync_env(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the rendered commands instead of only printing them.",
    ),
) -> None:
    """Render or execute the sync commands for an environment profile."""
    _run_env_profile_action(
        project_id=project_id,
        profile_id=profile_id,
        action="sync",
        profiles_dir=profiles_dir,
        execute=execute,
    )


@app.command("verify-env")
def verify_env(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the rendered commands instead of only printing them.",
    ),
) -> None:
    """Render or execute the verify commands for an environment profile."""
    _run_env_profile_action(
        project_id=project_id,
        profile_id=profile_id,
        action="verify",
        profiles_dir=profiles_dir,
        execute=execute,
    )


@app.command("inspect-env")
def inspect_env(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries.",
    ),
    persist: bool = typer.Option(
        True,
        "--persist/--no-persist",
        help="Persist the inspection snapshot under the BhaashikKit state directory.",
    ),
    state_root: Path | None = typer.Option(
        None,
        "--state-root",
        help="Directory where BhaashikKit should persist environment and install state.",
    ),
) -> None:
    """Inspect the environment instance implied by a project/profile pair."""
    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    try:
        profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    backend = _build_environment_backend(profile.backend)
    env, details, previous_exists, snapshot_changed, snapshot_path = _inspect_and_persist_env_state(
        project_id=project_id,
        profile_id=profile_id,
        profile=profile,
        backend=backend,
        persist=persist,
        state_root=state_root,
    )

    lines = [
        f"project_id: {project_id}",
        f"profile_id: {profile_id}",
        f"backend: {profile.backend}",
        f"environment_root_dir: {env.root_dir}",
        f"python_executable: {env.python_executable}",
        f"exists: {env.exists}",
        f"inspection_backend: {details.get('backend', '-')}",
        f"inspection_root_dir: {details.get('root_dir', '-')}",
        f"inspection_python_executable: {details.get('python_executable', '-')}",
        f"inspection_exists: {details.get('exists', '-')}",
        f"previous_snapshot_exists: {previous_exists}",
        f"snapshot_changed: {snapshot_changed}",
        f"snapshot_path: {snapshot_path}",
    ]
    typer.echo("\n".join(lines))


@app.command("show-env-state")
def show_env_state(
    project_id: str,
    profile_id: str,
    profiles_dir: Path | None = typer.Option(
        None,
        "--profiles-dir",
        help="Directory containing environment profile TOML entries for live comparison.",
    ),
    compare_live: bool = typer.Option(
        True,
        "--compare-live/--no-compare-live",
        help="Compare the stored snapshot against a fresh backend inspection.",
    ),
    state_root: Path | None = typer.Option(
        None,
        "--state-root",
        help="Directory where BhaashikKit persists environment and install state.",
    ),
) -> None:
    """Show the last persisted environment snapshot for a project/profile pair."""
    state_service = EnvironmentStateService(state_root=_resolve_state_root(state_root))
    if not state_service.has_snapshot(project_id, profile_id):
        raise typer.Exit(code=1)

    snapshot = state_service.load_snapshot(project_id, profile_id)
    live_exists = "-"
    live_changed = "-"
    if compare_live:
        env_service = _build_environment_profile_service()
        env_service.load_profiles_from_directory(
            directory=profiles_dir or _repo_root() / "profiles" / "projects",
            schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
        )
        try:
            profile = env_service.get_profile(project_id, profile_id)
        except KeyError:
            raise typer.Exit(code=1) from None
        backend = _build_environment_backend(profile.backend)
        env = backend.env_instance_for_profile(profile)
        details = backend.inspect(env)
        live_exists = str(details.get("exists", "-"))
        live_changed = str(
            snapshot.model_dump()
            != state_service.build_snapshot(env, details).model_dump()
        ).lower()
    lines = [
        f"project_id: {snapshot.project_id}",
        f"profile_id: {snapshot.profile_id}",
        f"backend: {snapshot.backend}",
        f"root_dir: {snapshot.root_dir}",
        f"python_executable: {snapshot.python_executable}",
        f"exists: {snapshot.exists}",
        f"details: {_format_mapping(snapshot.details)}",
        f"live_exists: {live_exists}",
        f"live_changed_since_snapshot: {live_changed}",
        f"snapshot_path: {state_service.snapshot_path(project_id, profile_id)}",
    ]
    typer.echo("\n".join(lines))


@app.command("show-install-run")
def show_install_run(
    project_id: str,
    run_id: str,
    state_root: Path | None = typer.Option(
        None,
        "--state-root",
        help="Directory where BhaashikKit persists environment and install state.",
    ),
) -> None:
    """Show a persisted install-run record."""
    service = InstallRunStateService(state_root=_resolve_state_root(state_root))
    record = service.load_run(project_id, run_id)
    lines = [
        f"run_id: {record.run_id}",
        f"project_id: {record.project_id}",
        f"profile_id: {record.profile_id}",
        f"backend: {record.backend}",
        f"mode: {record.mode}",
        f"selected_steps: {_format_aliases(record.selected_steps)}",
        f"ok: {record.ok}",
        f"state_before_exists: {record.state_before_exists or '-'}",
        f"state_after_exists: {record.state_after_exists or '-'}",
        f"state_after_changed: {record.state_after_changed or '-'}",
        f"steps: {_format_install_steps(record.steps)}",
        f"run_path: {service.run_path(project_id, run_id)}",
    ]
    typer.echo("\n".join(lines))


@app.command("list-install-runs")
def list_install_runs(
    project_id: str,
    limit: int = typer.Option(
        10,
        "--limit",
        min=1,
        help="Maximum number of runs to show, newest first.",
    ),
    failed_only: bool = typer.Option(
        False,
        "--failed-only",
        help="Only show failed install runs.",
    ),
    state_root: Path | None = typer.Option(
        None,
        "--state-root",
        help="Directory where BhaashikKit persists environment and install state.",
    ),
) -> None:
    """List persisted install-run records for a project."""
    service = InstallRunStateService(state_root=_resolve_state_root(state_root))
    run_paths = sorted(service.list_runs(project_id), reverse=True)[:limit]
    for run_path in run_paths:
        run_id = run_path.stem
        record = service.load_run(project_id, run_id)
        if failed_only and record.ok:
            continue
        typer.echo(
            f"{record.run_id}\t{record.profile_id}\t{record.backend}\t{record.ok}"
            f"\t{_format_aliases(record.selected_steps)}"
        )


@app.command("status")
def show_status(
    project_id: str,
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
    """Show a combined operational status view for a project/profile pair."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )
    try:
        profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    backend = _build_environment_backend(profile.backend)
    env = backend.env_instance_for_profile(profile)
    live_details = backend.inspect(env)

    resolved_state_root = _resolve_state_root(state_root)
    env_state_service = EnvironmentStateService(state_root=resolved_state_root)
    snapshot = None
    snapshot_changed = "-"
    if env_state_service.has_snapshot(project_id, profile_id):
        snapshot = env_state_service.load_snapshot(project_id, profile_id)
        snapshot_changed = str(
            snapshot.model_dump() != env_state_service.build_snapshot(env, live_details).model_dump()
        ).lower()

    run_service = InstallRunStateService(state_root=resolved_state_root)
    recent_run_paths = sorted(run_service.list_runs(project_id), reverse=True)[:run_limit]
    recent_runs = [run_service.load_run(project_id, path.stem) for path in recent_run_paths]
    layout_checks = list(_iter_project_layout_checks(project))
    layout_paths_checked = sum(1 for _, path, _ in layout_checks if path is not None)
    layout_missing_count = sum(1 for _, path, kind in layout_checks if path is not None and kind == "missing")
    repository_exists = _resolve_repo_path(project.repository_path).exists()
    health = _format_status_health(
        live_exists=bool(live_details.get("exists", False)),
        snapshot=snapshot,
        snapshot_changed=snapshot_changed,
        recent_runs=recent_runs,
    )

    lines = [
        f"project_id: {project_id}",
        f"profile_id: {profile_id}",
        f"backend: {profile.backend}",
        f"health: {health}",
        f"repository_exists: {repository_exists}",
        f"layout_paths_checked: {layout_paths_checked}",
        f"layout_missing_count: {layout_missing_count}",
        f"required_data: {_format_aliases(project.required_data_package_ids)}",
        f"optional_data: {_format_aliases(project.optional_data_package_ids)}",
        f"live_exists: {live_details.get('exists', '-')}",
        f"live_root_dir: {live_details.get('root_dir', '-')}",
        f"live_python_executable: {live_details.get('python_executable', '-')}",
        f"snapshot_exists: {snapshot.exists if snapshot is not None else '-'}",
        f"snapshot_changed: {snapshot_changed}",
        f"snapshot_path: {env_state_service.snapshot_path(project_id, profile_id)}",
        f"recent_runs_count: {len(recent_runs)}",
        f"recent_runs: {_format_recent_runs(recent_runs)}",
    ]
    typer.echo("\n".join(lines))


@app.command("install")
def install_project(
    project_id: str,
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
    skip_create: bool = typer.Option(
        False,
        "--skip-create",
        help="Skip the create step.",
    ),
    skip_sync: bool = typer.Option(
        False,
        "--skip-sync",
        help="Skip the sync step.",
    ),
    skip_verify: bool = typer.Option(
        False,
        "--skip-verify",
        help="Skip the verify step.",
    ),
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
    """Build and optionally execute the full install flow for a project/profile pair."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()

    try:
        project = registry_service.get_project(project_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    try:
        env_profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    plan = InstallService().create_plan(project, profile_id, env_profile=env_profile)
    backend = _build_environment_backend(env_profile.backend)
    selected_steps = _select_install_steps(
        verify_only=verify_only,
        skip_create=skip_create,
        skip_sync=skip_sync,
        skip_verify=skip_verify,
    )

    if not execute:
        typer.echo("mode: dry-run")
        typer.echo(f"project_id: {plan.project_id}")
        typer.echo(f"profile_id: {plan.environment_profile_id}")
        typer.echo(f"backend: {plan.backend}")
        typer.echo(f"python_version: {plan.python_version}")
        typer.echo(f"environment_root_dir: {plan.environment_root_dir}")
        typer.echo(f"data_packages: {_format_aliases(plan.data_package_ids)}")
        typer.echo(f"selected_steps: {_format_aliases(selected_steps)}")
        for step_name in selected_steps:
            typer.echo(f"{step_name}_commands:")
            for command in backend.render_profile_action(env_profile, step_name):
                typer.echo(f"- {command}")
        return

    run_id = uuid4().hex[:12]
    resolved_state_root = _resolve_state_root(state_root)
    run_service = InstallRunStateService(state_root=resolved_state_root)
    _, _, previous_exists, before_snapshot_changed, before_snapshot_path = _inspect_and_persist_env_state(
        project_id=project_id,
        profile_id=profile_id,
        profile=env_profile,
        backend=backend,
        persist=True,
        state_root=state_root,
    )
    typer.echo("mode: execute")
    typer.echo(f"project_id: {plan.project_id}")
    typer.echo(f"profile_id: {plan.environment_profile_id}")
    typer.echo(f"backend: {plan.backend}")
    typer.echo(f"selected_steps: {_format_aliases(selected_steps)}")
    typer.echo(f"state_before_exists: {previous_exists}")
    typer.echo(f"state_before_snapshot_changed: {before_snapshot_changed}")
    typer.echo(f"state_before_snapshot_path: {before_snapshot_path}")
    step_results: list[bool] = []
    final_state_exists = "-"
    final_state_changed = "-"
    final_state_path = "-"
    recorded_steps = []
    steps = [
        (step_name, backend.execute_profile_action(env_profile, step_name))
        for step_name in selected_steps
    ]
    for step_name, results in steps:
        typer.echo(f"step: {step_name}")
        for index, result in enumerate(results, start=1):
            typer.echo(f"  result_{index}_ok: {result.ok}")
            typer.echo(f"  result_{index}_command: {result.message}")
        _, post_details, _, post_snapshot_changed, post_snapshot_path = _inspect_and_persist_env_state(
            project_id=project_id,
            profile_id=profile_id,
            profile=env_profile,
            backend=backend,
            persist=True,
            state_root=state_root,
        )
        step_ok = all(result.ok for result in results)
        step_results.append(step_ok)
        typer.echo(f"  step_ok: {step_ok}")
        typer.echo(f"  state_exists: {post_details.get('exists', '-')}")
        typer.echo(f"  state_snapshot_changed: {post_snapshot_changed}")
        typer.echo(f"  state_snapshot_path: {post_snapshot_path}")
        final_state_exists = str(post_details.get("exists", "-"))
        final_state_changed = post_snapshot_changed
        final_state_path = post_snapshot_path
        recorded_steps.append(
            {
                "step_name": step_name,
                "ok": step_ok,
                "state_exists": bool(post_details.get("exists", False)),
                "snapshot_changed": post_snapshot_changed,
            }
        )
        if not step_ok:
            run_path = run_service.save_run(
                _build_install_run_record(
                    run_id=run_id,
                    plan=plan,
                    mode="execute",
                    selected_steps=selected_steps,
                    ok=False,
                    state_before_exists=previous_exists,
                    state_after_exists=final_state_exists,
                    state_after_changed=final_state_changed,
                    recorded_steps=recorded_steps,
                )
            )
            typer.echo(f"summary_ok: False")
            typer.echo(f"summary_steps_total: {len(selected_steps)}")
            typer.echo(f"summary_steps_completed: {len(step_results)}")
            typer.echo(f"summary_state_after_exists: {final_state_exists}")
            typer.echo(f"summary_state_after_changed: {final_state_changed}")
            typer.echo(f"summary_state_after_path: {final_state_path}")
            typer.echo(f"summary_run_id: {run_id}")
            typer.echo(f"summary_run_path: {run_path}")
            raise typer.Exit(code=1)
    run_path = run_service.save_run(
        _build_install_run_record(
            run_id=run_id,
            plan=plan,
            mode="execute",
            selected_steps=selected_steps,
            ok=True,
            state_before_exists=previous_exists,
            state_after_exists=final_state_exists,
            state_after_changed=final_state_changed,
            recorded_steps=recorded_steps,
        )
    )
    typer.echo(f"summary_ok: True")
    typer.echo(f"summary_steps_total: {len(selected_steps)}")
    typer.echo(f"summary_steps_completed: {len(step_results)}")
    typer.echo(f"summary_state_after_exists: {final_state_exists}")
    typer.echo(f"summary_state_after_changed: {final_state_changed}")
    typer.echo(f"summary_state_after_path: {final_state_path}")
    typer.echo(f"summary_run_id: {run_id}")
    typer.echo(f"summary_run_path: {run_path}")


def _build_registry_service(
    projects_dir: Path | None = None,
    data_dir: Path | None = None,
) -> RegistryService:
    repo_root = _repo_root()
    service = RegistryService()
    service.set_registry_paths(
        project_registry_path=projects_dir or repo_root / "registries" / "projects" / "examples",
        data_registry_path=data_dir or repo_root / "registries" / "data" / "examples",
        project_schema_path=repo_root / "registries" / "projects" / "schemas" / "project.schema.json",
        data_schema_path=repo_root / "registries" / "data" / "schemas" / "data-package.schema.json",
    )
    return service


def _build_environment_profile_service() -> EnvironmentProfileService:
    return EnvironmentProfileService()


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _resolve_repo_path(path: Path) -> Path:
    if path.is_absolute():
        return path
    return (_repo_root() / path).resolve()


def _resolve_state_root(state_root: Path | None) -> Path:
    return state_root or _repo_root() / "state"


def _resolve_data_root(data_root: Path | None) -> Path:
    return data_root or _repo_root() / ".bhaashikkit" / "data"


def _resolve_cache_root(cache_root: Path | None) -> Path:
    return cache_root or _repo_root() / ".bhaashikkit" / "cache" / "downloads"


def _build_environment_backend(backend_name: str):
    if backend_name == "conda":
        return CondaEnvironmentBackend(repo_root=_repo_root())
    if backend_name == "uv":
        return UvEnvironmentBackend(repo_root=_repo_root())
    raise KeyError(f"Unsupported environment backend '{backend_name}'")


def _inspect_and_persist_env_state(
    *,
    project_id: str,
    profile_id: str,
    profile,
    backend,
    persist: bool,
    state_root: Path | None,
):
    env = backend.env_instance_for_profile(profile)
    details = backend.inspect(env)
    state_service = EnvironmentStateService(state_root=_resolve_state_root(state_root))
    previous_snapshot = None
    if state_service.has_snapshot(project_id, profile_id):
        previous_snapshot = state_service.load_snapshot(project_id, profile_id)

    snapshot_path = "-"
    snapshot_changed = "-"
    previous_exists = "-"
    if persist:
        snapshot = state_service.save_snapshot(env, details)
        snapshot_path = str(state_service.snapshot_path(snapshot.project_id, snapshot.profile_id))
        if previous_snapshot is None:
            snapshot_changed = "new"
        else:
            previous_exists = str(previous_snapshot.exists)
            snapshot_changed = str(previous_snapshot.model_dump() != snapshot.model_dump()).lower()
    elif previous_snapshot is not None:
        previous_exists = str(previous_snapshot.exists)

    return env, details, previous_exists, snapshot_changed, snapshot_path


def _run_env_profile_action(
    project_id: str,
    profile_id: str,
    action: str,
    profiles_dir: Path | None,
    execute: bool,
) -> None:
    env_service = _build_environment_profile_service()
    env_service.load_profiles_from_directory(
        directory=profiles_dir or _repo_root() / "profiles" / "projects",
        schema_path=_repo_root() / "profiles" / "schemas" / "environment-profile.schema.json",
    )

    try:
        profile = env_service.get_profile(project_id, profile_id)
    except KeyError:
        raise typer.Exit(code=1) from None

    backend = _build_environment_backend(profile.backend)
    commands = backend.render_profile_action(profile, action)
    if not execute:
        typer.echo(f"mode: dry-run")
        typer.echo(f"project_id: {project_id}")
        typer.echo(f"profile_id: {profile_id}")
        typer.echo(f"action: {action}")
        typer.echo("commands:")
        for command in commands:
            typer.echo(f"- {command}")
        return

    results = backend.execute_profile_action(profile, action)
    typer.echo(f"mode: execute")
    typer.echo(f"project_id: {project_id}")
    typer.echo(f"profile_id: {profile_id}")
    typer.echo(f"action: {action}")
    for index, result in enumerate(results, start=1):
        typer.echo(f"step_{index}_ok: {result.ok}")
        typer.echo(f"step_{index}_command: {result.message}")
        if result.stdout:
            typer.echo(f"step_{index}_stdout: {result.stdout.strip()}")
        if result.stderr:
            typer.echo(f"step_{index}_stderr: {result.stderr.strip()}")
    if not all(result.ok for result in results):
        raise typer.Exit(code=1)


def _format_aliases(values: list[str]) -> str:
    if not values:
        return "-"
    return ", ".join(values)


def _format_profiles(project) -> str:
    if not project.profiles:
        return "-"
    return ", ".join(
        f"{profile.profile_id}:{profile.backend}:py{profile.python}"
        for profile in project.profiles
    )


def _format_mapping(values: dict[str, str]) -> str:
    if not values:
        return "-"
    return ", ".join(f"{key}={value}" for key, value in values.items())


def _data_source_issues(package) -> list[str]:
    issues: list[str] = []
    if not package.source_urls:
        issues.append("missing-source-urls")
    else:
        parsed_urls = [urlparse(source_url) for source_url in package.source_urls]
        if any(parsed.scheme in ("http", "https") and parsed.netloc == "example.org" for parsed in parsed_urls):
            issues.append("placeholder-remote-url")

    checksum_status = DataPackageService._checksum_status(package.checksum)
    if checksum_status == "missing":
        issues.append("missing-checksum")
    elif checksum_status == "placeholder":
        issues.append("placeholder-checksum")

    if package.source_urls:
        has_remote_source = any(urlparse(source_url).scheme in ("http", "https") for source_url in package.source_urls)
        if has_remote_source and checksum_status != "resolved":
            issues.append("strict-checksum-blocked")
    return issues


def _format_install_steps(steps) -> str:
    if not steps:
        return "-"
    return ", ".join(
        f"{step.step_name}:{step.ok}:{step.state_exists}:{step.snapshot_changed}"
        for step in steps
    )


def _format_recent_runs(runs) -> str:
    if not runs:
        return "-"
    return ", ".join(f"{run.run_id}:{run.ok}:{run.profile_id}" for run in runs)


def _format_status_health(*, live_exists: bool, snapshot, snapshot_changed: str, recent_runs) -> str:
    if not live_exists:
        return "env-missing"
    if snapshot is None:
        return "env-present-no-snapshot"
    if snapshot_changed == "true":
        return "env-changed-since-snapshot"
    if recent_runs and not recent_runs[0].ok:
        return "last-install-failed"
    return "ok"


def _build_install_run_record(
    *,
    run_id: str,
    plan,
    mode: str,
    selected_steps: list[str],
    ok: bool,
    state_before_exists: str,
    state_after_exists: str,
    state_after_changed: str,
    recorded_steps: list[dict[str, object]],
):
    from bhaashikkit_core.domain.install import InstallRunRecord, InstallRunStep

    return InstallRunRecord(
        run_id=run_id,
        project_id=plan.project_id,
        profile_id=plan.environment_profile_id,
        backend=plan.backend,
        mode=mode,
        selected_steps=list(selected_steps),
        ok=ok,
        state_before_exists=state_before_exists,
        state_after_exists=state_after_exists,
        state_after_changed=state_after_changed,
        steps=[InstallRunStep.model_validate(step) for step in recorded_steps],
    )


def _select_install_steps(
    *,
    verify_only: bool,
    skip_create: bool,
    skip_sync: bool,
    skip_verify: bool,
) -> list[str]:
    if verify_only:
        return ["verify"]

    steps: list[str] = []
    if not skip_create:
        steps.append("create")
    if not skip_sync:
        steps.append("sync")
    if not skip_verify:
        steps.append("verify")
    if not steps:
        raise typer.BadParameter("At least one install step must remain enabled.")
    return steps
