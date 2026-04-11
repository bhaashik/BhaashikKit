from __future__ import annotations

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
