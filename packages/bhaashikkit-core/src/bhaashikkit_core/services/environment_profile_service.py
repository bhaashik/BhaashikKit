from __future__ import annotations

import json
import tomllib
from pathlib import Path

from bhaashikkit_core.domain.environment import EnvProfile
from bhaashikkit_core.registry.environment_profiles import EnvironmentProfileEntry

try:
    from jsonschema import ValidationError as JsonSchemaValidationError
    from jsonschema import validate as jsonschema_validate
except ImportError:  # pragma: no cover - optional during bootstrap
    JsonSchemaValidationError = None
    jsonschema_validate = None


class EnvironmentProfileService:
    """Loads TOML-backed environment profile definitions."""

    def __init__(self) -> None:
        self._profiles: dict[tuple[str, str], EnvProfile] = {}

    def load_profiles_from_directory(
        self,
        directory: Path,
        schema_path: Path | None = None,
    ) -> list[EnvProfile]:
        profiles: list[EnvProfile] = []
        resolved_schema_path = self._resolve_schema_path(directory=directory, explicit_path=schema_path)
        for entry_path in sorted(directory.rglob("*.toml")):
            payload = self._load_toml(entry_path)
            self._validate_against_schema(entry_path=entry_path, payload=payload, schema_path=resolved_schema_path)
            entry = EnvironmentProfileEntry.model_validate(payload)
            profile = entry.to_domain(source_file=entry_path)
            self._profiles[(profile.project_id or "", profile.profile_id)] = profile
            profiles.append(profile)
        return profiles

    def get_profile(self, project_id: str, profile_id: str) -> EnvProfile:
        return self._profiles[(project_id, profile_id)]

    @staticmethod
    def _load_toml(entry_path: Path) -> dict[str, object]:
        with entry_path.open("rb") as handle:
            return tomllib.load(handle)

    @staticmethod
    def _load_json(schema_path: Path) -> dict[str, object]:
        with schema_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _validate_against_schema(
        self,
        entry_path: Path,
        payload: dict[str, object],
        schema_path: Path,
    ) -> None:
        if not schema_path.exists():
            raise FileNotFoundError(f"Schema file not found for environment profile '{entry_path}': {schema_path}")

        if jsonschema_validate is None:
            return

        schema = self._load_json(schema_path)
        try:
            jsonschema_validate(payload, schema)
        except JsonSchemaValidationError as exc:
            raise ValueError(f"Schema validation failed for '{entry_path}': {exc.message}") from exc

    @staticmethod
    def _resolve_schema_path(directory: Path, explicit_path: Path | None) -> Path:
        if explicit_path is not None:
            return explicit_path
        return directory.parent / "schemas" / "environment-profile.schema.json"
