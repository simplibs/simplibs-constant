import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods import bool_or_raise_validate_error
from simplibs.exception.testing import assert_exception_function


class Age(SimpleConstant):
    _type = int
    _default = 5


class Name(SimpleConstant):
    _type = str | bytes
    _default = "x"


@pytest.mark.parametrize(
    ("cls", "value", "problem"),
    [(Age, -1, "must not be negative"), (Name, "", "must not be empty")],
    ids=["int", "union"],
)
def test_bool_or_raise_validate_error_contract(subtests, cls, value, problem) -> None:
    exc = assert_exception_function(
        subtests,
        bool_or_raise_validate_error,
        invalid_params=(cls, value, problem),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALIDATE_CUSTOM_REJECTION_ERROR",
        label="value",
        expected=f"A valid configuration for '{cls.__name__}'.",
        value=value,
        problem=problem,
        context=f"Triggered inside custom validation of '{cls.__name__}'.",
        how_to_fix=(
            f"Ensure that the data provided to '{cls.__name__}' meets the validation criteria.",
            f"The expected base type or format is '{cls.meta.value_type_name}'.",
        ),
        exception=ValueError,
        verbose=False,
    )

    assert isinstance(exc, ValueError)


def test_the_helper_gives_false_when_a_bool_is_asked_for() -> None:
    assert bool_or_raise_validate_error(Age, -1, "must not be negative", return_bool=True) is False
