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
from simplibs.constant.testing import assert_mutable_behavior


def test_a_class_with_a_mutable_instance_that_takes_a_new_value_passes(subtests) -> None:
    assert assert_mutable_behavior(subtests, Age, new_value=9, verbose=False) is None


@pytest.mark.parametrize("new_value", [-1, "x", 5], ids=["rejected", "wrong-type", "same-as-default"])
def test_a_new_value_that_cannot_be_applied_fails_the_test(subtests, new_value) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_mutable_behavior(subtests, Age, new_value=new_value, verbose=False)


def test_a_class_that_cannot_create_a_mutable_instance_fails_the_test(subtests) -> None:
    def refusing(mutable):
        raise ValueError("refused")

    with pytest.raises(pytest.fail.Exception):
        assert_mutable_behavior(subtests, refusing, new_value=9, verbose=False)


def test_a_class_that_returns_nothing_fails_the_test(subtests) -> None:
    with pytest.raises(FAILS):
        assert_mutable_behavior(subtests, lambda mutable: None, new_value=9, verbose=False)


def test_a_class_that_cannot_create_a_mutable_instance_ends_the_check_when_the_failure_is_swallowed(swallowing) -> None:
    def refusing(mutable):
        raise ValueError("refused")

    assert assert_mutable_behavior(swallowing, refusing, new_value=9, verbose=True) is None
    assert swallowing.failed
