from typing import Any, NoReturn, TYPE_CHECKING
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleConstantProtocol


def raise_type_error(
    cls: "SimpleConstantProtocol",
    value: Any,
) -> NoReturn:
    """Raise the error for a value that is not an instance of the constant's `_type`.

    Args:
        cls: The constant class.
        value: The rejected value.
    """

    # 1. The facts for the message
    expected_types = cls.meta.value_type_name
    class_name = cls.__name__

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALUE_NOT_OF_TYPE_ERROR",
        label="value",
        value=value,
        expected=f"An instance of type '{expected_types}'.",
        problem=(
            f"The provided value does not match the required type for constant "
            f"'{class_name}'."
        ),
        context=(
            f"Runtime type enforcement for '{class_name}' requires a value of "
            f"type {expected_types}."
        ),
        how_to_fix=(
            f"Ensure that the provided value is an instance of: {expected_types}.",
            "Check whether any unintended type conversion or transformation "
            "occurs before this validation.",
        ),
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_type_error — A Value of the Wrong Type

## Purpose
Raised by `validate_type` when `isinstance` fails and `return_bool` is not set.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=TypeError`, so a plain `except TypeError` catches it as
well. `error_name` is `CONSTANT_VALUE_NOT_OF_TYPE_ERROR`. The fix points at unintended conversions
before the validation.
"""
