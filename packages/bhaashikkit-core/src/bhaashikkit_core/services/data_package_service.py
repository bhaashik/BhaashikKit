from __future__ import annotations

import hashlib
import json
import shutil
import tarfile
import zipfile
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

from bhaashikkit_core.domain.data_package import DataInstallPlan, DataInstallResult, DataPackage


class DataPackageService:
    """Plans and materializes BhaashikKit data packages."""

    def __init__(self, workspace_root: Path, downloader=None) -> None:
        self._workspace_root = workspace_root
        self._downloader = downloader or self._download_to_path

    def create_install_plan(
        self,
        package: DataPackage,
        *,
        data_root: Path,
        cache_root: Path,
        strict_checksum: bool = False,
    ) -> DataInstallPlan:
        if not package.source_urls:
            raise ValueError(f"Data package '{package.package_id}' does not declare any source URLs")

        source_url = package.source_urls[0]
        source_kind, source_path = self._resolve_source(source_url)
        has_remote_sources = any(urlparse(candidate).scheme in ("http", "https") for candidate in package.source_urls)
        install_path = data_root / self._relative_install_destination(package)
        cache_name = source_path.name if source_path is not None else Path(urlparse(source_url).path).name
        cache_path = cache_root / cache_name

        supported_for_execute = source_kind in {"local-file", "remote-url"}
        support_reason = None
        checksum_status = self._checksum_status(package.checksum)
        if strict_checksum and has_remote_sources and checksum_status != "resolved":
            supported_for_execute = False
            support_reason = (
                "Strict checksum mode requires a resolved checksum for packages with remote sources."
            )

        actions = [
            f"stage source into cache: {cache_path}",
            f"materialize into install destination: {install_path}",
        ]
        actions.append(f"checksum policy: {checksum_status}")
        if package.unpack_mode:
            actions.append(f"unpack archive using mode: {package.unpack_mode}")
        if self._has_resolved_checksum(package.checksum):
            actions.append("validate sha256 checksum")
        actions.append("write bhaashikkit-data.json manifest")

        return DataInstallPlan(
            package_id=package.package_id,
            version=package.version,
            package_type=package.package_type,
            source_urls=list(package.source_urls),
            source_url=source_url,
            source_kind=source_kind,
            source_path=source_path,
            cache_path=cache_path,
            install_path=install_path,
            unpack_mode=package.unpack_mode,
            checksum=package.checksum,
            checksum_status=checksum_status,
            strict_checksum=strict_checksum,
            supported_for_execute=supported_for_execute,
            support_reason=support_reason,
            actions=actions,
        )

    def install_package(self, plan: DataInstallPlan) -> DataInstallResult:
        if not plan.supported_for_execute:
            return DataInstallResult(
                ok=False,
                package_id=plan.package_id,
                cache_path=plan.cache_path,
                install_path=plan.install_path,
                message=plan.support_reason or "Data package is not executable",
            )
        plan.cache_path.parent.mkdir(parents=True, exist_ok=True)
        plan.install_path.parent.mkdir(parents=True, exist_ok=True)
        resolution_errors: list[str] = []
        selected_source_url = plan.source_url
        selected_source_kind = plan.source_kind
        for candidate_source_url in plan.source_urls or [plan.source_url]:
            candidate_kind, candidate_path = self._resolve_source(candidate_source_url)
            try:
                self._stage_source(
                    source_url=candidate_source_url,
                    source_kind=candidate_kind,
                    source_path=candidate_path,
                    cache_path=plan.cache_path,
                )
                selected_source_url = candidate_source_url
                selected_source_kind = candidate_kind
                break
            except Exception as exc:  # pragma: no cover - failures are exercised in tests via result path
                resolution_errors.append(f"{candidate_source_url}: {exc}")
        else:
            return DataInstallResult(
                ok=False,
                package_id=plan.package_id,
                cache_path=plan.cache_path,
                install_path=plan.install_path,
                message="All data package sources failed: " + "; ".join(resolution_errors),
            )

        if self._has_resolved_checksum(plan.checksum):
            actual_checksum = self._sha256(plan.cache_path)
            expected_checksum = self._normalized_checksum(plan.checksum)
            if actual_checksum != expected_checksum:
                return DataInstallResult(
                    ok=False,
                    package_id=plan.package_id,
                    cache_path=plan.cache_path,
                    install_path=plan.install_path,
                    message=(
                        f"Checksum mismatch for '{plan.package_id}': "
                        f"expected {expected_checksum}, got {actual_checksum}"
                    ),
                )

        self._materialize_cached_source(plan)
        manifest_path = self._write_manifest(
            plan,
            selected_source_url=selected_source_url,
            selected_source_kind=selected_source_kind,
        )
        return DataInstallResult(
            ok=True,
            package_id=plan.package_id,
            cache_path=plan.cache_path,
            install_path=plan.install_path,
            manifest_path=manifest_path,
            message=f"Installed data package '{plan.package_id}' into {plan.install_path}",
        )

    def _resolve_source(self, source_url: str) -> tuple[str, Path | None]:
        parsed = urlparse(source_url)
        if parsed.scheme in ("http", "https"):
            return "remote-url", None
        if parsed.scheme == "file":
            return "local-file", Path(parsed.path)
        return "local-file", (self._workspace_root / source_url).resolve()

    @staticmethod
    def _relative_install_destination(package: DataPackage) -> Path:
        if package.install_destination:
            return Path(package.install_destination)
        return Path(package.package_type) / package.package_id / package.version

    @staticmethod
    def _has_resolved_checksum(checksum: str | None) -> bool:
        return DataPackageService._checksum_status(checksum) == "resolved"

    @staticmethod
    def _checksum_status(checksum: str | None) -> str:
        if checksum is None:
            return "missing"
        normalized = checksum.removeprefix("sha256:")
        if normalized in {"", "replace-with-real-checksum"}:
            return "placeholder"
        return "resolved"

    @staticmethod
    def _normalized_checksum(checksum: str | None) -> str:
        if checksum is None:
            return ""
        return checksum.removeprefix("sha256:")

    @staticmethod
    def _sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _materialize_cached_source(self, plan: DataInstallPlan) -> None:
        if plan.install_path.exists():
            if plan.install_path.is_dir():
                shutil.rmtree(plan.install_path)
            else:
                plan.install_path.unlink()

        if plan.unpack_mode == "zip":
            plan.install_path.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(plan.cache_path) as archive:
                archive.extractall(plan.install_path)
            return

        if plan.unpack_mode == "tar.gz":
            plan.install_path.mkdir(parents=True, exist_ok=True)
            with tarfile.open(plan.cache_path, "r:gz") as archive:
                archive.extractall(plan.install_path, filter="data")
            return

        if plan.unpack_mode in (None, "", "none"):
            plan.install_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(plan.cache_path, plan.install_path)
            return

        raise ValueError(f"Unsupported unpack mode '{plan.unpack_mode}' for '{plan.package_id}'")

    def _stage_source(
        self,
        *,
        source_url: str,
        source_kind: str,
        source_path: Path | None,
        cache_path: Path,
    ) -> None:
        if source_kind == "local-file":
            if source_path is None or not source_path.exists():
                raise FileNotFoundError(f"Local data source not found: {source_path}")
            shutil.copy2(source_path, cache_path)
            return
        if source_kind == "remote-url":
            self._downloader(source_url, cache_path)
            return
        raise ValueError(f"Unsupported source kind '{source_kind}'")

    @staticmethod
    def _download_to_path(source_url: str, destination: Path) -> None:
        with urlopen(source_url) as response, destination.open("wb") as handle:
            shutil.copyfileobj(response, handle)

    def _write_manifest(
        self,
        plan: DataInstallPlan,
        *,
        selected_source_url: str,
        selected_source_kind: str,
    ) -> Path:
        manifest_path = plan.install_path / "bhaashikkit-data.json"
        if plan.install_path.is_file():
            manifest_path = plan.install_path.with_suffix(f"{plan.install_path.suffix}.bhaashikkit-data.json")

        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(
            json.dumps(
                {
                    "package_id": plan.package_id,
                    "version": plan.version,
                    "package_type": plan.package_type,
                    "source_urls": list(plan.source_urls),
                    "source_url": selected_source_url,
                    "source_kind": selected_source_kind,
                    "cache_path": str(plan.cache_path),
                    "install_path": str(plan.install_path),
                    "unpack_mode": plan.unpack_mode,
                    "checksum": plan.checksum,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        return manifest_path
