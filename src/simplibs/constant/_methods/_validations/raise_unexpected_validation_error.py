from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleConstantProtocol


def raise_unexpected_validation_error(
    cls: "SimpleConstantProtocol",
    value: Any,
    original_exception: Exception,
) -> NoReturn:
    """Raise the error for an unexpected exception that escaped the user's `_validate`.

    Args:
        cls: The constant class.
        value: The value being validated.
        original_exception: The intercepted exception.
    """

    # 1. The class name for the message
    class_name = cls.__name__

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR",
        label="value",
        value=value,
        expected="A value that satisfies the user-defined validation logic.",
        problem=(
            f"The value could not be validated successfully. "
            f"An unexpected exception occurred during validation in '{class_name}'."
        ),
        context=(
            f"The validation pipeline for '{class_name}' intercepted an exception "
            f"raised inside the user-defined '_validate' method. "
            f"This may indicate either an invalid value or an internal error in the validation logic."
        ),
        how_to_fix=(
            "Review the intercepted exception shown at the end of this error message "
            "to determine whether the issue is caused by invalid input or a bug in "
            "the '_validate' method.",
            "If you intend to raise custom validation errors, ensure they inherit "
            "from 'SimpleBaseError' so they are handled as expected.",
            "If the error is unintended, verify that the validation logic does not "
            "perform unsafe operations or rely on assumptions that may not hold."
        ),
        exception=original_exception,
    )


_DESIGN_NOTES = """
# raise_unexpected_validation_error — An Exception Inside `_validate`

## Purpose
`validate` lets a `SimpleBaseError` through, and wraps any other exception in this card so the
failure is reported in the same form.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=` set to the exception that was intercepted, so the card
shows its cause. `error_name` is `CONSTANT_VALIDATE_UNEXPECTED_EXCEPTION_ERROR`. The fix says to
read the intercepted exception, and to derive custom errors from `SimpleBaseError`.
"""
