import pytest
from simplibs.base.exceptions import SimpleRuntimeError
from simplibs.constant import SimpleConstant
from simplibs.constant._methods._validations import raise_unexpected_validation_error
from simplibs.exception.testing import assert_exception_function


class Age(SimpleConstant):
    _type = int
    _default = 5


@pytest.mark.parametrize(
    ("value", "original"),
    [(5, KeyError("k")), ("x", ZeroDivisionError("division")), (None, RuntimeError("boom"))],
    ids=["key-error", "zero-division", "runtime"],
)
def test_raise_unexpected_validation_error_contract(subtests, value, original) -> None:
    class_name = Age.__name__

    exc = assert_exception_function(
        subtests,
        raise_unexpected_validation_error,
        invalid_params=(Age, value, original),
        exception_type=SimpleRuntimeError,
        error_name="CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR",
        label="value",
        expected="A value that satisfies the user-defined validation logic.",
        value=value,
        problem=f"The value could not be validated successfully. An unexpected exception occurred during validation in '{class_name}'.",
        context=f"The validation pipeline for '{class_name}' intercepted an exception raised inside the user-defined '_validate' method. This may indicate either an invalid value or an internal error in the validation logic.",
        how_to_fix=(
            "Review the intercepted exception shown at the end of this error message to determine whether the issue is caused by invalid input or a bug in the '_validate' method.",
            "If you intend to raise custom validation errors, ensure they inherit from 'SimpleBaseError' so they are handled as expected.",
            "If the error is unintended, verify that the validation logic does not perform unsafe operations or rely on assumptions that may not hold.",
        ),
        exception=original,
        verbose=False,
    )

    assert isinstance(exc, type(original))
