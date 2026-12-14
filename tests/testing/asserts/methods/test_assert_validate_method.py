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
from simplibs.constant.testing import assert_validate_method
from simplibs.sentinels import UNSET


class Anything(SimpleConstant):
    __slots__ = ()
    _type = object
    _default = 1


def fake(
    *,
    accepts_default=True,
    rejects_unset=True,
    rejects_none=True,
    raises_when_asked=True,
    type_accepts=(),
    none_raises=True,
):
    def validate(value, return_bool=False):
        if value is UNSET:
            bad = rejects_unset
        elif value is None:
            bad = rejects_none
        else:
            return accepts_default
        if bad:
            if return_bool or not raises_when_asked or (value is None and not none_raises):
                return False
            raise ValueError("refused")
        return True

    def validate_type(value, return_bool=False):
        return any(value is accepted for accepted in type_accepts)

    return SimpleNamespace(
        __name__="Fake",
        meta=SimpleNamespace(default=1),
        validate=validate,
        validate_type=validate_type,
    )


def test_a_class_that_accepts_its_default_and_refuses_unset_and_none_passes(subtests) -> None:
    assert assert_validate_method(subtests, Age, verbose=False) is None


def test_the_same_checks_pass_for_an_object_that_behaves_like_that(subtests) -> None:
    assert assert_validate_method(subtests, fake(), verbose=False) is None


@pytest.mark.parametrize(
    "broken",
    [
        {"accepts_default": False},
        {"rejects_unset": False},
        {"rejects_none": False},
    ],
    ids=["default-refused", "unset-accepted", "none-accepted"],
)
def test_a_class_that_breaks_one_of_the_checks_fails_the_test(subtests, broken) -> None:
    with pytest.raises(AssertionError):
        assert_validate_method(subtests, fake(**broken), verbose=False)


def test_a_class_that_does_not_raise_for_unset_when_asked_to_fails_the_test(subtests) -> None:
    with pytest.raises(pytest.fail.Exception):
        assert_validate_method(subtests, fake(raises_when_asked=False), verbose=False)


def test_a_class_with_the_type_object_passes_although_it_accepts_unset_and_none(subtests) -> None:
    assert assert_validate_method(subtests, Anything, verbose=False) is None


def test_a_sentinel_that_the_type_accepts_is_not_expected_to_fail(subtests) -> None:
    both = fake(type_accepts=(UNSET, None), rejects_unset=False, rejects_none=False)

    assert assert_validate_method(subtests, both, verbose=False) is None


def test_the_other_sentinel_is_still_checked(subtests) -> None:
    only_unset = fake(type_accepts=(UNSET,), rejects_unset=False, rejects_none=False)

    with pytest.raises(AssertionError):
        assert_validate_method(subtests, only_unset, verbose=False)

    only_none = fake(type_accepts=(None,), rejects_unset=False, rejects_none=False)

    with pytest.raises(AssertionError):
        assert_validate_method(subtests, only_none, verbose=False)


def test_none_that_does_not_raise_in_exception_mode_fails_the_test(subtests) -> None:
    with pytest.raises(FAILS):
        assert_validate_method(subtests, fake(none_raises=False), verbose=False)
