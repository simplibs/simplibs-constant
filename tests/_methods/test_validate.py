import pytest
from simplibs.base.exceptions import SimpleDefinitionError, SimpleBaseError, SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods import validate


class Age(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value > 0


class Anything(SimpleConstant):
    _type = int
    _default = 5


class Quiet(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return None


class Crashing(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value == 5:
            return True
        raise KeyError("missing")


class Custom(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value == 5:
            return True
        raise SimpleDefinitionError(error_name="OWN_ERROR", exception=ValueError)


class Explaining(SimpleConstant):
    _type = int
    _default = 5

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        if value < 0:
            return cls.bool_or_raise_validate_error(value, "must not be negative", return_bool=return_bool)
        return True


def test_a_value_of_the_right_type_that_the_rule_accepts_is_valid() -> None:
    assert validate(Age, 3) is True
    assert validate(Age, 3, return_bool=True) is True


def test_a_class_without_its_own_rule_accepts_any_value_of_the_type() -> None:
    assert validate(Anything, -100) is True


def test_a_rule_that_returns_nothing_counts_as_accepted() -> None:
    assert validate(Quiet, 3) is True


def test_a_value_of_the_wrong_type_is_refused_with_the_type_error() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate(Age, "x")

    assert caught.value.error_name == "CONSTANT_VALUE_NOT_OF_TYPE_ERROR"


def test_the_rule_is_not_asked_when_the_type_is_wrong() -> None:
    asked = []

    class Watching(SimpleConstant):
        _type = int
        _default = 5

        @classmethod
        def _validate(cls, value, *, return_bool=False):
            asked.append(value)
            return True

    asked.clear()
    with pytest.raises(SimpleRuntimeError):
        validate(Watching, "x")

    assert asked == []


def test_a_value_that_the_rule_rejects_is_refused_with_the_rejected_value_error() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate(Age, -1)

    assert caught.value.error_name == "CONSTANT_VALIDATE_REJECTED_VALUE_ERROR"
    assert caught.value.value == -1
    assert isinstance(caught.value, ValueError)


@pytest.mark.parametrize("value", [-1, "x", None, 1.5], ids=["rejected", "wrong-type-text", "wrong-type-none", "wrong-type-float"])
def test_a_refused_value_gives_false_when_a_bool_is_asked_for(value) -> None:
    assert validate(Age, value, return_bool=True) is False


def test_an_error_of_the_simple_family_raised_by_the_rule_passes_through_unchanged() -> None:
    with pytest.raises(SimpleDefinitionError) as caught:
        validate(Custom, 7)

    assert caught.value.error_name == "OWN_ERROR"


def test_another_exception_raised_by_the_rule_is_wrapped_in_the_unexpected_error() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate(Crashing, 7)

    assert caught.value.error_name == "CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR"
    assert caught.value.value == 7
    assert isinstance(caught.value.exception, KeyError)


def test_any_exception_of_the_rule_gives_false_when_a_bool_is_asked_for() -> None:
    assert validate(Crashing, 7, return_bool=True) is False
    assert validate(Custom, 7, return_bool=True) is False


def test_the_rule_may_explain_its_rejection_through_the_helper() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate(Explaining, -4)

    assert caught.value.error_name == "CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR"
    assert validate(Explaining, -4, return_bool=True) is False


class Truthy(SimpleConstant):
    """A rule that returns the value itself when it is falsy (`value and value > 0`)."""
    _type = int
    _default = 1

    @classmethod
    def _validate(cls, value, *, return_bool=False):
        return value and value > 0


def test_a_rule_that_returns_zero_is_a_mistake_of_the_rule_not_an_acceptance() -> None:
    with pytest.raises(SimpleRuntimeError) as caught:
        validate(Truthy, 0)

    assert caught.value.error_name == "CONSTANT_VALIDATE_INVALID_RETURN_ERROR"
    assert isinstance(caught.value, TypeError)


def test_the_boolean_mode_says_false_for_a_rule_that_answers_with_another_type() -> None:
    assert validate(Truthy, 0, return_bool=True) is False
    assert Truthy.is_valid(0) is False


def test_the_rule_that_answers_true_or_none_or_false_is_still_understood() -> None:
    assert validate(Truthy, 5) is True
    assert validate(Quiet, 5) is True
    assert validate(Age, -1, return_bool=True) is False
