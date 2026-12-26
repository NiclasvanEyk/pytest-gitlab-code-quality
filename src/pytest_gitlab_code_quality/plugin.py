from __future__ import annotations

from pathlib import Path
from warnings import WarningMessage

from pytest import Config

from pytest_gitlab_code_quality.fingerprint import FingerprintFunction
from pytest_gitlab_code_quality.recorder import ViolationRecorder
from pytest_gitlab_code_quality.report import Lines, Location, Violation


class GitlabCodeQualityReportPlugin:
    """
    Orchestrates the test warnings to be recorded.
    """

    def __init__(  # type: ignore[ignoreMissingSuperCall]
        self,
        recorder: ViolationRecorder,
        root: Path,
        fingerprint: FingerprintFunction,
    ) -> None:
        self._recorder = recorder
        self._root = root
        self._fingerprint = fingerprint

    def pytest_warning_recorded(
        self,
        warning_message: WarningMessage,
        when: str,
        nodeid: str,
        location: tuple[str, int, str] | None,
    ) -> None:
        path = warning_message.filename.replace(str(self._root), "")
        if path.startswith("/"):
            path = path.removeprefix("/")

        message = str(warning_message.message)

        violation = Violation(
            description=message,
            check_name=f"Pytest{warning_message.category.__name__}",
            fingerprint=self._fingerprint(path, message, nodeid),
            severity="minor",
            location=Location(path=path, lines=Lines(begin=warning_message.lineno)),
        )

        self._recorder.record(violation)

    def pytest_unconfigure(self, config: Config) -> None:
        self._recorder.close()
