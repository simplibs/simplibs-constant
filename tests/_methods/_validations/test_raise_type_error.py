import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods._validations import raise_type_error
from simplibs.exception.testing import assert_exception_function


class Age(SimpleConstant):
    _type = int
    _default = 5


class Name(SimpleConstant):
    _type = str | bytes
    _default = "x"


@pytest.mark.parametrize(
    ("cls", "value"),
    [(Age, "text"), (Age, None), (Name, 5), (Name, [1])],
    ids=["int-text", "int-none", "union-number", "union-list"],
)
def test_raise_type_error_contract(subtests, cls, value) -> None:
    class_name = cls.__name__
    expected_types = cls.meta.value_type_name

    exc = assert_exception_function(
        subtests,
        raise_type_error,
        invalid_params=(cls, value),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALUE_NOT_OF_TYPE_ERROR",
        label="value",
        expected=f"An instance of type '{expected_types}'.",
        value=value,
        problem=f"The provided value does not match the required type for constant '{class_name}'.",
        context=f"Runtime type enforcement for '{class_name}' requires a value of type {expected_types}.",
        how_to_fix=(
            f"Ensure that the provided value is an instance of: {expected_types}.",
            "Check whether any unintended type conversion or transformation occurs before this validation.",
        ),
        exception=TypeError,
        verbose=False,
    )

    assert isinstance(exc, TypeError)
