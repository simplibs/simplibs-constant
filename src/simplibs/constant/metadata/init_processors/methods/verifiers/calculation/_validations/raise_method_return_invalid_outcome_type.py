from typing import Any, TYPE_CHECKING, NoReturn
from types import UnionType
from simplibs.base.exceptions import SimpleDefinitionError
# Outers
from ..._exceptions_helpers import exception_info_for_classmethod
from ......._tools import format_type_name
# Annotations
if TYPE_CHECKING:
    from .......protocols import SimpleClassLike


def raise_method_return_invalid_outcome_type(
    calculated_value: Any,
    expected_return_type: type | UnionType,
    owner_class: "SimpleClassLike",
    method_name: str,
    return_hint: str = "",
) -> NoReturn:
    """Raise the error for a method that returned a value of an unexpected type.

    Args:
        calculated_value: What the method returned.
        expected_return_type: The expected return type.
        owner_class: The class that defines the method.
        method_name: The name of the method in the class.
        return_hint: A line for the fix; empty for none.
    """

    # 1. The facts for the message
    class_name, method_name, context = exception_info_for_classmethod(owner_class, method_name)

    # 2. The type names for the message
    expected_type_name = format_type_name(expected_return_type)
    calculated_type_name = type(calculated_value).__name__

    # 3. The lines of the fix; the hint of the caller only when there is one
    how_to_fix = (
        "Inspect the method logic and ensure the returned value matches the expected type.",
        *((return_hint,) if return_hint else ()),
        f"Modify the method so that it returns an instance of '{expected_type_name}'.",
        "The return type is fixed by the contract of the method.",
        "Example:",
        "    @classmethod",
        f"    def {method_name}(cls, ...) -> {expected_type_name}:",
        f"        return ...  # Must be an instance of {expected_type_name}",
    )

    # 4. The card
    raise SimpleDefinitionError(
        error_name="CONSTANT_METHOD_RETURN_TYPE_ERROR",
        label=method_name,
        value=calculated_value,
        expected=expected_type_name,
        problem=f"Method '{method_name}' returned an invalid type '{calculated_type_name}'.",
        context=context,
        how_to_fix=how_to_fix,
        exception=TypeError,
    )


_DESIGN_NOTES = """
# raise_method_return_invalid_outcome_type — The Method Returned the Wrong Type

## Purpose
Checks the result of the dry run against the type the contract of the method expects.

## Exception Card Design
Raises `SimpleDefinitionError` with `exception=TypeError`, so a plain `except TypeError` catches it
as well. `error_name` is `CONSTANT_METHOD_RETURN_TYPE_ERROR`. The fix repeats the expected type and
shows a code example; the hint of the caller (`return_hint`) comes first when there is one.
"""
