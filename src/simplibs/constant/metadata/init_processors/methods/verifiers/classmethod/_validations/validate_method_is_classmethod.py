from typing import Any
from simplibs.base.exceptions import SimpleDefinitionError


def validate_method_is_classmethod(
    raw_method: Any,
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the declared method is decorated with `@classmethod`.

    Args:
        raw_method: The raw attribute from the class `__dict__`.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Only a plain function reaches the card
    if not isinstance(raw_method, classmethod):
        # 1.1 The facts for the message
        class_name, method_name, context = exception_info

        # 1.2 The card
        raise SimpleDefinitionError(
            error_name="CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR",
            label=method_name,
            value=raw_method,
            problem=f"'{class_name}.{method_name}' is not a classmethod.",
            expected="A method decorated with '@classmethod'.",
            how_to_fix=(
                f"Add '@classmethod' to '{method_name}'.",
                "Without this decorator, the system cannot bind the method correctly.",
            ) + expected_structure,
            context=context,
            exception=TypeError,
        )


_DESIGN_NOTES = """
# validate_method_is_classmethod — The Method Is a classmethod

## Purpose
The engine binds the method to the class, which needs a `classmethod`.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_NOT_CLASSMETHOD_ERROR`. The fix says to add
`@classmethod`.
"""
