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
from simplibs.constant.testing import assert_simple_constant


class WithoutOwnRule(SimpleConstant):
    _type = int
    _default = 5


def test_a_good_constant_passes_and_its_instance_is_returned(subtests) -> None:
    instance = assert_simple_constant(subtests, Age, verbose=False)

    assert isinstance(instance, Age)
    assert instance.value == 5


def test_every_optional_part_can_be_asked_for_at_once(subtests) -> None:
    instance = assert_simple_constant(
        subtests,
        Age,
        test_value_change=7,
        test_mutability=9,
        test_immutability=9,
        verbose=False,
    )

    assert instance.value == 7


def test_the_given_mixins_are_used_for_the_returned_instance(subtests) -> None:
    class Marker(SimpleMixin):
        __slots__ = ()

        def marked(self) -> bool:
            return True

    assert assert_simple_constant(subtests, Age, mixins=(Marker,), verbose=False).marked() is True


def test_a_class_without_an_own_rule_passes_without_the_check_of_the_rule(subtests) -> None:
    assert assert_simple_constant(subtests, WithoutOwnRule, verbose=False).value == 5


@pytest.mark.parametrize("candidate", [int, object, 5], ids=["int", "object", "number"])
def test_a_class_that_is_not_a_constant_fails_the_test(subtests, candidate) -> None:
    with pytest.raises(AssertionError):
        assert_simple_constant(subtests, candidate, verbose=False)


@pytest.mark.parametrize(
    "kwargs",
    [{"test_value_change": -1}, {"test_value_change": 5}, {"test_mutability": -1}, {"test_immutability": 5}, {"mixins": [SimpleMixin]}],
    ids=["change-invalid", "change-same", "mutability-invalid", "immutability-same", "mixins-not-a-tuple"],
)
def test_a_part_that_does_not_hold_fails_the_test(subtests, kwargs) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_simple_constant(subtests, Age, verbose=False, **kwargs)


def test_the_deep_check_can_be_switched_off(subtests) -> None:
    assert assert_simple_constant(subtests, Age, deep_check=False, verbose=False) is not None


def test_a_failed_creation_ends_the_whole_check_when_the_failure_is_swallowed(swallowing) -> None:
    assert assert_simple_constant(swallowing, WithoutOwnRule, mixins=[SimpleMixin], verbose=True) is None
    assert swallowing.failed
