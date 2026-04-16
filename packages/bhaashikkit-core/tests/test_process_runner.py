from __future__ import annotations

from bhaashikkit_core.domain.process import ProcessRequest
from bhaashikkit_core.services.process_runner import ProcessRunner


def test_process_runner_passes_environment_variables() -> None:
    result = ProcessRunner().run(
        ProcessRequest(
            argv=["python", "-c", "import os; print(os.environ['BHAASHIKKIT_TEST_ENV'])"],
            env={"BHAASHIKKIT_TEST_ENV": "process-runner-ok"},
        )
    )

    assert result.ok is True
    assert result.stdout.strip() == "process-runner-ok"
