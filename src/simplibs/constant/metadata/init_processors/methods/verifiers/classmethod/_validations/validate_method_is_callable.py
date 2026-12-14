from typing import Any
from simplibs.base.exceptions import SimpleDefinitionError


def validate_method_is_callable(
    raw_method: Any,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the declared method is callable.

    Args:
        raw_method: The raw attribute from the class `__dict__`.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a non-callable reaches the card
    if not callable(raw_method):
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_NOT_CALLABLE_ERROR",
            label=method_name,
            value=raw_method,
            problem=f"'{class_name}.{method_name}' is not callable.",
            expected="A callable classmethod.",
            how_to_fix=(
                f"Ensure '{method_name}' is defined as a function.",
                "Verify it was not overwritten by a data attribute.",
            ) + expected_structure,
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_method_is_callable — The Method Is Callable

## Purpose
A data attribute may have replaced the method.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_NOT_CALLABLE_ERROR`. The fix says to define a function.
"""
