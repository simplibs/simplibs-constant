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
from simplibs.constant.testing import assert_value_change


def test_a_valid_new_value_is_applied_and_returned(subtests) -> None:
    instance = Age()

    assert assert_value_change(subtests, instance, value=9, verbose=False) == 9
    assert instance.value == 9


@pytest.mark.parametrize("value", [-1, "x", None], ids=["rejected", "wrong-type", "none"])
def test_a_value_that_is_not_valid_fails_the_test(subtests, value) -> None:
    instance = Age()

    with pytest.raises(pytest.fail.Exception):
        assert_value_change(subtests, instance, value=value, verbose=False)

    assert instance.value == 5


def test_a_value_equal_to_the_current_one_fails_the_test(subtests) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_value_change(subtests, Age(), value=5, verbose=False)


def test_a_value_is_applied_to_the_instance_it_is_given_and_never_resolved_elsewhere(subtests) -> None:
    # A value with an `as_instance_tuple` is just a value now: that notion belongs to a layer above.
    instance = Age()
    value = SimpleNamespace(as_instance_tuple=lambda root: (root, 8))

    with pytest.raises(FAILS):
        assert_value_change(subtests, instance, value=value, verbose=False)

    assert instance.value == 5


def test_a_target_that_does_not_take_the_value_fails_the_test(subtests) -> None:
    class Stubborn:
        meta = SimpleNamespace(name_snake="stubborn")

        @property
        def value(self):
            return 5

        @value.setter
        def value(self, new_value):
            pass

        def validate(self, candidate, return_bool=False):
            return True

    with pytest.raises(pytest.fail.Exception):
        assert_value_change(subtests, Stubborn(), value=9, verbose=False)


def test_a_target_that_fails_when_the_value_is_applied_fails_the_test(subtests) -> None:
    class Failing:
        meta = SimpleNamespace(name_snake="failing")

        def __init__(self) -> None:
            self._value = 5

        @property
        def value(self):
            return self._value

        @value.setter
        def value(self, new_value):
            raise RuntimeError("cannot")

        def validate(self, candidate, return_bool=False):
            return True

    with pytest.raises(pytest.fail.Exception):
        assert_value_change(subtests, Failing(), value=9, verbose=False)


def test_an_invalid_value_ends_the_check_before_the_setter_when_the_failure_is_swallowed(swallowing) -> None:
    instance = Age()

    assert assert_value_change(swallowing, instance, value=-1, verbose=True) is None
    assert swallowing.failed
    assert instance.value == 5


def test_an_unchanged_value_ends_the_check_before_the_setter_when_the_failure_is_swallowed(swallowing) -> None:
    instance = Age()

    assert assert_value_change(swallowing, instance, value=5, verbose=True) is None
    assert swallowing.failed
