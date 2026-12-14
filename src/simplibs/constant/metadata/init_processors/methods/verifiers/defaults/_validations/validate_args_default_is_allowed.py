from typing import Any
from simplibs.base.exceptions import SimpleDefinitionError


def validate_args_default_is_allowed(
    param_name: str,
    value: Any,
    expected_by_name: dict[str, Any],
    exception_info: tuple[str, str, str],
    expected_structure: tuple[str, ...],
) -> None:
    """Check that the contract expects a default for the parameter at all.

    Args:
        param_name: The parameter that has a default.
        value: The default the method declares.
        expected_by_name: The expected defaults by the name of their parameter.
        exception_info: `(class_name, method_name, context)` of the method, from `exception_info_for_classmethod`.
        expected_structure: Lines that show the expected shape of the method; they end the fix.
    """

    # 1. Quiet exit: the contract has a default for it
    if param_name in expected_by_name:
        return

    # 2. The facts for the message
    class_name, method_name, context = exception_info

    # 3. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR",
        label=param_name,
        value=value,
        expected="No default value.",
        problem=f"Parameter '{param_name}' has a default value, but its contract has none.",
        context=context,
        how_to_fix=(
            f"Remove the default of '{param_name}'; the framework injects the defaults it needs.",
        ) + expected_structure,
        exception=ValueError,
    )


_DESIGN_NOTES = """
# validate_args_default_is_allowed — A Default Where the Contract Has None

## Purpose
A default on a parameter that the contract gives no default (such as `value` of `_validate`) would be
dropped when the engine injects its own. The card says so, instead of leaving the author to believe that the
default took effect.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=ValueError`, so a plain `except ValueError` catches
it as well. `error_name` is `CONSTANT_METHOD_ARGS_DEFAULT_NOT_EXPECTED_ERROR`. The fix says to remove
the default.
"""
