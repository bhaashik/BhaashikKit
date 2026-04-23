from __future__ import annotations

import subprocess
import tomllib
from pathlib import Path

import typer


deploy_app = typer.Typer(
    help="Deployment coordination commands.",
    no_args_is_help=True,
)


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _deployment_docs_root() -> Path:
    return _repo_root() / "docs" / "deployment"


def _wheelhouse_dir_default() -> Path:
    return Path.home() / "package-repo" / "wheelhouse"


def _workspace_member_paths() -> list[Path]:
    pyproject_path = _repo_root() / "pyproject.toml"
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    members = pyproject.get("tool", {}).get("uv", {}).get("workspace", {}).get("members", [])
    package_roots = []
    for member in members:
        member_path = (_repo_root() / member).resolve()
        if (member_path / "pyproject.toml").exists():
            package_roots.append(member_path)
    return package_roots


def _wheelhouse_commands(wheelhouse_dir: Path) -> list[str]:
    commands = [
        f"mkdir -p {wheelhouse_dir}",
    ]
    for member in _workspace_member_paths():
        relative_member = member.relative_to(_repo_root())
        commands.append(f"python -m build --wheel --outdir {wheelhouse_dir} {relative_member}")
    return commands


def _build_wheelhouse(wheelhouse_dir: Path) -> list[Path]:
    wheelhouse_dir.mkdir(parents=True, exist_ok=True)
    built_packages: list[Path] = []
    for member in _workspace_member_paths():
        command = [
            "python",
            "-m",
            "build",
            "--wheel",
            "--outdir",
            str(wheelhouse_dir),
            str(member),
        ]
        subprocess.run(command, check=True)
        built_packages.append(member)
    return built_packages


def _deployment_status_lines(track: str, summary: str, commands: list[str]) -> list[str]:
    docs_root = _deployment_docs_root()
    lines = [
        f"track: {track}",
        f"summary: {summary}",
        f"plan_doc: {_repo_root() / 'DEPLOYMENT_PLAN_DRAFT.md'}",
        f"docs_root: {docs_root}",
        f"docs_root_exists: {docs_root.exists()}",
        f"command_count: {len(commands)}",
    ]
    if commands:
        lines.append("commands:")
        lines.extend(f"- {command}" for command in commands)
    return lines


def _echo_track(track: str, summary: str, commands: list[str]) -> None:
    typer.echo("\n".join(_deployment_status_lines(track, summary, commands)))


@deploy_app.command("status")
def deployment_status() -> None:
    """Summarize the deployment tracks BhaashikKit currently coordinates."""
    wheelhouse_dir = _wheelhouse_dir_default()
    wheelhouse_exists = wheelhouse_dir.exists()
    lines = [
        f"repo_root: {_repo_root()}",
        f"deployment_plan: {_repo_root() / 'DEPLOYMENT_PLAN_DRAFT.md'}",
        f"wheelhouse_dir: {wheelhouse_dir}",
        f"wheelhouse_dir_exists: {wheelhouse_exists}",
        f"workspace_packages: {len(_workspace_member_paths())}",
        "tracks:",
        "- editable: supported today",
        "- wheelhouse: being set up",
        "- devpi: being set up",
        "- github-releases: being set up",
        "- ci-cd: being set up",
    ]
    typer.echo("\n".join(lines))


@deploy_app.command("editable")
def deployment_editable() -> None:
    """Show the editable-install setup commands."""
    _echo_track(
        "editable",
        "development-time installs with immediate source visibility",
        [
            "uv sync",
            "python -m pip install -e packages/bhaashikkit-core",
            "python -m pip install -e packages/bhaashikkit-cli",
        ],
    )


@deploy_app.command("wheelhouse")
def deployment_wheelhouse() -> None:
    """Build workspace wheels into the shared wheelhouse."""
    wheelhouse_dir = _wheelhouse_dir_default()
    _echo_track(
        "wheelhouse",
        "reproducible local installs from built wheels",
        _wheelhouse_commands(wheelhouse_dir),
    )


@deploy_app.command("wheelhouse-build")
def deployment_wheelhouse_build(
    wheelhouse_dir: Path = typer.Option(
        _wheelhouse_dir_default(),
        "--wheelhouse-dir",
        help="Directory where built wheels should be written.",
    ),
) -> None:
    """Build the workspace wheels into the target wheelhouse directory."""
    wheelhouse_dir = wheelhouse_dir.expanduser()
    built_packages = _build_wheelhouse(wheelhouse_dir)
    lines = [
        f"wheelhouse_dir: {wheelhouse_dir}",
        f"workspace_packages_built: {len(built_packages)}",
    ]
    if built_packages:
        lines.append("built_packages:")
        lines.extend(f"- {package}" for package in built_packages)
    typer.echo("\n".join(lines))


@deploy_app.command("devpi")
def deployment_devpi() -> None:
    """Show the devpi setup commands."""
    _echo_track(
        "devpi",
        "local private package index for team distribution",
        [
            "python3 -m venv ~/venvs/devpi",
            "source ~/venvs/devpi/bin/activate",
            "pip install devpi-server devpi-client",
            "devpi-server --init --serverdir ~/devpi-data",
            "devpi-server --serverdir ~/devpi-data --host 0.0.0.0 --port 3141",
            "devpi use http://localhost:3141",
        ],
    )


@deploy_app.command("github-releases")
def deployment_github_releases() -> None:
    """Show the GitHub Releases setup commands."""
    _echo_track(
        "github-releases",
        "tagged artifact distribution through GitHub Releases",
        [
            "git tag v0.1.0",
            "git push origin v0.1.0",
            "python -m build",
            "gh release create v0.1.0 dist/*",
        ],
    )


@deploy_app.command("ci-cd")
def deployment_ci_cd() -> None:
    """Show the CI/CD release workflow setup."""
    _echo_track(
        "ci-cd",
        "automated release validation and publication",
        [
            "Create .github/workflows/release.yml",
            "Run tests before building artifacts",
            "Build release wheels or bundles",
            "Publish artifacts only after release checks pass",
        ],
    )
