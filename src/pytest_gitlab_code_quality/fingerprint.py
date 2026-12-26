from collections.abc import Callable
from enum import StrEnum
from hashlib import md5
from typing import assert_never
from uuid import uuid4

FingerprintFunction = Callable[[str, str, str], str]


class FingerprintStrategy(StrEnum):
    STABLE = "stable"
    RANDOM = "random"


def get_fingerprint_function(strategy: FingerprintStrategy) -> FingerprintFunction:
    match strategy:
        case FingerprintStrategy.STABLE:
            return _stable_fingerprint
        case FingerprintStrategy.RANDOM:
            return _random_fingerprint
        case _:
            assert_never(strategy)


def _stable_fingerprint(path: str, message: str, nodeid: str) -> str:
    fingerprint = md5(usedforsecurity=False)
    fingerprint.update(path.encode("utf-8"))
    fingerprint.update(message.encode("utf-8"))
    if nodeid:
        fingerprint.update(nodeid.encode("utf-8"))
    return fingerprint.hexdigest()


def _random_fingerprint(_path: str, _message: str, _nodeid: str) -> str:
    return uuid4().hex
