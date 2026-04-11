from __future__ import annotations

from pathlib import Path

import typer

from bhaashikkit_core.backends.conda import CondaEnvironmentBackend
from bhaashikkit_core.backends.uv import UvEnvironmentBackend
from bhaashikkit_core.services.environment_profile_service import EnvironmentProfileService
from bhaashikkit_core.services.install_service import InstallService
from bhaashikkit_core.services.registry_service import RegistryService

app = typer.Typer(
    help="BhaashikKit general CLI.",
    no_args_is_help=True,
)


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
        f"python_versions: {_format_aliases(project.supported_python_versions)}",
        f"required_data: {_format_aliases(project.required_data_package_ids)}",
        f"optional_data: {_format_aliases(project.optional_data_package_ids)}",
        f"profiles: {_format_profiles(project)}",
        f"ui: desktop={project.has_desktop_ui}, web={project.has_web_ui}",
        f"notebooks: {project.has_notebooks}",
        f"tags: {_format_aliases(project.tags)}",
    ]
    typer.echo("\n".join(lines))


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

    if not execute:
        typer.echo("mode: dry-run")
        typer.echo(f"project_id: {plan.project_id}")
        typer.echo(f"profile_id: {plan.environment_profile_id}")
        typer.echo(f"backend: {plan.backend}")
        typer.echo(f"python_version: {plan.python_version}")
        typer.echo(f"environment_root_dir: {plan.environment_root_dir}")
        typer.echo(f"data_packages: {_format_aliases(plan.data_package_ids)}")
        typer.echo("create_commands:")
        for command in backend.render_profile_action(env_profile, "create"):
            typer.echo(f"- {command}")
        typer.echo("sync_commands:")
        for command in backend.render_profile_action(env_profile, "sync"):
            typer.echo(f"- {command}")
        typer.echo("verify_commands:")
        for command in backend.render_profile_action(env_profile, "verify"):
            typer.echo(f"- {command}")
        return

    steps = [
        ("create", backend.execute_profile_action(env_profile, "create")),
        ("sync", backend.execute_profile_action(env_profile, "sync")),
        ("verify", backend.execute_profile_action(env_profile, "verify")),
    ]
    typer.echo("mode: execute")
    typer.echo(f"project_id: {plan.project_id}")
    typer.echo(f"profile_id: {plan.environment_profile_id}")
    typer.echo(f"backend: {plan.backend}")
    for step_name, results in steps:
        typer.echo(f"step: {step_name}")
        for index, result in enumerate(results, start=1):
            typer.echo(f"  result_{index}_ok: {result.ok}")
            typer.echo(f"  result_{index}_command: {result.message}")
        if not all(result.ok for result in results):
            raise typer.Exit(code=1)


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


def _build_environment_backend(backend_name: str):
    if backend_name == "conda":
        return CondaEnvironmentBackend(repo_root=_repo_root())
    if backend_name == "uv":
        return UvEnvironmentBackend(repo_root=_repo_root())
    raise KeyError(f"Unsupported environment backend '{backend_name}'")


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
