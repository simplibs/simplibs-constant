from typing import TYPE_CHECKING, Any
from simplibs.base.exceptions import SimpleDefinitionError
# Annotations
if TYPE_CHECKING:
    from .......protocols import ClassMethodProtocol


def validate_kwargs_defaults(
    expected_kwargs_defaults: dict[str, Any],
    bound_method: "ClassMethodProtocol",
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the defaults of the keyword-only parameters are the expected ones.

    Args:
        expected_kwargs_defaults: The expected defaults by name.
        bound_method: The method bound to its class.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. The defaults the method has
    method_kwargs_defaults = bound_method.__func__.__kwdefaults__ or {}
    if not method_kwargs_defaults:
        return

    # 2. The facts for the message
    class_name, method_name, context = exception_info

    # 3. Compare each default
    for name, value in method_kwargs_defaults.items():
        expected_value = expected_kwargs_defaults.get(name)
        if value != expected_value:
            # 3.1 A mismatch: the card
            raise SimpleDefinitionError(
                error_name="CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR",
                label=name,
                value=value,
                expected=repr(expected_value),
                problem=f"Parameter '{name}' has an incorrect default value.",
                context=context,
                how_to_fix=(
                    f"Set the default value of '{name}' to '{expected_value}'.",
                    "Or remove the default entirely; the framework will inject it automatically.",
                ) + expected_structure,
                exception=ValueError,
            )


_DESIGN_NOTES = """
# validate_kwargs_defaults — Defaults of Keyword Parameters

## Purpose
The mirror of `validate_args_defaults` for keyword-only parameters.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `CONSTANT_METHOD_KWARGS_DEFAULT_MISMATCH_ERROR`. The fix says to set the
expected value or to remove the default.
"""
