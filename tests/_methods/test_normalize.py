import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods import normalize


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0


class Tags(SimpleConstant):
    _type = frozenset
    _default = frozenset({1, 2})


class Weird:
    def __eq__(self, other):
        raise RuntimeError("cannot compare")

    __hash__ = object.__hash__


class Holder(SimpleConstant):
    _type = Weird
    _default = Weird()


def test_a_valid_value_is_returned_unchanged() -> None:
    assert normalize(Age, 7) == 7


def test_a_value_equal_to_the_default_is_returned_as_itself_not_as_the_default_object() -> None:
    other = frozenset({2, 1})

    result = normalize(Tags, other)

    assert result is other
    assert result is not Tags.meta.default


def test_none_is_refused_by_default() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        normalize(Age, None)

    assert caught.value.error_name == "CONSTANT_VALUE_IS_NONE_ERROR"
    assert isinstance(caught.value, ValueError)


def test_none_becomes_the_default_when_asked_for() -> None:
    assert normalize(Age, None, process_none=True) == 5


def test_an_invalid_value_is_refused_by_the_validation() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        normalize(Age, -3)

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"


def test_a_value_of_the_wrong_type_is_refused_by_the_validation() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        normalize(Age, "x")

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"


def test_a_comparison_that_fails_is_ignored_and_the_value_goes_to_the_validation() -> None:
    value = Weird()

    assert normalize(Holder, value) is value
