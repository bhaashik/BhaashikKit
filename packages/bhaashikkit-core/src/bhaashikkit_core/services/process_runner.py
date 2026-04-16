from __future__ import annotations

import os
import subprocess

from bhaashikkit_core.domain.process import ProcessRequest, ProcessResult


class ProcessRunner:
    """Thin subprocess wrapper used by backend adapters."""

    def run(self, request: ProcessRequest) -> ProcessResult:
        env = os.environ.copy()
        env.update(request.env)
        completed = subprocess.run(
            request.argv,
            cwd=request.cwd,
            env=env,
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
