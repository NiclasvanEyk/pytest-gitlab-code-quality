from json import loads

from pytest import ExitCode, Pytester


def test_throws_if_called_without_file_path(pytester: Pytester) -> None:
    result = pytester.runpytest("--gitlab-code-quality-report")
    assert "argument --gitlab-code-quality-report: expected one argument" in str(
        result.stderr
    )


def test_works_for_empty_tests(pytester: Pytester) -> None:
    result = pytester.runpytest("--gitlab-code-quality-report", "pytest-warnings.json")
    assert result.ret == ExitCode.NO_TESTS_COLLECTED

    report_file = pytester.path / "pytest-warnings.json"
    assert report_file.exists()
    assert loads(report_file.read_text()) == []


def test_works_for_manually_emitted_warning(pytester: Pytester) -> None:
    pytester.makepyfile("""
        import warnings

        def test_no_warning():
            assert 1 == 1

        def test_has_warning():
            warnings.warn("beware!")
    """)
    result = pytester.runpytest("--gitlab-code-quality-report", "pytest-warnings.json")
    assert result.ret == 0

    report_file = pytester.path / "pytest-warnings.json"
    assert report_file.exists()

    warnings = loads(report_file.read_text())
    assert len(warnings) == 1
    assert warnings[0]["description"] == "beware!"
    assert warnings[0]["check_name"] == "PytestUserWarning"
    assert (
        warnings[0]["location"]["path"] == "test_works_for_manually_emitted_warning.py"
    )
    assert warnings[0]["location"]["lines"]["begin"] == 7


def test_works_for_multiple_warnings(pytester: Pytester) -> None:
    pytester.makepyfile("""
        import warnings

        def test_no_warning():
            assert 1 == 1

        def test_has_warning():
            warnings.warn("beware!")

        def test_also_has_warning():
            warnings.warn("also beware!")
    """)
    result = pytester.runpytest("--gitlab-code-quality-report", "pytest-warnings.json")
    assert result.ret == 0

    report_file = pytester.path / "pytest-warnings.json"
    assert report_file.exists()

    warnings = loads(report_file.read_text())
    assert len(warnings) == 2
    assert warnings[0]["description"] == "beware!"
    assert warnings[0]["check_name"] == "PytestUserWarning"
    assert warnings[0]["location"]["path"] == "test_works_for_multiple_warnings.py"
    assert warnings[0]["location"]["lines"]["begin"] == 7

    assert warnings[1]["description"] == "also beware!"
    assert warnings[1]["check_name"] == "PytestUserWarning"
    assert warnings[1]["location"]["path"] == "test_works_for_multiple_warnings.py"
    assert warnings[1]["location"]["lines"]["begin"] == 10


def test_fingerprint_strategies(pytester: Pytester) -> None:
    pytester.makepyfile(
        test_example="""
        import warnings

        def test_warns():
            for _ in range(2):
                warnings.warn("beware!")
    """
    )

    def run(*options: str) -> list[str]:
        result = pytester.runpytest(
            "-W",
            "always",
            "--gitlab-code-quality-report=pytest-warnings.json",
            *options,
        )
        result.assert_outcomes(passed=1, warnings=2)
        report = loads((pytester.path / "pytest-warnings.json").read_text())
        return [warning["fingerprint"] for warning in report]

    # Pin the fingerprint from the existing algorithm for this warning.
    stable = ["50323385abada10a5125518c7538be80"] * 2
    assert run() == stable
    assert run("--gitlab-code-quality-fingerprint=stable") == stable

    first_run = run("--gitlab-code-quality-fingerprint=random")
    second_run = run("--gitlab-code-quality-fingerprint=random")
    assert len(set(first_run + second_run)) == 4
