from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class Workspace(BaseModel):
    workspace_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    root_dir: Path
    project_ids: list[str] = Field(default_factory=list)
    data_collection_ids: list[str] = Field(default_factory=list)


class Distribution(BaseModel):
    distribution_id: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    workspace_ids: list[str] = Field(default_factory=list)
