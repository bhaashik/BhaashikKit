from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path

from bhaashikkit_core.domain.data_package import DataPackage
from bhaashikkit_core.services.data_package_service import DataPackageService


def test_create_install_plan_marks_remote_sources_as_executable(tmp_path: Path) -> None:
    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=["https://example.org/bhaashik/remote-model-1.0.0.zip"],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )

    assert plan.source_kind == "remote-url"
    assert plan.supported_for_execute
    assert plan.support_reason is None
    assert plan.source_urls == ["https://example.org/bhaashik/remote-model-1.0.0.zip"]
    assert plan.checksum_status == "missing"


def test_install_package_unpacks_zip_and_writes_manifest(tmp_path: Path) -> None:
    source_zip = tmp_path / "sample.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("content/example.txt", "sample-data")

    package = DataPackage(
        package_id="local-zip",
        display_name="Local Zip",
        version="1.0.0",
        package_type="dataset",
        source_urls=[source_zip.as_posix()],
        install_destination="datasets/local-zip/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert result.ok
    assert (plan.install_path / "content" / "example.txt").read_text(encoding="utf-8") == "sample-data"
    assert result.manifest_path is not None
    assert result.manifest_path.exists()


def test_install_package_unpacks_tar_gz(tmp_path: Path) -> None:
    source_tar = tmp_path / "sample.tar.gz"
    source_file = tmp_path / "payload.txt"
    source_file.write_text("tar-data", encoding="utf-8")
    with tarfile.open(source_tar, "w:gz") as archive:
        archive.add(source_file, arcname="payload/payload.txt")

    package = DataPackage(
        package_id="local-tar",
        display_name="Local Tar",
        version="1.0.0",
        package_type="dataset",
        source_urls=[source_tar.as_posix()],
        install_destination="datasets/local-tar/1.0.0",
        unpack_mode="tar.gz",
    )

    service = DataPackageService(workspace_root=tmp_path)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert result.ok
    assert (plan.install_path / "payload" / "payload.txt").read_text(encoding="utf-8") == "tar-data"


def test_install_package_downloads_remote_archive_via_injected_downloader(tmp_path: Path) -> None:
    source_zip = tmp_path / "remote-source.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("remote/example.txt", "remote-data")

    def fake_downloader(source_url: str, destination: Path) -> None:
        assert source_url == "https://example.org/bhaashik/remote-model-1.0.0.zip"
        destination.write_bytes(source_zip.read_bytes())

    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=["https://example.org/bhaashik/remote-model-1.0.0.zip"],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path, downloader=fake_downloader)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert result.ok
    assert (plan.install_path / "remote" / "example.txt").read_text(encoding="utf-8") == "remote-data"


def test_install_package_reports_remote_download_failure(tmp_path: Path) -> None:
    def failing_downloader(source_url: str, destination: Path) -> None:
        raise RuntimeError("network unreachable")

    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=["https://example.org/bhaashik/remote-model-1.0.0.zip"],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path, downloader=failing_downloader)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert not result.ok
    assert "All data package sources failed" in result.message


def test_install_package_falls_back_to_second_remote_source(tmp_path: Path) -> None:
    source_zip = tmp_path / "remote-source.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("remote/example.txt", "remote-data")

    calls: list[str] = []

    def fake_downloader(source_url: str, destination: Path) -> None:
        calls.append(source_url)
        if source_url.endswith("primary.zip"):
            raise RuntimeError("primary unavailable")
        destination.write_bytes(source_zip.read_bytes())

    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=[
            "https://example.org/bhaashik/primary.zip",
            "https://mirror.example.org/bhaashik/fallback.zip",
        ],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path, downloader=fake_downloader)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert result.ok
    assert calls == [
        "https://example.org/bhaashik/primary.zip",
        "https://mirror.example.org/bhaashik/fallback.zip",
    ]
    assert (plan.install_path / "remote" / "example.txt").read_text(encoding="utf-8") == "remote-data"


def test_install_package_falls_back_from_missing_local_source_to_remote(tmp_path: Path) -> None:
    source_zip = tmp_path / "remote-source.zip"
    with zipfile.ZipFile(source_zip, "w") as archive:
        archive.writestr("remote/example.txt", "remote-data")

    def fake_downloader(source_url: str, destination: Path) -> None:
        destination.write_bytes(source_zip.read_bytes())

    package = DataPackage(
        package_id="mixed-source-model",
        display_name="Mixed Source Model",
        version="1.0.0",
        package_type="model",
        source_urls=[
            "missing-local.zip",
            "https://example.org/bhaashik/fallback.zip",
        ],
        install_destination="models/mixed-source-model/1.0.0",
        unpack_mode="zip",
    )

    service = DataPackageService(workspace_root=tmp_path, downloader=fake_downloader)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
    )
    result = service.install_package(plan)

    assert result.ok
    assert (plan.install_path / "remote" / "example.txt").read_text(encoding="utf-8") == "remote-data"


def test_create_install_plan_strict_checksum_blocks_remote_placeholder_checksums(tmp_path: Path) -> None:
    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=["https://example.org/bhaashik/remote-model-1.0.0.zip"],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
        checksum="sha256:replace-with-real-checksum",
    )

    service = DataPackageService(workspace_root=tmp_path)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
        strict_checksum=True,
    )

    assert plan.checksum_status == "placeholder"
    assert plan.strict_checksum
    assert not plan.supported_for_execute
    assert plan.support_reason is not None


def test_create_install_plan_strict_checksum_allows_remote_resolved_checksums(tmp_path: Path) -> None:
    package = DataPackage(
        package_id="remote-model",
        display_name="Remote Model",
        version="1.0.0",
        package_type="model",
        source_urls=["https://example.org/bhaashik/remote-model-1.0.0.zip"],
        install_destination="models/remote-model/1.0.0",
        unpack_mode="zip",
        checksum="sha256:" + ("a" * 64),
    )

    service = DataPackageService(workspace_root=tmp_path)
    plan = service.create_install_plan(
        package,
        data_root=tmp_path / "data",
        cache_root=tmp_path / "cache",
        strict_checksum=True,
    )

    assert plan.checksum_status == "resolved"
    assert plan.strict_checksum
    assert plan.supported_for_execute
