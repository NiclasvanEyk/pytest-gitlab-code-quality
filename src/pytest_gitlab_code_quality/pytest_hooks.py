from pathlib import Path

from pytest import Config, Parser, PytestPluginManager

from pytest_gitlab_code_quality.fingerprint import (
    FingerprintStrategy,
    get_fingerprint_function,
)
from pytest_gitlab_code_quality.plugin import GitlabCodeQualityReportPlugin
from pytest_gitlab_code_quality.recorder import ViolationRecorder


def pytest_addoption(parser: Parser, pluginmanager: PytestPluginManager) -> None:
    parser.addoption(
        "--gitlab-code-quality-report",
        default="pytest-warnings.json",
        required=False,
        help="Outputs warnings in GitLabs Code Quality Report file.",
    )
    parser.addoption(
        "--gitlab-code-quality-fingerprint",
        choices=[strategy.value for strategy in FingerprintStrategy],
        default=FingerprintStrategy.STABLE.value,
        help="Use stable warning fingerprints (default) or a random ID per occurrence.",
    )


def pytest_configure(config: Config) -> None:
    report_path = config.getoption("gitlab_code_quality_report")
    if report_path is None:
        return

    strategy = FingerprintStrategy(config.getoption("gitlab_code_quality_fingerprint"))
    fingerprint = get_fingerprint_function(strategy)
    file = Path(str(report_path)).open("w")  # ruff: ignore[open-file-without-context-manager] - file is kept open for streaming, closed via pytest_unconfigure
    recorder = ViolationRecorder(file)
    recorder.prepare()
    plugin = GitlabCodeQualityReportPlugin(recorder, config.rootpath, fingerprint)

    _ = config.pluginmanager.register(plugin, "gitlab_code_quality")
