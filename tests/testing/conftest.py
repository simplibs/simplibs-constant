from contextlib import contextmanager

import pytest


class SwallowingSubtests:
    """A stand-in for the `subtests` fixture that swallows the failure of a subtest and goes on.

    The real fixture does the same in verbose mode: a failed subtest does not stop the test, so the
    guard clauses after it have to hold. A test with the real fixture could not reach them without failing.
    """

    def __init__(self) -> None:
        self.failed: list[str] = []

    @contextmanager
    def test(self, msg=None, **kwargs):
        try:
            yield
        except (AssertionError, pytest.fail.Exception):
            self.failed.append(msg)


@pytest.fixture
def swallowing() -> SwallowingSubtests:
    return SwallowingSubtests()
