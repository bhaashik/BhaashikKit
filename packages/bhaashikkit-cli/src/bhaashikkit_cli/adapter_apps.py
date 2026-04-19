from __future__ import annotations

import importlib.util
import os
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


def _run_cross_repo_workflow(
    *,
    steps: list[tuple[str, Path, list[str], dict[str, str] | None]],
    execute: bool,
) -> None:
    typer.echo(f"workflow_steps: {len(steps)}")
    for index, (label, cwd, argv, env) in enumerate(steps, start=1):
        command = " ".join(shlex.quote(arg) for arg in argv)
        typer.echo(f"step_{index}_label: {label}")
        typer.echo(f"step_{index}_cwd: {cwd}")
        typer.echo(f"step_{index}_command: {command}")
        if env:
            typer.echo(
                f"step_{index}_env: {', '.join(f'{key}={value}' for key, value in sorted(env.items()))}"
            )

    if not execute:
        typer.echo("mode: dry-run")
        return

    for index, (label, cwd, argv, env) in enumerate(steps, start=1):
        typer.echo(f"running_step: {index}/{len(steps)} ({label})")
        result = ProcessRunner().run(ProcessRequest(argv=argv, cwd=cwd, env=env or {}))
        typer.echo(f"step_{index}_ok: {result.ok}")
        typer.echo(f"step_{index}_returncode: {result.returncode}")
        if result.stdout:
            typer.echo(f"step_{index}_stdout: {result.stdout.strip()}")
        if result.stderr:
            typer.echo(f"step_{index}_stderr: {result.stderr.strip()}")
        if not result.ok:
            raise typer.Exit(code=1)

    typer.echo("mode: execute")


def _render_readiness_report(
    *,
    project_id: str,
    repo_root: Path,
    checks: list[tuple[str, bool, str]],
    ready_labels: list[tuple[str, bool]],
    hints: list[str],
    commands: list[str] | None = None,
) -> None:
    lines = [
        f"project_id: {project_id}",
        f"repository_path: {repo_root}",
    ]
    lines.extend(f"{label}: {ok} ({detail})" for label, ok, detail in checks)
    lines.extend(f"{label}: {ready}" for label, ready in ready_labels)
    lines.append(f"hint_count: {len(hints)}")
    if hints:
        lines.append("hints:")
        lines.extend(f"- {hint}" for hint in hints)
    command_list = commands or []
    lines.append(f"command_count: {len(command_list)}")
    if command_list:
        lines.append("commands:")
        lines.extend(f"- {command}" for command in command_list)
    typer.echo("\n".join(lines))


def _probe_command(
    *,
    repo_root: Path,
    argv: list[str],
    env: dict[str, str] | None = None,
) -> tuple[bool, str]:
    result = ProcessRunner().run(ProcessRequest(argv=argv, cwd=repo_root, env=env or {}))
    if result.ok:
        return True, result.stdout.strip() or "probe completed"
    return False, result.stderr.strip() or result.stdout.strip() or f"returncode={result.returncode}"


def _py_client_workspace_env(repo_root: Path) -> dict[str, str]:
    pythonpath_entries = [str(Path("src"))]

    ssf_src = (repo_root.parent / "BhaashikSSFPyAPI" / "src").resolve()
    if ssf_src.exists():
        pythonpath_entries.append(str(ssf_src))

    pyalign_root = (repo_root.parent / "BhaashikPyAlign").resolve()
    if pyalign_root.exists():
        pythonpath_entries.append(str(pyalign_root))

    return {"PYTHONPATH": os.pathsep.join(pythonpath_entries)}


def _align_workspace_env(repo_root: Path) -> dict[str, str]:
    pythonpath_entries = [str(Path("."))]

    ssf_src = (repo_root.parent / "BhaashikSSFPyAPI" / "src").resolve()
    if ssf_src.exists():
        pythonpath_entries.append(str(ssf_src))

    return {"PYTHONPATH": os.pathsep.join(pythonpath_entries)}


def _django_host_env(repo_root: Path) -> dict[str, str]:
    env = {
        "PYTHONPATH": str(Path(".")),
        "DJANGO_SETTINGS_MODULE": "DjangoCoreMainWebSite.settings",
    }
    py_client_root = (repo_root.parent / "BhaashikPyClient").resolve()
    if py_client_root.exists():
        env["BHAASHIK_PY_CLIENT_ROOT"] = str(py_client_root)
    return env


def _django_py_client_bridge_env(repo_root: Path) -> dict[str, str]:
    env = _django_host_env(repo_root)
    pythonpath_entries = [str(Path("."))]
    py_client_src = repo_root.parent / "BhaashikPyClient" / "src"
    ssf_src = repo_root.parent / "BhaashikSSFPyAPI" / "src"
    pyalign_root = repo_root.parent / "BhaashikPyAlign"
    if py_client_src.exists():
        pythonpath_entries.append(str(py_client_src))
    if ssf_src.exists():
        pythonpath_entries.append(str(ssf_src))
    if pyalign_root.exists():
        pythonpath_entries.append(str(pyalign_root))
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env["DCE_PLUGIN_APPS"] = "bhaashik_py_client.django_bridge"
    env["DCE_PLUGIN_URLS"] = "tools/py-client=bhaashik_py_client.django_bridge.urls"
    return env


def _django_align_bridge_env(repo_root: Path) -> dict[str, str]:
    env = _django_host_env(repo_root)
    pythonpath_entries = [str(Path("."))]
    pyalign_root = repo_root.parent / "BhaashikPyAlign"
    ssf_src = repo_root.parent / "BhaashikSSFPyAPI" / "src"
    if pyalign_root.exists():
        pythonpath_entries.append(str(pyalign_root))
    if ssf_src.exists():
        pythonpath_entries.append(str(ssf_src))
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env["DCE_PLUGIN_APPS"] = "bhaashik_py_align.django_bridge"
    env["DCE_PLUGIN_URLS"] = "tools/align=bhaashik_py_align.django_bridge.urls"
    return env


def _django_ssf_bridge_env(repo_root: Path) -> dict[str, str]:
    env = _django_host_env(repo_root)
    pythonpath_entries = [str(Path("."))]
    ssf_src = repo_root.parent / "BhaashikSSFPyAPI" / "src"
    if ssf_src.exists():
        pythonpath_entries.append(str(ssf_src))
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env["DCE_PLUGIN_APPS"] = "bhaashik.ssf.django_bridge"
    env["DCE_PLUGIN_URLS"] = "tools/ssf=bhaashik.ssf.django_bridge.urls"
    return env


def _django_morph_bridge_env(repo_root: Path) -> dict[str, str]:
    env = _django_host_env(repo_root)
    pythonpath_entries = [str(Path("."))]
    morph_src = repo_root.parent / "BhaashikMorphologician" / "src"
    if morph_src.exists():
        pythonpath_entries.append(str(morph_src))
    env["PYTHONPATH"] = os.pathsep.join(pythonpath_entries)
    env["DCE_PLUGIN_APPS"] = "bhaashik.morph.django_bridge"
    env["DCE_PLUGIN_URLS"] = "tools/morph=bhaashik.morph.django_bridge.urls"
    return env


def _lowres_data_base_dir(base_dir: Path | None = None) -> Path:
    if base_dir is not None:
        return base_dir.expanduser().resolve()
    return (Path.home() / "nlp_resources").resolve()


def _lowres_data_runtime_env(base_dir: Path | None = None) -> dict[str, str]:
    resolved_base = _lowres_data_base_dir(base_dir)
    return {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
        "HF_DATASETS_CACHE": str(resolved_base / "cache" / "datasets"),
        "HF_HOME": str(resolved_base / "cache" / "huggingface"),
        "TRANSFORMERS_CACHE": str(resolved_base / "cache" / "transformers"),
    }


def _python_module_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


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

align_app = build_project_adapter_app(
    project_id="align",
    help_text="BhaashikKit adapter CLI for the Bhaashik Align project.",
)

lowres_data_app = build_project_adapter_app(
    project_id="lowres-data",
    help_text="BhaashikKit adapter CLI for the Bhaashik Low-Resource Data Collection project.",
)

py_client_app = build_project_adapter_app(
    project_id="py-client",
    help_text="BhaashikKit adapter CLI for the Bhaashik Py Client project.",
)

django_app = build_project_adapter_app(
    project_id="django",
    help_text="BhaashikKit adapter CLI for the Django Core Extensible host project.",
)


@django_app.command("host-assets")
def django_host_assets(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the key generic-host assets for the Django multi-app website repository."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)

    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"
    urls_py = repo_root / "DjangoCoreMainWebSite" / "urls.py"
    plugin_host_py = repo_root / "DjangoCoreMainWebSite" / "plugin_host.py"
    asgi_py = repo_root / "DjangoCoreMainWebSite" / "asgi.py"
    wsgi_py = repo_root / "DjangoCoreMainWebSite" / "wsgi.py"
    main_app = repo_root / "main"
    main_app_config = main_app / "apps.py"
    templates_dir = repo_root / "templates"
    static_dir = repo_root / "static"
    environment_main = repo_root / "environment-main.yml"
    environment_yml = repo_root / "environment.yml"
    environment_manager = repo_root / "manage-environments.sh"
    py_client_bridge_script = repo_root / "run-py-client-bridge.sh"
    align_bridge_script = repo_root / "run-align-bridge.sh"
    ssf_bridge_script = repo_root / "run-ssf-bridge.sh"
    morph_bridge_script = repo_root / "run-morph-bridge.sh"
    project_toml = repo_root / "DjangoCoreExtensibleProject.toml"
    plugin_protocol = repo_root / "PLUGIN-HOST-PROTOCOL.md"
    readme = repo_root / "README.md"
    backend_dir = repo_root / "backend"
    frontend_dir = repo_root / "frontend"
    apps_dir = repo_root / "apps"
    py_client_root = (repo_root.parent / "BhaashikPyClient").resolve()
    align_root = (repo_root.parent / "BhaashikPyAlign").resolve()
    ssf_root = (repo_root.parent / "BhaashikSSFPyAPI").resolve()
    morph_root = (repo_root.parent / "BhaashikMorphologician").resolve()

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"manage_py: {manage_py}",
        f"manage_py_exists: {manage_py.exists()}",
        f"settings_py: {settings_py}",
        f"settings_py_exists: {settings_py.exists()}",
        f"urls_py: {urls_py}",
        f"urls_py_exists: {urls_py.exists()}",
        f"plugin_host_py: {plugin_host_py}",
        f"plugin_host_py_exists: {plugin_host_py.exists()}",
        f"asgi_py: {asgi_py}",
        f"asgi_py_exists: {asgi_py.exists()}",
        f"wsgi_py: {wsgi_py}",
        f"wsgi_py_exists: {wsgi_py.exists()}",
        f"main_app_dir: {main_app}",
        f"main_app_dir_exists: {main_app.exists()}",
        f"main_app_config: {main_app_config}",
        f"main_app_config_exists: {main_app_config.exists()}",
        f"templates_dir: {templates_dir}",
        f"templates_dir_exists: {templates_dir.exists()}",
        f"static_dir: {static_dir}",
        f"static_dir_exists: {static_dir.exists()}",
        f"environment_main_yml: {environment_main}",
        f"environment_main_yml_exists: {environment_main.exists()}",
        f"environment_yml: {environment_yml}",
        f"environment_yml_exists: {environment_yml.exists()}",
        f"manage_environments_script: {environment_manager}",
        f"manage_environments_script_exists: {environment_manager.exists()}",
        f"py_client_bridge_script: {py_client_bridge_script}",
        f"py_client_bridge_script_exists: {py_client_bridge_script.exists()}",
        f"align_bridge_script: {align_bridge_script}",
        f"align_bridge_script_exists: {align_bridge_script.exists()}",
        f"ssf_bridge_script: {ssf_bridge_script}",
        f"ssf_bridge_script_exists: {ssf_bridge_script.exists()}",
        f"morph_bridge_script: {morph_bridge_script}",
        f"morph_bridge_script_exists: {morph_bridge_script.exists()}",
        f"project_toml: {project_toml}",
        f"project_toml_exists: {project_toml.exists()}",
        f"plugin_protocol_doc: {plugin_protocol}",
        f"plugin_protocol_doc_exists: {plugin_protocol.exists()}",
        f"readme: {readme}",
        f"readme_exists: {readme.exists()}",
        f"backend_dir: {backend_dir}",
        f"backend_dir_exists: {backend_dir.exists()}",
        f"frontend_dir: {frontend_dir}",
        f"frontend_dir_exists: {frontend_dir.exists()}",
        f"apps_dir: {apps_dir}",
        f"apps_dir_exists: {apps_dir.exists()}",
        f"py_client_repo: {py_client_root}",
        f"py_client_repo_exists: {py_client_root.exists()}",
        f"align_repo: {align_root}",
        f"align_repo_exists: {align_root.exists()}",
        f"ssf_repo: {ssf_root}",
        f"ssf_repo_exists: {ssf_root.exists()}",
        f"morph_repo: {morph_root}",
        f"morph_repo_exists: {morph_root.exists()}",
    ]
    typer.echo("\n".join(lines))


@django_app.command("runserver")
def django_runserver(
    port: int = typer.Option(8000, "--port", min=1, help="Port to use for the Django dev server."),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the Django dev server instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the generic Django-host development server command."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "runserver", str(port)],
        execute=execute,
        env=_django_host_env(repo_root),
    )


@django_app.command("check-host")
def django_check_host(
    deploy: bool = typer.Option(
        False,
        "--deploy",
        help="Include Django's deployment-oriented system checks.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the Django system checks instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the generic Django-host system checks."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = ["python", "manage.py", "check"]
    if deploy:
        argv.append("--deploy")
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=_django_host_env(repo_root),
    )


@django_app.command("run-py-client-bridge")
def django_run_py_client_bridge(
    port: int = typer.Option(8000, "--port", min=1, help="Port to use for the Django dev server."),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the bridge-backed Django dev server instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the Django host with the PyClient bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "runserver", str(port)],
        execute=execute,
        env=_django_py_client_bridge_env(repo_root),
    )


@django_app.command("check-py-client-bridge")
def django_check_py_client_bridge(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run Django system checks with the PyClient bridge plugin mounted.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute Django system checks with the PyClient bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "check"],
        execute=execute,
        env=_django_py_client_bridge_env(repo_root),
    )


@django_app.command("run-align-bridge")
def django_run_align_bridge(
    port: int = typer.Option(8000, "--port", min=1, help="Port to use for the Django dev server."),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the bridge-backed Django dev server instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the Django host with the Align bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "runserver", str(port)],
        execute=execute,
        env=_django_align_bridge_env(repo_root),
    )


@django_app.command("check-align-bridge")
def django_check_align_bridge(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run Django system checks with the Align bridge plugin mounted.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute Django system checks with the Align bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "check"],
        execute=execute,
        env=_django_align_bridge_env(repo_root),
    )


@django_app.command("run-ssf-bridge")
def django_run_ssf_bridge(
    port: int = typer.Option(8000, "--port", min=1, help="Port to use for the Django dev server."),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the bridge-backed Django dev server instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the Django host with the SSF bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "runserver", str(port)],
        execute=execute,
        env=_django_ssf_bridge_env(repo_root),
    )


@django_app.command("check-ssf-bridge")
def django_check_ssf_bridge(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run Django system checks with the SSF bridge plugin mounted.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute Django system checks with the SSF bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "check"],
        execute=execute,
        env=_django_ssf_bridge_env(repo_root),
    )


@django_app.command("run-morph-bridge")
def django_run_morph_bridge(
    port: int = typer.Option(8000, "--port", min=1, help="Port to use for the Django dev server."),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the bridge-backed Django dev server instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the Django host with the Morph bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "runserver", str(port)],
        execute=execute,
        env=_django_morph_bridge_env(repo_root),
    )


@django_app.command("check-morph-bridge")
def django_check_morph_bridge(
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run Django system checks with the Morph bridge plugin mounted.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute Django system checks with the Morph bridge plugin mounted."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "manage.py", "check"],
        execute=execute,
        env=_django_morph_bridge_env(repo_root),
    )


@django_app.command("plugin-readiness")
def django_plugin_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight Django import probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current checkout looks ready as a generic Django plugin host."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)

    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"
    urls_py = repo_root / "DjangoCoreMainWebSite" / "urls.py"
    plugin_host_py = repo_root / "DjangoCoreMainWebSite" / "plugin_host.py"
    main_app = repo_root / "main"
    main_app_config = main_app / "apps.py"
    templates_dir = repo_root / "templates"
    static_dir = repo_root / "static"
    environment_main = repo_root / "environment-main.yml"
    environment_manager = repo_root / "manage-environments.sh"
    py_client_bridge_script = repo_root / "run-py-client-bridge.sh"
    align_bridge_script = repo_root / "run-align-bridge.sh"
    ssf_bridge_script = repo_root / "run-ssf-bridge.sh"
    morph_bridge_script = repo_root / "run-morph-bridge.sh"
    project_toml = repo_root / "DjangoCoreExtensibleProject.toml"
    plugin_protocol = repo_root / "PLUGIN-HOST-PROTOCOL.md"
    backend_dir = repo_root / "backend"
    frontend_dir = repo_root / "frontend"
    apps_dir = repo_root / "apps"
    python_tool = shutil.which("python")
    django_module = _python_module_available("django")

    checks = [
        ("manage_py_exists", manage_py.exists(), str(manage_py)),
        ("settings_py_exists", settings_py.exists(), str(settings_py)),
        ("urls_py_exists", urls_py.exists(), str(urls_py)),
        ("plugin_host_py_exists", plugin_host_py.exists(), str(plugin_host_py)),
        ("main_app_dir_exists", main_app.exists(), str(main_app)),
        ("main_app_config_exists", main_app_config.exists(), str(main_app_config)),
        ("templates_dir_exists", templates_dir.exists(), str(templates_dir)),
        ("static_dir_exists", static_dir.exists(), str(static_dir)),
        ("environment_main_yml_exists", environment_main.exists(), str(environment_main)),
        ("manage_environments_script_exists", environment_manager.exists(), str(environment_manager)),
        ("py_client_bridge_script_exists", py_client_bridge_script.exists(), str(py_client_bridge_script)),
        ("align_bridge_script_exists", align_bridge_script.exists(), str(align_bridge_script)),
        ("ssf_bridge_script_exists", ssf_bridge_script.exists(), str(ssf_bridge_script)),
        ("morph_bridge_script_exists", morph_bridge_script.exists(), str(morph_bridge_script)),
        ("project_toml_exists", project_toml.exists(), str(project_toml)),
        ("plugin_protocol_doc_exists", plugin_protocol.exists(), str(plugin_protocol)),
        ("tool_python", python_tool is not None, python_tool or "not found on PATH"),
        ("module_django", django_module, "importlib.util.find_spec('django')"),
        ("backend_dir_exists", backend_dir.exists(), str(backend_dir)),
        ("frontend_dir_exists", frontend_dir.exists(), str(frontend_dir)),
        ("apps_dir_exists", apps_dir.exists(), str(apps_dir)),
    ]

    generic_host_ready = all(
        [
            manage_py.exists(),
            settings_py.exists(),
            urls_py.exists(),
            plugin_host_py.exists(),
            main_app.exists(),
            main_app_config.exists(),
            templates_dir.exists(),
            static_dir.exists(),
            environment_main.exists(),
            environment_manager.exists(),
            py_client_bridge_script.exists(),
            align_bridge_script.exists(),
            ssf_bridge_script.exists(),
            morph_bridge_script.exists(),
            plugin_protocol.exists(),
        ]
    )
    plugin_host_ready = all([generic_host_ready, apps_dir.exists()])
    documented_split_matches_repo = all([backend_dir.exists(), frontend_dir.exists()])

    hints: list[str] = []
    commands: list[str] = []
    if not django_module:
        hints.append("Install Django and the host dependencies before relying on manage.py checks from this checkout.")
        commands.append("bk-django install --profile dev-conda")
    if not apps_dir.exists():
        hints.append("The repo is currently a single-root Django host; add a stable apps/ plugin layout before treating it as a true multi-app plugin host.")
    if not documented_split_matches_repo:
        hints.append("Keep the generic host contract aligned with the real repo layout; the current README-style backend/frontend split is not the active checkout structure.")
    commands.extend(
        [
            "bk-django check-host",
            "bk-django runserver --port 8000",
            "bk-django check-py-client-bridge",
            "bk-django run-py-client-bridge --port 8000",
            "bk-django check-align-bridge",
            "bk-django run-align-bridge --port 8000",
            "bk-django check-ssf-bridge",
            "bk-django run-ssf-bridge --port 8000",
            "bk-django check-morph-bridge",
            "bk-django run-morph-bridge --port 8000",
        ]
    )

    if probe:
        settings_probe_ok, settings_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "-c", "import DjangoCoreMainWebSite.settings"],
            env=_django_host_env(repo_root),
        )
        manage_probe_ok, manage_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "manage.py", "check"],
            env=_django_host_env(repo_root),
        )
        checks.extend(
            [
                ("settings_probe_ok", settings_probe_ok, settings_probe_detail),
                ("manage_check_probe_ok", manage_probe_ok, manage_probe_detail),
            ]
        )
        if not settings_probe_ok:
            hints.append("Fix the Django checkout bootstrap so DjangoCoreMainWebSite.settings can be imported from the repo root.")
        if not manage_probe_ok:
            hints.append("Fix the host dependency/bootstrap path so python manage.py check succeeds.")

    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("generic_host_ready", generic_host_ready),
            ("plugin_host_ready", plugin_host_ready),
            ("documented_split_matches_repo", documented_split_matches_repo),
        ],
        hints=hints,
        commands=commands,
    )


@django_app.command("align-bridge-readiness")
def django_align_bridge_readiness(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the Django host is aligned with BhaashikPyAlign as a hosted web plugin."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    align_root = (repo_root.parent / "BhaashikPyAlign").resolve()
    align_readme = align_root / "README.md"
    align_django_dir = align_root / "Django"
    align_django_readme = align_django_dir / "README.md"
    align_django_bridge = align_django_dir / "web-host-bridge.toml"
    align_plugin_app = align_root / "bhaashik_py_align" / "django_bridge" / "apps.py"
    align_plugin_urls = align_root / "bhaashik_py_align" / "django_bridge" / "urls.py"
    align_dashboard = (
        align_root
        / "bhaashik_py_align"
        / "django_bridge"
        / "templates"
        / "bhaashik_py_align"
        / "django_bridge"
        / "dashboard.html"
    )
    align_sample_input = align_root / "input" / "hin-bho.A3.final"
    align_sample_output = align_root / "output" / "hindi_bhojpuri.A3.final"
    align_bridge_script = repo_root / "run-align-bridge.sh"
    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"

    checks = [
        ("django_manage_py_exists", manage_py.exists(), str(manage_py)),
        ("django_settings_py_exists", settings_py.exists(), str(settings_py)),
        ("align_repo_exists", align_root.exists(), str(align_root)),
        ("align_readme_exists", align_readme.exists(), str(align_readme)),
        ("align_django_dir_exists", align_django_dir.exists(), str(align_django_dir)),
        ("align_django_readme_exists", align_django_readme.exists(), str(align_django_readme)),
        ("align_django_bridge_exists", align_django_bridge.exists(), str(align_django_bridge)),
        ("align_plugin_app_exists", align_plugin_app.exists(), str(align_plugin_app)),
        ("align_plugin_urls_exists", align_plugin_urls.exists(), str(align_plugin_urls)),
        ("align_dashboard_exists", align_dashboard.exists(), str(align_dashboard)),
        ("align_sample_input_exists", align_sample_input.exists(), str(align_sample_input)),
        ("align_sample_output_exists", align_sample_output.exists(), str(align_sample_output)),
        ("align_bridge_script_exists", align_bridge_script.exists(), str(align_bridge_script)),
    ]

    bridge_declared = all(
        [
            align_root.exists(),
            align_readme.exists(),
            align_django_dir.exists(),
            align_django_readme.exists(),
            align_django_bridge.exists(),
            align_plugin_app.exists(),
            align_plugin_urls.exists(),
            align_bridge_script.exists(),
        ]
    )
    hosted_surface_ready = all(
        [
            bridge_declared,
            manage_py.exists(),
            settings_py.exists(),
            align_dashboard.exists(),
            align_sample_input.exists(),
        ]
    )
    hints = [
        "Keep the Django host generic-first; Align should expose a plugin surface instead of becoming a host-specific fork.",
        "Let the Align bridge focus on hosted alignment views while standalone desktop packaging stays with BhaashikPyClient.",
        "Use lightweight sample data and bridge payloads here; heavier alignment workflows should remain in the core Align CLI and library surfaces.",
    ]
    commands = [
        "bk-align alignment-assets",
        "bk-django check-align-bridge",
        "bk-django run-align-bridge --port 8000",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("bridge_declared", bridge_declared),
            ("hosted_surface_ready", hosted_surface_ready),
        ],
        hints=hints,
        commands=commands,
    )


@django_app.command("ssf-bridge-readiness")
def django_ssf_bridge_readiness(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the Django host is aligned with BhaashikSSFPyAPI as a hosted web plugin."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    ssf_root = (repo_root.parent / "BhaashikSSFPyAPI").resolve()
    ssf_readme = ssf_root / "README.md"
    ssf_django_dir = ssf_root / "Django"
    ssf_django_readme = ssf_django_dir / "README.md"
    ssf_django_bridge = ssf_django_dir / "web-host-bridge.toml"
    ssf_plugin_app = ssf_root / "src" / "bhaashik" / "ssf" / "django_bridge" / "apps.py"
    ssf_plugin_urls = ssf_root / "src" / "bhaashik" / "ssf" / "django_bridge" / "urls.py"
    ssf_dashboard = (
        ssf_root
        / "src"
        / "bhaashik"
        / "ssf"
        / "django_bridge"
        / "templates"
        / "bhaashik"
        / "ssf"
        / "django_bridge"
        / "dashboard.html"
    )
    ssf_sample = ssf_root / "tests" / "data" / "simple_sentence.ssf"
    ssf_bridge_script = repo_root / "run-ssf-bridge.sh"
    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"

    checks = [
        ("django_manage_py_exists", manage_py.exists(), str(manage_py)),
        ("django_settings_py_exists", settings_py.exists(), str(settings_py)),
        ("ssf_repo_exists", ssf_root.exists(), str(ssf_root)),
        ("ssf_readme_exists", ssf_readme.exists(), str(ssf_readme)),
        ("ssf_django_dir_exists", ssf_django_dir.exists(), str(ssf_django_dir)),
        ("ssf_django_readme_exists", ssf_django_readme.exists(), str(ssf_django_readme)),
        ("ssf_django_bridge_exists", ssf_django_bridge.exists(), str(ssf_django_bridge)),
        ("ssf_plugin_app_exists", ssf_plugin_app.exists(), str(ssf_plugin_app)),
        ("ssf_plugin_urls_exists", ssf_plugin_urls.exists(), str(ssf_plugin_urls)),
        ("ssf_dashboard_exists", ssf_dashboard.exists(), str(ssf_dashboard)),
        ("ssf_sample_exists", ssf_sample.exists(), str(ssf_sample)),
        ("ssf_bridge_script_exists", ssf_bridge_script.exists(), str(ssf_bridge_script)),
    ]

    bridge_declared = all(
        [
            ssf_root.exists(),
            ssf_readme.exists(),
            ssf_django_dir.exists(),
            ssf_django_readme.exists(),
            ssf_django_bridge.exists(),
            ssf_plugin_app.exists(),
            ssf_plugin_urls.exists(),
            ssf_bridge_script.exists(),
        ]
    )
    hosted_surface_ready = all(
        [
            bridge_declared,
            manage_py.exists(),
            settings_py.exists(),
            ssf_dashboard.exists(),
            ssf_sample.exists(),
        ]
    )
    hints = [
        "Keep the Django host generic-first; SSF should expose a plugin surface instead of duplicating host logic.",
        "Use the SSF bridge for lightweight parser and conversion views while heavier corpus workflows stay in the SSF CLI and scripts.",
        "Leave desktop wrapping to BhaashikPyClient even when the underlying web surface is hosted through Django.",
    ]
    commands = [
        "bk-django check-ssf-bridge",
        "bk-django run-ssf-bridge --port 8000",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("bridge_declared", bridge_declared),
            ("hosted_surface_ready", hosted_surface_ready),
        ],
        hints=hints,
        commands=commands,
    )


@django_app.command("morph-bridge-readiness")
def django_morph_bridge_readiness(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the Django host is aligned with BhaashikMorphologician as a hosted web plugin."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    morph_root = (repo_root.parent / "BhaashikMorphologician").resolve()
    morph_readme = morph_root / "README.md"
    morph_django_dir = morph_root / "Django"
    morph_django_readme = morph_django_dir / "README.md"
    morph_django_bridge = morph_django_dir / "web-host-bridge.toml"
    morph_plugin_app = morph_root / "src" / "bhaashik" / "morph" / "django_bridge" / "apps.py"
    morph_plugin_urls = morph_root / "src" / "bhaashik" / "morph" / "django_bridge" / "urls.py"
    morph_dashboard = (
        morph_root
        / "src"
        / "bhaashik"
        / "morph"
        / "django_bridge"
        / "templates"
        / "bhaashik"
        / "morph"
        / "django_bridge"
        / "dashboard.html"
    )
    morph_sample_runtime = morph_root / "tests" / "fixtures" / "sample_runtime.dix"
    morph_bridge_script = repo_root / "run-morph-bridge.sh"
    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"

    checks = [
        ("django_manage_py_exists", manage_py.exists(), str(manage_py)),
        ("django_settings_py_exists", settings_py.exists(), str(settings_py)),
        ("morph_repo_exists", morph_root.exists(), str(morph_root)),
        ("morph_readme_exists", morph_readme.exists(), str(morph_readme)),
        ("morph_django_dir_exists", morph_django_dir.exists(), str(morph_django_dir)),
        ("morph_django_readme_exists", morph_django_readme.exists(), str(morph_django_readme)),
        ("morph_django_bridge_exists", morph_django_bridge.exists(), str(morph_django_bridge)),
        ("morph_plugin_app_exists", morph_plugin_app.exists(), str(morph_plugin_app)),
        ("morph_plugin_urls_exists", morph_plugin_urls.exists(), str(morph_plugin_urls)),
        ("morph_dashboard_exists", morph_dashboard.exists(), str(morph_dashboard)),
        ("morph_sample_runtime_exists", morph_sample_runtime.exists(), str(morph_sample_runtime)),
        ("morph_bridge_script_exists", morph_bridge_script.exists(), str(morph_bridge_script)),
    ]

    bridge_declared = all(
        [
            morph_root.exists(),
            morph_readme.exists(),
            morph_django_dir.exists(),
            morph_django_readme.exists(),
            morph_django_bridge.exists(),
            morph_plugin_app.exists(),
            morph_plugin_urls.exists(),
            morph_bridge_script.exists(),
        ]
    )
    hosted_surface_ready = all(
        [
            bridge_declared,
            manage_py.exists(),
            settings_py.exists(),
            morph_dashboard.exists(),
            morph_sample_runtime.exists(),
        ]
    )
    hints = [
        "Keep the Django host generic-first; Morph should expose a plugin surface instead of duplicating host logic.",
        "Use the Morph bridge for lightweight notation and runtime previews while heavier build and packaging workflows stay in the Morph CLI.",
        "Leave standalone desktop wrapping to BhaashikPyClient even when Morph exposes a hosted web surface.",
    ]
    commands = [
        "bk-django check-morph-bridge",
        "bk-django run-morph-bridge --port 8000",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("bridge_declared", bridge_declared),
            ("hosted_surface_ready", hosted_surface_ready),
        ],
        hints=hints,
        commands=commands,
    )


@django_app.command("py-client-bridge-readiness")
def django_py_client_bridge_readiness(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the Django host is aligned with PyClient as the desktop handoff layer."""
    project = _load_project("django", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    py_client_root = (repo_root.parent / "BhaashikPyClient").resolve()
    py_client_integration_matrix = py_client_root / "docs" / "architecture" / "integration-matrix.md"
    py_client_django_dir = py_client_root / "Django"
    py_client_django_readme = py_client_django_dir / "README.md"
    py_client_django_bridge = py_client_django_dir / "web-host-bridge.toml"
    py_client_plugin_app = py_client_root / "src" / "bhaashik_py_client" / "django_bridge" / "apps.py"
    py_client_plugin_urls = py_client_root / "src" / "bhaashik_py_client" / "django_bridge" / "urls.py"
    py_client_bridge_script = repo_root / "run-py-client-bridge.sh"
    lowres_bridge = py_client_root / "src" / "frontend" / "public" / "lowres-data-inventory.json"
    integration_bridge = py_client_root / "src" / "frontend" / "public" / "integration-status.json"
    manage_py = repo_root / "manage.py"
    settings_py = repo_root / "DjangoCoreMainWebSite" / "settings.py"

    checks = [
        ("django_manage_py_exists", manage_py.exists(), str(manage_py)),
        ("django_settings_py_exists", settings_py.exists(), str(settings_py)),
        ("py_client_repo_exists", py_client_root.exists(), str(py_client_root)),
        ("py_client_integration_matrix_exists", py_client_integration_matrix.exists(), str(py_client_integration_matrix)),
        ("py_client_django_dir_exists", py_client_django_dir.exists(), str(py_client_django_dir)),
        ("py_client_django_readme_exists", py_client_django_readme.exists(), str(py_client_django_readme)),
        ("py_client_django_bridge_exists", py_client_django_bridge.exists(), str(py_client_django_bridge)),
        ("py_client_plugin_app_exists", py_client_plugin_app.exists(), str(py_client_plugin_app)),
        ("py_client_plugin_urls_exists", py_client_plugin_urls.exists(), str(py_client_plugin_urls)),
        ("py_client_bridge_script_exists", py_client_bridge_script.exists(), str(py_client_bridge_script)),
        ("py_client_lowres_bridge_exists", lowres_bridge.exists(), str(lowres_bridge)),
        ("py_client_integration_bridge_exists", integration_bridge.exists(), str(integration_bridge)),
    ]

    desktop_handoff_ready = all(
        [
            manage_py.exists(),
            settings_py.exists(),
            py_client_root.exists(),
            py_client_integration_matrix.exists(),
            py_client_django_dir.exists(),
            py_client_django_readme.exists(),
            py_client_django_bridge.exists(),
            py_client_plugin_app.exists(),
            py_client_plugin_urls.exists(),
            py_client_bridge_script.exists(),
            lowres_bridge.exists(),
            integration_bridge.exists(),
        ]
    )
    bridge_declared = all(
        [
            py_client_root.exists(),
            py_client_integration_matrix.exists(),
            py_client_django_dir.exists(),
            py_client_django_readme.exists(),
            py_client_django_bridge.exists(),
            py_client_plugin_app.exists(),
            py_client_plugin_urls.exists(),
            py_client_bridge_script.exists(),
        ]
    )
    hints = [
        "Keep DjangoCoreExtensibleProject generic-first; Bhaashik-specific web integrations should layer on top instead of redefining the host as a domain-specific app.",
        "Route standalone desktop packaging through BhaashikPyClient rather than adding a separate desktop packaging stack inside the Django host repo.",
        "Treat PyClient's frontend bridge files as the current structured handoff surface for desktop-facing status and shared artifact visibility.",
        "Let web-app integrations target this Django host, while PyClient remains the desktop shell that can wrap or surface those web experiences.",
    ]
    commands = [
        "bk-py-client sync-frontend-bridges",
        "bk-py-client lowres-data-readiness",
        "bk-django check-py-client-bridge",
        "bk-django run-py-client-bridge --port 8000",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("bridge_declared", bridge_declared),
            ("desktop_handoff_ready", desktop_handoff_ready),
        ],
        hints=hints,
        commands=commands,
    )


@lowres_data_app.command("storage-assets")
def lowres_data_storage_assets(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the key config, runtime, and download scripts for heavy artifact management."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("lowres-data")
    repo_root = _resolve_repo_path(project.repository_path)

    config_file = repo_root / "config" / "config.yaml"
    runtime_file = repo_root / "bhaashik" / "lowres_data" / "runtime.py"
    download_all = repo_root / "scripts" / "download_all.py"
    download_nllb = repo_root / "scripts" / "download_nllb.py"
    verify_downloads = repo_root / "scripts" / "verify_downloads.py"
    artifact_inventory = repo_root / "scripts" / "generate_artifact_inventory.py"
    monitor_downloads = repo_root / "scripts" / "monitor_downloads.py"
    legacy_base_dir = "/mnt/data/nlp_resources"
    default_base_dir = _lowres_data_base_dir()

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"config_file: {config_file}",
        f"config_file_exists: {config_file.exists()}",
        f"runtime_file: {runtime_file}",
        f"runtime_file_exists: {runtime_file.exists()}",
        f"download_all_script: {download_all}",
        f"download_all_script_exists: {download_all.exists()}",
        f"download_nllb_script: {download_nllb}",
        f"download_nllb_script_exists: {download_nllb.exists()}",
        f"verify_downloads_script: {verify_downloads}",
        f"verify_downloads_script_exists: {verify_downloads.exists()}",
        f"artifact_inventory_script: {artifact_inventory}",
        f"artifact_inventory_script_exists: {artifact_inventory.exists()}",
        f"monitor_downloads_script: {monitor_downloads}",
        f"monitor_downloads_script_exists: {monitor_downloads.exists()}",
        f"legacy_config_base_dir: {legacy_base_dir}",
        f"canonical_default_base_dir: {default_base_dir}",
    ]
    typer.echo("\n".join(lines))


@lowres_data_app.command("resolve-base-dir")
def lowres_data_resolve_base_dir(
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the canonical derived heavy-artifact paths for one base directory."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    env = _lowres_data_runtime_env(resolved_base)

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"effective_base_dir: {resolved_base}",
        f"datasets_dir: {resolved_base / 'datasets'}",
        f"models_dir: {resolved_base / 'models'}",
        f"cache_dir: {resolved_base / 'cache'}",
        f"logs_dir: {resolved_base / 'logs'}",
        f"hf_datasets_cache: {env['HF_DATASETS_CACHE']}",
        f"hf_home: {env['HF_HOME']}",
        f"transformers_cache: {env['TRANSFORMERS_CACHE']}",
    ]
    typer.echo("\n".join(lines))


@lowres_data_app.command("download-all")
def lowres_data_download_all(
    resources: str | None = typer.Option(
        None,
        "--resources",
        help="Comma-separated resources to download.",
    ),
    skip_llms: bool = typer.Option(
        True,
        "--skip-llms/--include-llms",
        help="Skip the optional LLM downloads by default.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the download command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the lowres-data bulk download entrypoint with canonical paths."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = ["python", "scripts/download_all.py"]
    if resources:
        argv.extend(["--resources", resources])
    if skip_llms:
        argv.append("--skip-llms")
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=_lowres_data_runtime_env(base_dir),
    )


@lowres_data_app.command("download-nllb")
def lowres_data_download_nllb(
    models: str | None = typer.Option(
        None,
        "--models",
        help="Comma-separated NLLB model names to download.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the NLLB download command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the NLLB downloader with canonical paths."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = ["python", "scripts/download_nllb.py"]
    if models:
        argv.extend(["--models", models])
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=_lowres_data_runtime_env(base_dir),
    )


@lowres_data_app.command("verify-downloads")
def lowres_data_verify_downloads(
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the verification command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the download-verification workflow with canonical paths."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "scripts/verify_downloads.py"],
        execute=execute,
        env=_lowres_data_runtime_env(base_dir),
    )


@lowres_data_app.command("artifact-inventory")
def lowres_data_artifact_inventory(
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output JSON path. Defaults to $BASE_DIR/logs/artifact_inventory.json.",
    ),
    pretty: bool = typer.Option(
        False,
        "--pretty",
        help="Pretty-print the inventory to stdout in addition to writing the file.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the inventory command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the shared artifact-inventory generator."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    argv = ["python", "scripts/generate_artifact_inventory.py"]
    if output:
        argv.extend(["--output", str(output)])
    if pretty:
        argv.append("--pretty")
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=_lowres_data_runtime_env(base_dir),
    )


@lowres_data_app.command("artifact-readiness")
def lowres_data_artifact_readiness(
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Base directory for datasets, models, and caches. Defaults to ~/nlp_resources.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether lowres-data is aligned with the BhaashikKit artifact-root policy."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    env = _lowres_data_runtime_env(resolved_base)

    config_file = repo_root / "config" / "config.yaml"
    runtime_file = repo_root / "bhaashik" / "lowres_data" / "runtime.py"
    download_all = repo_root / "scripts" / "download_all.py"
    download_nllb = repo_root / "scripts" / "download_nllb.py"
    verify_downloads = repo_root / "scripts" / "verify_downloads.py"
    artifact_inventory = repo_root / "scripts" / "generate_artifact_inventory.py"

    legacy_config_base_dir = '/mnt/data/nlp_resources'
    checks = [
        ("config_file_exists", config_file.exists(), str(config_file)),
        ("runtime_file_exists", runtime_file.exists(), str(runtime_file)),
        ("download_all_script_exists", download_all.exists(), str(download_all)),
        ("download_nllb_script_exists", download_nllb.exists(), str(download_nllb)),
        ("verify_downloads_script_exists", verify_downloads.exists(), str(verify_downloads)),
        ("artifact_inventory_script_exists", artifact_inventory.exists(), str(artifact_inventory)),
        ("canonical_base_dir_absolute", resolved_base.is_absolute(), str(resolved_base)),
        ("hf_home_under_base_dir", Path(env["HF_HOME"]).is_relative_to(resolved_base), env["HF_HOME"]),
        ("hf_datasets_cache_under_base_dir", Path(env["HF_DATASETS_CACHE"]).is_relative_to(resolved_base), env["HF_DATASETS_CACHE"]),
        ("transformers_cache_under_base_dir", Path(env["TRANSFORMERS_CACHE"]).is_relative_to(resolved_base), env["TRANSFORMERS_CACHE"]),
        ("legacy_config_base_dir_present", False, legacy_config_base_dir),
    ]

    adapter_policy_ready = all(
        [
            config_file.exists(),
            runtime_file.exists(),
            download_all.exists(),
            download_nllb.exists(),
            verify_downloads.exists(),
            artifact_inventory.exists(),
            resolved_base.is_absolute(),
        ]
    )
    repo_policy_ready = True

    hints = [
        "Use a user-selected BASE_DIR when available; otherwise default to ~/nlp_resources.",
        "Keep BHAASHIK_LOWRES_DATA_ROOT aligned with BASE_DIR unless you intentionally consume a different shared download root.",
        "Treat NLPLowResLangDataCollection as the canonical owner for shared downloaded corpora and models.",
        "Publish $BASE_DIR/logs/artifact_inventory.json so sibling consumers can inspect shared artifact state without duplicating discovery logic.",
    ]
    commands = [
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} HF_DATASETS_CACHE={env['HF_DATASETS_CACHE']} HF_HOME={env['HF_HOME']} TRANSFORMERS_CACHE={env['TRANSFORMERS_CACHE']} python scripts/download_all.py --skip-llms",
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} HF_DATASETS_CACHE={env['HF_DATASETS_CACHE']} HF_HOME={env['HF_HOME']} TRANSFORMERS_CACHE={env['TRANSFORMERS_CACHE']} python scripts/verify_downloads.py",
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} HF_DATASETS_CACHE={env['HF_DATASETS_CACHE']} HF_HOME={env['HF_HOME']} TRANSFORMERS_CACHE={env['TRANSFORMERS_CACHE']} python scripts/generate_artifact_inventory.py",
    ]

    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[
            ("adapter_policy_ready", adapter_policy_ready),
            ("repo_policy_ready", repo_policy_ready),
        ],
        hints=hints,
        commands=commands,
    )


@lowres_data_app.command("consumer-alignment")
def lowres_data_consumer_alignment(
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Audit whether sibling consumer projects are aligned to the shared lowres-data root."""
    project = _load_project("lowres-data", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    py_client_root = (repo_root.parent / "BhaashikPyClient").resolve()
    lrl_trans_root = (repo_root.parent / "BhaashikLowsResLangTrans").resolve()
    bilingual_root = (repo_root.parent / "BilingualEmbeddings").resolve()

    checks = [
        ("canonical_root_absolute", resolved_base.is_absolute(), str(resolved_base)),
        ("py_client_repo_exists", py_client_root.exists(), str(py_client_root)),
        ("lrl_trans_repo_exists", lrl_trans_root.exists(), str(lrl_trans_root)),
        ("bilingual_embeddings_repo_exists", bilingual_root.exists(), str(bilingual_root)),
        (
            "artifact_inventory_script_exists",
            (repo_root / "scripts" / "generate_artifact_inventory.py").exists(),
            str(repo_root / "scripts" / "generate_artifact_inventory.py"),
        ),
        (
            "py_client_integration_matrix_exists",
            (py_client_root / "docs" / "architecture" / "integration-matrix.md").exists(),
            str(py_client_root / "docs" / "architecture" / "integration-matrix.md"),
        ),
        (
            "lrl_trans_env_template_exists",
            (lrl_trans_root / ".env.example").exists(),
            str(lrl_trans_root / ".env.example"),
        ),
        (
            "bilingual_setup_script_exists",
            (bilingual_root / "setup_project.py").exists(),
            str(bilingual_root / "setup_project.py"),
        ),
    ]
    consumers_declared = all(
        [
            py_client_root.exists(),
            lrl_trans_root.exists(),
            bilingual_root.exists(),
            (repo_root / "scripts" / "generate_artifact_inventory.py").exists(),
            (py_client_root / "docs" / "architecture" / "integration-matrix.md").exists(),
            (lrl_trans_root / ".env.example").exists(),
            (bilingual_root / "setup_project.py").exists(),
        ]
    )
    hints = [
        "Keep NLPLowResLangDataCollection as the owner of shared downloaded corpora/models.",
        "Point consumer repos at the same BHAASHIK_LOWRES_DATA_ROOT to avoid duplicate downloads.",
        "Publish and inspect artifact_inventory.json so consumers can discover shared resources from one canonical snapshot.",
        "Use repo-local paths only for derived outputs such as checkpoints, embeddings, reports, and packaged UI assets.",
    ]
    commands = [
        f"bk-lowres-data resolve-base-dir --base-dir {resolved_base}",
        f"bk-lowres-data artifact-inventory --base-dir {resolved_base}",
        f"bk-py-client lowres-data-readiness --base-dir {resolved_base}",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[("consumers_declared", consumers_declared)],
        hints=hints,
        commands=commands,
    )


@align_app.command("alignment-assets")
def align_alignment_assets(
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Show the key examples, notebooks, docs, and sample alignment outputs."""
    registry_service = _build_registry_service(projects_dir=projects_dir)
    registry_service.load_projects_from_directory()
    project = registry_service.get_project("align")
    repo_root = _resolve_repo_path(project.repository_path)

    examples_dir = repo_root / "examples"
    notebooks_dir = repo_root / "notebooks"
    install_doc = repo_root / "INSTALL.md"
    test_report = repo_root / "TEST_REPORT.md"
    output_dir = repo_root / "output"
    sample_output = output_dir / "hindi_bhojpuri.A3.final"
    reverse_sample_output = output_dir / "bhojpuri_hindi.A3.final"
    gdfa_output = output_dir / "hindi_bhojpuri.gdfa.A3.final"

    example_names = sorted(path.name for path in examples_dir.glob("*.py")) if examples_dir.exists() else []
    notebook_names = sorted(path.name for path in notebooks_dir.iterdir()) if notebooks_dir.exists() else []

    lines = [
        f"project_id: {project.project_id}",
        f"repository_path: {repo_root}",
        f"examples_dir: {examples_dir}",
        f"examples_dir_exists: {examples_dir.exists()}",
        f"examples: {', '.join(example_names) if example_names else '-'}",
        f"notebooks_dir: {notebooks_dir}",
        f"notebooks_dir_exists: {notebooks_dir.exists()}",
        f"notebooks: {', '.join(notebook_names) if notebook_names else '-'}",
        f"install_doc: {install_doc}",
        f"install_doc_exists: {install_doc.exists()}",
        f"test_report: {test_report}",
        f"test_report_exists: {test_report.exists()}",
        f"output_dir: {output_dir}",
        f"output_dir_exists: {output_dir.exists()}",
        f"sample_output: {sample_output}",
        f"sample_output_exists: {sample_output.exists()}",
        f"reverse_sample_output: {reverse_sample_output}",
        f"reverse_sample_output_exists: {reverse_sample_output.exists()}",
        f"gdfa_output: {gdfa_output}",
        f"gdfa_output_exists: {gdfa_output.exists()}",
    ]
    typer.echo("\n".join(lines))


@align_app.command("sentence-demo")
def align_sentence_demo(
    src: str = typer.Option(
        "the cat sat on the mat",
        "--src",
        help="Source sentence for the alignment demo.",
    ),
    tgt: str = typer.Option(
        "le chat était sur le tapis",
        "--tgt",
        help="Target sentence for the alignment demo.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the sentence alignment command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented sentence-alignment demo."""
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=["python", "-m", "bhaashik.align.cli", "sentence", "--src", src, "--tgt", tgt],
        execute=execute,
        env=_align_workspace_env(repo_root),
    )


@align_app.command("file-demo")
def align_file_demo(
    src_file: Path = typer.Option(
        Path("data/corpus.eng.tok"),
        "--src-file",
        help="Source tokenized corpus path relative to the Align repository.",
    ),
    tgt_file: Path = typer.Option(
        Path("data/corpus.fra.tok"),
        "--tgt-file",
        help="Target tokenized corpus path relative to the Align repository.",
    ),
    output_dir: Path = typer.Option(
        Path("output"),
        "--output-dir",
        help="Output directory relative to the Align repository.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the file alignment command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented file-alignment workflow."""
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=[
            "python",
            "-m",
            "bhaashik.align.cli",
            "--log-level",
            "INFO",
            "--log-file",
            "alignment.log",
            "file",
            "--src-file",
            str(src_file),
            "--tgt-file",
            str(tgt_file),
            "--output-dir",
            str(output_dir),
        ],
        execute=execute,
        env=_align_workspace_env(repo_root),
    )


@align_app.command("tokenize-demo")
def align_tokenize_demo(
    src_dir: Path = typer.Option(
        Path("data/eng"),
        "--src-dir",
        help="Source directory root relative to the Align repository.",
    ),
    tgt_dir: Path = typer.Option(
        Path("data/fra"),
        "--tgt-dir",
        help="Target directory root relative to the Align repository.",
    ),
    src_lang: str = typer.Option(
        "eng",
        "--src-lang",
        help="Source language code.",
    ),
    tgt_lang: str = typer.Option(
        "fra",
        "--tgt-lang",
        help="Target language code.",
    ),
    tokenizer: str = typer.Option(
        "whitespace",
        "--tokenizer",
        help="Tokenizer choice to render.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the tokenize command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented tokenization workflow."""
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=[
            "python",
            "-m",
            "bhaashik.align.cli",
            "tokenize",
            "--src-dir",
            str(src_dir),
            "--tgt-dir",
            str(tgt_dir),
            "--src-lang",
            src_lang,
            "--tgt-lang",
            tgt_lang,
            "--tokenizer",
            tokenizer,
            "--verbose",
            "--dry-run",
        ],
        execute=execute,
        env=_align_workspace_env(repo_root),
    )


@align_app.command("dir-demo")
def align_dir_demo(
    src_dir: Path = typer.Option(
        Path("data/eng"),
        "--src-dir",
        help="Source directory root relative to the Align repository.",
    ),
    tgt_dir: Path = typer.Option(
        Path("data/fra"),
        "--tgt-dir",
        help="Target directory root relative to the Align repository.",
    ),
    output_root: Path = typer.Option(
        Path("output"),
        "--output-root",
        help="Output root relative to the Align repository.",
    ),
    src_lang: str = typer.Option(
        "eng",
        "--src-lang",
        help="Source language code.",
    ),
    tgt_lang: str = typer.Option(
        "fra",
        "--tgt-lang",
        help="Target language code.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the directory alignment command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the documented directory-alignment workflow."""
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=[
            "python",
            "-m",
            "bhaashik.align.cli",
            "dir",
            "--src-dir",
            str(src_dir),
            "--tgt-dir",
            str(tgt_dir),
            "--output-root",
            str(output_root),
            "--src-lang",
            src_lang,
            "--tgt-lang",
            tgt_lang,
            "--verbose",
            "--dry-run",
        ],
        execute=execute,
        env=_align_workspace_env(repo_root),
    )


@align_app.command("refine-demo")
def align_refine_demo(
    alignment_file: Path = typer.Option(
        Path("output/hindi_bhojpuri.A3.final"),
        "--alignment-file",
        help="Input A3.final file relative to the Align repository.",
    ),
    output_file: Path = typer.Option(
        Path("output/hindi_bhojpuri.refined.A3.final"),
        "--output-file",
        help="Output refined A3.final file relative to the Align repository.",
    ),
    src_treebank: Path = typer.Option(
        Path("../BhaashikSSFPyAPI/tests/data/simple_sentence.ssf"),
        "--src-treebank",
        help="Source SSF treebank path relative to the Align repository.",
    ),
    tgt_treebank: Path = typer.Option(
        Path("../BhaashikSSFPyAPI/tests/data/simple_sentence.ssf"),
        "--tgt-treebank",
        help="Target SSF treebank path relative to the Align repository.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the refinement command instead of only printing it.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the alignment-refinement workflow against SSF treebanks."""
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    _run_project_command(
        repo_root=repo_root,
        argv=[
            "python",
            "-m",
            "bhaashik.align.cli",
            "refine",
            "--alignment-file",
            str(alignment_file),
            "--output-file",
            str(output_file),
            "--src-treebank",
            str(src_treebank),
            "--tgt-treebank",
            str(tgt_treebank),
            "--matching-strategy",
            "line_number",
            "--verbose",
        ],
        execute=execute,
        env=_align_workspace_env(repo_root),
    )


@align_app.command("workflow-readiness")
def align_workflow_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight import probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current Align checkout looks ready for core workflows."""
    _align_workflow_readiness(projects_dir=projects_dir, mode="all", probe=probe)


@align_app.command("core-readiness")
def align_core_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight import probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current Align checkout looks ready for the core Python workflow."""
    _align_workflow_readiness(projects_dir=projects_dir, mode="core", probe=probe)


@align_app.command("neural-readiness")
def align_neural_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight import probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current Align checkout looks ready for neural alignment workflows."""
    _align_workflow_readiness(projects_dir=projects_dir, mode="neural", probe=probe)


@align_app.command("refinement-readiness")
def align_refinement_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight import probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current Align checkout looks ready for SSF-backed refinement workflows."""
    _align_workflow_readiness(projects_dir=projects_dir, mode="refinement", probe=probe)


def _align_workflow_readiness(*, projects_dir: Path | None, mode: str, probe: bool) -> None:
    project = _load_project("align", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)

    cli_entry = repo_root / "bhaashik" / "align" / "cli.py"
    usage_doc = repo_root / "USAGE.md"
    install_doc = repo_root / "INSTALL.md"
    environment_yml = repo_root / "environment.yml"
    environment_minimal_yml = repo_root / "environment-minimal.yml"
    examples_dir = repo_root / "examples"
    sample_output = repo_root / "output" / "hindi_bhojpuri.A3.final"
    ssf_repo = (repo_root.parent / "BhaashikSSFPyAPI").resolve()
    ssf_src = ssf_repo / "src"
    python_tool = shutil.which("python")
    fast_align_tool = shutil.which("fast_align") or os.environ.get("FAST_ALIGN_BIN")
    sortedcontainers_module = _python_module_available("sortedcontainers")
    torch_module = _python_module_available("torch")
    transformers_module = _python_module_available("transformers")
    awesome_align_module = _python_module_available("awesome_align")
    indicnlp_module = _python_module_available("indicnlp")

    checks = [
        ("cli_entry_exists", cli_entry.exists(), str(cli_entry)),
        ("usage_doc_exists", usage_doc.exists(), str(usage_doc)),
        ("install_doc_exists", install_doc.exists(), str(install_doc)),
        ("environment_yml_exists", environment_yml.exists(), str(environment_yml)),
        ("environment_minimal_yml_exists", environment_minimal_yml.exists(), str(environment_minimal_yml)),
        ("examples_dir_exists", examples_dir.exists(), str(examples_dir)),
        ("sample_output_exists", sample_output.exists(), str(sample_output)),
        ("sibling_ssf_repo_exists", ssf_repo.exists(), str(ssf_repo)),
        ("sibling_ssf_src_exists", ssf_src.exists(), str(ssf_src)),
        ("tool_python", python_tool is not None, python_tool or "not found on PATH"),
        ("tool_fast_align", bool(fast_align_tool), str(fast_align_tool or "not found on PATH or FAST_ALIGN_BIN")),
        ("module_sortedcontainers", sortedcontainers_module, "importlib.util.find_spec('sortedcontainers')"),
        ("module_torch", torch_module, "importlib.util.find_spec('torch')"),
        ("module_transformers", transformers_module, "importlib.util.find_spec('transformers')"),
        ("module_awesome_align", awesome_align_module, "importlib.util.find_spec('awesome_align')"),
        ("module_indicnlp", indicnlp_module, "importlib.util.find_spec('indicnlp')"),
    ]

    core_ready = all(
        [
            cli_entry.exists(),
            usage_doc.exists(),
            install_doc.exists(),
            python_tool is not None,
            sortedcontainers_module,
        ]
    )
    neural_ready = all([core_ready, torch_module, transformers_module, awesome_align_module])
    statistical_ready = all([core_ready, bool(fast_align_tool)])
    refinement_ready = all([core_ready, ssf_repo.exists(), ssf_src.exists()])
    indic_tokenization_ready = all([core_ready, indicnlp_module])

    hints: list[str] = []
    commands: list[str] = []
    if not core_ready:
        hints.append("Install the core Align package dependencies before relying on checkout-local imports.")
        commands.append("python -m pip install -e .")
    if not neural_ready:
        hints.append("Install the neural alignment extras before relying on awesome-align workflows.")
        commands.append("python -m pip install -e .[neural]")
    if not indic_tokenization_ready:
        hints.append("Install Indic NLP support before using indicnlp tokenization workflows.")
        commands.append("python -m pip install -e .[indic]")
    if not statistical_ready:
        hints.append("Install or expose fast_align before relying on the statistical alignment workflow.")
        commands.append("export FAST_ALIGN_BIN=/path/to/fast_align/build/fast_align")
    if not refinement_ready:
        hints.append("Ensure BhaashikSSFPyAPI is available for SSF-backed alignment refinement.")
        commands.append("python -m pip install -e ../BhaashikSSFPyAPI")

    if probe:
        cli_probe_ok, cli_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "-c", "import bhaashik.align.cli"],
            env=_align_workspace_env(repo_root),
        )
        refine_probe_ok, refine_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=[
                "python",
                "-c",
                "from bhaashik_py_align.utils.treebank_loader import is_ssf_available; print(is_ssf_available())",
            ],
            env=_align_workspace_env(repo_root),
        )
        checks.extend(
            [
                ("cli_probe_ok", cli_probe_ok, cli_probe_detail),
                ("refine_probe_ok", refine_probe_ok, refine_probe_detail),
            ]
        )
        if not cli_probe_ok:
            hints.append("Fix the checkout-local Python path so bhaashik.align.cli can be imported.")
        if not refine_probe_ok and "ModuleNotFoundError: No module named 'sortedcontainers'" in refine_probe_detail:
            hints.append("Install the Align core dependency set so refinement imports can load sortedcontainers.")
        elif not refine_probe_ok:
            hints.append("Fix the SSF bootstrap path so treebank_loader can see BhaashikSSFPyAPI.")

    filtered_checks = checks
    filtered_ready_labels = [
        ("core_ready", core_ready),
        ("neural_ready", neural_ready),
        ("statistical_ready", statistical_ready),
        ("refinement_ready", refinement_ready),
        ("indic_tokenization_ready", indic_tokenization_ready),
    ]
    filtered_hints = hints
    filtered_commands = commands

    if mode == "core":
        allowed = {
            "cli_entry_exists",
            "usage_doc_exists",
            "install_doc_exists",
            "environment_yml_exists",
            "environment_minimal_yml_exists",
            "tool_python",
            "module_sortedcontainers",
            "cli_probe_ok",
        }
        filtered_checks = [check for check in checks if check[0] in allowed]
        filtered_ready_labels = [("core_ready", core_ready)]
        filtered_hints = [
            hint for hint in hints
            if "core" in hint.lower() or "checkout-local Python path" in hint
        ]
        filtered_commands = [command for command in commands if command == "python -m pip install -e ."]
    elif mode == "neural":
        allowed = {
            "cli_entry_exists",
            "tool_python",
            "module_sortedcontainers",
            "module_torch",
            "module_transformers",
            "module_awesome_align",
            "cli_probe_ok",
        }
        filtered_checks = [check for check in checks if check[0] in allowed]
        filtered_ready_labels = [("neural_ready", neural_ready)]
        filtered_hints = [
            hint for hint in hints
            if "core" in hint.lower()
            or "awesome-align" in hint.lower()
            or "checkout-local Python path" in hint
        ]
        filtered_commands = [
            command for command in commands if command in {"python -m pip install -e .", "python -m pip install -e .[neural]"}
        ]
    elif mode == "refinement":
        allowed = {
            "cli_entry_exists",
            "sample_output_exists",
            "sibling_ssf_repo_exists",
            "sibling_ssf_src_exists",
            "tool_python",
            "module_sortedcontainers",
            "refine_probe_ok",
        }
        filtered_checks = [check for check in checks if check[0] in allowed]
        filtered_ready_labels = [("refinement_ready", refinement_ready)]
        filtered_hints = [
            hint for hint in hints
            if "core" in hint.lower()
            or "sortedcontainers" in hint.lower()
            or "ssf" in hint.lower()
        ]
        filtered_commands = [
            command for command in commands
            if command in {"python -m pip install -e .", "python -m pip install -e ../BhaashikSSFPyAPI"}
        ]

    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=filtered_checks,
        ready_labels=filtered_ready_labels,
        hints=filtered_hints,
        commands=filtered_commands,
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


@morph_app.command("desktop-readiness")
def morph_desktop_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight launch and release probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current Morph checkout looks ready for desktop launch and packaging."""
    project = _load_project("morph", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)

    ui_entry = repo_root / "src" / "bhaashik_morph" / "ui" / "app.py"
    hindi_reference = repo_root / "input" / "hindi" / "apertium-hin.hin.dix"
    mappings_dir = repo_root / "mappings"
    reports_dir = repo_root / "reports"
    icon_file = repo_root / "assets" / "icon.svg"
    desktop_file = repo_root / "packaging" / "linux" / "bhaashik-morphologician.desktop"
    appdata_file = repo_root / "packaging" / "linux" / "org.bhaashik.Morphologician.appdata.xml"
    dist_dir = repo_root / "dist"
    release_dir = repo_root / "release" / "linux" / "BhaashikMorphologician"
    python_tool = shutil.which("python")
    pyinstaller_tool = shutil.which("pyinstaller")
    pyinstaller_module = _python_module_available("PyInstaller")

    checks = [
        ("ui_entry_exists", ui_entry.exists(), str(ui_entry)),
        ("hindi_reference_exists", hindi_reference.exists(), str(hindi_reference)),
        ("mappings_dir_exists", mappings_dir.exists(), str(mappings_dir)),
        ("reports_dir_exists", reports_dir.exists(), str(reports_dir)),
        ("icon_file_exists", icon_file.exists(), str(icon_file)),
        ("desktop_file_exists", desktop_file.exists(), str(desktop_file)),
        ("appdata_file_exists", appdata_file.exists(), str(appdata_file)),
        ("dist_dir_exists", dist_dir.exists(), str(dist_dir)),
        ("release_dir_exists", release_dir.exists(), str(release_dir)),
        ("tool_python", python_tool is not None, python_tool or "not found on PATH"),
        ("tool_pyinstaller", pyinstaller_tool is not None, pyinstaller_tool or "not found on PATH"),
        ("module_pyinstaller", pyinstaller_module, "importlib.util.find_spec('PyInstaller')"),
    ]
    launch_ready = all([ui_entry.exists(), hindi_reference.exists(), mappings_dir.exists()])
    release_ready = all(
        [
            icon_file.exists(),
            desktop_file.exists(),
            appdata_file.exists(),
            python_tool is not None,
            pyinstaller_module,
        ]
    )
    hints: list[str] = []
    commands: list[str] = []
    if not ui_entry.exists():
        hints.append("Restore src/bhaashik_morph/ui/app.py before attempting desktop launch.")
    if not hindi_reference.exists():
        hints.append("Restore input/hindi/apertium-hin.hin.dix before running the desktop client.")
    if not (python_tool and pyinstaller_module):
        hints.append("Install desktop build tooling so python can import PyInstaller for the Morph build path.")
        commands.append(
            "UV_CACHE_DIR=/tmp/uv-cache uv sync --extra fst --extra desktop --extra bundle"
        )
    if not icon_file.exists() or not desktop_file.exists() or not appdata_file.exists():
        hints.append("Restore the Linux packaging metadata under assets/ and packaging/linux/ before release assembly.")
        commands.append("git restore assets/icon.svg packaging/linux/bhaashik-morphologician.desktop packaging/linux/org.bhaashik.Morphologician.appdata.xml")
    if probe:
        launch_probe_ok, launch_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "-c", "import bhaashik_morph.ui.app"],
            env={"PYTHONPATH": "src"},
        )
        release_probe_ok, release_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "-m", "bhaashik_morph.cli.main", "build-desktop-client", "--dry-run"],
            env={"PYTHONPATH": "src"},
        )
        checks.extend(
            [
                ("launch_probe_ok", launch_probe_ok, launch_probe_detail),
                ("release_probe_ok", release_probe_ok, release_probe_detail),
            ]
        )
        if not launch_probe_ok:
            hints.append("Fix the Morph desktop import path so the UI module can be imported from the checkout.")
        if not release_probe_ok:
            hints.append("Fix the Morph desktop build dry-run path so build-desktop-client --dry-run succeeds.")
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[("launch_ready", launch_ready), ("release_ready", release_ready)],
        hints=hints,
        commands=commands,
    )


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
    lowres_repo = repo_root.parent / "NLPLowResLangDataCollection"
    lowres_matrix = repo_root / "docs" / "architecture" / "integration-matrix.md"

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
        f"lowres_data_repo: {lowres_repo}",
        f"lowres_data_repo_exists: {lowres_repo.exists()}",
        f"lowres_data_integration_matrix: {lowres_matrix}",
        f"lowres_data_integration_matrix_exists: {lowres_matrix.exists()}",
    ]
    typer.echo("\n".join(lines))


@py_client_app.command("lowres-data-readiness")
def py_client_lowres_data_readiness(
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether PyClient is aligned with the shared lowres-data root policy."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    lowres_repo = (repo_root.parent / "NLPLowResLangDataCollection").resolve()
    lrl_trans_repo = (repo_root.parent / "BhaashikLowsResLangTrans").resolve()
    bilingual_repo = (repo_root.parent / "BilingualEmbeddings").resolve()
    integration_matrix = repo_root / "docs" / "architecture" / "integration-matrix.md"
    frontend_bridge = repo_root / "src" / "frontend" / "public" / "lowres-data-inventory.json"
    integration_bridge = repo_root / "src" / "frontend" / "public" / "integration-status.json"
    env = _lowres_data_runtime_env(resolved_base)
    artifact_inventory = resolved_base / "logs" / "artifact_inventory.json"

    checks = [
        ("canonical_root_absolute", resolved_base.is_absolute(), str(resolved_base)),
        ("lowres_data_repo_exists", lowres_repo.exists(), str(lowres_repo)),
        ("lrl_trans_repo_exists", lrl_trans_repo.exists(), str(lrl_trans_repo)),
        ("bilingual_embeddings_repo_exists", bilingual_repo.exists(), str(bilingual_repo)),
        ("integration_matrix_exists", integration_matrix.exists(), str(integration_matrix)),
        ("artifact_inventory_exists", artifact_inventory.exists(), str(artifact_inventory)),
        ("frontend_bridge_exists", frontend_bridge.exists(), str(frontend_bridge)),
        ("integration_bridge_exists", integration_bridge.exists(), str(integration_bridge)),
        ("hf_home_under_base_dir", Path(env["HF_HOME"]).is_relative_to(resolved_base), env["HF_HOME"]),
        (
            "transformers_cache_under_base_dir",
            Path(env["TRANSFORMERS_CACHE"]).is_relative_to(resolved_base),
            env["TRANSFORMERS_CACHE"],
        ),
    ]
    lowres_data_ready = all(
        [
            resolved_base.is_absolute(),
            lowres_repo.exists(),
            lrl_trans_repo.exists(),
            bilingual_repo.exists(),
            integration_matrix.exists(),
            artifact_inventory.exists(),
            frontend_bridge.exists(),
            integration_bridge.exists(),
        ]
    )
    hints = [
        "Use BHAASHIK_LOWRES_DATA_ROOT to point UI-facing integrations at the same shared downloader root used by lowres-data.",
        "Keep PyClient packaging assets repo-local; consume only shared corpora/models from the canonical lowres-data root.",
        "Prefer the canonical artifact_inventory.json from NLPLowResLangDataCollection when presenting shared dataset/model availability in UI workflows.",
        "Use subprocess adapters for heavy translation and embeddings workflows rather than duplicating their downloads inside PyClient.",
    ]
    commands = [
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} bk-py-client sync-frontend-bridges --base-dir {resolved_base}",
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} bk-lowres-data artifact-inventory --base-dir {resolved_base} --execute",
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} bk-lowres-data verify-downloads --base-dir {resolved_base}",
        f"BASE_DIR={resolved_base} BHAASHIK_LOWRES_DATA_ROOT={resolved_base} bk-py-client launch-readiness",
    ]
    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=checks,
        ready_labels=[("lowres_data_ready", lowres_data_ready)],
        hints=hints,
        commands=commands,
    )


@py_client_app.command("lowres-data-inventory")
def py_client_lowres_data_inventory(
    kind: str | None = typer.Option(
        None,
        "--kind",
        help="Optional resource kind filter (for example: dataset or model).",
    ),
    present_only: bool = typer.Option(
        False,
        "--present-only",
        help="Show only resources currently present in the shared inventory.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the inventory reader instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute PyClient's shared lowres-data inventory browser."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    argv = [
        "python",
        "-c",
        (
            "from bhaashik_py_client.services import IntegrationService; "
            f"print(IntegrationService().format_lowres_data_inventory(kind={kind!r}, present_only={present_only!r}))"
        ),
    ]
    env = _py_client_workspace_env(repo_root) | {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
    }
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=env,
    )


@py_client_app.command("export-lowres-inventory")
def py_client_export_lowres_inventory(
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output path for the frontend bridge JSON.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the exporter instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the PyClient frontend bridge export for shared lowres data."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    argv = ["python", "src/scripts/export-lowres-inventory.py"]
    if output is not None:
        argv.extend(["--output", str(output)])
    env = _py_client_workspace_env(repo_root) | {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
    }
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=env,
    )


@py_client_app.command("export-integration-status")
def py_client_export_integration_status(
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output path for the frontend integration-status JSON.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the exporter instead of only printing the command.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Render or execute the PyClient frontend integration-health bridge export."""
    project = _load_project("py-client", projects_dir=projects_dir)
    repo_root = _resolve_repo_path(project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    argv = ["python", "src/scripts/export-integration-status.py"]
    if output is not None:
        argv.extend(["--output", str(output)])
    env = _py_client_workspace_env(repo_root) | {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
    }
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=env,
    )


@py_client_app.command("sync-lowres-bridge")
def py_client_sync_lowres_bridge(
    output: Path | None = typer.Option(
        None,
        "--output",
        help="Optional output path for the frontend bridge JSON.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the full refresh workflow instead of only printing the steps.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Refresh lowres-data inventory and the PyClient frontend bridge in one workflow."""
    py_client_project = _load_project("py-client", projects_dir=projects_dir)
    lowres_project = _load_project("lowres-data", projects_dir=projects_dir)
    py_client_repo = _resolve_repo_path(py_client_project.repository_path)
    lowres_repo = _resolve_repo_path(lowres_project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    lowres_env = _lowres_data_runtime_env(resolved_base)
    py_client_env = _py_client_workspace_env(py_client_repo) | {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
    }
    export_argv = ["python", "src/scripts/export-lowres-inventory.py"]
    if output is not None:
        export_argv.extend(["--output", str(output)])
    steps = [
        (
            "refresh_artifact_inventory",
            lowres_repo,
            ["python", "scripts/generate_artifact_inventory.py"],
            lowres_env,
        ),
        (
            "export_frontend_bridge",
            py_client_repo,
            export_argv,
            py_client_env,
        ),
    ]
    _run_cross_repo_workflow(steps=steps, execute=execute)


@py_client_app.command("sync-frontend-bridges")
def py_client_sync_frontend_bridges(
    output_dir: Path | None = typer.Option(
        None,
        "--output-dir",
        help="Optional frontend public directory override for exported bridge JSON files.",
    ),
    base_dir: Path | None = typer.Option(
        None,
        "--base-dir",
        help="Canonical shared downloader root. Defaults to ~/nlp_resources.",
    ),
    execute: bool = typer.Option(
        False,
        "--execute",
        help="Run the full refresh workflow instead of only printing the steps.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Refresh the shared artifact inventory plus all current PyClient frontend bridge JSON files."""
    py_client_project = _load_project("py-client", projects_dir=projects_dir)
    lowres_project = _load_project("lowres-data", projects_dir=projects_dir)
    py_client_repo = _resolve_repo_path(py_client_project.repository_path)
    lowres_repo = _resolve_repo_path(lowres_project.repository_path)
    resolved_base = _lowres_data_base_dir(base_dir)
    lowres_env = _lowres_data_runtime_env(resolved_base)
    py_client_env = _py_client_workspace_env(py_client_repo) | {
        "BASE_DIR": str(resolved_base),
        "BHAASHIK_LOWRES_DATA_ROOT": str(resolved_base),
    }
    frontend_public = output_dir or Path("src/frontend/public")
    lowres_export_argv = [
        "python",
        "src/scripts/export-lowres-inventory.py",
        "--output",
        str(frontend_public / "lowres-data-inventory.json"),
    ]
    integration_export_argv = [
        "python",
        "src/scripts/export-integration-status.py",
        "--output",
        str(frontend_public / "integration-status.json"),
    ]
    steps = [
        (
            "refresh_artifact_inventory",
            lowres_repo,
            ["python", "scripts/generate_artifact_inventory.py"],
            lowres_env,
        ),
        (
            "export_lowres_inventory_bridge",
            py_client_repo,
            lowres_export_argv,
            py_client_env,
        ),
        (
            "export_integration_status_bridge",
            py_client_repo,
            integration_export_argv,
            py_client_env,
        ),
    ]
    _run_cross_repo_workflow(steps=steps, execute=execute)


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
    _run_project_command(
        repo_root=repo_root,
        argv=argv,
        execute=execute,
        env=_py_client_workspace_env(repo_root),
    )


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
        env=_py_client_workspace_env(repo_root),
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
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run lightweight launch and release probes in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current checkout looks ready for launch and desktop packaging work."""
    _py_client_desktop_readiness(projects_dir=projects_dir, mode="all", probe=probe)


@py_client_app.command("launch-readiness")
def py_client_launch_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run a lightweight launch probe in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current checkout looks ready for local desktop launch."""
    _py_client_desktop_readiness(projects_dir=projects_dir, mode="launch", probe=probe)


@py_client_app.command("release-readiness")
def py_client_release_readiness(
    probe: bool = typer.Option(
        False,
        "--probe",
        help="Run a lightweight release probe in addition to static checks.",
    ),
    projects_dir: Path | None = typer.Option(
        None,
        "--projects-dir",
        help="Directory containing project registry TOML entries.",
    ),
) -> None:
    """Report whether the current checkout looks ready for desktop packaging work."""
    _py_client_desktop_readiness(projects_dir=projects_dir, mode="release", probe=probe)


def _py_client_desktop_readiness(*, projects_dir: Path | None, mode: str, probe: bool) -> None:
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

    python_tool = shutil.which("python")
    node_tool = shutil.which("node")
    corepack_tool = shutil.which("corepack")
    pnpm_tool = shutil.which("pnpm")
    pyside6_deploy_tool = shutil.which("pyside6-deploy")
    pyinstaller_tool = shutil.which("pyinstaller")
    pyinstaller_module = _python_module_available("PyInstaller")
    pyside6_module = _python_module_available("PySide6")

    checks = [
        ("launch_entry_exists", main_module.exists(), str(main_module)),
        ("frontend_dir_exists", frontend_dir.exists(), str(frontend_dir)),
        ("frontend_node_modules_exists", frontend_node_modules.exists(), str(frontend_node_modules)),
        ("frontend_dist_exists", frontend_dist.exists(), str(frontend_dist)),
        ("fonts_dir_exists", fonts_dir.exists(), str(fonts_dir)),
        ("resources_dir_exists", resources_dir.exists(), str(resources_dir)),
        ("props_overrides_dir_exists", props_overrides_dir.exists(), str(props_overrides_dir)),
        ("release_packaging_doc_exists", release_doc.exists(), str(release_doc)),
        ("sibling_ssf_repo_exists", ssf_repo.exists(), str(ssf_repo)),
        ("sibling_pyalign_repo_exists", pyalign_repo.exists(), str(pyalign_repo)),
        ("tool_python", python_tool is not None, python_tool or "not found on PATH"),
        ("tool_node", node_tool is not None, node_tool or "not found on PATH"),
        ("tool_corepack", corepack_tool is not None, corepack_tool or "not found on PATH"),
        ("tool_pnpm", pnpm_tool is not None, pnpm_tool or "not found on PATH"),
        (
            "tool_pyside6_deploy",
            pyside6_deploy_tool is not None,
            pyside6_deploy_tool or "not found on PATH",
        ),
        ("tool_pyinstaller", pyinstaller_tool is not None, pyinstaller_tool or "not found on PATH"),
        ("module_pyside6", pyside6_module, "importlib.util.find_spec('PySide6')"),
        ("module_pyinstaller", pyinstaller_module, "importlib.util.find_spec('PyInstaller')"),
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
            python_tool is not None,
            node_tool is not None,
            pnpm_tool is not None or corepack_tool is not None,
            pyside6_deploy_tool is not None or pyinstaller_tool is not None or pyinstaller_module,
        ]
    )
    launch_hints: list[str] = []
    release_hints: list[str] = []
    launch_commands: list[str] = []
    release_commands: list[str] = []
    if not main_module.exists():
        launch_hints.append("Restore src/bhaashik_py_client/__main__.py before attempting desktop launch.")
    if not ssf_repo.exists():
        launch_hints.append("Check out the sibling BhaashikSSFPyAPI repository for the default launch path.")
        launch_commands.append("git clone https://github.com/bhaashik/BhaashikSSFPyAPI.git ../BhaashikSSFPyAPI")
    if not node_tool:
        release_hints.append("Install Node.js before running frontend and release workflows.")
    if not pnpm_tool:
        if corepack_tool:
            release_hints.append("Enable pnpm through corepack before running frontend and release workflows.")
            release_commands.append("corepack enable")
            release_commands.append("corepack prepare pnpm@10.7.0 --activate")
        else:
            release_hints.append("Install pnpm or corepack before running frontend and release workflows.")
    if not (pyside6_deploy_tool or pyinstaller_tool or pyinstaller_module):
        release_hints.append("Install pyside6-deploy or PyInstaller before running desktop packaging.")
        release_commands.append("python -m pip install -e .[dev,release]")
    if not release_doc.exists():
        release_hints.append("Restore docs/release/packaging.md so the desktop release path remains documented.")
    if probe:
        launch_probe_ok, launch_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=[
                "python",
                "-c",
                "from bhaashik_py_client.services import IntegrationService; print(len(IntegrationService().list_adapters()))",
            ],
            env=_py_client_workspace_env(repo_root),
        )
        release_probe_ok, release_probe_detail = _probe_command(
            repo_root=repo_root,
            argv=["python", "-c", "import pathlib; print((pathlib.Path('src/frontend') / 'package.json').exists())"],
            env=_py_client_workspace_env(repo_root),
        )
        checks.extend(
            [
                ("launch_probe_ok", launch_probe_ok, launch_probe_detail),
                ("release_probe_ok", release_probe_ok, release_probe_detail),
            ]
        )
        if not launch_probe_ok:
            launch_hints.append("Fix the PyClient integration bootstrap path so IntegrationService can initialize from the checkout.")
            launch_commands.append("python -m pip install -e ../BhaashikSSFPyAPI -e ../BhaashikPyAlign")
        if not release_probe_ok:
            release_hints.append("Fix the frontend workspace path so a minimal packaging probe can see src/frontend/package.json.")
            release_commands.append("corepack prepare pnpm@10.7.0 --activate && pnpm --dir src/frontend install")

    filtered_checks = checks
    filtered_ready_labels = [("launch_ready", launch_ready), ("release_ready", release_ready)]
    filtered_hints = launch_hints + release_hints
    filtered_commands = launch_commands + release_commands
    if mode == "launch":
        allowed = {
            "launch_entry_exists",
            "fonts_dir_exists",
            "resources_dir_exists",
            "props_overrides_dir_exists",
            "sibling_ssf_repo_exists",
            "sibling_pyalign_repo_exists",
            "tool_python",
            "launch_probe_ok",
        }
        filtered_checks = [check for check in checks if check[0] in allowed]
        filtered_ready_labels = [("launch_ready", launch_ready)]
        filtered_hints = launch_hints
        filtered_commands = launch_commands
    elif mode == "release":
        allowed = {
            "frontend_dir_exists",
            "frontend_node_modules_exists",
            "frontend_dist_exists",
            "release_packaging_doc_exists",
            "tool_python",
            "tool_node",
            "tool_corepack",
            "tool_pnpm",
            "tool_pyside6_deploy",
            "tool_pyinstaller",
            "module_pyside6",
            "module_pyinstaller",
            "release_probe_ok",
        }
        filtered_checks = [check for check in checks if check[0] in allowed]
        filtered_ready_labels = [("release_ready", release_ready)]
        filtered_hints = release_hints
        filtered_commands = release_commands

    _render_readiness_report(
        project_id=project.project_id,
        repo_root=repo_root,
        checks=filtered_checks,
        ready_labels=filtered_ready_labels,
        hints=filtered_hints,
        commands=filtered_commands,
    )
