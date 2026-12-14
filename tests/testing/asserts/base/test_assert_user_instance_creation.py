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
from simplibs.constant.testing import assert_user_instance_creation


class Marker(SimpleMixin):
    __slots__ = ()

    def marked(self) -> bool:
        return True


def test_an_instance_without_mixins_is_returned(subtests) -> None:
    instance = assert_user_instance_creation(subtests, Age, verbose=False)

    assert isinstance(instance, Age)
    assert instance.value == 5


def test_the_given_mixins_are_applied(subtests) -> None:
    instance = assert_user_instance_creation(subtests, Age, mixins=(Marker,), verbose=False)

    assert instance.marked() is True


@pytest.mark.parametrize("mixins", [[Marker], Marker, "Marker"], ids=["list", "class", "text"])
def test_mixins_that_are_not_a_tuple_fail_the_test(subtests, mixins) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_user_instance_creation(subtests, Age, mixins=mixins, verbose=False)


def test_a_mixin_that_cannot_be_applied_fails_the_test_with_the_reason(subtests) -> None:
    strict = type("Strict", (SimpleMixin,), {"__slots__": (), "_composite_only": True})

    with pytest.raises(pytest.fail.Exception):
        assert_user_instance_creation(subtests, Age, mixins=(strict,), verbose=False)


def test_a_class_that_returns_nothing_fails_the_test(subtests) -> None:
    with pytest.raises(FAILS):
        assert_user_instance_creation(subtests, lambda mixins: None, verbose=False)


def test_mixins_that_are_not_a_tuple_end_the_check_when_the_failure_is_swallowed(swallowing) -> None:
    assert assert_user_instance_creation(swallowing, Age, mixins=[SimpleMixin], verbose=True) is None
    assert swallowing.failed
