from __future__ import annotations

import subprocess

from bhaashikkit_core.domain.process import ProcessRequest, ProcessResult


class ProcessRunner:
    """Thin subprocess wrapper used by backend adapters."""

    def run(self, request: ProcessRequest) -> ProcessResult:
        completed = subprocess.run(
            request.argv,
            cwd=request.cwd,
            capture_output=True,
            text=True,
        )
        return ProcessResult(
            ok=completed.returncode == 0,
            returncode=completed.returncode,
            message="Command completed" if completed.returncode == 0 else "Command failed",
            stdout=completed.stdout,
            stderr=completed.stderr,
        )
