from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


class DataPackage(BaseModel):
    package_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    package_type: Literal["dataset", "model", "artifact", "sample", "notebook-support"] = "dataset"
    description: str = ""
    checksum: str | None = None
    size_bytes: int | None = Field(default=None, ge=0)
    license_name: str | None = None
    source_urls: list[str] = Field(default_factory=list)
    install_destination: str | None = None
    unpack_mode: str | None = None
    consumer_project_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class DataCollection(BaseModel):
    collection_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    package_ids: list[str] = Field(default_factory=list)


class DataInstallPlan(BaseModel):
    package_id: str = Field(min_length=1)
    version: str = Field(min_length=1)
    package_type: str = Field(min_length=1)
    source_urls: list[str] = Field(default_factory=list)
    source_url: str = Field(min_length=1)
    source_kind: Literal["local-file", "remote-url"] = "local-file"
    source_path: Path | None = None
    cache_path: Path
    install_path: Path
    unpack_mode: str | None = None
    checksum: str | None = None
    checksum_status: Literal["resolved", "placeholder", "missing"] = "missing"
    strict_checksum: bool = False
    supported_for_execute: bool = True
    support_reason: str | None = None
    actions: list[str] = Field(default_factory=list)


class DataInstallResult(BaseModel):
    ok: bool
    package_id: str = Field(min_length=1)
    cache_path: Path | None = None
    install_path: Path | None = None
    manifest_path: Path | None = None
    message: str = ""
