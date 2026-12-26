from os import environ


def probably_runs_in_gitlab_ci() -> bool:
    return "GITLAB_CI" in environ
