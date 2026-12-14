import pytest
from types import SimpleNamespace

from simplibs.base import SimpleMixin
from simplibs.constant import SimpleConstant

FAILS = (AssertionError, pytest.fail.Exception)


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value >= 0
from simplibs.constant.testing import assert_immutable_behavior


def test_a_class_with_an_immutable_instance_that_refuses_a_new_value_passes(subtests) -> None:
    assert assert_immutable_behavior(subtests, Age, new_value=9, verbose=False) is None


@pytest.mark.parametrize("new_value", [-1, "x", 5], ids=["rejected", "wrong-type", "same-as-default"])
def test_a_new_value_that_would_prove_nothing_fails_the_test(subtests, new_value) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_immutable_behavior(subtests, Age, new_value=new_value, verbose=False)


def test_an_instance_that_takes_the_new_value_fails_the_test(subtests) -> None:
    class Loose:
        __name__ = "Loose"

        def __call__(self, mutable):
            return Age()

    with pytest.raises(pytest.fail.Exception):
        assert_immutable_behavior(subtests, Loose(), new_value=9, verbose=False)


def test_a_class_that_cannot_create_an_immutable_instance_fails_the_test(subtests) -> None:
    class Refusing:
        __name__ = "Refusing"

        def __call__(self, mutable):
            raise ValueError("refused")

    with pytest.raises(pytest.fail.Exception):
        assert_immutable_behavior(subtests, Refusing(), new_value=9, verbose=False)


def test_a_class_that_returns_nothing_fails_the_test(subtests) -> None:
    with pytest.raises(FAILS):
        assert_immutable_behavior(subtests, lambda mutable: None, new_value=9, verbose=False)


def test_a_class_that_cannot_create_an_immutable_instance_ends_the_check_when_the_failure_is_swallowed(swallowing) -> None:
    def refusing(mutable):
        raise ValueError("refused")

    assert assert_immutable_behavior(swallowing, refusing, new_value=9, verbose=True) is None
    assert swallowing.failed


def test_a_value_the_class_would_not_accept_ends_the_check_when_the_failure_is_swallowed(swallowing) -> None:
    assert assert_immutable_behavior(swallowing, Age, new_value=-1, verbose=True) is None
    assert swallowing.failed


def test_an_instance_that_changes_its_value_and_then_refuses_fails_the_test(subtests) -> None:
    class Leaky:
        def __init__(self) -> None:
            self._value = 5

        @property
        def value(self):
            return self._value

        @value.setter
        def value(self, new_value):
            self._value = new_value
            raise ValueError("locked")

        def validate(self, value, return_bool=False):
            return True

    def leaky(mutable):
        return Leaky()

    with pytest.raises(FAILS):
        assert_immutable_behavior(subtests, leaky, new_value=9, verbose=False)
