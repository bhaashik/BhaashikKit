from __future__ import annotations

from pydantic import BaseModel


class OperationResult(BaseModel):
    ok: bool
    message: str
    stdout: str = ""
    stderr: str = ""
