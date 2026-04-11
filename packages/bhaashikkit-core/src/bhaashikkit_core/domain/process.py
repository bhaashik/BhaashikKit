from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, Field


class ProcessRequest(BaseModel):
    argv: list[str] = Field(min_length=1)
    cwd: Path | None = None


class ProcessResult(BaseModel):
    ok: bool
    returncode: int
    message: str
    stdout: str = ""
    stderr: str = ""
