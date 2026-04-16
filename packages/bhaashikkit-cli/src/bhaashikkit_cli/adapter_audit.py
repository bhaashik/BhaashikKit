from __future__ import annotations

from pathlib import Path


def build_adapter_checklist_report(*, project, profiles, repo_root: Path) -> dict[str, object]:
    declared_profile_ids = sorted(profile.profile_id for profile in project.profiles)
    discovered_profile_ids = sorted(profile.profile_id for profile in profiles)
    readme_path = repo_root / "README.md"
    checks = [
        _check(
            label="repository_exists",
            ok=repo_root.exists(),
            detail=str(repo_root),
            hint="Ensure the sibling repository checkout exists at the configured repository path.",
        ),
        _check(
            label="adapter_declared",
            ok=bool(project.adapter_command),
            detail=project.adapter_command or "-",
            hint="Add commands.adapter in the project registry entry and wire the adapter CLI script.",
        ),
        _check(
            label="native_commands_declared",
            ok=bool(project.native_commands),
            detail=", ".join(project.native_commands) if project.native_commands else "-",
            hint="Declare the project's native CLI commands in the project registry entry.",
        ),
        _check(
            label="profile_registry_alignment",
            ok=declared_profile_ids == discovered_profile_ids,
            detail=f"declared={declared_profile_ids} discovered={discovered_profile_ids}",
            hint="Bring registries/projects/examples and profiles/projects back into sync for this project.",
        ),
        _check(
            label="readme_exists",
            ok=readme_path.exists(),
            detail=str(readme_path),
            hint="Add a repository README so the adapter can point operators to project-local guidance.",
        ),
        _check(
            label="desktop_ui_declared",
            ok=project.has_desktop_ui,
            detail=str(project.has_desktop_ui),
            hint="Set ui.desktop=true in the project registry if this project is meant to be desktop-facing.",
        ),
    ]
    ok_count = sum(1 for check in checks if check["ok"])
    return {
        "project_id": project.project_id,
        "check_count": len(checks),
        "check_ok_count": ok_count,
        "health": "ok" if ok_count == len(checks) else "needs-work",
        "checks": checks,
        "hints": [check["hint"] for check in checks if not check["ok"]],
    }


def render_adapter_checklist_report(report: dict[str, object]) -> list[str]:
    checks = report["checks"]
    hints = report["hints"]
    lines = [
        f"project_id: {report['project_id']}",
        f"check_count: {report['check_count']}",
        f"check_ok_count: {report['check_ok_count']}",
        f"health: {report['health']}",
        "checks:",
    ]
    lines.extend(
        f"- {check['label']}: {check['ok']} ({check['detail']})"
        for check in checks
    )
    lines.append(f"hint_count: {len(hints)}")
    if hints:
        lines.append("hints:")
        lines.extend(f"- {hint}" for hint in hints)
    return lines


def render_adapter_audit_summary(reports: list[dict[str, object]]) -> list[str]:
    ok_count = sum(1 for report in reports if report["health"] == "ok")
    lines = [
        f"projects_checked: {len(reports)}",
        f"projects_ok: {ok_count}",
        f"projects_needing_work: {len(reports) - ok_count}",
        "projects:",
    ]
    lines.extend(
        f"- {report['project_id']}: {report['health']}:{report['check_ok_count']}/{report['check_count']}"
        for report in reports
    )
    return lines


def _check(*, label: str, ok: bool, detail: str, hint: str) -> dict[str, object]:
    return {
        "label": label,
        "ok": ok,
        "detail": detail,
        "hint": hint,
    }
