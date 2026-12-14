from typing import TYPE_CHECKING, NoReturn
from simplibs.base.exceptions import SimpleRuntimeError
# Annotations
if TYPE_CHECKING:
    from ...protocols import SimpleConstantProtocol


def raise_missing_value_error(
    cls: "SimpleConstantProtocol",
) -> NoReturn:
    """Raise the error for `None` given to `normalize` without `process_none=True`.

    Args:
        cls: The constant class.
    """

    # 1. The facts for the message
    class_name = cls.__name__
    expected_type = cls.meta.value_type_name

    # 2. The card
    raise SimpleRuntimeError(
        error_name="CONSTANT_VALUE_IS_NONE_ERROR",
        label="value",
        value=None,
        expected=f"A valid instance of type '{expected_type}' (not None).",
        problem=f"The class '{class_name}' requires a concrete value, but received None.",
        context=(
            f"Normalization phase for '{class_name}' rejected a None value because "
            f"a constant never holds None."
        ),
        how_to_fix=(
            "Provide a valid value or an instance of the required type.",
            "If you want the system to automatically substitute the default value "
            "when None is provided, call the method with 'process_none=True'.",
        ),
        exception=ValueError,
    )


_DESIGN_NOTES = """
# raise_missing_value_error — None Is Not a Value

## Purpose
A constant always holds a concrete value, so `None` is rejected unless the caller asks for the
default to be used instead.

## Exception Card Design
Raises `SimpleRuntimeError` with `exception=ValueError`, so a plain `except ValueError` catches it
as well. `error_name` is `CONSTANT_VALUE_IS_NONE_ERROR`. The fix names `process_none=True`.
"""
