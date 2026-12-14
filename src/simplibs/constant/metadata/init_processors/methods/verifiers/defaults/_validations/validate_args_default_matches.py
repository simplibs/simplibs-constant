from typing import Any
from simplibs.base.exceptions import SimpleDefinitionError


def validate_args_default_matches(
    param_name: str,
    value: Any,
    expected_by_name: dict[str, Any],
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the default of a parameter is the one the contract expects.

    Args:
        param_name: The parameter that has a default (it has an expected one).
        value: The default the method declares.
        expected_by_name: The expected defaults by the name of their parameter.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Quiet exit: the default is the expected one
    expected_value = expected_by_name[param_name]
    if value == expected_value:
        return

    # 2. The facts for the message
    class_name, method_name, context = exception_info

    # 3. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR",
        label=param_name,
        value=value,
        expected=repr(expected_value),
        problem=f"Parameter '{param_name}' has an incorrect default value.",
        context=context,
        how_to_fix=(
            f"Set the default value of '{param_name}' to '{expected_value}'.",
            "Or remove the default entirely; the framework will inject it automatically.",
        ) + expected_structure,
        exception=ValueError,
    )


_DESIGN_NOTES = """
# validate_args_default_matches — The Default Is the Expected One

## Purpose
The defaults of a method are part of its contract: they come from the definitions of the layer. A default
that differs is an attempt to override them.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `CONSTANT_METHOD_ARGS_DEFAULT_MISMATCH_ERROR`. The fix says to set the
expected value or to remove the default.
"""
