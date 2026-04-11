from __future__ import annotations

from bhaashikkit_core.domain.environment import EnvProfile
from bhaashikkit_core.domain.install import InstallPlan
from bhaashikkit_core.domain.operation import OperationResult
from bhaashikkit_core.domain.project import ProjectSpec


class InstallService:
    """Builds lightweight install plans and placeholder install outcomes."""

    def create_plan(
        self,
        project: ProjectSpec,
        environment_profile_id: str,
        env_profile: EnvProfile | None = None,
    ) -> InstallPlan:
        if not project.profiles:
            raise ValueError(f"Project '{project.project_id}' does not define any install profiles")

        selected_profile = next(
            (profile for profile in project.profiles if profile.profile_id == environment_profile_id),
            None,
        )
        if selected_profile is None:
            raise KeyError(
                f"Profile '{environment_profile_id}' is not defined for project '{project.project_id}'"
            )

        resolved_env_profile = env_profile or EnvProfile(
            project_id=project.project_id,
            profile_id=selected_profile.profile_id,
            backend=selected_profile.backend,
            python=selected_profile.python,
            root_dir=project.repository_path / ".bhaashikkit" / "envs" / selected_profile.profile_id,
        )

        return InstallPlan(
            project_id=project.project_id,
            environment_profile_id=selected_profile.profile_id,
            backend=selected_profile.backend,
            python_version=resolved_env_profile.python,
            environment_root_dir=resolved_env_profile.root_dir,
            environment_name=resolved_env_profile.environment_name,
            manager_file=resolved_env_profile.manager_file,
            description=resolved_env_profile.description,
            conda_channels=list(resolved_env_profile.resolver.channels),
            conda_packages=list(resolved_env_profile.resolver.conda_packages),
            python_packages=_build_python_packages(project, resolved_env_profile),
            editable_packages=list(resolved_env_profile.resolver.editable_packages),
            data_package_ids=[
                *project.required_data_package_ids,
                *project.optional_data_package_ids,
            ],
            verification_commands=list(resolved_env_profile.commands.verify),
            editable=True,
        )

    def install(self, plan: InstallPlan) -> OperationResult:
        return OperationResult(
            ok=True,
            message=(
                f"Install plan prepared for project '{plan.project_id}' "
                f"using profile '{plan.environment_profile_id}'"
            ),
        )


def _build_python_packages(project: ProjectSpec, env_profile: EnvProfile) -> list[str]:
    packages = list(env_profile.resolver.python_packages)
    if project.package_name not in packages and f"-e {project.repository_path}" not in packages:
        packages.append(project.package_name)
    return packages
